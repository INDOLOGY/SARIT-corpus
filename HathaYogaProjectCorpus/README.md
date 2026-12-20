# Haṭha Yoga Project texts from the Muktabodha Digital Library

TEI versions of the e-texts in the Muktabodha Digital Library
(https://muktabodha-digital-library.org/) whose catalogue records say
"From the Haṭha Yoga Project". They are the published texts in the range
Y00005–Y00072, added to the library in December 2026.

**Licence.** Muktabodha publishes these e-texts under CC BY-NC 4.0. The TEI
files here are distributed under CC BY-NC-SA 4.0
(https://creativecommons.org/licenses/by-nc-sa/4.0/). Credit is due to the
Muktabodha Indological Research Institute, the Haṭha Yoga Project and SARIT.
Muktabodha asks that the data version be stated: the files were taken from
its data repository (https://github.com/muktabodha-v2/muktalib-v2-data),
commit 1948eab, on 2026-12-20; the library dates the data 2026-12-03.

## Contents

- `*.xml`: one SARIT TEI file for each text, valid against `../schemas/sarit.rng`.
- `originals/`: the files as downloaded:
  `txt_IAST/` (the source of the conversion), `html_IAST/` (the HTML served
  by the library), `metadata/` (catalogue records) and
  `curators_overviews/`.
- `conversion-scripts/sources.py`: the printed editions and manuscripts,
  divided by hand into TEI fields, with links to scans at the Internet
  Archive where one was found.
- `conversion-scripts/convert.py`: the conversion script. Run it with
  `python3 conversion-scripts/convert.py COMMIT DATA_DATE TODAY`.
- `conversion-report.tsv`: counts of the elements in each file, and whether
  the letters of the TEI text are identical to those of the source (they
  are, for all 20 files).

## Texts

| Cat. no. | File | Title |
|---|---|---|
| Y00005 | astangayoganirupana.xml | Aṣṭāṅgayoganirūpaṇa |
| Y00009 | adinatha-khecarividya.xml | Khecarīvidyā of Ādinātha |
| Y00010 | goraksasamhita.xml | Gorakṣasaṃhitā |
| Y00014 | dattatreyayogasastra.xml | Dattātreyayogaśāstra |
| Y00025 | mahakalasamhita-kamakalakhanda.xml | Mahākālasaṃhitā, Kāmakalākhaṇḍa |
| Y00031 | yogataravali.xml | Yogatārāvalī |
| Y00038 | yogayajnavalkya.xml | Yogayājñavalkya |
| Y00041 | yogavisaya.xml | Yogaviṣaya |
| Y00042 | hemacandra-yogasastra.xml | Yogaśāstra of Hemacandra |
| Y00049 | vajroliyoga.xml | Vajroliyoga |
| Y00051 | vimanarcanakalpa-yoga-patalas.xml | Vimānārcanākalpa, paṭalas on yoga |
| Y00054 | vivekamukura.xml | Vivekamukura |
| Y00060 | sivasamhita.xml | Śivasaṃhitā |
| Y00062 | haribhadra-saddarsanasamuccaya.xml | Ṣaḍdarśanasamuccaya of Haribhadra |
| Y00063 | rajasekharasuri-saddarsanasamuccaya.xml | Ṣaḍdarśanasamuccaya of Rājaśekharasūri |
| Y00066 | sarvasiddhantasangraha-patanjalipaksa-10.xml | Sarvasiddhāntasaṅgraha, Patañjalipakṣa |
| Y00068 | balabhadra-siddhasiddhantasangraha.xml | Siddhasiddhāntasaṃgraha of Balabhadra |
| Y00070 | skandapurana-1-2-55.xml | Skandapurāṇa 1.2.55 |
| Y00071 | skandapurana-4-41.xml | Skandapurāṇa 4.41 |
| Y00072 | skandapurana-6-261-63.xml | Skandapurāṇa 6.261–263 |

The other catalogue numbers in the range (Y00006–Y00008, Y00011–Y00013,
and so on) are not published by the library: its data repository holds only
catalogue records for most of them, and no e-text.

## Encoding

Page and folio markers of the source become `pb`; other remarks in double
angle brackets become `note`. Verses are `lg`/`l`, with the verse number
copied to `lg/@n`; other blocks are `p`. Colophons (`trailer`) close a
`div`, and short lines at the start of a `div` are taken as `head`. This
structure was inferred by script and is a first approximation: some
chapters without a colophon in the source are not divided, and some
headings and invocations may be misclassified. Details are in each file's
`encodingDesc` and `revisionDesc`.
