"""Prüft Felder, die Pandoc als Linkdefinition oder LaTeX-Befehl verschlucken kann."""
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class FormularfelderTest(unittest.TestCase):
    def test_anhoerung_enthaelt_den_berichtigten_nachweis(self):
        ordner = ROOT / "verkehrsrecht/anhorung-verkehrsordnungswidrigkeit"
        datei = ordner / ordner.name
        url = "https://nrwe.justiz.nrw.de/ovgs/ovg_nrw/j2023/8_A_2361_22_Urteil_20230531.html"
        self.assertIn(url, datei.with_suffix(".md").read_text(encoding="utf-8"))
        with zipfile.ZipFile(datei.with_suffix(".odt")) as archiv:
            xml = ET.fromstring(archiv.read("content.xml"))
        self.assertIn(url, {e.get("{http://www.w3.org/1999/xlink}href") for e in xml.iter()})
        self.assertIn("naheliegenden, mit geringem Aufwand", " ".join("".join(xml.itertext()).split()))

    def test_felder_in_quelle_und_odt(self):
        vorlagen = {
            "energierecht/redispatch-2-0-massnahmenanforderung": (
                "[Option 1 — Bestätigung]",
                "[Option 2 — Teilweise Umsetzung / Ablehnung]",
            ),
            "verwaltungsrecht/antrag-informationszugang-laender": (
                "[Name der Behörde, z. B. Landesministerium, Landesamt, Stadtverwaltung oder Landkreis]",
            ),
        }
        for pfad, felder in vorlagen.items():
            ordner = ROOT / pfad
            quelle = (ordner / f"{ordner.name}.md").read_text(encoding="utf-8")
            with zipfile.ZipFile(ordner / f"{ordner.name}.odt") as archiv:
                xml = ET.fromstring(archiv.read("content.xml"))
            absatz = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}p"
            odt = "\n".join(" ".join("".join(p.itertext()).split()) for p in xml.iter(absatz))
            for feld in felder:
                with self.subTest(vorlage=pfad, feld=feld):
                    self.assertEqual(quelle.count(feld), 1, "Feld in Markdown fehlt oder ist doppelt")
                    self.assertEqual(odt.count(feld), 1, "Feld in ODT fehlt oder ist doppelt")
