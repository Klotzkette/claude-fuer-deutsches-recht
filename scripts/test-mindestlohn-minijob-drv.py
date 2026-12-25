#!/usr/bin/env python3
"""Berechnet mit den veröffentlichten Tabellenwerten. Fallbeurteilungen in quality/evals."""
from datetime import date
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LABOUR = ROOT / "arbeitsrecht/skills"
TAX = ROOT / "steuerrecht-anwalt-und-berater/skills"


def cent(value):
    return int(value.replace(",", ""))


class Mindestlohn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pay = (LABOUR / "mindestlohn-arbeitszeit-erfassung/FACHINHALT.md").read_text(encoding="utf-8")
        cls.drv = (TAX / "drv-sozialversicherungspruefung/FACHINHALT.md").read_text(encoding="utf-8")
        ref = (TAX / "lohnabrechnung-und-arbeitgeberpflichten/references/meldung-02.md").read_text(encoding="utf-8")
        cls.rates = {int(y): cent(rate) for y, rate in re.findall(
            r"^\| 1\.1\.(\d{4}) \| EUR (\d+,\d\d) \|", cls.pay, re.M)}
        cls.table = re.findall(r"^\| (\d\d\.\d\d\.\d{4}) \| (\d+,\d\d) \| [^|]+ \| (\d+) \|$", ref, re.M)

    def test_routing(self):
        for root, skill, module in (
            (LABOUR, "entgelt-urlaub-arbeitszeit-bearbeiten", "mindestlohn-arbeitszeit-erfassung"),
            (TAX, "lohn-personal-steuer-sv-bearbeiten", "drv-sozialversicherungspruefung"),
        ):
            self.assertIn(f"../{module}/FACHINHALT.md", (root / skill / "SKILL.md").read_text(encoding="utf-8"))

    def test_grenzen_und_aufrundung(self):
        expected = [("01.10.2022", 1200, 520), ("01.01.2024", 1241, 538),
                    ("01.01.2025", 1282, 556), ("01.01.2026", 1390, 603), ("01.01.2027", 1460, 633)]
        self.assertEqual([(day, cent(rate), int(limit)) for day, rate, limit in self.table], expected)
        for day, cents, euros in expected:
            with self.subTest(day=day):
                self.assertEqual((cents * 130 + 299) // 300, euros)
                if day.startswith("01.01."):
                    self.assertEqual(self.rates[int(day[-4:])], cents)
                for source in (self.pay, self.drv):
                    self.assertRegex(source, rf"{re.escape(day)} (?:gelten )?{euros} EUR")

    def test_leistungsmonat_brutto_anrechnung_rest(self):
        rows = re.findall(r"^\| (?:Dezember|Januar) (\d+) \| (\d+) × ([\d,]+) \| (.*) \|$", self.pay, re.M)
        self.assertEqual([r[0] for r in rows], ["2026", "2027"])
        totals = [0, 0, 0]
        for year, hours, rate, amounts in rows:
            values = [cent(part.split()[0]) for part in amounts.split("|")]
            gross, paid, due = values
            self.assertEqual(cent(rate), self.rates[int(year)])
            self.assertEqual(int(hours) * cent(rate), gross)
            self.assertEqual(gross - paid, due)
            totals = [a + b for a, b in zip(totals, values)]
        self.assertEqual(totals, [28500, 26000, 2500])
        self.assertIn("| Summe | | 285,00 EUR | 260,00 EUR | 25,00 EUR |", self.pay)
        self.assertIn("[Satz am Leistungstag]", self.pay)
        self.assertIn("[Zahlungszweck und Zuordnung]", self.pay)

    def test_monatsgrenzen_in_cent(self):
        limits = {int(day[-4:]): int(limit) * 100 for day, _, limit in self.table}
        self.assertTrue({2022, 2026, 2027} <= limits.keys())
        for year, pay, within in ((2022, 53000, False), (2026, 62000, False), (2027, 62000, True),
                                  (2027, 63300, True), (2027, 63301, False), (2027, 65000, False)):
            self.assertEqual(pay <= limits[year], within)
        excess = 60000 + 40000 - limits[2027]
        self.assertEqual(excess, 36700)
        self.assertLessEqual(excess, limits[2027])
        self.assertIn("Überschreitung 367 EUR", self.drv)

    def test_ausnahme_und_zusammenrechnung(self):
        focus = self.drv.split("### Schwerpunkt 3", 1)[1].split("###", 1)[0]
        for term in ("Zeitjahr", "höchstens zwei Kalendermonate", "unvorhersehbarer",
                     "jeweils höchstens eine weitere Monatsgrenze", "Zusammenrechnung",
                     "Bekanntgabe", "vorsätzlich oder grob fahrlässig"):
            self.assertIn(term, focus)
        self.assertNotIn("ab Stunde 1", self.drv)

    def test_verjaehrung_und_zahlung(self):
        for term in ("§ 25 Abs. 1 SGB IV", "Ende des Fälligkeitsjahres", "§ 25 Abs. 2",
                     "Prüfungshemmung", "§ 28d SGB IV", "§ 28e Abs. 1 SGB IV", "Zahlungspflicht"):
            self.assertIn(term, self.drv)
        for years in (4, 30):
            self.assertIn(f"31.12.{2026 + years}", self.drv)
        self.assertEqual(date(2056, 12, 31).weekday(), 6)
        self.assertIn("Sonntag", self.drv)


if __name__ == "__main__":
    unittest.main()
