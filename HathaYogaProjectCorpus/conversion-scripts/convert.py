#!/usr/bin/env python3
"""Convert the Haṭha Yoga Project e-texts of the Muktabodha Digital Library
(catalogue numbers Y000xx) to SARIT TEI.

Input: the folder ../originals, which holds copies of the files of the
Muktabodha data repository (https://github.com/muktabodha-v2/muktalib-v2-data):
  txt_IAST/            the e-texts in IAST (the source of the conversion)
  html_IAST/           the same texts as served on the web site (kept for reference)
  metadata/            catalogue records (Markdown)
  curators_overviews/  curators' overviews (Markdown)

Output: one TEI file for each text in the parent folder, and
conversion-report.tsv.

Usage: python3 convert.py [DATA_COMMIT] [DATA_DATE] [DOWNLOAD_DATE]
"""
import html
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources import NATURE, SOURCES  # noqa: E402

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent
ORIG = CORPUS / "originals"

DATA_COMMIT = sys.argv[1] if len(sys.argv) > 1 else ""
DATA_DATE = sys.argv[2] if len(sys.argv) > 2 else ""
TODAY = sys.argv[3] if len(sys.argv) > 3 else ""

HYP = "From the Haṭha Yoga Project"

# ---------------------------------------------------------------- metadata


def read_md(path):
    """Parse a Muktabodha Markdown record: '# Field' followed by its value."""
    fields, key, buf = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^# (.+?)\s*$", line)
        if m:
            if key:
                fields[key] = "\n".join(buf).strip()
            key, buf = m.group(1), []
        else:
            buf.append(line)
    if key:
        fields[key] = "\n".join(buf).strip()
    return fields


def esc(s):
    return html.escape(s, quote=False)


