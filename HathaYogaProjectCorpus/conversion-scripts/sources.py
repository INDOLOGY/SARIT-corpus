"""Structured bibliographical data for the sources of the Muktabodha e-texts.

Transcribed by hand from the "Edition" and "Manuscript" fields of the
Muktabodha catalogue records (originals/metadata). Links to scans were found
on archive.org in December 2026; a link is given only where the scan is of
the same edition (or, for the Skandapurāṇa, of the volume holding the
section). Each entry is a list of TEI fragments that build_header() puts in
the source description.
"""

IA = "https://archive.org/details/"


def scan(identifier, label="Scan at the Internet Archive"):
    return f'<ref type="url" target="{IA}{identifier}">{label}</ref>'


SKANDA = ('<title level="m">Śrīskandamahāpurāṇam</title>'
          '<pubPlace>Delhi</pubPlace><publisher>Nag Publishers</publisher>'
          '<date when="1987">1986–1987</date><extent>7 vols.</extent>')


def skanda(vol, section, ident):
    return [f'<bibl>{SKANDA}<biblScope unit="volume">{vol}</biblScope>'
            f'<biblScope unit="section">{section}</biblScope>'
            f'{scan(ident, f"Scan of vol. {vol} at the Internet Archive")}'
            '<note>Muktabodha cites the set (vols. 1–7, 1987) without naming the volume. The volume was '
            'chosen from the order of the khaṇḍas in this edition (one khaṇḍa a volume) and has not been '
            'checked against the scan.</note></bibl>']


