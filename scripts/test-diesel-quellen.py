#!/usr/bin/env python3
"""Offline-Prüfung der EA288-Quellenzuordnung in Korpus, Tabelle und Abfrage."""

import json
import re
import runpy
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "diesel-schadensersatz"
TOOLS = PLUGIN / "tools"
sys.path.insert(0, str(TOOLS))
try:
    QUERY = runpy.run_path(str(TOOLS / "ea288-corpus-query.py"))
finally:
    sys.path.pop(0)


class DieselQuellen(unittest.TestCase):
    def setUp(self):
        self.corpus = QUERY["load_corpus"]()
        self.cases = [
            record for record in self.corpus["entscheidungen"]
            if record["typ"] == "instanzentscheidung"
        ]
        self.case = next(record for record in self.cases if record["podcast_url"])

    def reload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probe.json"
            path.write_text(json.dumps(self.corpus), encoding="utf-8")
            return QUERY["load_corpus"](path)

    def test_tabelle_und_korpus(self):
        table = PLUGIN / "references" / "ea288-rechtsprechung-instanzen.md"
        rows = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in table.read_text(encoding="utf-8").splitlines()
            if re.match(r"^\| \d+ \|", line)
        ]
        self.assertEqual(len(rows), len(self.cases))
        for record, row in zip(self.cases, rows):
            with self.subTest(az=record["az"]):
                self.assertEqual(row[1], record["gericht"])
                self.assertEqual(row[2], date.fromisoformat(record["datum"]).strftime("%d.%m.%Y"))
                self.assertEqual(row[3], f"`{record['az']}`")
                self.assertEqual(row[8], f"[PDF]({record['volltext_url']})")
                audio = record["podcast_url"]
                self.assertEqual(row[9], f"[Audio]({audio})" if audio else "–")

    def test_abfrage_zitiert_urteil_auch_mit_begleitpodcast(self):
        result = QUERY["render_markdown"]([self.case], total=1, truncated=False)
        self.assertIn(f"[Volltext]({self.case['volltext_url']})", result)
        self.assertNotIn(self.case["podcast_url"], result)

    def test_simmern_ohne_podcast_auffindbar(self):
        filters = QUERY["Filters"](az="37 C 324/25", mit_volltext=True)
        record, = QUERY["filter_records"](self.cases, filters, "datum-desc")
        self.assertEqual(record["gericht"], "Amtsgericht Simmern/Hunsrück")
        self.assertNotIn("1e9kIOc8", record["podcast_url"] or "")

    def test_kein_podcast_erforderlich(self):
        self.case["podcast_url"] = None
        self.reload()

    def test_volltext_erforderlich(self):
        self.case["volltext_url"] = None
        with self.assertRaisesRegex(ValueError, "volltext_url"):
            self.reload()

    def test_audio_ist_keine_volltextquelle(self):
        for url in (self.case["podcast_url"], "https://example.org/a.MP3?t=42"):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "volltext_url"):
                self.case["volltext_url"] = url
                self.reload()

    def test_podcast_mit_unsicherer_adresse(self):
        self.case["podcast_url"] = "http://example.org/a.mp3"
        with self.assertRaisesRegex(ValueError, "podcast_url"):
            self.reload()

    def test_registerzeichen_aus_den_gerichtsunterlagen(self):
        for court, az in (("Berlin", "3 O 177/20"), ("Offenburg", "2 O 182/20"),
                          ("Aachen", "7 O 274/20"), ("Oldenburg", "1 O 939/20")):
            with self.subTest(court=court):
                self.assertTrue(any(r["gericht"] == f"Landgericht {court}" and r["az"] == az
                                    for r in self.cases))

    def test_verschlucktes_registerzeichen(self):
        self.case["az"] = "30 177/20"
        with self.assertRaisesRegex(ValueError, "Registerzeichen"):
            self.reload()


if __name__ == "__main__":
    unittest.main()
