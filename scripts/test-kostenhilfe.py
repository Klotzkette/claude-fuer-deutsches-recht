#!/usr/bin/env python3
"""Prüft Referenzkonsistenz und die deterministischen Kostenhilfe-Gegenproben."""
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILD = runpy.run_path(str(ROOT / "scripts/build-kostenhilfe-release.py"))
FIXTURES = ROOT / "quality/source-audits/kostenhilfe/eingaben.json"


class KostenhilfeTests(unittest.TestCase):
    def test_reference_consistency(self):
        BUILD["check_reference"]()
        plugin = BUILD["PLUGIN"]
        for manifest in ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            self.assertEqual(json.loads((plugin / manifest).read_text())["version"], BUILD["version"]())

    def test_case_inventory_and_deadline(self):
        cases = json.loads(FIXTURES.read_text())
        self.assertEqual(list(cases), [f"K{n:02}" for n in range(1, 9)])
        for case in cases.values():
            self.assertTrue(case["sachverhalt"] and case["auftrag"])
        data = cases["K01"]["daten"]
        deadline = date.fromisoformat(data["zustellung"]) + timedelta(weeks=2)
        self.assertEqual(deadline.isoformat(), "2026-12-17")
        self.assertEqual(deadline.weekday(), 3)
        self.assertLess(deadline, date.fromisoformat(data["belegfrist"]))
        self.assertEqual(data["hauptforderung"] - data["zahlungen"], 2400)
        self.assertEqual(data["netto"] - data["wohnen"] - data["belastung"], 820)

    def test_rate_thresholds_and_cost_boundary(self):
        def rate(value):
            income = Decimal(value)
            amount = int(income / 2 if income <= 600 else income - 300)
            return amount if amount >= 10 else 0
        pairs = {"-25": 0, "19.99": 0, "20": 10, "21.99": 10, "600": 300, "650": 350}
        for income, expected in pairs.items():
            with self.subTest(income=income):
                self.assertEqual(rate(income), expected)
        limit = 4 * rate("100") + 100
        self.assertEqual(limit, 300)


if __name__ == "__main__":
    unittest.main()
