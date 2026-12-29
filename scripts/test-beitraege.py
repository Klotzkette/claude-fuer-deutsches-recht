#!/usr/bin/env python3
"""Vorgangshistorie, Arbeitsfassungen und konkrete Rückfälle prüfen."""
import csv
import hashlib
import json
import re
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

from pypdf import PdfWriter

import werkstatt_edition as edition
import werkstatt_fallproben as workshop
from themen_profile import _ableitung, profile_for

ROOT = Path(__file__).resolve().parents[1]


def ledger(name):
    with (ROOT / "docs/vorgangshistorie" / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=";"))


class Beitraege(unittest.TestCase):
    def test_einbuergerung_und_altantraege(self):
        skill = ROOT / "fachanwalt-migrationsrecht/skills/einbuergerung/FACHINHALT.md"
        text = skill.read_text(encoding="utf-8")
        for expected in ("30. Oktober 2025", "§ 40a StAG", "23. August 2023",
                         "früheren § 10 Abs. 1 Satz 1 Nr. 3 StAG", "Blaue Karte EU",
                         "bis zu drei Monaten", "erlassen wurde", "§ 38 Abs. 2 StAG",
                         "zehn Jahren nach Bekanntgabe", "§ 75 VwGO"):
            self.assertIn(expected, text)
        for obsolete in ("beschleunigt erwaegen", "§ 12 StAG n.", "§ 52 StAG",
                         "bis 1 Jahr", "Mindestabfindung", "Verkürzung auf vier oder drei"):
            self.assertNotIn(obsolete, text)

    def test_geschaeftsgeheimnisse_und_schutz_der_meldung(self):
        base = ROOT / "fachanwalt-gewerblicher-rechtsschutz/skills"
        skill, = base.glob("fachanwalt-gewrechts-geschgehg-kollisionen-*/FACHINHALT.md")
        text = skill.read_text(encoding="utf-8")
        for expected in ("Abs. 1 und 2 sehen Freiheitsstrafe bis zu drei Jahren",
                         "Abs. 3 betrifft anvertraute", "bis zu zwei Jahre Freiheitsstrafe",
                         "Abs. 4 sieht", "bis zu fünf Jahre Freiheitsstrafe",
                         "§ 2 HinSchG", "§§ 32 und 33 HinSchG"):
            self.assertIn(expected, text)
        self.assertNotIn("öffentliche Meldestellen", text)

    def test_einweisung_und_berufungsgrenze(self):
        text = (ROOT / "ki-native-kanzlei/skills/workflow-uebergabe/FACHINHALT.md").read_text()
        self.assertIn("allein belegt keine erfolgte Einweisung", text)
        routes = list((ROOT / "selbstvertreter-amtsgericht/skills").glob("berufung*/FACHINHALT.md"))
        self.assertGreaterEqual(len(routes), 2)
        for route in routes:
            text = route.read_text()
            self.assertIn("§ 47 EGZPO", text)
            self.assertIn("Schriftsatzfrist", text)
            self.assertNotIn("Justizstandort-Staerkungsgesetz", text)

    def test_zuordnung_der_entscheidungen_und_fachgebiete(self):
        self.assertEqual(_ableitung("verwaltung", key="gegenprobe").entscheidungen, ())
        for plugin, key, required, excluded in (
            ("email-umformulierer-berufsrecht", "mailredaktion", "Empfänger", "Kammeraufsicht"),
            ("aussenwirtschaft-zoll-sanktionen", "exportkontrolle", "Endverwendung", "Fracht"),
            ("richter-verwaltungsgericht", "verwaltungsgericht", "VwGO", "WPflG"),
        ):
            profile = profile_for(plugin)
            self.assertEqual(profile.key, key)
            text = " ".join((*profile.normen, *profile.stationen, *profile.entscheidungen))
            self.assertIn(required, text)
            self.assertNotIn(excluded, text)

    def test_belegabgleich_mit_zwanzig_originalen(self):
        text = (workshop.ARCHIVE.parent / "Belegabgleich.md").read_text(encoding="utf-8")
        with ZipFile(workshop.ARCHIVE) as archive:
            self.assertIn(text, archive.read("README.md").decode())
        cases = set()
        for line in text.splitlines():
            if not line.startswith("| ") or ".docx" not in line:
                continue
            case = line.split("`")[1]
            self.assertRegex(case, r"^[a-z0-9-]+$")
            cases.add(case)
            pair = re.findall(r"`([\w-]+\.docx)` · „([^“]+)“", line)
            self.assertEqual(len(pair), 2)
            self.assertNotEqual(pair[0][0], pair[1][0])
            for name, excerpt in pair:
                with ZipFile(ROOT / "testakten" / case / name) as doc:
                    root = ElementTree.fromstring(doc.read("word/document.xml"))
                    self.assertIn(excerpt, " ".join(" ".join(root.itertext()).split()), name)
        self.assertEqual(len(cases), 10)

    def test_geschichte_ohne_luecken_und_systemantworten(self):
        issues = ledger("Vorgaenge-791.csv")
        notes = ledger("Codex-Hinweise-541.csv")
        self.assertEqual([int(row["Nummer"]) for row in issues], list(range(1, 792)))
        self.assertEqual(sum(r["Typ"] == "PR" for r in issues), 757)
        self.assertEqual(sum(r["GitHub"] == "MERGED" for r in issues), 713)
        self.assertEqual(len(notes), 541)
        self.assertEqual(len({r["Schlüssel"] for r in notes}), len(notes))
        lines = [r for r in notes if r["Quelle"] == "Zeile"]
        self.assertEqual(len({r["Link"] for r in lines}), 505)
        for r in issues:
            if r["Typ"] == "PR":
                self.assertEqual(int(r["Threads"]), sum(x["PR"] == r["Nummer"] for x in lines))
        for r in notes:
            self.assertTrue(r["Hinweis"] and r["Begründung"])
            self.assertTrue(r["Link"].startswith(issues[int(r["PR"]) - 1]["Vorgang"] + "#"))

    def test_komplette_arbeitsfassungen(self):
        self.assertEqual(workshop.pruefen(), len(list(workshop.rows())))
        proben = json.loads(workshop.CONFIG.read_bytes())["proben"]
        self.assertGreaterEqual(len(set(proben.values())), 75)
        with ZipFile(workshop.ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            for name in archive.namelist()[1:]:
                text = archive.read(name).decode()
                self.assertEqual(text.count(workshop.HINWEIS), 1, name)
                self.assertEqual(text.count(workshop.FORTSETZUNG), 1, name)

    def test_probe_nicht_im_codeblock_oder_an_falscher_stelle(self):
        start = "Einleitung. " * 60 + "\n\n```\n## Kein Abschnitt\n```\n\n"
        text = start + "## 1 Auftrag\n\nText.\n\n## 2 Ergebnis\n"
        current = workshop.einbetten(text, "Probe.")
        self.assertTrue(current.startswith(start + workshop.HINWEIS))
        self.assertEqual(workshop.einbetten(current, "Probe."), current)
        for invalid in (current + current, current.replace("Probe.", "Geändert."), current[len(start):] + start):
            with self.assertRaises(ValueError):
                workshop.einbetten(invalid, "Probe.")

    def test_akten_und_vorfassungen(self):
        rows = edition.proof(ROOT, edition.BEITRAEGE_PIN)["files"]
        for name, row in rows.items():
            path = ROOT / name
            data = path.read_bytes()
            old = edition.vor_beitraegen(ROOT, name, data, row["plugin"])
            self.assertEqual(hashlib.sha256(old).hexdigest(), row["before_sha256"])
            with self.assertRaises(ValueError):
                edition.vor_beitraegen(ROOT, name, data + b"x", row["plugin"])
            with self.assertRaises(ValueError):
                edition.vor_beitraegen(ROOT, name, data, "fremdes-plugin")

    def test_pruefprofil_bindet_aktuelle_und_fruehere_fassung(self):
        plugin = "bauwirtschaft-anfaenger"
        folder = ROOT / "bauwirtschaft-rundum" / plugin
        profile = json.loads((ROOT / "quality/evals" / f"{plugin}.json").read_bytes())
        path = folder / f"{plugin}-werkstatt.md"
        expected = profile["workshop_review"]["sha256"]
        self.assertNotEqual(edition.digest(path.read_bytes()), expected)
        self.assertEqual(edition.prompt_review_digest(ROOT, path, plugin), expected)
        with self.assertRaises(ValueError):
            edition.prompt_review_digest(ROOT, path, "bauwirtschaft-fortgeschrittene")
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            proof = Path(edition.BEITRAEGE_PIN["path"])
            (root / proof).parent.mkdir(parents=True)
            (root / proof).write_bytes((ROOT / proof).read_bytes())
            copy = root / path.relative_to(ROOT)
            copy.parent.mkdir(parents=True)
            data = path.read_bytes()
            copy.write_bytes(data)
            self.assertEqual(edition.prompt_review_digest(root, copy, plugin), expected)
            for damaged in (data + b"x", data.replace(b"Gegenprobe", b"Probe", 1)):
                copy.write_bytes(damaged)
                with self.assertRaises(ValueError):
                    edition.prompt_review_digest(root, copy, plugin)
        mini = folder / f"{plugin}-schnellstart.md"
        self.assertEqual(edition.prompt_review_digest(ROOT, mini, plugin), edition.digest(mini.read_bytes()))

    def test_zahlungsziel_und_bfh_fristen(self):
        text = (ROOT / "vertragsrecht/skills/vertragspruefung/FACHINHALT.md").read_text()
        for phrase in ("§ 308 Nr. 1a und 1b", "mehr als 30 Tage", "mehr als 15 Tagen",
                       "§ 271a BGB", "§ 310 Abs. 1a BGB", "VOB/B"):
            self.assertIn(phrase, text)
        for prefix in ("", "fa-stu-"):
            folder = ROOT / "steuerrecht-anwalt-und-berater/skills" / (prefix + "onboarding-fristen-uebersicht")
            text = (folder / "FACHINHALT.md").read_text()
            for ref in ("§ 116 Abs. 3 FGO", "§ 120 Abs. 2", "§ 116 Abs. 7 FGO"):
                self.assertIn(ref, text)
            self.assertNotIn("1 Monat ab FG-Urteil", text)

    def test_rechenstatus_statt_zeitstempel(self):
        folder = ROOT / "testakten/kurpfalz-taxware-software-ip-insolvenz/05_Finanzierung_Sicherheiten"
        with ZipFile(folder / "12_Anlage_1_Auszahlungsvoraussetzungen.xlsx") as book:
            for index in (1, 2):
                root = ElementTree.fromstring(book.read(f"xl/worksheets/sheet{index}.xml"))
                self.assertIn("Sperre", root.findtext(".//{*}c[@r='H15']/{*}f"))
                log = ElementTree.fromstring(book.read("xl/worksheets/sheet3.xml"))
                target = log.find(f".//{{*}}c[@r='F{5 + index}']")
                self.assertEqual(target.findtext("{*}f"), f"Tranche_{index}!H15")
                self.assertEqual(target.findtext("{*}v"), "Freigabefähig")

    def test_signaturhinweis_stoppt_vor_dem_stempeln(self):
        module = runpy.run_path(str(ROOT / "ki-native-kanzlei/scripts/build_anlagenkonvolut.py"))
        with tempfile.TemporaryDirectory() as work:
            original, dest = Path(work) / "original.pdf", Path(work) / "K1.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=200, height=300)
            writer.add_metadata({"/ByteRange": "technischer Testmarker"})
            writer.write(str(original))
            before = original.read_bytes()
            with self.assertRaisesRegex(RuntimeError, "Signaturhinweis"):
                module["anlage_stempeln"](original, dest, "K1", False)
            self.assertFalse(dest.exists())
            self.assertEqual(original.read_bytes(), before)

    def test_neuinitialisierung_erhaelt_geprueftes_landesrecht(self):
        module = runpy.run_path(str(ROOT / "scripts/build-strafvollzug-jva-akten.py"))
        with tempfile.TemporaryDirectory() as work, patch.object(sys, "argv", ["test", "--seed", "--data-only"]):
            target = Path(work) / "daten.json"
            original = module["DATA"].read_bytes()
            target.write_bytes(original)
            with patch.dict(module["main"].__globals__, DATA=target):
                module["main"]()
            self.assertEqual(original, target.read_bytes())


if __name__ == "__main__":
    unittest.main()
