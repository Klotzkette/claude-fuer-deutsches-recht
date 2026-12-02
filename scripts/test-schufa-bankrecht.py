#!/usr/bin/env python3
"""Prüft die Zugangswege zu den SCHUFA-Fachtexten und ihre belegten Vorfassungen."""
import unittest
from pathlib import Path

import main_skill_revisions as revisions

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "fachanwalt-bank-kapitalmarktrecht"


def module_paths(topic):
    return [ROOT / PLUGIN / "skills" / (prefix + topic) / "FACHINHALT.md"
            for prefix in ("", PLUGIN + "-")]


class SchufaBankrecht(unittest.TestCase):
    def test_mahnfall_beide_wege(self):
        for topic in ("schufa-eintrag", "schufa-loeschungsanspruch"):
            for path in module_paths(topic):
                with self.subTest(path=path):
                    text = path.read_text(encoding="utf-8").casefold()
                    self.assertIn("§ 37a", text)
                    self.assertRegex(text, r"erste\w*(?: schriftliche)?(?: mahnung)?[^\n]{0,255}mindestens (?:vier|4) wochen")
                    self.assertNotRegex(text, r"zwei (?:qualifizierte )?mahnungen(?:\*\*)? "
                                        r"(?:mit 4-wochen-abstand|im abstand von mindestens vier wochen)")
                    self.assertNotIn("beschwerde kostenlos, frist 1 monat", text)
                    self.assertNotIn("loeschungspflicht nach § 31 bdsg", text)
                    self.assertRegex(text, r"18 monat")
                    self.assertRegex(text, r"100.tag")

    def test_kuendigungsfall_hat_eigene_pruefung(self):
        for path in module_paths("kreditkuendigung-490-bgb"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertIn("Art. 6 Abs. 1", text)
                self.assertIn("§ 37a Abs. 3 Nr. 5", text)
                self.assertNotIn("§ 4 DSGVO", text)
                self.assertIn("../schufa-eintrag/FACHINHALT.md", text)

    def test_jede_vorfassung_ist_rekonstruierbar(self):
        paths = {path for topic in ("schufa-eintrag", "schufa-loeschungsanspruch", "kreditkuendigung-490-bgb")
                 for path in module_paths(topic)}
        rows = revisions.fachkorrektur_register(ROOT, "schufa", required=True)
        self.assertEqual(set(rows), {path.relative_to(ROOT).as_posix() for path in paths})
        for name, row in rows.items():
            with self.subTest(name=name):
                current = (ROOT / name).read_bytes()
                previous = revisions.historical_bytes(ROOT, ROOT / name, row["vorher"], plugin=PLUGIN)
                self.assertNotEqual(previous, current)
                self.assertEqual(revisions.digest(previous), row["vorher"])
                self.assertEqual(revisions.digest(current), row["nachher"])


if __name__ == "__main__":
    unittest.main()
