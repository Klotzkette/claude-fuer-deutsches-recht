#!/usr/bin/env python3
"""Offline-Invarianten der Quellenprüfung. Kein Ersatz für die inhaltliche Lektüre."""
import hashlib
import json
from pathlib import Path
import unittest

from werkstatt_edition import followup_rows, restore_reviewed

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "quality/nachpruefung-entscheidungen"


def load(name):
    return json.loads((AUDIT / f"{name}.json").read_bytes())


class Nachpruefung(unittest.TestCase):
    def test_ausgangsziele_bleiben_nachvollziehbar(self):
        rows = load("linkziele")
        self.assertEqual([x["id"] for x in rows], list(range(1, 210)))
        original = [row["ausgang"] for row in rows]
        self.assertEqual(len({x["url"] for x in original}), 199)
        self.assertEqual(sum(len(x["fundorte"]) for x in original), 361)
        signatures = {}
        for entry in original:
            url = entry["url"]
            self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
            identity = (entry["http"], entry["sha256"])
            self.assertEqual(signatures.setdefault(url, identity), identity)

    def test_aussage_und_grenzen_pro_beleg(self):
        findings = []
        for name, count in (("linkziele", 209), ("bgh", 106), ("weitere", 41), ("diesel", 131)):
            rows = load(name)
            self.assertEqual(len(rows), count)
            self.assertEqual(len({r["id"] for r in rows}), count)
            for row in rows:
                with self.subTest(register=name, nummer=row["id"]):
                    self.assertTrue(all(row[key].strip() for key in ("az", "gericht", "stelle", "befund", "grenze")))
                    self.assertTrue(row["url"].startswith("https://"))
                    self.assertIn(row["status"], ("volltext", "teilweise", "offen"))
                    if row["status"] == "volltext":
                        self.assertRegex(row["datum"], r"^\d{4}-\d{2}-\d{2}$")
                        findings.append((row["gericht"], row["datum"], row["az"]))
        self.assertEqual((len(findings), len(set(findings))), (457, 424))

    def test_diesel_nur_entscheidungstext(self):
        path = ROOT / "diesel-schadensersatz/references/ea288-rechtsprechung-instanzen.json"
        cases = json.loads(path.read_bytes())["entscheidungen"]
        sources = {c["volltext_url"]: c for c in cases if c["typ"] == "instanzentscheidung"}
        self.assertEqual(set(sources), {x["url"] for x in load("diesel")})
        for row in load("diesel"):
            case = sources[row["url"]]
            for key in ("az", "gericht", "datum"):
                self.assertEqual(row[key], case[key], row["id"])
            self.assertNotEqual(case["podcast_url"], row["url"])

    def test_spaete_erstrechnung_und_berichtigung(self):
        name = "steuerrecht-anwalt-und-berater"
        plugin = ROOT / name
        for path in [plugin / f"{name}-schnellstart.md", plugin / f"{name}-werkstatt.md",
                     plugin / "ustva/mini.md", plugin / "ustva/werkstatt.md",
                     plugin / "skills/umsatzsteuer-vorsteuerabzug-pruefen/FACHINHALT.md",
                     plugin / "skills/umsatzsteuer-voranmeldung-erstellen/FACHINHALT.md",
                     ROOT / f"testakten/megaprompts/{name}.md"]:
            text = path.read_text(encoding="utf-8")
            self.assertIn("26.11.2026 – C-167/26 RX", text, path)
            self.assertNotIn("62026CC0167", text, path)
            if path.name not in ("mini.md", f"{name}-schnellstart.md"):
                self.assertIn("V R 7/26", text, path)

    def test_modelllaeufe_sind_der_ausgangsakte_zugeordnet(self):
        tests = load("modelltests")
        self.assertEqual(len(tests["faelle"]), 7)
        for case in tests["faelle"]:
            self.assertNotEqual(case["A"], case["B"])
            self.assertTrue(case["raster"] and case["aufgabe"] and case["beurteilung"])
        pdf = ROOT / tests["C"]["datei"]
        self.assertEqual(hashlib.sha256(pdf.read_bytes()).hexdigest(), tests["C"]["sha256"])
        readme = ROOT / "docs/workshops/status-notariat/Grundakte-zum-Bescheid/README.md"
        self.assertIn(tests["C"]["auftrag"], readme.read_text(encoding="utf-8"))

    def test_fassungskette_erkennt_fremde_eingriffe(self):
        for name, row in followup_rows(ROOT).items():
            data = (ROOT / name).read_bytes()
            old = restore_reviewed(name, data, row, row["plugin"])
            self.assertNotEqual(data, old)
            for changed in (old, data + b"x"):
                with self.assertRaises(ValueError):
                    restore_reviewed(name, changed, row, row["plugin"])
            with self.assertRaises(ValueError):
                restore_reviewed(name, data, row, "anderes-plugin")


if __name__ == "__main__":
    unittest.main()
