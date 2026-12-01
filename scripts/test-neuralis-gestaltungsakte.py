#!/usr/bin/env python3
"""Offline-Regressionsprüfung für die gestufte Neuralis-Akte und ihre fünf Ausgabeformen."""

import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.text.paragraph import Paragraph
from openpyxl import load_workbook
from pypdf import PdfReader
from PIL import Image

from akteneingang.quellen import digest
from release_asset_common import sha256_file
from testakte_gestufte_lesefassung import NEURALIS

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "testakten" / NEURALIS
GRUND = "Grundakte"
BESCHEID = "01_Bescheid_und_erste_Aenderung"
ENTWUERFE = "02_Gestaltungsvorschlaege"
PROZESS = "03_Sozialgerichtliches_Verfahren"
REGISTER = "04_Registerarchiv_und_Nachreichung"
DOWNLOADS = ROOT / "docs/downloads/neuralis"
SPAETERE_VORGAENGE = r"C 25/8146|E-2603-11|UVZ 126/2026|Widerspruchsbescheid|Klageerwiderung"
EXPECTED = {
    GRUND: [f"A{i:02d}" for i in range(1, 25)],
    BESCHEID: [f"B{i:02d}" for i in range(1, 6)] + ["B05a"] + [f"B{i:02d}" for i in range(6, 15)],
    ENTWUERFE: [f"G{i:02d}" for i in range(1, 12)],
    PROZESS: ["P00", "P01", "P02", "P03"],
    REGISTER: ["R01", "R02", "R03", "R04"],
}


def pdf_text(pdf):
    return " ".join(" ".join(page.extract_text() for page in pdf.pages).split())


def lesefassung(source):
    if source.suffix == ".pdf":
        return source
    directory = "gestaltung" if source.parent.name == ENTWUERFE else source.parent.name
    return ROOT / "docs/workshops/status-notariat/lesefassungen" / directory / source.with_suffix(".pdf").name


def aktenstueck(stage, identifier):
    source, = (CASE / stage).glob(identifier + "_*")
    return source


