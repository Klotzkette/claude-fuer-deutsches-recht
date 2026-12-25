#!/usr/bin/env python3
"""Regressionsschutz für beide fachlichen Zugänge zur Losprüfung."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "fachanwalt-vergaberecht/skills"
MODULE = "losbildung-mittelstandsfoerderung"
OTHER = f"fachanwalt-vergaberecht-{MODULE}"


def read(name, filename="FACHINHALT.md"):
    return (SKILLS / name / filename).read_text(encoding="utf-8").replace("**", "")


class Losbildung(unittest.TestCase):
    main = read(MODULE)
    review = read(OTHER)

    def test_wege(self):
        for skill, target in (("vergabeart-und-schwelle-bearbeiten", MODULE),
                              ("nachpruefung-bearbeiten", OTHER)):
            self.assertIn(f"../{target}/FACHINHALT.md", read(skill, "SKILL.md"))
        self.assertIn(f"../{MODULE}/FACHINHALT.md", self.review)
        profile = json.loads((ROOT / "quality/evals/fachanwalt-vergaberecht.json").read_bytes())
        targets = {c["id"]: c["target_skill"] for c in profile["cases"]}
        for suffix in ("altverfahren", "neuverfahren", "kommunalstrasse", "sondervermoegen",
                       "unterauftraege"):
            self.assertEqual(targets.get("lose-" + suffix), "vergabeart-und-schwelle-bearbeiten")
        self.assertEqual(targets.get("lose-chancenlosigkeit"), "nachpruefung-bearbeiten")

    def test_einleitung_und_altverfahren(self):
        for text in (self.main, self.review):
            for term in ("§ 187 Abs. 2", "01.07.2026", "anhängige Nachprüfungen",
                         "§ 97 Abs. 4 Satz 2 und 3 GWB a.F.", "§ 97a", "Teillose", "Fachlose"):
                self.assertIn(term, text)

    def test_kg_entscheidung_und_abwaegung(self):
        for term in ("Verg 2/25", "NJRE001636752", "08.10.2025", "Rn. 19–23",
                     "Koordinierungsaufwand", "Generalunternehmer", "Zeitersparnis",
                     "Rn. 20, 24–28", "Beurteilungsspielraum", "offen (Rn. 29–30)",
                     "wirtschaftliche oder technische Gründe"):
            self.assertIn(term, self.main)

    def test_zeitliche_ausnahme(self):
        self.assertIn("### 3.2.", self.main)
        section = self.main.split("### 3.2.", 1)[1].split("###", 1)[0]
        for term in ("alle drei Voraussetzungen", "Zeitliche Gründe", "ohne Umsatzsteuer",
                     "mindestens das Zweifache", "Gleichheit genügt", "(SVIK) oder",
                     "Eisenbahninfrastruktur", "Bundesfernstraßen", "Bundeswasserstraßen", "Flugplätze",
                     "kommunale Straße genügt als solche nicht"):
            self.assertIn(term, section)
        self.assertIn("kumulativ", self.review)

    def test_unterauftraege(self):
        self.assertIn("### 3.3.", self.main)
        section = self.main.split("### 3.3.", 1)[1].split("##", 1)[0]
        for term in ("kann", "keine feste Quote", "Satz 2", "weder öffentlicher Auftraggeber",
                     "muss", "§ 97 Abs. 4 und § 97a Abs. 1 bis 4"):
            self.assertIn(term, section)

    def test_darlegung_und_ruege(self):
        for text in (self.main, self.review):
            for term in ("§ 160 Abs. 2", "§ 160 Abs. 3", "§ 163 Abs. 1", "Schaden", "Chancenlosigkeit"):
                self.assertIn(term, text)
        self.assertIn("Rn. 13–17", self.main)
        self.assertIn("trägt der Auftraggeber die Darlegungs- und Beweislast", self.main)

    def test_losruege_und_dokumentation(self):
        objection = read("ruegeschriftsatz-erstellen")
        self.assertIn("§ 160 Abs. 2 GWB | Antragsbefugnis", objection)
        self.assertIn("§ 8 Abs. 2 Satz 2 Nr. 11 VgV", self.main)
        self.assertIn("Losbündelung nach Abs. 2 Satz 2 Nr. 11", objection)
        self.assertNotIn("§ 134 VgV", objection)
        self.assertIn("15 Kalendertage ab Eingang", objection)

    def test_vob_verweisung(self):
        for term in ("07.09.2026", "08.09.2026", "§ 5 EU Abs. 2", "§ 5a EU Abs. 6",
                     "§ 5b EU", "BAnz AT 24.08.2026 B6", "2026 I Nr. 250"):
            self.assertIn(term, self.main)


if __name__ == "__main__":
    unittest.main()
