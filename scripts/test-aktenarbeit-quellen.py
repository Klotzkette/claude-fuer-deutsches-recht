#!/usr/bin/env python3
"""Regressionsproben für Datumsgrenzen und den Belegabgleich im Arbeitsvermerk."""

from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from openpyxl import Workbook

from aktenarbeit_excel import excel_auszuege
from aktenarbeit_inhalte import akte, postquellen
from aktenarbeit_quellen import extract, saetze
from aktenbestand import ROOT, fallquellen


def xlsx_bytes(buch, caches=None):
    quelle = BytesIO()
    buch.save(quelle)
    if caches is None:
        return quelle.getvalue()
    # openpyxl schreibt keinen Formelcache. Die gespeicherten Prüfergebnisse
    # ergänzen wir daher als Zellwerte im XLSX-Dokument.
    ziel = BytesIO()
    with ZipFile(quelle) as original, ZipFile(ziel, "w") as geaendert:
        for name in original.namelist():
            data = original.read(name)
            if name == "xl/worksheets/sheet1.xml":
                ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
                blatt = ET.fromstring(data)
                for zelle in blatt.findall(".//s:c", ns):
                    if zelle.attrib["r"] in caches:
                        zelle.find("s:v", ns).text = str(caches[zelle.attrib["r"]])
                data = ET.tostring(blatt, encoding="utf-8")
            geaendert.writestr(name, data)
    return ziel.getvalue()


class ExcelTest(unittest.TestCase):
    def test_kurze_beschriftungen_und_zahlen(self):
        buch = Workbook()
        blatt = buch.active
        blatt.title = "Wertung 'West'"
        blatt.append(["Preis", "Punkte"])
        blatt.append([380000, 40])
        blatt.append([400000, 38])
        blatt.append([])
        blatt.append([96, 7])
        data = xlsx_bytes(buch)
        self.assertEqual(extract(data, "grundakte.zip!Wertung.XLSX"), [
            ("Preis · Punkte\n380.000 · 40\n400.000 · 38", "'Wertung ''West'''!A1:B3"),
        ])

    def test_formate_folgen_den_gespeicherten_zellen(self):
        buch = Workbook()
        blatt = buch.active
        blatt.append(["Betrag", "Fremdwährung", "Quote", "Einheit", "Datum", "Termin"])
        blatt.append([1234.5, 50, 0.0725, 3.5, date(2026, 11, 29), datetime(2026, 11, 29, 0, 0)])
        for zelle, fmt in {
            "A2": '#,##0.00 "€"', "B2": "[$USD-409]#,##0.00", "C2": "0.00%",
            "D2": '0.00"%"', "E2": "[$-409]dd/mm/yyyy", "F2": "dd.mm.yyyy hh:mm",
        }.items():
            blatt[zelle].number_format = fmt
        texte, tabellen = excel_auszuege(xlsx_bytes(buch))
        self.assertEqual(texte, [])
        self.assertEqual(tabellen[0].rows, [
            ["1.234,50 €", "50,00 USD", "7,25 %", "3,50", "29.11.2026", "29.11.2026 00:00:00"],
        ])

    def test_formeln_mit_und_ohne_cache_neben_originaltext(self):
        buch = Workbook()
        blatt = buch.active
        hinweis = "Dieser längere Originaltext bleibt unter seiner eigenen Zelladresse auffindbar."
        blatt.append([hinweis])
        blatt.append(["Preis", "Gesamt", "Quote"])
        blatt.append([0, "=A3", "=1/4"])
        blatt.append([1, "=A4*2", "=A4/4"])
        blatt["C4"].number_format = "0%"
        data = xlsx_bytes(buch, {"B3": 0, "B4": 2, "C4": 0.25})
        texte, tabellen = excel_auszuege(data)
        self.assertEqual(texte, [(hinweis, "Sheet!A1")])
        self.assertEqual(tabellen[0].rows, [
            ["0", "=A3 (gespeichert: 0)", "=1/4 (kein auslesbares gespeichertes Ergebnis)"],
            ["1", "=A4*2 (gespeichert: 2)", "=A4/4 (gespeichert: 25 %)"],
        ])


class ArbeitsvermerkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.quellen = {v["id"]: (k, v) for k, v in fallquellen().items()}
        cls.eingang = postquellen(ROOT)

    def vermerk(self, ident):
        key, item = self.quellen[ident]
        return akte(ROOT, key, item, self.eingang)[2]

    def test_datum_und_nummer_im_fragesatz(self):
        frage = "Was prüften Sie am 20. und 21. Oktober zu Antwort Nr. 6?"
        self.assertEqual(saetze("Anbei der Bogen. " + frage), ["Anbei der Bogen.", frage])

    def test_rechnung_belegt_den_betrag(self):
        vermerk = self.vermerk("agb-fahrradwerkstatt-kettenglueck-leipzig")
        beleg = next(e for e in vermerk["evidence"] if e["title"] == "04_Rechnung_RK286.pdf")
        self.assertIn("Rechnungsbetrag 310,00 Euro", beleg["text"])
        self.assertEqual(beleg["source"], "Seite 1")

    def test_veroeffentlichte_antwort_und_interne_wertung(self):
        vermerk = self.vermerk("interstate-11-it-baupruefung")
        belege = {e["source"]: e["text"] for e in vermerk["evidence"] if "text" in e}
        self.assertIn("Eine separate Zuordnungsdatei ist zulässig", belege["Textabsatz 3"])
        self.assertIn("C ohne Bild im Hauptblatt", belege["Aufstellung!A6"])
        self.assertIn("Was haben die beiden Prüfenden bei C am 20. und 21. Oktober", vermerk["fields"][-1])

    def test_interstate_preis_und_wertung_sind_nachrechenbar(self):
        vermerk = self.vermerk("interstate-11-it-baupruefung")
        tabellen = {e["source"]: e["table"] for e in vermerk["evidence"] if "table" in e}
        preise = tabellen["Aufstellung!A8:E12"]
        self.assertEqual(preise["headers"][-2:], ["Planquell · EP EUR", "Pultfeld · EP EUR"])
        self.assertEqual([zeile[0] for zeile in preise["rows"]], ["1.01", "1.02", "1.03", "1.04"])

        def zahl(value):
            return Decimal(value.replace(".", "").replace(",", "."))

        betraege = [sum(zahl(r[1]) * zahl(r[i]) for r in preise["rows"]) for i in (3, 4)]
        self.assertEqual(betraege, [380000, 400000])
        wertung = tabellen["Aufstellung!A8:F10"]
        self.assertEqual(wertung["headers"][-2:], ["E3 / 20", "Summe / 100"])
        self.assertEqual(wertung["rows"], [
            ["Planquell Systeme", "380.000", "40", "32", "10", "82"],
            ["Pultfeld Digital", "400.000", "38", "31", "20", "89"],
        ])
        self.assertEqual([40 * min(betraege) / betrag for betrag in betraege], [40, 38])
        self.assertEqual([sum(map(int, row[2:5])) for row in wertung["rows"]], [82, 89])
        self.assertEqual(sum(map(int, wertung["rows"][0][2:4])) + 20, 92)


if __name__ == "__main__":
    unittest.main()