class NeuralisTests(unittest.TestCase):
    def test_stimmen_aus_urkunde_und_protokoll(self):
        anteile, = (CASE / GRUND).glob("A04_*")
        protokoll, = (CASE / BESCHEID).glob("B11_*")
        satzung, = (CASE / GRUND).glob("A02_*")
        fonds = "FrankenHealth Ventures GmbH"
        namen = [fonds, "Dr. Henrik Vogt", "Dr. Miriam Seidl"]
        verzeichnis = pdf_text(PdfReader(anteile))
        beschluss = pdf_text(PdfReader(protokoll))
        stimmabgabe = {}
        for name in namen:
            anteil = re.search(re.escape(name) + r", \w+ ([\d.]+) €", verzeichnis)
            votum = re.search(re.escape(name) + r" ([\d.]+) (Ja|Nein)", beschluss)
            self.assertIsNotNone(anteil, name)
            self.assertIsNotNone(votum, name)
            self.assertEqual(anteil[1], votum[1], name)
            stimmabgabe[name] = (int(votum[1].replace(".", "")), votum[2])
        self.assertEqual(list(stimmabgabe.values()), [(51_000, "Ja"), (32_000, "Nein"), (17_000, "Ja")])
        gesamt = sum(stimmen for stimmen, _ in stimmabgabe.values())
        ja = sum(stimmen for stimmen, votum in stimmabgabe.values() if votum == "Ja")
        self.assertEqual((gesamt, ja), (100_000, 68_000))
        regel = pdf_text(PdfReader(lesefassung(satzung)))
        self.assertIn("einfachen Mehrheit der abgegebenen Stimmen", regel)
        self.assertIn("mindestens fünfundsiebzig Prozent der abgegebenen Stimmen", regel)
        self.assertGreater(ja, gesamt / 2)
        self.assertLess(ja, gesamt * .75)
        self.assertIn("Antrag als angenommen", beschluss)

    def test_grundakte_ohne_spaetere_verfahrenskenntnis(self):
        historical = ROOT / "testakten/statusfeststellung-gmbh-geschaeftsfuehrer-minderheit-erlangen"
        for identifier, name in [("A02", "02_gesellschaftsvertrag.docx"), ("A03", "03_geschaeftsfuehrervertrag.docx")]:
            source, = (CASE / GRUND).glob(identifier + "_*")
            self.assertEqual(source.read_bytes(), (historical / name).read_bytes())
        filenames = sorted((CASE / GRUND).glob("*"))
        self.assertEqual([item.name.split("_")[0] for item in filenames], EXPECTED[GRUND])
        for source in filenames:
            with self.subTest(beleg=source.name):
                self.assertNotRegex(pdf_text(PdfReader(lesefassung(source))), SPAETERE_VORGAENGE)

    def test_mehrheiten_desselben_gesellschafterkreises(self):
        protokoll, = (CASE / GRUND).glob("A14_*.pdf")
        text = pdf_text(PdfReader(protokoll))
        # Bei der ersten Abstimmung zählen alle 100.000 abgegebenen Stimmen.
        # Die Enthaltung bei der zweiten verringert nur deren Nenner.
        budget, bericht = text.split("2 Befristete Anweisung an die Geschäftsführung")
        self.assertIn("310.000 Euro", budget)
        self.assertIn("1 · Jahresbudget 51.000 Ja 32.000 Nein 17.000 Ja", text)
        self.assertIn("68.000 Ja-Stimmen und 32.000 Nein-Stimmen", text)
        self.assertIn("75.000 der 100.000 abgegebenen Stimmen", budget)
        self.assertIn("die Ablehnung fest", budget)
        self.assertIn("2 · Berichtsweisung 51.000 Ja 32.000 Nein 17.000 Enthaltung", bericht)
        self.assertIn("83.000 abgegebenen Stimmen", bericht)
        self.assertIn("Annahme nach Ziffern 4.3 und 6.1", bericht)
        antwort, = (CASE / GRUND).glob("A15_*.eml")
        antworttext = pdf_text(PdfReader(lesefassung(antwort)))
        for marker in ("1. bis 5. März", "6. März", "damalige Regel", "persönliches Vetorecht", "50.000 Euro"):
            self.assertIn(marker, antworttext)

    def test_aktenpfade_und_lesezeichen(self):
        combined = PdfReader(CASE / "gesamt-pdf" / f"{NEURALIS}_gesamt.pdf")
        outline = combined.outline
        self.assertEqual(len(outline), 2 * len(EXPECTED))
        themen = ["Grundakte", "Bescheid", "Gestaltungsvorschläge", "sozialgerichtlich", "Register"]
        for index, (stage, identifiers) in enumerate(EXPECTED.items()):
            sources = sorted((CASE / stage).iterdir())
            self.assertEqual([p.name.split("_")[0] for p in sources], identifiers)
            heading, children = outline[2 * index:2 * index + 2]
            self.assertIn(themen[index].casefold(), heading.title.casefold())
            self.assertEqual([mark.title for mark in children], [p.stem.replace("_", " ") for p in sources])
            self.assertEqual(combined.get_destination_page_number(heading), combined.get_destination_page_number(children[0]))

    def test_bearbeitbare_schriftsaetze_und_lesefassungen(self):
        for identifier in ("P00", "P02", "P03"):
            path = aktenstueck(PROZESS, identifier)
            doc = Document(path)
            self.pruefe_word_lesefassung(path, doc)
            # Anlagen oder Briefköpfe als Bilder wären zulässig. Begründung und
            # Antrag müssen im nativen Text stehen und sich ändern lassen.
            native = " ".join(p.text for p in doc.paragraphs)
            self.assertIn("68.000", native)
            self.assertIn("32.000", native)

    def pruefe_word_lesefassung(self, path, doc):
        self.assertFalse(doc.settings.element.xpath(".//w:documentProtection"), path.name)
        # Beim Seitenwechsel kann der gedruckte Briefkopf den Haupttext unterbrechen.
        printed = pdf_text(PdfReader(lesefassung(path)))
        pdf_words = iter(re.findall(r"\w+", printed.casefold()))
        for paragraph in doc.element.body.xpath(".//w:p"):
            text = Paragraph(paragraph, doc).text.casefold()
            for word in re.findall(r"\w+", text):
                self.assertIn(word, pdf_words, f"{path.name}: Text fehlt oder ist umgestellt: {text}")

    def test_vollstaendige_vertragsvorlagen_ohne_verlust_der_vorfassung(self):
        for original, working in (("A03", "A17"), ("A02", "A18")):
            with self.subTest(vorlage=working):
                urkunde = Document(aktenstueck(GRUND, original))
                vorlage = Document(aktenstueck(GRUND, working))
                alt = [p.text for p in urkunde.paragraphs if p.text.strip()]
                abschnitte = [p.text for p in vorlage.paragraphs if p.text.strip()]
                anfang = abschnitte.index(alt[0])
                self.assertEqual(abschnitte[anfang:anfang + len(alt)], alt)
                self.assertGreater(len(abschnitte), len(alt))
        for stage, identifier in ((GRUND, "A16"), (GRUND, "A17"), (GRUND, "A18"),
                                  (GRUND, "A19"), (ENTWUERFE, "G11"), (REGISTER, "R02")):
            with self.subTest(aktenstueck=identifier):
                path = aktenstueck(stage, identifier)
                self.assertEqual(path.suffix, ".docx")
                self.pruefe_word_lesefassung(path, Document(path))

    def test_geschaeftsplan_etat_und_quartalsliquiditaet(self):
        plan = Document(aktenstueck(GRUND, "A19"))
        budget = next(table for table in plan.tables if "Ansatz" in table.cell(0, 0).text)
        euro = [int(row.cells[1].text.replace(".", "")) for row in budget.rows[1:]]
        self.assertEqual(euro, [64_000, 40 * 1900, 54_000, 46_000, 40_000, 280_000])
        self.assertEqual(sum(euro[:-1]), euro[-1])
        bruecke = next(table for table in plan.tables if table.cell(0, 1).text == "Q2")
        bewegungen = [[int(c.text.replace("−", "-")) for c in row.cells[1:]] for row in bruecke.rows[1:]]
        start, end = bewegungen[0], bewegungen[-1]
        self.assertEqual(start, [360, 315, 280])
        self.assertEqual(end, [315, 280, 320])
        self.assertEqual([sum(quartal) for quartal in zip(*bewegungen[:-1], strict=True)], end)
        self.assertEqual(start[1:], end[:-1])
        genehmigung = pdf_text(PdfReader(aktenstueck(GRUND, "A20")))
        for marker in ("29.03.2023", "BP-23/01", "280.000 Euro", "64.000 Euro",
                       "100.000 auf Ja", "75.000 Ja-Stimmen", "Eine Bestellung steht heute nicht zur Abstimmung"):
            self.assertIn(marker, genehmigung)
        kauf = pdf_text(PdfReader(aktenstueck(GRUND, "A05")))
        self.assertIn("62.400", kauf)

    def test_mail_chatexport_und_sichtbarer_bildausschnitt(self):
        mail = BytesParser(policy=policy.default).parsebytes(aktenstueck(GRUND, "A21").read_bytes())
        self.assertEqual(parsedate_to_datetime(mail["Date"]).date().isoformat(), "2023-07-20")
        self.assertIn(str(mail["In-Reply-To"]), str(mail["References"]))
        verlauf = mail.get_body(preferencelist=("plain",)).get_content()
        self.assertIn("30.000", verlauf)
        self.assertIn("Bestellwert", verlauf)
        bild = aktenstueck(GRUND, "A23")
        pdf = PdfReader(lesefassung(bild))
        bildtext = pdf_text(pdf)
        export = aktenstueck(GRUND, "A22")
        alle = export.read_text(encoding="utf-8").splitlines()
        archivtext = pdf_text(PdfReader(lesefassung(export)))
        self.assertEqual(len(alle), 8)
        for line in alle:
            self.assertIn(line, archivtext)
            zeitpunkt, beitrag = line.split(" - ", 1)
            datum, zeit = zeitpunkt.split(", ", 1)
            person, wortlaut = beitrag.split(": ", 1)
            if datum == "21.07.23":
                self.assertIn(zeit + " " + person + " " + wortlaut, bildtext)
            else:
                self.assertEqual(datum, "20.07.23")
                self.assertNotIn(wortlaut, bildtext)
        self.assertIn("Ein Auftrag, eine Zeile.", bildtext)
        self.pruefe_druckbild(bild, pdf)

    def pruefe_druckbild(self, bild, pdf):
        self.assertEqual(len(pdf.pages), 1)
        with Image.open(bild) as original:
            eingebettet, = pdf.pages[0].images
            self.assertEqual(eingebettet.image.size, original.size)
            self.assertEqual(digest(eingebettet.image.convert("RGB").tobytes()),
                             digest(original.convert("RGB").tobytes()))

    def test_bestellstatus_im_freigabefach(self):
        bild = aktenstueck(BESCHEID, "B14")
        pdf = PdfReader(lesefassung(bild))
        self.pruefe_druckbild(bild, pdf)
        freigabefach = pdf_text(pdf)
        for marker in ("E-2603-11", "21.600,00 EUR", "18.000,00 EUR", "wartet auf Beschluss",
                       "Fachlich geprüft", "Bestellung nicht versandt", "Bestellversand gesperrt", "16:27 Uhr"):
            self.assertIn(marker, freigabefach)
        lieferant = BytesParser(policy=policy.default).parsebytes(aktenstueck(BESCHEID, "B13").read_bytes())
        eingang = parsedate_to_datetime(lieferant["Date"])
        self.assertEqual(eingang.strftime("%d.%m.%Y, %H:%M Uhr"), "19.03.2026, 16:18 Uhr")
        self.assertIn(eingang.strftime("%d.%m.%Y, %H:%M Uhr"), freigabefach)

    def test_archivfund_erscheint_erst_in_der_nachreichung(self):
        nachricht = BytesParser(policy=policy.default).parsebytes(aktenstueck(REGISTER, "R01").read_bytes())
        self.assertEqual(parsedate_to_datetime(nachricht["Date"]).date().isoformat(), "2026-07-06")
        archivzeichen = "RB 18442/Altwortlaut"
        body = nachricht.get_body(preferencelist=("plain",)).get_content()
        self.assertIn("einfache Abschrift", body)
        abschrift = aktenstueck(REGISTER, "R02")
        anlagen = {part.get_filename(): part.get_payload(decode=True) for part in nachricht.iter_attachments()}
        self.assertEqual(set(anlagen), {"Registerabruf_HRB18442.pdf", abschrift.name})
        self.assertEqual(anlagen[abschrift.name], abschrift.read_bytes())
        abruf = pdf_text(PdfReader(io.BytesIO(anlagen["Registerabruf_HRB18442.pdf"])))
        for zeichen in (archivzeichen, "3. Juli 2026", "1. bis 5. März 2023", "22.05.2021", "HRB 18442"):
            self.assertIn(zeichen, abruf)
        rechtslage_2021 = pdf_text(PdfReader(lesefassung(abschrift)))
        for marker in ("22. Mai 2021", "51.000", "32.000", "17.000", "zwei Drittel des Stammkapitals",
                       "Mehrheit der abgegebenen Stimmen", "Finanzierungskreis", "60.000 Euro"):
            self.assertIn(marker, rechtslage_2021)
        sitzung = pdf_text(PdfReader(aktenstueck(REGISTER, "R03")))
        self.assertIn("15.11.2022", sitzung)
        self.assertIn("49.000 Ja und 51.000 Nein", sitzung)
        self.assertIn("51.000 Ja und 32.000 Nein", sitzung)
        for stage in (GRUND, BESCHEID, ENTWUERFE, PROZESS):
            for source in (CASE / stage).iterdir():
                with self.subTest(vor_registerantwort=source.name):
                    self.assertNotIn(archivzeichen.casefold(), pdf_text(PdfReader(lesefassung(source))).casefold())

    def test_gescheitertes_mandat_und_befristeter_abruf(self):
        maerz = pdf_text(PdfReader(aktenstueck(BESCHEID, "B11")))
        juli = pdf_text(PdfReader(aktenstueck(REGISTER, "R04")))
        self.assertIn("49.000 Ja-Stimmen, 51.000 Nein-Stimmen", juli)
        self.assertIn("Mandatsantrag als abgelehnt", juli)
        self.assertRegex(juli, r"100\.000 Ja-\s*Stimmen bei null Nein-Stimmen")
        self.assertIn("31. August 2026", juli)
        self.assertIn("ändern oder aufheben", juli)
        def betraege(muster, text):
            treffer = re.search(muster, text)
            self.assertIsNotNone(treffer, muster)
            return [int(zahl.replace(".", "")) for zahl in treffer.groups()]

        schwelle, = betraege(r"Beratungsleistungen ab ([\d.]+) Euro netto je Auftrag", maerz)
        angebot, = betraege(r"für zwei Kliniken für ([\d.]+) Euro", maerz)
        grenze, gesamt = betraege(r"auf ([\d.]+) Euro netto je Auftrag und ([\d.]+) Euro netto insgesamt", juli)
        erster, rest = betraege(r"erster Abruf von ([\d.]+) Euro ließe daher höchstens ([\d.]+) Euro", juli)
        self.assertEqual((schwelle, angebot, grenze, gesamt), (18_000, 21_600, 20_000, 37_500))
        self.assertLess(schwelle, erster)
        self.assertLessEqual(erster, grenze)
        self.assertEqual(gesamt - erster, rest)
        self.assertIn("21.600 Euro", juli)
        self.assertGreater(angebot, grenze)

    def test_gesellschaftervertrag_und_abschlussvollmacht_getrennt(self):
        protokoll = pdf_text(PdfReader(aktenstueck(GRUND, "A24")))
        vertrag = Document(aktenstueck(GRUND, "A03"))
        self.assertIn("Prof. Dr. Cornelius Baumhauer", vertrag.paragraphs[-2].text)
        for marker in ("24.02.2023", "Baumhauer", "Abschlussvollmacht", "Dienstvertrag",
                       "68.000", "32.000 vom Stimmrecht ausgeschlossen"):
            self.assertIn(marker.casefold(), protokoll.casefold())
        entwurf = pdf_text(PdfReader(lesefassung(aktenstueck(ENTWUERFE, "G11"))))
        for marker in ("17. April 2026", "ununterzeichnet", "Gesellschafterversammlung", "Stimmverbot",
                       "Urlaub", "Vergütung", "Beschluss", "Unterzeichnung", "D&O"):
            self.assertIn(marker.casefold(), entwurf.casefold())

    def test_verwaltungsverfahren_und_klagegegenstand(self):
        # Originale von Antrag und Ausgangsbescheid bezeichnen die konkrete Tätigkeit.
        # Das spätere Prozessmaterial muss den Parteien, Daten und Beweisen entsprechen.
        belegstellen = {
            (BESCHEID, "B01"): ("15.12.2025", "gemeinsam", "§ 7a Abs. 1 SGB IV", "1. März 2023"),
            (BESCHEID, "B04"): ("09.02.2026", "seit diesem Tag im Rahmen einer Beschäftigung",
                                 "1. bis 5. März 2023", "vorherige Satzungswortlaut", "ab 6. März 2023",
                                 "51.000 von 83.000 abgegebenen Stimmen", "Beitragsbeträge", "keine Entscheidung"),
            (BESCHEID, "B05a"): ("18. Februar 2026", "für die Gesellschaft", "in eigener Sache"),
            (BESCHEID, "B07"): ("24.02.2026", "neunzig Prozent", "Patentfamilie NLM-4", "mindestens 25 Prozent",
                                 "klinische Studie unmittelbar unterbricht", "Für andere Weisungen"),
            (BESCHEID, "B10"): ("09.03.2026", "Register"),
            (BESCHEID, "B11"): ("19.03.2026", "21.600", "E-2603-11", "Beide Studien liefen unverändert weiter"),
            (PROZESS, "P00"): ("Widerspruch", "Henrik Vogt", "Neuralis MedTech GmbH", "9. Februar 2026", "B11"),
            (PROZESS, "P01"): ("Widerspruchsbescheid", "zurückgewiesen", "Henrik Vogt", "Neuralis MedTech GmbH",
                                "ZU-NM-0521-01", "07:56", "ZU-NM-0521-02", "10:18", "Seit 9. März 2026"),
            (PROZESS, "P02"): ("Entwurf", "Sozialgericht Nürnberg", "Rehbogen", "Henrik Vogt",
                                "Deutsche Rentenversicherung Bund", "B04", "P01", "75 Abs. 2"),
            (PROZESS, "P03"): ("Entwurf", "Sozialgericht Nürnberg", "Deutsche Rentenversicherung Bund",
                                "9. Februar 2026", "21. Mai 2026", "B12"),
        }
        for (stage, identifier), markers in belegstellen.items():
            path, = (CASE / stage).glob(identifier + "_*")
            text = pdf_text(PdfReader(lesefassung(path)))
            with self.subTest(beleg=identifier):
                for marker in markers:
                    self.assertIn(marker.casefold(), text.casefold())

    def test_prozessrollen_zeitraum_und_zustellung(self):
        def text(vorgang):
            quelle, = (CASE / PROZESS).glob(vorgang + "_*")
            return pdf_text(PdfReader(lesefassung(quelle))).casefold()

        bescheid = text("P01")
        self.assertRegex(bescheid, r"22\.\s*(05\.\s*|mai\s+)2026")
        self.assertIn("klage", bescheid)
        klage = text("P02")
        for antrag in ("aufzuheben", "festzustellen", "notwendige beiladung der neuralis medtech gmbh"):
            self.assertIn(antrag, klage)
        self.assertRegex(klage, r"22\.\s*(06\.\s*|juni\s+)2026")
        erwiderung = text("P03")
        self.assertIn("klage abzuweisen", erwiderung)
        for name, schrift in (("P02", klage), ("P03", erwiderung)):
            with self.subTest(beleg=name):
                self.assertIn("beschäftigung", schrift)
                self.assertIn("b07", schrift)
                self.assertRegex(schrift, r"1\.\s*(bis|[–-])\s*(zum\s+)?5\.\s*märz|01\.03\.[^;]{0,26}05\.03\.")

    def test_reisekosten_summe_und_erstattung(self):
        path = CASE / GRUND / "A12_Reisekosten_Pruefzentrum.xlsx"
        values = load_workbook(path, data_only=True)
        formulas = load_workbook(path)
        self.addCleanup(values.close)
        self.addCleanup(formulas.close)
        sheet = values["RK-2307-04"]
        self.assertEqual(formulas[sheet.title]["E15"].value, "=SUM(E11:E13)")
        receipts = [sheet[f"E{row}"].value for row in (11, 12, 13)]
        self.assertEqual(receipts, [54.80, 18.60, 3.00])
        self.assertEqual(sheet["E15"].value, round(sum(receipts), 2))
        self.assertEqual(sheet["E18"].value, sheet["E15"].value)
        self.assertEqual(sheet["A18"].value.date().isoformat(), "2023-07-12")

    def test_stimmanteile_kaufpreis_und_liquiditaet(self):
        path = CASE / ENTWUERFE / "G10_Kapitalvarianten_zur_Finanzierungsrunde.xlsx"
        values = load_workbook(path, data_only=True)
        formulas = load_workbook(path)
        self.addCleanup(values.close)
        self.addCleanup(formulas.close)
        capital = values["Kapital"]
        for column, shares in (("B", [51_000, 32_000, 17_000, 100_000]),
                               ("D", [33_000, 50_000, 17_000, 100_000]),
                               ("F", [51_000, 68_000, 17_000, 136_000])):
            self.assertEqual([capital[f"{column}{row}"].value for row in range(7, 11)], shares)
            for row, share in enumerate(shares, start=7):
                self.assertAlmostEqual(capital.cell(row, capital[column + "7"].column + 1).value, share / shares[-1])
        self.assertEqual([capital[f"B{n}"].value for n in (13, 14, 15, 16)], [18_000, 36_000, 2_000_000, 120_000])
        self.assertEqual([capital[f"B{n}"].value for n in (18, 19, 20)], [360_000, 240_000, 36_000])

        # Teilnahme, abgegebene Stimmen und Zustimmung sind verschiedene Bezugsgrößen.
        voting = values["Zählprobe"]
        expected = ((100_000, 68_000, 32_000, 0, .68), (100_000, 50_000, 50_000, 0, .5),
                    (100_000, 50_000, 0, 50_000, 1), (50_000, 50_000, 0, 0, 1),
                    (136_000, 68_000, 68_000, 0, .5))
        self.assertEqual(tuple(voting.iter_rows(min_row=7, max_row=11, min_col=3, max_col=7, values_only=True)), expected)
        for sheet, cells in (("Kapital", ("D7", "D8", "F8", "B18", "B19", "B20")),
                             ("Zählprobe", ("G7", "G8", "G9", "G10", "G11"))):
            for cell in cells:
                self.assertEqual(formulas[sheet][cell].data_type, "f", (sheet, cell))

    def test_aktenstaende_lesefassungen_und_exporte(self):
        # Der Release-Builder gleicht Originalbytes, Einzel-PDFs und sämtliche
        # Seiten samt Lesezeichen im Gesamt-PDF mit dem Checkout ab.
        with tempfile.TemporaryDirectory() as scratch:
            dist = Path(scratch)
            builder = [sys.executable, str(ROOT / "scripts/build-werkstatt-partnerakten-release.py")]
            subprocess.run([*builder, "--dist", str(dist)], cwd=ROOT, check=True)
            subprocess.run([*builder, "--verify", str(dist)], cwd=ROOT, check=True)
            inventory = json.loads((dist / "release-bestand.json").read_text(encoding="utf-8"))
            self.assertEqual((dist / "release-bestand.json").read_bytes(), (DOWNLOADS / "bestand.json").read_bytes())
            self.assertEqual(set(inventory["akten"]), {NEURALIS})
            report = inventory["akten"][NEURALIS]
            # Die PDF-Reihenfolge folgt dem dokumentierten Aktenzeichen.
            records = report["dokumente"]
            readme = (CASE / "README.md").read_text(encoding="utf-8")
            fach = report["fachausgabe"]
            self.assertEqual(len(records), 58)
            self.assertEqual(fach["aktenstuecke"], 64)
            self.assertIn(f"{len(records)} Belege mit Lesezeichen auf {report['seiten']} Seiten", readme)
            self.assertIn(f"{fach['druckseiten']} Seiten und ein ZIP mit {fach['aktenstuecke']} Einzel-PDFs", readme)
            for asset in dist.glob("*.zip"):
                self.assertIn(f"../../docs/downloads/neuralis/{asset.name})", readme)
                self.assertEqual(asset.read_bytes(), (DOWNLOADS / asset.name).read_bytes(), asset.name)
            self.pruefe_einzelabruf(dist, fach["druckseiten"])
            for stage, identifiers in EXPECTED.items():
                actual = [Path(row["original"]).name.split("_", 1)[0] for row in records
                          if Path(row["original"]).parent.name == stage]
                self.assertEqual(actual, identifiers, stage)

            # In der erweiterten Druckakte müssen auch die zusätzlichen
            # Eingangsunterlagen und die Arbeitsfassung am richtigen Leseziel stehen.
            with ZipFile(dist / f"druckakte-{NEURALIS}.zip") as bundle:
                merged = PdfReader(io.BytesIO(bundle.read(f"{NEURALIS}/Gesamtakte.pdf")))
                with ZipFile(io.BytesIO(bundle.read(f"{NEURALIS}/Einzel-PDFs.zip"))) as singles:
                    pdf_names = [name for name in singles.namelist() if name.endswith(".pdf")]
                    self.assertEqual({Path(name).stem for name in pdf_names}, {item.title for item in merged.outline})
                    self.assertEqual(len(merged.outline), len(records) + 5 + 1)
                    labels = [mark.title for mark in merged.outline]
                    self.assertTrue(all(label.startswith(GRUND + "__00_Posteingang__") for label in labels[:5]))
                    nach_grundakte = 5 + len(EXPECTED[GRUND])
                    self.assertTrue(labels[nach_grundakte].startswith(GRUND + "__Arbeitsfassungen__"))
                    core_labels = labels[5:nach_grundakte] + labels[nach_grundakte + 1:]
                    self.assertEqual(core_labels, [Path(row["lesefassung"]).with_suffix("").as_posix().replace("/", "__")
                                                   for row in records])
                    page_count = 0
                    for bookmark in merged.outline:
                        part = PdfReader(io.BytesIO(singles.read(bookmark.title + ".pdf")))
                        self.assertEqual(merged.get_destination_page_number(bookmark), page_count)
                        if bookmark.title.startswith(GRUND + "__"):
                            self.assertNotRegex(pdf_text(part), SPAETERE_VORGAENGE, bookmark.title)
                        for page in part.pages:
                            self.assertEqual(merged.pages[page_count].extract_text(), page.extract_text(), bookmark.title)
                            page_count += 1
                    self.assertEqual(len(merged.pages), page_count)

            # Kontrollstellen beziehen sich auf die lesbaren Dokumente. Auch eine
            # vertauschte oder inhaltlich falsche PDF mit aktualisiertem Hash fällt auf.
            witnesses = {
                "A04": ("51.000", "32.000", "17.000"), "A05": ("23.06.2023", "E-2306-19"),
                "B04": ("09.02.2026", "1. März 2023", "Beschäftigung"),
                "B05": ("2026-02-11", "08:12", "09:06"), "B05a": ("18. Februar 2026", "Widersprüche"),
                "B07": ("24.02.2026", "100.000 Ja-Stimmen", "neunzig Prozent"),
                "B09": ("26.02.2026", "Anmeldung"), "B10": ("09.03.2026", "Eintragung"),
                "B11": ("19.03.2026", "68.000 Ja-", "32.000 Nein-Stimmen"),
                "B12": ("E-2603-11", "21.600", "Einzelfreigabe"),
                "G02": ("2. April 2026", "Zustimmung"), "G04": ("9. April 2026", "18.000"),
                "A11": ("E-2306-19", "62.400"), "A12": ("RK-2307-04", "76,40"),
                "A13": ("2021-0417", "400.000"), "B13": ("E-2603-11", "21.600"),
                "G06": ("6.5.1", "Zustimmung", "7.3", "Umlauf"),
                "G07": ("fünften Werktags", "31. März 2027"),
                "G08": ("18.000", "360.000", "120.000", "240.000"),
                "G09": ("Vollmacht", "Gesamtbudget", "360.000"),
                "G10": ("136.000", "360.000", "240.000", "36.000"),
            }
            with ZipFile(dist / f"testakte-{NEURALIS}-einzelpdfs.zip") as printed:
                for row in records:
                    identifier = Path(row["original"]).name.split("_", 1)[0]
                    if identifier in witnesses:
                        pdf = PdfReader(io.BytesIO(printed.read(row["lesefassung"])))
                        text = " ".join(" ".join(page.extract_text() for page in pdf.pages).split())
                        with self.subTest(akte=identifier):
                            for marker in witnesses[identifier]:
                                self.assertIn(marker, text)

    def pruefe_einzelabruf(self, release, druckseiten):
        # Der eigenständige Fachakten-Aufruf muss denselben Fallstand bauen.
        with tempfile.TemporaryDirectory() as scratch:
            work = Path(scratch)
            referenzen = json.loads((ROOT / "scripts/data/grundakten-vertiefung/einzelausgaben.json").read_text())
            for feld, suffix in (("source", ""), ("print", "-einzelpdfs")):
                quelle = release / f"testakte-{NEURALIS}{suffix}.zip"
                self.assertEqual(referenzen["testakten/" + NEURALIS][feld],
                                 {"sha256": sha256_file(quelle), "size": quelle.stat().st_size})
            stage = work / "stage"
            dist = work / "dist"
            subprocess.run([
                sys.executable, str(ROOT / "scripts/build-grundakten-lebenswelt.py"),
                "--vertiefung", "--akte", NEURALIS,
                "--stage", str(stage), "--dist", str(dist),
            ], cwd=ROOT, check=True)
            akte = stage / NEURALIS
            bestand = json.loads((akte / "bestand.json").read_text())
            self.assertEqual((bestand["aktenstuecke"], bestand["eingangspost"]), (64, 5))
            self.assertEqual(len(PdfReader(akte / "Gesamtakte.pdf").pages), druckseiten)
            name = f"lebensakte-{NEURALIS}.zip"
            self.assertEqual(sha256_file(dist / name), sha256_file(release / name))
            with ZipFile(release / f"druckakte-{NEURALIS}.zip") as archiv:
                for name in ("Gesamtakte.pdf", "Einzel-PDFs.zip"):
                    self.assertEqual(sha256_file(akte / name), digest(archiv.read(f"{NEURALIS}/{name}")), name)


if __name__ == "__main__":
    unittest.main()
