#!/usr/bin/env python3
"""Offline-Prüfung der Lernpakete ab Zustellung des Neuralis-Bescheids."""

import hashlib
import unittest
from email import policy
from email.parser import BytesParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

from testakte_disclaimer import NOTICE_DE, NOTICE_EN, normalize_text

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/downloads/neuralis-bescheid"
CASE = ROOT / "testakten/neuralis-medtech-erlangen-gestaltungsakte"
OTHER = ROOT / "testakten/statusfeststellung-gmbh-geschaeftsfuehrer-minderheit-erlangen"
WORKSHOP = ROOT / "docs/workshops/status-notariat"
STAGES = {
    "01_Grundakte": "M01 A03 A02 A16 A04 A24 A14 B04 B05",
    "02_Belege": "B01 B02 B03 A01 A05 A06 A07 A08 A09 A10 A11 A12 A13 A15 A19 A20 A21 A22 A23",
    "03_Aenderung": "M02 B05a B06 B07 B08 B09 B10 B11 B12 B13 B14",
    "04_Vorschlaege": "M03 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 A17 A18",
    "05_Gegenprobe": "G01 P00 P01 P02 P03",
    "06_Archiv": "R01 R02 R03 R04",
}
FULL = OUT / "Neuralis-Arbeitsakte.zip"
START = OUT / "Neuralis-Grundakte.zip"
PDF = OUT / "Neuralis-Grundakte.pdf"
ALT = OUT / "Neuralis-Vergleichsfall-2025.zip"


def pages(reader):
    return [normalize_text(page.extract_text()) for page in reader.pages]


