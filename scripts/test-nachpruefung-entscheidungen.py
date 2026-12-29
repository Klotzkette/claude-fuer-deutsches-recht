#!/usr/bin/env python3
"""Offline-Invarianten der Quellenprüfung. Kein Ersatz für die inhaltliche Lektüre."""
from collections import Counter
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

    def test_abgleich_der_322_meldungen(self):
        rows = load("abgleich-322")
        self.assertEqual([x["id"] for x in rows], list(range(1, 323)))
        index = {(k, r["id"]): r for k in ("bgh", "diesel", "weitere", "linkziele") for r in load(k)}
        resolved = []
        for x in rows:
            self.assertTrue(x["gemeldet"] and x["fundort"])
            item = x["pruefung"] if "pruefung" in x else index[x["register"], x["nummer"]]
            self.assertTrue(item["url"].startswith("https://"))
            self.assertTrue(all(item[k] for k in ("gericht", "az", "stelle", "befund", "grenze")))
            if item["status"] == "volltext":
                self.assertRegex(item["datum"], r"^\d{4}-\d{2}-\d{2}$")
            resolved.append(item)
        self.assertEqual(sum("pruefung" in x for x in rows), 50)
        self.assertEqual(Counter(x["status"] for x in resolved), {"volltext": 283, "offen": 23, "teilweise": 16})
        self.assertEqual([resolved[i]["az"] for i in (165, 166)], ["V ZB 41/26", "V ZB 37/24"])

    def test_versicherte_und_traeger_auseinanderhalten(self):
        base = ROOT / "krankenkassenrecht-krankenversicherung/skills"

        def text(slug):
            return (base / slug / "FACHINHALT.md").read_text(encoding="utf-8")

        tarif = text("krankenversicherung-selbstbehalt-wahltarif-kuendigung")
        self.assertIn("kein Rückforderungsanspruch", tarif)
        self.assertIn("besonderen Härtefällen", tarif)
        self.assertNotIn("§ 53 Abs. 9 SGB V** – Rückforderungsrecht", tarif)
        erstattung = text("erstattungsstreit-zwischen-leistungstraegern")
        geld = text("verletztengeld-krankengeld-abgrenzung")
        for t in (erstattung, geld, text("unfallversicherung-oder-krankenkasse-zustaendigkeitsstrei")):
            self.assertIn("§ 43 SGB I", t)
            self.assertIn("§ 24 Satz 3 SGB IX", t)
            self.assertNotIn("GKV muss vorleisten", t)
        self.assertIn("Ausschlussfrist nach § 111 SGB X", erstattung)
        self.assertIn("Verjährung nach § 113 SGB X", erstattung)
        self.assertIn("1/360 des Höchstjahresarbeitsverdienstes", geld)
        self.assertIn("70 Euro Verletztengeld und 63 Euro Krankengeld", geld)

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

    def test_gesellschaftervereinbarung_nur_fuenf_bgh_links_ersetzt(self):
        path = ROOT / "gesellschaftervereinbarung/references/rechtsquellen.md"
        text = path.read_text(encoding="utf-8")
        # Die fünf ursprünglichen Linkziele zurücksetzen. Der Ausgangshash aus
        # test-schwerpunkt-coverage.py vor #774 erfasst auch alle anderen URLs.
        prior = {
            "II ZR 173/04": "https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/document.py?Art=pm&Blank=1&Datum=2005&Gericht=bgh&file=dokument.pdf&linked=urt&nr=34075",
            "II ZR 216/13": "https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/document.py?Art=en&Blank=1.pdf&Gericht=bgh&nr=68169",
            "II ZR 275/14": "https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/document.py?Art=pm&Blank=1&Datum=2016-4&Gericht=bgh&file=dokument.pdf&linked=urt&nr=74918",
            "II ZR 99/22": "https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/document.py?Art=en&Blank=1.pdf&Gericht=bgh&nr=138046",
            "II ZR 255/08": "https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/document.py?Art=en&Blank=1.pdf&Datum=2009-4-6&Gericht=bgh&nr=47949",
        }
        records = load("bgh") + load("linkziele")
        for az, original in prior.items():
            record, = (r for r in records if r["az"] == az)
            self.assertEqual(record["status"], "volltext")
            self.assertIn(az, next(line for line in text.splitlines() if record["url"] in line))
            text = text.replace(record["url"], original, 1)
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),
                         "eee336e3ace832e04f8c958b74c7cf2291a513ad73b0e7057dade483b4b90c3c")

    def test_kostenhilfe_sichert_beide_pruefstaende(self):
        import werkstatt_edition as editions
        files = editions.proof(ROOT, editions.KOSTENHILFE_PIN)["files"]
        plugin = "beratungshilfe-prozesskostenhilfe"
        self.assertEqual(set(files), {plugin + "/README.md", plugin + "/references/quellen.md",
                                      "testakten/megaprompts/" + plugin + ".md"})
        prior = editions.proof(ROOT, editions.FOLLOWUP_PIN)["files"]
        updates = editions.proof(ROOT, editions.URTEILE_PIN)["files"]
        corrections = editions.proof(ROOT, editions.ANKER_PIN)["files"]
        hardship = editions.proof(ROOT, editions.HAERTE_PIN)["files"]
        pension = editions.proof(ROOT, editions.VORSORGE_PIN)["files"]
        for name, row in files.items():
            current = (ROOT / name).read_bytes()
            published = current
            for stage in (pension, hardship, corrections, updates):
                if name in stage:
                    published = restore_reviewed(name, published, stage[name], plugin)
            self.assertEqual(hashlib.sha256(published).hexdigest(), row["after_sha256"])
            earlier = restore_reviewed(name, published, row, plugin)
            self.assertEqual(hashlib.sha256(earlier).hexdigest(), prior[name]["after_sha256"])
            self.assertEqual(restore_reviewed(name, earlier, prior[name], plugin),
                             restore_reviewed(name, current, followup_rows(ROOT)[name], plugin))
            with self.assertRaises(ValueError):
                restore_reviewed(name, published, dict(row, prior=dict(prior[name], reverse=[])), plugin)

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
