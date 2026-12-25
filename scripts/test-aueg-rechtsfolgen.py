#!/usr/bin/env python3
"""Text- und Verweisregressionen. Die Ergebnisfälle stehen im Evaluationsprofil."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "fachanwalt-arbeitsrecht"
SKILL = "entgelt-urlaub-arbeitszeit-bearbeiten"


class Leiharbeit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        skills = ROOT / PLUGIN / "skills"
        cls.text = (skills / "ar-leiharbeit-equal-pay-spezial/FACHINHALT.md").read_text(encoding="utf-8").replace("**", "")
        cls.rows = {k: (fact, event) for k, fact, event in re.findall(
            r"^\| Nr\. (1[ab]?) \| ([^|]+) \| ([^|]+) \|$", cls.text, re.M)}

    def test_einbindung(self):
        path = ROOT / PLUGIN / "skills" / SKILL / "SKILL.md"
        self.assertIn("../ar-leiharbeit-equal-pay-spezial/FACHINHALT.md", path.read_text(encoding="utf-8"))
        cases = json.loads((ROOT / "quality/evals" / (PLUGIN + ".json")).read_bytes())["cases"]
        targets = {c["id"]: c["target_skill"] for c in cases}
        for suffix in ("erlaubnis-dauer", "erlaubnis-beginn", "verdeckter-einsatz", "verleiherwechsel",
                       "erklaerung-zugang", "fachportal"):
            self.assertEqual(targets.get("aueg-" + suffix), SKILL)

    def test_erlaubnis_und_spaeterer_wegfall(self):
        self.assertEqual(set(self.rows), {"1", "1a", "1b"})
        fact, event = self.rows["1"]
        self.assertIn("Erlaubnis fehlt", fact)
        self.assertIn("Überlassungsbeginn", event)
        self.assertIn("Eintritt", event)
        self.assertNotIn("nach Kenntnis der fehlenden Erlaubnis", self.text)

    def test_verdeckte_ueberlassung(self):
        self.assertIn("1a", self.rows)
        fact, event = self.rows["1a"]
        self.assertRegex(fact, r"bezeichnet und .*nicht .*konkretisiert")
        self.assertIn("Überlassungsbeginn", event)
        self.assertIn("9 AZR 204/23", self.text)

    def test_erlaubnis_schliesst_fiktion_nicht_aus(self):
        self.assertIn("1b", self.rows)
        fact, event = self.rows["1b"]
        self.assertIn("auch bei vorhandener Erlaubnis", fact)
        self.assertIn("Überschreitung", event)
        self.assertIn("Arbeitsvertrag nach § 9 unwirksam", self.text)
        self.assertIn("§ 10 Abs. 1 Satz 1", self.text)
        self.assertNotIn("greift nur bei fehlender Erlaubnis", self.text)

    def test_einsatzkette(self):
        for part in ("höchstens drei Monaten", "andere Verleiher", "Einsatzbranche",
                     "18 Monate", "19 Monate", "mehr als drei Monaten", "nur neun Monate"):
            self.assertIn(part, self.text)

    def test_zwei_zugangsgrenzen(self):
        for part in ("Arbeitsvertrags mit dem Verleiher", "Schriftliche Erklärung",
                     "Persönliche Vorlage vor Abgabe", "Datum des Vorlagetags",
                     "Feststellung der Identität", "Zugang beim Verleiher oder Entleiher",
                     "dritten Tag nach Vorlage und innerhalb der Monatsfrist",
                     "vor Beginn der einschlägigen Monatsfrist ist unwirksam",
                     "erneute Festhaltenserklärung ist unwirksam"):
            self.assertIn(part, self.text)

    def test_portal_und_uebergang(self):
        for part in ("§ 1a Abs. 1", "§ 2 Abs. 1", "01.01.2027", "Fachportal",
                     "31.12.2027", "01.01.2028", "E-Mail", "2026 I Nr. 411",
                     "weniger als 50 Beschäftigte", "höchstens zwölf Monate"):
            self.assertIn(part, self.text)


if __name__ == "__main__":
    unittest.main()