class NeuralisBescheid(unittest.TestCase):
    def test_pruefsummen_und_hinweise(self):
        manifest = (OUT / "SHA256SUMS.txt").read_text().splitlines()
        self.assertCountEqual(manifest, [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
                                         for p in (PDF, START, FULL, ALT)])
        for p in (START, FULL, ALT):
            with self.subTest(paket=p.name), ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()), len(set(z.namelist())))
                notice = z.read("README.txt").decode()
                self.assertTrue(notice.startswith(f"{NOTICE_DE}\n\n{NOTICE_EN}\n"))

    def test_grundakte_bis_eingang_ohne_spaetere_entwuerfe(self):
        with ZipFile(START) as first, ZipFile(FULL) as full:
            names = [name for name in full.namelist() if name.startswith("01_Grundakte/")]
            self.assertEqual(len(names), 10)
            self.assertCountEqual(first.namelist(), names + ["README.txt"])
            for name in names:
                self.assertEqual(first.read(name), full.read(name), name)
            self.assertEqual(first.read("01_Grundakte/Lesefassung.pdf"), PDF.read_bytes())
        text = pages(PdfReader(PDF))
        self.assertEqual(len(text), 21)
        self.assertIn("ich schreibe Ihnen für mich persönlich", text[0])
        self.assertIn("Geschäftsführer-Anstellungsvertrag", text[1])
        self.assertIn("Gesellschaftsvertrag der Neuralis", text[3])
        self.assertIn("Geschäftsordnung des Beirats", text[8])
        self.assertIn("C 25/8146-NM", text[16])
        self.assertIn("09.02.2026", text[16])
        self.assertTrue(all("Deutsche Rentenversicherung Bund" in page for page in text[16:20]))
        self.assertIn("Die beiden Briefe aus Berlin", text[20])
        self.assertNotRegex(" ".join(text), r"SV-2023-771402|UVZ 126/2026|Widerspruchsbescheid|Klageerwiderung")

    def test_stufen_originale_und_lesefassungen(self):
        sources = list(CASE.glob("*/[ABGPR][0-9][0-9]*_*"))
        self.assertEqual(len(sources), 58)
        by_id = {p.name.split("_")[0]: p for p in sources}
        dates = {"M01": "2026-02-12", "M02": "2026-03-20", "M03": "2026-04-17"}
        with ZipFile(FULL) as z:
            expected = ["README.txt", "Arbeitsmittel/Pruefbogen.xlsx", "Arbeitsmittel/Besprechung.docx"]
            seen = []
            for folder, sequence in STAGES.items():
                reader = PdfReader(BytesIO(z.read(folder + "/Lesefassung.pdf")))
                text = pages(reader)
                for forbidden in (NOTICE_DE, NOTICE_EN, "SV-2023-771402-VOGT"):
                    self.assertNotIn(forbidden, " ".join(text))
                names = sorted(n for n in z.namelist() if n.startswith(folder + "/Belege/"))
                expected.extend(names + [folder + "/Lesefassung.pdf"])
                keys = sequence.split()
                self.assertEqual([Path(n).name.split("_")[1] for n in names], keys)
                self.assertEqual([item.title.split()[0] for item in reader.outline], keys)
                index = 0
                for item, name, key in zip(reader.outline, names, keys):
                    with self.subTest(beleg=key):
                        self.assertEqual(reader.get_destination_page_number(item), index)
                        data = z.read(name)
                        if key in dates:
                            msg = BytesParser(policy=policy.default).parsebytes(data)
                            self.assertEqual(msg["Date"].datetime.date().isoformat(), dates[key])
                            self.assertIn(msg["Subject"], text[index])
                            self.assertIn(normalize_text(msg.get_content()), text[index])
                            index += 1
                            continue
                        source = by_id[key]
                        seen.append(source)
                        self.assertEqual(data, source.read_bytes())
                        path = source
                        if source.suffix != ".pdf":
                            sub = "gestaltung" if source.parent.name == "02_Gestaltungsvorschlaege" else source.parent.name
                            path = WORKSHOP / "lesefassungen" / sub / source.with_suffix(".pdf").name
                        original = pages(PdfReader(path))
                        self.assertEqual(text[index:index + len(original)], original)
                        index += len(original)
                self.assertEqual(index, len(text))
            self.assertCountEqual(z.namelist(), expected)
            self.assertCountEqual(seen, sources)

    def test_arbeitsmittel_ohne_vorgabe_eines_ergebnisses(self):
        with ZipFile(FULL) as z:
            book = load_workbook(BytesIO(z.read("Arbeitsmittel/Pruefbogen.xlsx")))
            doc = Document(BytesIO(z.read("Arbeitsmittel/Besprechung.docx")))
        self.assertEqual(book.sheetnames, ["Zeitstrahl", "Rechtsmacht", "Abstimmungen", "Fristen", "Entwürfe"])
        for sheet in book:
            self.assertEqual(sheet.max_row, 19)
            for r, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
                expected = [None] * sheet.max_column
                if sheet.title == "Abstimmungen":
                    expected[4] = f'=IF(AND(COUNT(B{r}:D{r})=3,MIN(B{r}:D{r})>=0),SUM(B{r}:C{r}),"")'
                    expected[5] = f'=IF(AND(ISNUMBER(E{r}),E{r}>0),B{r}/E{r},"")'
                    self.assertEqual(sheet[f"F{r}"].number_format, "0.00%")
                self.assertEqual(list(row), expected, (sheet.title, r))
        self.assertEqual([p.text.split()[0] for p in doc.paragraphs if p.style.name == "Heading 2"], list("12345"))
        self.assertEqual(sum(p.text.startswith("___") for p in doc.paragraphs), 5)

    def test_vergleichsfall_eigenes_geschaeftszeichen(self):
        with ZipFile(ALT) as z:
            names = [n for n in z.namelist() if n != "README.txt"]
            self.assertEqual(len(names), 24)
            sources = [OTHER / Path(name).name.split("_", 1)[1] for name in names]
            self.assertEqual(len(set(sources)), 24)
            for name, source in zip(names, sources):
                self.assertEqual(z.read(name), source.read_bytes(), name)
            bescheid, = [name for name in names if name.startswith("01_Grundakte/") and "_17_drv_" in name]
            doc = Document(BytesIO(z.read(bescheid)))
            text = " ".join(p.text for p in doc.paragraphs)
            self.assertIn("SV-2023-771402-VOGT", text)
            self.assertNotIn("C 25/8146-NM", text)


if __name__ == "__main__":
    unittest.main()
