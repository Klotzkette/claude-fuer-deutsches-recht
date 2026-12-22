"""Prüft Pflichtangaben und Wahlmöglichkeiten der wettbewerbsrechtlichen Abmahnung."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET
import zipfile


ORDNER = Path(__file__).resolve().parents[1] / "gewerblicher-rechtsschutz" / "abmahnung-wettbewerbsrecht"


class AbmahnungFormularTest(unittest.TestCase):
    def test_pflichtangaben_in_markdown_und_odt(self):
        quelle = (ORDNER / f"{ORDNER.name}.md").read_text(encoding="utf-8")
        with zipfile.ZipFile(ORDNER / f"{ORDNER.name}.odt") as archiv:
            xml = ET.fromstring(archiv.read("content.xml"))
        odt = "\n".join(
            " ".join("".join(element.itertext()).split())
            for element in xml.iter() if element.tag.endswith(("}p", "}h"))
        )
        angaben = ("Vertretung", "Anspruchsberechtigung", "Berechnung",
                   "tatsächliche Umstände", "Ausschluss des Aufwendungsersatzes")
        for formatname, text in (("Markdown", quelle), ("ODT", odt)):
            with self.subTest(format=formatname):
                for nr, angabe in enumerate(angaben, 1):
                    self.assertRegex(text, rf"1\.{nr} [^\n]*{angabe} \(§ 13 Abs\. 2 Nr\. {nr} UWG\)")
                self.assertNotRegex(text, r"§ 13 Abs\. 2 Nr\. [67]\b")
                self.assertIn("keinen Aufwendungsersatz geltend", text)
                self.assertIn("Wir verlangen daher keine Vertragsstrafe", text)
                self.assertIn("Anspruchsberechtigte Stelle", text)
                self.assertRegex(text, r"Anlage 2[\s|]+Vorschlag für eine Unterlassungs-")
        self.assertNotRegex(quelle, re.compile(r"^\s*[a-z][.)]\s+", re.MULTILINE))

    def test_hinweise_trennen_kosten_und_vertragsstrafe(self):
        hinweise = (ORDNER / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("Nummern 1 bis 7", hinweise)
        self.assertRegex(hinweise, r"weniger als 250 Mitarbeiter[^\n]*§ 13 Abs\. 4 Nr\. 2 UWG")
        self.assertRegex(hinweise, r"erstmaliger Abmahnung[^\n]*weniger als 100 Mitarbeiter[^\n]*§ 13a Abs\. 2 UWG")
        self.assertRegex(hinweise, r"1\.000 Euro[^\n]*nur unerheblich[^\n]*§ 13a Abs\. 3 UWG")
