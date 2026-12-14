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
REGELN = runpy.run_path(str(BUILD["PLUGIN"] / "scripts/kostenhilfe_regeln.py"))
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
        rate = REGELN["monatsrate"]
        pairs = {"-25": 0, "0": 0, "19.99": 0, "20": 10, "21.99": 10,
                 "100": 50, "599.99": 299, "600": 300, "600.01": 300,
                 "600.99": 300, "601": 301, "800": 500, "1000": 700}
        for income, expected in pairs.items():
            with self.subTest(income=income):
                self.assertEqual(rate(Decimal(income)), expected)
        self.assertEqual(REGELN["HOECHSTRATEN"], 48)
        self.assertEqual(4 * rate(Decimal("100")) + 100, 300)

    def test_calendar_month_and_local_holiday(self):
        deadline = REGELN["beschwerdefrist"]
        cases = [
            (date(2026, 12, 15), set(), date(2027, 1, 15)),
            (date(2024, 1, 31), set(), date(2024, 2, 29)),
            (date(2025, 1, 31), set(), date(2025, 2, 28)),
            (date(2026, 11, 12), set(), date(2026, 12, 14)),
            (date(2026, 11, 13), set(), date(2026, 12, 14)),
            (date(2026, 11, 25), {date(2026, 12, 25)}, date(2026, 12, 28)),
            (None, set(), None),
        ]
        for start, holidays, expected in cases:
            with self.subTest(start=start):
                self.assertEqual(deadline(start, holidays), expected)

    def test_value_limit_remedy_and_transition(self):
        threshold = REGELN["wertgrenze"]
        barred = REGELN["wertgrenze_steht_entgegen"]
        kind = REGELN["Ablehnungsgrund"]
        boundary = threshold(date(2026, 1, 1))
        self.assertEqual(boundary, Decimal("1000"))
        self.assertEqual(threshold(date(2025, 12, 31)), Decimal("600"))
        self.assertEqual(threshold(date(2026, 1, 1), date(2025, 12, 31)), Decimal("600"))
        self.assertEqual(threshold(date(2026, 1, 1), schriftsatzschluss=date(2025, 12, 31)), Decimal("600"))
        self.assertIsNone(threshold(None))
        for value, expected in (("999.99", True), ("1000", True), ("1000.01", False)):
            self.assertIs(barred(Decimal(value), boundary, {kind.ERFOLGSAUSSICHT}), expected)
        for reasons in ({kind.PERSOENLICH}, {kind.WIRTSCHAFTLICH}, {kind.PERSOENLICH, kind.WIRTSCHAFTLICH}):
            self.assertFalse(barred(Decimal("100"), boundary, reasons))
        self.assertTrue(barred(Decimal("100"), boundary, {kind.WIRTSCHAFTLICH, kind.ERFOLGSAUSSICHT}))
        self.assertIsNone(barred(Decimal("100"), boundary, None))

    def test_notification_and_appointment(self):
        note = REGELN["mitteilung_noetig"]
        for amount, expected in (("99.99", False), ("100", False), ("100.01", True)):
            self.assertIs(note(Decimal(amount), Decimal(0), True, False, True), expected)
        self.assertFalse(note(Decimal("100.01"), Decimal(0), False, False, True))
        self.assertTrue(note(Decimal(0), Decimal("100.01"), True, False, True))
        self.assertTrue(note(Decimal(0), Decimal(0), False, True, True))
        self.assertFalse(note(Decimal("100.01"), Decimal("100.01"), True, True, False))
        appoint = REGELN["beiordnungstatbestand"]
        for i in range(3):
            self.assertTrue(appoint(*(j == i for j in range(3))))
        self.assertFalse(appoint(False, False, False))

    def test_fictitious_assets_require_all_findings(self):
        check = REGELN["fiktiver_vermoegensansatz"]
        # Rn. 12: historische 11.281,76 Euro abzüglich 5.000 Euro Schonvermögen.
        cases = [
            ("alle Merkmale festgestellt", True, True, True, "6281.76", Decimal("6281.76")),
            ("Kosten noch unvorhersehbar", False, True, True, "6281.76", Decimal(0)),
            ("unaufschiebbare notwendige Ausgabe", True, False, None, "6281.76", Decimal(0)),
            ("kein vorwerfbarer Vermögensverzehr", True, True, False, "6281.76", Decimal(0)),
            ("vollständig geschützter Betrag", True, True, True, "0", Decimal(0)),
            ("Vorwerfbarkeit ungeklärt", True, True, None, "6281.76", None),
            ("Härte oder Höhe ungeklärt", True, True, True, None, None),
            ("letzter einsetzbarer Cent", True, True, True, "0.01", Decimal("0.01")),
        ]
        for label, foreseeable, avoidable, culpable, amount, expected in cases:
            with self.subTest(case=label):
                self.assertEqual(check(
                    kosten_absehbar=foreseeable,
                    ausgabe_vermeidbar=avoidable,
                    leistungsunfaehigkeit_vorwerfbar_verursacht=culpable,
                    einsetzbarer_kausaler_betrag=None if amount is None else Decimal(amount),
                ), expected)

    def test_fictitious_assets_guidance_is_in_each_entry_point(self):
        plugin = BUILD["PLUGIN"]
        name = BUILD["NAME"]
        paths = (
            plugin / f"{name}-kompakt.md", plugin / f"{name}-werkstatt.md",
            plugin / "references/vermoegen-und-haerte.md",
            plugin / "skills/beduerftigkeit-berechnen/SKILL.md",
            ROOT / "testakten/megaprompts" / f"{name}.md",
        )
        for path in paths:
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertIn("böswillig herbeigeführt", text)
                self.assertIn("damals rechtlich und tatsächlich einsetzbar", text)
                self.assertIn("Vorwerfbarkeit oder Höhe offen", text)

    def test_rules_are_available_in_active_materials(self):
        paths = {
            "selbstvertreter-amtsgericht/skills/beratungshilfe-aussergerichtlich-brh/FACHINHALT.md":
                ("Nr. 2500", "erlassen", "§ 7 BerHG", "§ 12 BerHG", "§§ 114 ff. ZPO"),
            "selbstvertreter-sozialgericht/skills/beratungshilfe-vor-widerspruch-brh/FACHINHALT.md":
                ("§ 1 BerHG", "§ 6 BerHG", "vier Wochen", "erlassen"),
            "selbstvertreter-amtsgericht/skills/pkh-bewilligung-ablehnung-folgen/FACHINHALT.md":
                ("§ 47 EGZPO", "Monat", "Staatskasse", "§ 193 BGB"),
            "selbstvertreter-amtsgericht/skills/pkh-ratenzahlung-bewilligung/FACHINHALT.md":
                ("48 Monatsraten", "weniger als 10 Euro", "100 Euro brutto"),
            "selbstvertreter-amtsgericht/skills/prozesskostenhilfe-pkh-114-zpo/FACHINHALT.md":
                ("Gegner anwaltlich vertreten", "§ 121 Abs. 2 ZPO"),
            "arbeitsrecht/skills/kueschk-streitwert-kostenfolge-prozesskostenhilfe/FACHINHALT.md":
                ("§ 120 ZPO", "§ 120a ZPO"),
            "buerokratieversteher-entbuerokratisierer/skills/beratungshilfe-pkh/FACHINHALT.md":
                ("§ 120a ZPO", "zum Nachteil ausgeschlossen"),
        }
        paths.update({
            "fachanwalt-sozialrecht/skills/laienhilfe-fehlervermeidung-sozialrecht/FACHINHALT.md":
                ("Nr. 2500 VV RVG", "erlassen"),
            "beratungshilfe-prozesskostenhilfe/references/verfahrensordnungen.md":
                ("§ 147 Abs. 1 Satz 1 VwGO", "zwei Wochen"),
            "beratungshilfe-prozesskostenhilfe/skills/pkh-ablehnung-angreifen/SKILL.md":
                ("§ 127 Abs. 3 ZPO", "Staatskasse", "§ 47 EGZPO"),
        })
        for path, phrases in paths.items():
            text = (ROOT / path).read_text(encoding="utf-8")
            for phrase in phrases:
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, text)
            for stale in ("PKH ist ein Darlehen", "Beschwerde-Frist 2 Wochen", "§ 6a BerHG** — Schutzgebuehr"):
                self.assertNotIn(stale, text)


if __name__ == "__main__":
    unittest.main()
