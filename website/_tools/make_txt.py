#!/usr/bin/env python3
"""
Make the plain-text downloads of the SARIT corpus site.

Every text listed in data/catalogue.json (written by extract.py) is converted from its
TEI file with the XSLT stylesheet tei-to-txt.xsl, and written to data/txt/<id>.txt.
The files are made during the GitHub Actions build and are not committed.

Usage:  python3 website/_tools/make_txt.py --repo . --gretil _gretil --data website/data
"""
import argparse, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))


def tidy(s):
    """Tidy the whitespace left by the stylesheet."""
    s = s.replace('\u2028', '\n')
    s = re.sub(r'[ \u00a0]+', ' ', s)              # runs of spaces
    s = re.sub(r' *\n *', '\n', s)                 # spaces at the ends of lines
    s = re.sub(r'\n{3,}', '\n\n', s)               # at most one blank line
    s = re.sub(r'\[ +', '[', s)
    s = re.sub(r' +\]', ']', s)
    return s.strip('\n') + '\n'


def preamble(t, url):
    """Title, author, source edition and licence of a text, from its catalogue record."""
    lines = [t['title']]
    if t.get('subtitle'):
        lines.append(t['subtitle'])
    authors = ', '.join(x for x in t.get('authors') or [] if x)
    if authors:
        lines.append('Author: ' + authors)
    for s in t.get('source') or []:
        lines.append('Source: ' + s)
    for s in t.get('gretilHeader') or []:
        lines.append('GRETIL: ' + s)
    for s in t.get('resp') or []:
        lines.append('Responsibility: ' + s)
    if t.get('licence'):
        lines.append('Licence: ' + t['licence'])
    lines.append('TEI source: ' + url)
    lines.append('Plain text made from the TEI file by the SARIT Corpora site. '
                 'Notes are given in [square brackets]; variant readings are left out.')
    return '\n'.join(re.sub(r'\s+', ' ', x).strip() for x in lines) + '\n' + '=' * 70 + '\n\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--gretil', default='')
    ap.add_argument('--data', default='website/data')
    ap.add_argument('--xsl', default=os.path.join(HERE, 'tei-to-txt.xsl'))
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    groot = os.path.abspath(a.gretil) if a.gretil else repo
    cat = json.load(open(os.path.join(a.data, 'catalogue.json'), encoding='utf-8'))
    xslt = etree.XSLT(etree.parse(a.xsl))
    out = os.path.join(a.data, 'txt')
    os.makedirs(out, exist_ok=True)
    parser = etree.XMLParser(huge_tree=True, recover=True, resolve_entities=False, no_network=True)
    total, bad = 0, 0
    for t in cat:
        root = groot if t['coll'] == 'GRETIL' else repo
        path = os.path.join(root, t['file'])
        url = 'https://github.com/%s/blob/%s/%s' % (t['repo'], t.get('branch', 'main'), t['file'])
        try:
            raw = open(path, 'rb').read()
            raw = re.sub(rb'^(\s*<\?xml[^>]*\?>)[^<]+', rb'\1\n', raw)   # stray characters before the root
            doc = etree.ElementTree(etree.fromstring(raw, parser))
            txt = preamble(t, url) + tidy(str(xslt(doc)))
        except Exception as e:
            print('!! %s: %s' % (t['file'], e), file=sys.stderr)
            bad += 1
            continue
        with open(os.path.join(out, t['id'] + '.txt'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(txt)
        total += len(txt.encode('utf-8'))
    print('plain-text files: %d written, %d failed, %.1f MB' % (len(cat) - bad, bad, total / 1e6), file=sys.stderr)


if __name__ == '__main__':
    main()