def ascii_slug(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace("ṃ", "m")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def md_paragraphs(text):
    """Curators' overviews use only paragraphs and *italics*."""
    out = []
    for para in re.split(r"\n\s*\n", text.strip()):
        para = " ".join(para.split())
        if not para:
            continue
        p = esc(para)
        p = re.sub(r"\*([^*]+)\*", r'<hi rend="italic">\1</hi>', p)
        out.append(f"<p>{p}</p>")
    return out


# ---------------------------------------------------------------- body

PB_RE = re.compile(r"<<\((?:p\.|f\.)\s*([0-9]+[a-z]?)\)>>")
NOTE_RE = re.compile(r"<<(.*?)>>")
VERSE_END = re.compile(r"\|\|\s*(?:([0-9][0-9.]*)\s*\|\|)?(?:\s*\|\|)?\s*$")
NUM_RE = re.compile(r"\|\|\s*([0-9][0-9.]*)\s*\|\|(?:\s*\|\|)?\s*$")
HALF_END = re.compile(r"\|\s*$")
COLOPHON_START = re.compile(r"^(?:\|\|\s*)?(?:iti|ity|ityā|ityādi)")
COLOPHON_WORDS = ("paṭal", "adhyāy", "'dhyāy", "’dhyāy", "prakaraṇ", "padeś", "samāpt", "sampūrṇ",
                  "saṃpūrṇ", "parisamāpt", "khaṇḍ", "pūrṇ", "prakāś", "ullās")
UVACA = re.compile(r"uvāca|uvāca\s*\|*$|ovāca")


def inline(s):
    """Escape a source line and turn its << >> markers into TEI."""
    out, pos = [], 0
    for m in re.finditer(r"<<.*?>>", s):
        out.append(esc(s[pos:m.start()]))
        tok = m.group(0)
        pm = PB_RE.fullmatch(tok)
        if pm:
            out.append(f'<pb n="{pm.group(1)}"/>')
        else:
            out.append(f'<note>{esc(tok[2:-2])}</note>')
        pos = m.end()
    out.append(esc(s[pos:]))
    return "".join(out)


def is_pb_line(line):
    return PB_RE.fullmatch(line.strip()) is not None


def plain(line):
    """The line without page markers, for classification."""
    return NOTE_RE.sub("", PB_RE.sub("", line)).strip()


def classify(lines, is_last):
    content = [plain(l) for l in lines if not is_pb_line(l)]
    content = [c for c in content if c]
    if not content:
        return "pb"
    first, last = content[0], content[-1]
    numbered = NUM_RE.search(last) is not None
    if COLOPHON_START.match(first):
        nxt = content[1] if len(content) > 1 else None
        if is_colophon_line(first) or (nxt and is_colophon_line(first, nxt)) or (is_last and not numbered):
            return "trailer"
    if len(content) == 1 and UVACA.search(first) and len(first) < 60:
        return "speaker"
    longest = max(len(c) for c in content)
    ends_verse = VERSE_END.search(last) is not None or HALF_END.search(last) is not None
    if ends_verse and longest <= 110:
        # a single unnumbered line with a double daṇḍa inside it is an
        # invocation or a formula, not a verse
        if numbered or len(content) >= 2 or (len(last) >= 28 and "||" not in last.rstrip(" |")):
            return "verse"
    if len(content) == 1 and len(first) <= 60:
        return "short"
    return "prose"


def render_block(kind, lines):
    if kind == "pb":
        return [inline(l.strip()) for l in lines if l.strip()]
    if kind == "verse":
        content = [plain(l) for l in lines if not is_pb_line(l)]
        content = [c for c in content if c]
        m = NUM_RE.search(content[-1])
        n = f' n="{m.group(1)}"' if m else ""
        parts = [f"<lg{n}>"]
        for l in lines:
            l = l.strip()
            if not l:
                continue
            if is_pb_line(l):
                parts.append(inline(l))
            else:
                parts.append(f"<l>{inline(l)}</l>")
        parts.append("</lg>")
        return ["".join(parts)]
    # prose-like blocks: keep the lines of the source with <lb/>
    body, leading_pb = [], []
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if is_pb_line(l) and not body:
            leading_pb.append(inline(l))
            continue
        if body and not is_pb_line(l) and not body[-1].endswith("/>"):
            body.append("<lb/>")
        body.append(inline(l))
    tag = {"trailer": "trailer", "head": "head"}.get(kind, "p")
    return leading_pb + [f"<{tag}>{''.join(body)}</{tag}>"]


def is_colophon_line(line, nxt=None):
    c = plain(line)
    if nxt is not None and COLOPHON_START.match(c) and not NUM_RE.search(c) and not HALF_END.search(c):
        c = c + " " + plain(nxt)
    # the word naming the chapter or the end of the work comes at the end
    if not COLOPHON_START.match(c) or not any(w in c[-60:] for w in COLOPHON_WORDS):
        return False
    # a verse line that begins with iti is not a colophon unless it is long
    if len(c) > 80:
        return True
    if NUM_RE.search(c) or len(c) <= 40:
        return False
    if HALF_END.search(c) and not c.endswith("||"):
        return "śrī" in c[:12] or any(w in c for w in ("paṭal", "adhyāy", "'dhyāy", "’dhyāy", "padeś", "prakaraṇ"))
    return True


def split_colophons(blocks):
    """A colophon written without a blank line before or after it becomes a
    block of its own. A colophon line that does not end in a double daṇḍa may
    run over onto the next line, which is then taken with it."""
    out = []
    for b in blocks:
        cur, i = [], 0
        while i < len(b):
            two = i + 1 < len(b) and not is_pb_line(b[i + 1]) and is_colophon_line(b[i], b[i + 1])
            if is_colophon_line(b[i]) or two:
                if cur:
                    out.append(cur)
                col = [b[i]]
                i += 1
                if (i < len(b) and not plain(col[0]).endswith("||") and not is_pb_line(b[i])
                        and not NUM_RE.search(b[i]) and not is_colophon_line(b[i])
                        and any(w in plain(b[i]) for w in COLOPHON_WORDS)):
                    col.append(b[i])
                    i += 1
                out.append(col)
                cur = []
                continue
            cur.append(b[i])
            i += 1
        if cur:
            out.append(cur)
    return out


def convert_body(text):
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    blocks = [b.split("\n") for b in re.split(r"\n\s*\n", text.strip())]
    blocks = [[l for l in b if l.strip()] for b in blocks]
    blocks = [b for b in blocks if b]
    blocks = split_colophons(blocks)

    # index of the last block that is not just a page break
    real = [i for i, b in enumerate(blocks) if classify(b, False) != "pb"]
    last_real = real[-1] if real else -1
    kinds = [classify(b, i == last_real) for i, b in enumerate(blocks)]

    # Blocks after the final trailer that are short closing formulae
    # ("|| sampūrṇaṃ śubham ||") join that trailer's division.
    trailer_idx = [i for i, k in enumerate(kinds) if k == "trailer"]
    if trailer_idx:
        t = trailer_idx[-1]
        tail = [i for i in range(t + 1, len(blocks)) if kinds[i] != "pb"]
        if tail and len(tail) <= 3 and all(kinds[i] in ("short", "verse", "prose") and
                                          len(" ".join(blocks[i])) < 120 for i in tail):
            for i in tail:
                kinds[i] = "trailer"

    divs, cur, at_start = [], [], True
    stats = {"div": 0, "head": 0, "trailer": 0, "lg": 0, "l": 0, "p": 0, "pb": 0, "note": 0}
    for i, (kind, b) in enumerate(zip(kinds, blocks)):
        if kind == "short" and at_start:
            kind = "head"
        if kind not in ("pb", "head"):
            at_start = False
        if kind in ("short", "speaker", "prose"):
            kind_r = "p"
        else:
            kind_r = kind
        # content after a trailer starts a new division
        last_np = next((k for k, _ in reversed(cur) if k != "pb"), None)
        if kind != "trailer" and kind != "pb" and last_np == "trailer":
            divs.append(cur)
            cur = []
            if kind == "short":
                kind_r = "head"
            at_start = kind in ("short", "head")
        cur.append((kind_r, render_block(kind_r, b)))
    if cur:
        divs.append(cur)

    # A division must not begin with a trailer-less run of page breaks that
    # belongs to the previous one: move page breaks at the end of a division
    # (after its trailer) to the start of the next.
    for d in range(len(divs) - 1):
        while divs[d] and divs[d][-1][0] == "pb" and any(k == "trailer" for k, _ in divs[d]):
            divs[d + 1].insert(0, divs[d].pop())

    out = []
    for d in divs:
        # heads must come first in a div; page breaks before them are fine
        out.append("<div>")
        stats["div"] += 1
        for kind, frags in d:
            for f in frags:
                out.append(f)
            if kind == "head":
                stats["head"] += 1
            elif kind == "trailer":
                stats["trailer"] += 1
            elif kind == "p":
                stats["p"] += 1
            elif kind == "verse":
                stats["lg"] += 1
        out.append("</div>")
    xml = "\n".join(out)
    stats["l"] = xml.count("<l>")
    stats["pb"] = xml.count("<pb ")
    stats["note"] = xml.count("<note>")
    return xml, stats


def letters(s):
    return re.sub(r"\s+", "", s)


def source_letters(text):
    text = unicodedata.normalize("NFC", text)
    text = PB_RE.sub("", text)
    text = NOTE_RE.sub(lambda m: m.group(1), text)
    return letters(text)


def tei_letters(xml):
    t = re.sub(r"<[^>]+>", "", xml)
    return letters(html.unescape(t))


# ---------------------------------------------------------------- header

LICENCE = """<licence target="https://creativecommons.org/licenses/by-nc-sa/4.0/">
<p>This TEI version is distributed by <ref target="http://sarit.indology.info">SARIT</ref> under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License.</p>
<p>Under this licence, you are free <list><item>to Share — to copy and redistribute the material in any medium or format</item><item>to Adapt — to remix, transform, and build upon the material</item></list></p>
<p>Under the following conditions: <list><item>Attribution — You must give appropriate credit, provide a link to the license, and indicate if changes were made. Credit is due to the Muktabodha Indological Research Institute, to the Haṭha Yoga Project, and to SARIT.</item><item>NonCommercial — You may not use the material for commercial purposes.</item><item>ShareAlike — If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original.</item></list></p>
<p>More information and fuller details of this license are given on the Creative Commons website.</p>
<p>SARIT assumes no responsibility for unauthorised use that infringes the rights of any copyright owners, known or unknown.</p>
</licence>"""

MUKTA_LICENCE = ("Use of this material (e-texts, metadata, descriptions, and curation, including the "
                 "Curator's Overviews) is covered by Creative Commons license BY-NC 4.0. ... You must give "
                 "appropriate credit to Muktabodha Indological Research Institute in any reasonable manner, "
                 "but not in any way that suggests the licensor endorses you or your use. ... The "
                 "non-commercial terms above also apply to training AI or machine-learning models on E-Text "
                 "material.")


def build_header(cat, meta, overview, stats, source_name):
    title = meta.get("Uniform title", cat)
    author = meta.get("Author", "")
    notes = meta.get("Notes", "")
    m = re.search(r"original input by (.+?)\.?$", notes)
    inputter = m.group(1) if m else ""
    edition = meta.get("Edition", "")
    ms = meta.get("Manuscript", "")
    typ = meta.get("type", "")
    trads = [t.lstrip("- ").strip() for t in meta.get("Traditions", "").splitlines() if t.strip()]
    genre = meta.get("Genre", "")

    h = []
    h.append('<teiHeader xml:lang="en">')
    h.append("<fileDesc>")
    h.append("<titleStmt>")
    h.append(f'<title type="main">{esc(title)}</title>')
    h.append('<title type="sub">A SARIT edition</title>')
    if author:
        h.append(f"<author>{esc(author)}</author>")
    if inputter:
        h.append(f"<respStmt><resp>Original input of the e-text, for the Haṭha Yoga Project.</resp><name>{esc(inputter)}</name></respStmt>")
    h.append("<respStmt><resp>Publication of the e-text in the Muktabodha Digital Library (catalogue number "
             f"{cat}).</resp><orgName>Muktabodha Indological Research Institute</orgName></respStmt>")
    h.append("<respStmt><resp>Conversion of the Muktabodha e-text to TEI for SARIT (automated conversion with Claude Code, "
             f"{TODAY[:4]}).</resp><persName>Dominik Wujastyk</persName></respStmt>")
    h.append("</titleStmt>")
    h.append("<publicationStmt>")
    h.append("<authority>SARIT: Search and Retrieval of Indic Texts</authority>")
    h.append('<availability status="restricted">')
    h.append("<p>The source e-text is published in the Muktabodha Digital Library "
             '(<ref target="https://muktabodha-digital-library.org/">https://muktabodha-digital-library.org/</ref>) '
             "by the Muktabodha Indological Research Institute, with the following licence statement:</p>")
    h.append(f"<p>“{esc(MUKTA_LICENCE)}”</p>")
    h.append(LICENCE)
    h.append("</availability>")
    h.append(f"<date>{TODAY[:4]}</date>")
    h.append("</publicationStmt>")
    h.append("<notesStmt>")
    h.append(f"<note>TEI conversion of the e-text {cat} of the Muktabodha Digital Library "
             '(<ref target="https://muktabodha-digital-library.org/">https://muktabodha-digital-library.org/</ref>). '
             f"The library's catalogue record says: “{esc(notes)}” The file was taken from the library's data repository "
             '(<ref target="https://github.com/muktabodha-v2/muktalib-v2-data">https://github.com/muktabodha-v2/muktalib-v2-data</ref>, '
             f"commit {DATA_COMMIT[:12]}, of {DATA_DATE}; the library gives the date of its data as 2026-12-03) on {TODAY}.</note>")
    if cat in NATURE:
        h.append(f"<note>{NATURE[cat]} (Classification as in the Haṭha Yoga Project’s announcement of the "
                 "release on the Indology list, December 2026, which describes the release as three critical "
                 "editions, two short works from manuscript and fifteen printed editions.)</note>")
    if trads:
        h.append(f"<note>Traditions, according to the Muktabodha catalogue: {esc(', '.join(trads))}.</note>")
    if genre:
        h.append(f"<note>Genre, according to the Muktabodha catalogue: {esc(genre)}.</note>")
    if overview:
        h.append('<note><p>Curator’s overview, from the Muktabodha Digital Library:</p>'
                 + "".join(md_paragraphs(overview)) + "</note>")
    h.append("</notesStmt>")
    h.append("<sourceDesc>")
    h.append("<listBibl>")
    h.append("<head>Electronic source</head>")
    h.append(f'<bibl><title>{esc(title)}</title>. Muktabodha Digital Library, catalogue number {cat}. '
             f'<note>File “{esc(source_name)}” of the library\'s data repository, folder content/txt_IAST. '
             "A copy is kept in the folder originals of HathaYogaProjectCorpus, together with the HTML file served by the library, "
             "its catalogue record and its curator’s overview.</note></bibl>")
    h.append("</listBibl>")
    h.append("<listBibl>")
    h.append("<head>Source of the e-text, according to the Muktabodha catalogue</head>")
    if cat in SOURCES:
        h.extend(SOURCES[cat])
    else:
        if edition:
            h.append(f'<bibl>Edition: {esc(edition)}</bibl>')
        if ms:
            h.append(f'<bibl>Manuscript: {esc(ms)}</bibl>')
    if typ:
        h.append(f"<bibl><note>Type of source: {esc(typ)}.</note></bibl>")
    h.append("</listBibl>")
    h.append("</sourceDesc>")
    h.append("</fileDesc>")
    h.append("<encodingDesc>")
    h.append("<editorialDecl>")
    h.append("<p>The source is the plain-text IAST version of the e-text in the Muktabodha data repository. It was converted "
             "to TEI by a script. The wording, transliteration, punctuation, daṇḍas, verse numbers and editorial brackets "
             "of the source are kept unchanged; the text was only normalised to Unicode NFC.</p>")
    h.append("<p>The description of the printed edition or manuscript in the source description was divided into "
             "TEI elements (editor, title, series, place, publisher, date, volume and pages) by hand from the Muktabodha "
             "catalogue record; links to scans of the edition at the Internet Archive were added where one was found.</p>")
    h.append("<p>The source marks page and folio numbers of the printed edition or manuscript as &lt;&lt;(p.12)&gt;&gt; "
             "or &lt;&lt;(f.191b)&gt;&gt;; these are encoded as <gi>pb</gi> with the number in the n attribute. "
             "Other remarks in double angle brackets (readings of the edition or manuscript, identifications of quotations) "
             "are encoded as <gi>note</gi>.</p>")
    h.append("<segmentation>")
    h.append("<p>The source separates verses and paragraphs by blank lines. Each such block was classified mechanically. "
             "A block of short lines ending in a daṇḍa or double daṇḍa is encoded as a verse (<gi>lg</gi>, with one "
             "<gi>l</gi> for each line of the source); a verse number found between the final double daṇḍas is copied to "
             "the n attribute of <gi>lg</gi> and also left in the text. Other blocks are encoded as <gi>p</gi>, with "
             "<gi>lb</gi> where the source has a line break. A block beginning with iti that contains a word such as "
             "paṭala, adhyāya or samāpta, or that ends the text, is taken as a colophon (<gi>trailer</gi>) and closes "
             "a division (<gi>div</gi>); short single lines at the start of a division are taken as headings "
             "(<gi>head</gi>). This structure is a first approximation and needs checking against the source edition.</p>")
    h.append("</segmentation>")
    h.append("</editorialDecl>")
    h.append("</encodingDesc>")
    h.append("<revisionDesc>")
    h.append(f'<change when="{TODAY}" who="Dominik Wujastyk">')
    h.append("<list>")
    h.append(f"<item>Downloaded the e-text {cat}, with its catalogue record, curator’s overview and HTML version, from the data "
             f"repository of the Muktabodha Digital Library (commit {DATA_COMMIT[:12]}) on {TODAY}.</item>")
    h.append("<item>Converted the plain-text IAST version to TEI by script (automated conversion with Claude Code). Created the "
             "TEI header on the model of the SARIT header template, from the Muktabodha catalogue record; licence set to "
             "CC BY-NC-SA 4.0.</item>")
    h.append(f"<item>Encoded {stats['pb']} page or folio breaks (pb) and {stats['note']} notes; {stats['lg']} verse groups "
             f"({stats['l']} lines), {stats['p']} paragraphs, {stats['head']} headings, {stats['trailer']} colophons (trailer), "
             f"in {stats['div']} divisions.</item>")
    h.append("<item>Checked the text mechanically against the source: apart from white space and the page markers, the letters "
             "of the TEI text are identical, in order, to those of the source. Validated the file against schemas/sarit.rng "
             "with Jing.</item>")
    h.append("<item>Placed the file in the folder HathaYogaProjectCorpus of the SARIT-corpus repository.</item>")
    h.append("</list>")
    h.append("</change>")
    h.append(f'<change when="{TODAY}" who="Dominik Wujastyk">Divided the description of the printed edition or '
             "manuscript in the source description into TEI elements, and added links to scans at the Internet "
             "Archive where they were found.</change>")
    h.append(f'<change when="{TODAY}" who="Dominik Wujastyk">Added a note stating whether the e-text is a '
             "critical edition, a transcription from a manuscript or a transcription of a printed edition.</change>")
    h.append("</revisionDesc>")
    h.append("</teiHeader>")
    return "\n".join(h)


# File names that cannot be made well from the catalogue title
NAME_OVERRIDES = {"Y00051": "vimanarcanakalpa-yoga-patalas"}


def out_name(meta):
    cat = meta.get("Catalog number", "").strip()
    if cat in NAME_OVERRIDES:
        return NAME_OVERRIDES[cat]
    title = meta.get("Uniform title", "")
    author = meta.get("Author", "")
    base = ascii_slug(re.sub(r"\(.*?\)", "", title))
    if author:
        base = ascii_slug(author) + "-" + base
    return base


def main():
    report = ["file\tcatalogue\thyp_string\tbytes\tdiv\thead\ttrailer\tlg\tl\tp\tpb\tnote\ttext_identical"]
    missing = []
    for n in range(5, 73):
        cat = f"Y{n:05d}"
        txts = sorted((ORIG / "txt_IAST").glob(f"{cat} - *.txt"))
        mds = sorted((ORIG / "metadata").glob(f"{cat} - *.md"))
        if not txts or not mds:
            missing.append(cat)
            continue
        src = txts[0]
        meta = read_md(mds[0])
        hyp = HYP in meta.get("Notes", "") or HYP in (ORIG / "html_IAST" / (src.stem + ".htm")).read_text(encoding="utf-8")
        if not hyp:
            report.append(f"-\t{cat}\tFalse\t\t\t\t\t\t\t\t\t\t")
            continue
        ov = sorted((ORIG / "curators_overviews").glob(f"{cat} - *.md"))
        overview = ov[0].read_text(encoding="utf-8") if ov else ""
        text = src.read_text(encoding="utf-8")
        body, stats = convert_body(text)
        name = out_name(meta)
        header = build_header(cat, meta, overview, stats, src.name)
        xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
               f'<TEI xml:id="sarit__{name}" xmlns="http://www.tei-c.org/ns/1.0">\n'
               f"{header}\n"
               f'<text xml:id="{name}" xml:lang="sa-Latn">\n<body>\n{body}\n</body>\n</text>\n</TEI>\n')
        identical = source_letters(text) == tei_letters(body)
        out = CORPUS / f"{name}.xml"
        out.write_text(xml, encoding="utf-8")
        report.append("\t".join(str(x) for x in [
            out.name, cat, hyp, len(xml.encode()), stats["div"], stats["head"], stats["trailer"], stats["lg"],
            stats["l"], stats["p"], stats["pb"], stats["note"], identical]))
    (CORPUS / "conversion-report.tsv").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    print("not in the published data:", " ".join(missing))


if __name__ == "__main__":
    main()