SOURCES = {
    "Y00005": [
        '<msDesc><msIdentifier><settlement>Adyar (Chennai)</settlement>'
        '<repository>The Adyar Library and Research Centre</repository>'
        '<idno>TR470</idno></msIdentifier></msDesc>',
        '<bibl><note>Described in:</note> <editor>K. Parameswara Aithal</editor><editor>T. H. Visvanathan</editor>'
        '<editor>A. A. Ramanathan</editor>'
        '<title level="m">Descriptive Catalogue of Sanskrit Manuscripts in the Adyar Library</title>'
        '<biblScope unit="volume">8 (Sāṃkhya, Yoga, Vaiśeṣika and Nyāya)</biblScope>'
        '<pubPlace>Adyar</pubPlace><publisher>The Adyar Library and Research Centre</publisher>'
        '<date when="1972">1972</date><biblScope unit="page" from="293" to="294">293–294</biblScope>'
        + scan("adyar-dc", "Scan at the Internet Archive (all volumes; vol. 8 is the file “Adyar DC Vol.8”)")
        + '</bibl>'],
    "Y00009": [
        '<bibl><editor>James Mallinson</editor>'
        '<title level="m">The Khecarīvidyā of Ādinātha: A Critical Edition and Annotated Translation of an Early Text of Haṭhayoga</title>'
        '<series><title level="s">Routledge Studies in Tantric Traditions</title></series>'
        '<pubPlace>London</pubPlace><publisher>Routledge</publisher><date when="2007">2007</date></bibl>'],
    "Y00010": [
        '<bibl><editor>Janārdana Pāṇḍeya</editor>'
        '<title level="m">Gorakṣasaṃhitā</title><biblScope unit="part">1 (Prathamo Bhāgaḥ)</biblScope>'
        '<series><title level="s">Sarasvatībhavana Granthamālā</title><biblScope unit="volume">110</biblScope></series>'
        '<pubPlace>Varanasi</pubPlace><publisher>Sampurnanand Sanskrit Vishvavidyalaya</publisher>'
        '<date when="1976">1976</date>'
        + scan("chwP_goraksha-samhita-part-1-by-janardan-pandey-1976-sarasvati-bhavan-granth-mala-no.")
        + '</bibl>'],
    "Y00014": [
        '<bibl><editor>James Mallinson</editor>'
        '<title level="m">The Dattātreyayogaśāstra</title>'
        '<series><title level="s">Collection Indologie</title><biblScope unit="volume">162</biblScope></series>'
        '<series><title level="s">Haṭha Yoga Series</title><biblScope unit="volume">5</biblScope></series>'
        '<pubPlace>Pondicherry</pubPlace>'
        '<publisher>Institut Français de Pondichéry / École française d’Extrême-Orient</publisher>'
        '<date when="2024">2024</date></bibl>'],
    "Y00025": [
        '<bibl><editor>Gopīnātha Kavirāja</editor>'
        '<title level="m">Mahākālasaṃhitā (Kāmakalākhaṇḍa)</title>'
        '<pubPlace>Allahabad</pubPlace><publisher>Gaṅgānātha Jhā Kendrīya Saṃskṛta Vidyāpīṭha</publisher>'
        '<date when="1971">1971</date><biblScope unit="page" from="69" to="78">69–78</biblScope></bibl>'],
    "Y00031": [
        '<bibl><title level="m">Yogatārāvalī</title><note>Haṭha Yoga Project working edition.</note></bibl>'],
    "Y00038": [
        '<bibl><editor>Prahlad C. Divanji</editor>'
        '<title level="m">Yoga-yājñavalkya: A Treatise on Yoga as Taught by Yogī Yājñavalkya</title>'
        '<series><title level="s">B.B.R.A. Society Monograph</title><biblScope unit="volume">3</biblScope></series>'
        '<pubPlace>Bombay</pubPlace><publisher>Bombay Branch of the Royal Asiatic Society</publisher>'
        '<date when="1954">1954</date>' + scan("Divanji1954") + '</bibl>'],
    "Y00041": [
        '<bibl><editor>Kalyani Mallik</editor>'
        '<title level="m">Siddha-Siddhānta-Paddhati and Other Works of the Nātha Yogīs</title>'
        '<pubPlace>Poona</pubPlace><publisher>Poona Oriental Book House</publisher>'
        '<date when="1954">1954</date>'
        + scan("SiddhaSiddhantaPaddhatiAndOtherWorksOfTheNathaYogis1954")
        + '<note>Edited from Government Oriental Manuscripts Library, Madras (obtained from Tirupati), '
        'Ms. No. D. 4367, 60 granthas, 4 pages.</note></bibl>'],
    "Y00042": [
        '<bibl><editor>Olle Qvarnström</editor>'
        '<title level="m">A Handbook on the Three Jewels of Jainism: The Yogaśāstra of Hemacandra</title>'
        '<series><title level="s">Pandit Nathuram Premi Research Series</title><biblScope unit="volume">29</biblScope></series>'
        '<pubPlace>Mumbai</pubPlace><publisher>Hindi Granth Karyalay</publisher><date when="2012">2012</date></bibl>'],
    "Y00049": [
        '<msDesc><msIdentifier><settlement>Wai</settlement><repository>Prajñāpāṭhaśālā</repository>'
        '<idno>L.No. 6-4/399</idno></msIdentifier></msDesc>'],
    "Y00051": [
        '<bibl><editor>Prayāgadāsajī</editor><editor>Raghunāthacakravarti Bhaṭṭācārya</editor>'
        '<editor>Setu Mādhavācārya</editor>'
        '<title level="m">Śrī Vimānārcanākalpaḥ</title>'
        '<pubPlace>Madras</pubPlace><publisher>Śrī Veṅkateśvara Mudraṇālaya</publisher>'
        '<date when="1926">1926</date><biblScope unit="page" from="510" to="520">510–520</biblScope>'
        + scan("Vimanarcanakalpa1926") + '</bibl>'],
    "Y00054": [
        '<bibl><author>Nṛsiṃha Bhāratī</author><editor>Padma Padmanabhan</editor>'
        '<title level="a">Vivekamukura of Nṛsiṃha Bhāratī (Edited with Introduction, Notes and Index)</title>'
        '<title level="j">The Adyar Library Bulletin</title>'
        '<biblScope unit="volume">78–79</biblScope>'
        '<pubPlace>Chennai</pubPlace><publisher>The Adyar Library and Research Centre</publisher>'
        '<date from="2014" to="2015">2014–2015</date>'
        '<biblScope unit="page" from="617" to="665">617–665</biblScope></bibl>'],
    "Y00060": [
        '<bibl><editor>James Mallinson</editor>'
        '<title level="m">The Śiva Saṃhitā: A Critical Edition and an English Translation</title>'
        '<pubPlace>Woodstock, NY</pubPlace><publisher>YogaVidya.com</publisher><date when="2007">2007</date></bibl>'],
    "Y00062": [
        '<bibl><editor>Kāmeśvaranātha Miśra</editor><title level="m">Ṣaḍdarśanasamuccaya</title>'
        '<pubPlace>Varanasi</pubPlace><publisher>Caukhambā Saṃskṛta Sīrīja Āphisa</publisher>'
        '<date when="1979">1979</date></bibl>'],
    "Y00063": [
        '<bibl><editor>Kāmeśvaranātha Miśra</editor><title level="m">Ṣaḍdarśanasamuccaya</title>'
        '<pubPlace>Varanasi</pubPlace><publisher>Caukhambā Saṃskṛta Sīrīja Āphisa</publisher>'
        '<date when="1979">1979</date><biblScope unit="page" from="71" to="83">71–83</biblScope></bibl>'],
    "Y00066": [
        '<bibl><editor>M. Raṅgācārya</editor>'
        '<title level="m">The Sarva-siddhānta-saṅgraha of Śaṅkarācārya, Edited with an English Translation '
        'under the Orders of the Government of Madras</title>'
        '<pubPlace>Madras</pubPlace><publisher>Superintendent, Government Press</publisher>'
        '<date when="1909">1909</date>'
        + scan("dli.csl.7526", "Scan at the Internet Archive (Central Secretariat Library copy)")
        + '</bibl>'],
    "Y00068": [
        '<bibl><editor>Gopīnātha Kavirāja</editor>'
        '<title level="m">Siddha Siddhānta Sangraha of Balabhadra</title>'
        '<series><title level="s">Princess of Wales Sarasvati Bhavana Texts</title><biblScope unit="volume">13</biblScope></series>'
        '<pubPlace>Benares</pubPlace><publisher>Vidya Vilas Press</publisher><date when="1925">1925</date>'
        + scan("Saraswati_Bhavana_Texts_Series",
               "Scan at the Internet Archive (series collection; file “13SiddhaSiddhantaSangrahaOfBalabhadra-GopinathaKaviraja1925sbt.pdf”)")
        + '</bibl>'],
    "Y00070": skanda(1, "Māheśvarakhaṇḍa, Kaumārikākhaṇḍa, adhyāya 55",
                     "qxzi_the-skanda-mahapuranam-part-1-1986-delhi-nag-publishers"),
    "Y00071": skanda(4, "Kāśīkhaṇḍa, pūrvārdha, adhyāya 41",
                     "oshn_the-skanda-mahapuranam-part-4-1987-delhi-nag-publishers"),
    "Y00072": skanda(6, "Nāgarakhaṇḍa, adhyāyas 261–263",
                     "piba_the-skanda-mahapuranam-part-6-1987-delhi-nag-publishers"),
}


# The nature of each e-text, following the Haṭha Yoga Project's announcement of
# the release on the Indology list (December 2026): "It includes e-texts of
# three critical editions (Khecarīvidyā, Śivasaṃhitā, and the ERC funded
# Dattātreyayogaśāstra), two short works from manuscript
# (Aṣṭāṅgayoganirūpaṇa, Vajroliyoga), and fifteen printed editions."
CRITICAL = "This e-text is a critical edition."
MANUSCRIPT = "This e-text is a transcription from a manuscript."
PRINTED = "This e-text is a transcription of a printed edition."
NATURE = {cat: PRINTED for cat in SOURCES}
NATURE.update({"Y00009": CRITICAL, "Y00014": CRITICAL, "Y00060": CRITICAL,
               "Y00005": MANUSCRIPT, "Y00049": MANUSCRIPT})
