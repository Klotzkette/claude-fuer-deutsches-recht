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
                self.assertEqual(row[4], record["modell"] or "—")
                self.assertEqual(row[6], record["abschalteinrichtung"] or "—")
                self.assertEqual(row[7], QUERY["_format_amount"](record["differenzschaden_eur"]))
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

    def test_erklaerte_abweichungen_zur_kanzleiliste(self):
        for az, field, value, original in (
            ("8 U 131/21", "datum", "2025-11-10", "12.11.2025"),
            ("8 U 201/21", "datum", "2024-04-09", "11.04.2024"),
            ("011 O 412/20", "modell", "VW Golf VII 1.6 TDI Sportsvan", "1.5 TDI"),
        ):
            with self.subTest(az=az):
                record, = (r for r in self.cases if r["az"] == az)
                self.assertEqual(record[field], value)
                self.assertIn(original, record["quelle"])
                self.assertIn("PDF-S.", record["quelle"])

    def test_parallelkorpora_unterscheiden_tragende_und_offene_ausstattung(self):
        for stem in ("obergerichte", "2021-2026"):
            path = PLUGIN / "references" / f"diesel-rechtsprechung-{stem}.json"
            records = json.loads(path.read_text(encoding="utf-8"))["entscheidungen"]
            for az, phrase in (("8 U 131/21", "Fahrkurvenerkennung bleibt offen"),
                               ("3 U 604/25", "Umgebungsdruckkorrektur")):
                with self.subTest(korpus=stem, az=az):
                    record, = (r for r in records if r["az"] == az)
                    case, = (r for r in self.cases if r["az"] == az)
                    self.assertEqual(record["datum"], case["datum"])
                    self.assertEqual(record["quelle_url"], case["volltext_url"])
                    self.assertIn(phrase, record["kernaussage"])

    def test_besondere_verwendungsgrenzen_auch_im_einzeltreffer(self):
        for az, phrase in (
            ("11 C 368/21", "Klageabweisung"),
            ("712 C 174/21", "Klageabweisung"),
            ("30 C 22/22", "EA189"),
            ("28 O 118/20", "10.698,54"),
            ("1 O 939/20", "5.473,86"),
            ("1 O 89/20", "4.921,98"),
            ("10 O 40/22", "Listendatum"),
            ("3 U 366/25", "1.797,50"),
        ):
            with self.subTest(az=az):
                record, = (r for r in self.cases if r["az"] == az)
                result = QUERY["render_markdown"]([record], total=1, truncated=False)
                self.assertIn(phrase, result)
                self.assertIn(phrase, record["quelle"])

    def test_weitere_technische_suchmerkmale(self):
        for az, equipment in (("3 U 604/25", "Umgebungsdruck"),
                              ("3 U 366/25", "Umgebungsdruck"),
                              ("1 C 111/24", "SCR"),
                              ("3 O 177/20", "AdBlue")):
            with self.subTest(az=az):
                filters = QUERY["Filters"](az=az, einrichtung=equipment)
                self.assertEqual(len(QUERY["filter_records"](self.cases, filters, "korpus")), 1)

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
