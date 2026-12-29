#!/usr/bin/env python3
"""Konten, Quellbelege, Anhänge und Auslieferung der Dreijahresakte prüfen."""
import argparse
from collections import defaultdict
from datetime import date
from email import policy
from email.parser import BytesParser
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unittest
import zipfile

from openpyxl import load_workbook
from pypdf import PdfReader
from testakte_disclaimer import NOTICE_DE, NOTICE_EN, NOTICE_BYTES
from release_routing import RELEASE_BASE, plugin_asset_url, validate_plugin_version
from skill_sources import fachinhalt_path, active_owner
from testakte_zip_common import (
    original_zip_preserves_directories,
    safe_archive_name,
    source_zip_includes_gesamt_pdf,
    working_dump_archive_pairs,
)

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "betreuungsrecht"
SLUG = "betreuung-adelheid-pfister-dreijahresabrechnung"
CASE = ROOT / "testakten" / SLUG
DATA = json.loads((ROOT / "scripts/data/betreuung-pfister.json").read_text())
DIST = None


def validator(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "scripts" / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class UnterlagenTest(unittest.TestCase):
    def test_period_and_unique_records(self):
        rows = DATA["transactions"]
        self.assertGreaterEqual(len(rows), 450)
        self.assertEqual(len(rows), len({r["id"] for r in rows}))
        self.assertEqual(DATA["period_start"], "2023-10-01")
        self.assertEqual(DATA["period_end"], "2026-09-30")
        for row in rows:
            self.assertIs(type(row["amount_cents"]), int)
            self.assertLessEqual(DATA["period_start"], row["date"])
            self.assertLessEqual(row["date"], DATA["period_end"])
            date.fromisoformat(row["date"])
        self.assertEqual(len({r["date"][:7] for r in rows}), 36)

    def test_account_balances_and_internal_transfers(self):
        transfers = defaultdict(list)
        for account in DATA["accounts"]:
            net = sum(r["amount_cents"] for r in DATA["transactions"] if r["account"] == account["id"])
            self.assertEqual(account["opening_cents"] + net, account["closing_balance_cents"])
            statements = list((CASE / "02_Konten").glob(f'{account["id"]}_*.pdf'))
            self.assertEqual(len(statements), 36)
        for row in DATA["transactions"]:
            if row.get("transfer_id"):
                transfers[row["transfer_id"]].append(row)
        self.assertTrue(transfers)
        for key, rows in transfers.items():
            with self.subTest(transfer=key):
                self.assertEqual(len(rows), 2)
                self.assertEqual(len({r["account"] for r in rows}), 2)
                self.assertEqual(sum(r["amount_cents"] for r in rows), 0)

    def test_every_booking_has_actual_bank_source(self):
        text = {}
        for row in DATA["transactions"]:
            source = CASE / row["source_file"]
            self.assertTrue(source.is_file(), row["id"])
            if source not in text:
                text[source] = "\n".join(p.extract_text() or "" for p in PdfReader(source).pages)
            self.assertIn(row["id"], text[source])

    def test_invoice_totals_sources_and_payments(self):
        rows = {r["id"]: r for r in DATA["transactions"]}
        self.assertGreaterEqual(len(DATA["invoices"]), 70)
        for inv in DATA["invoices"]:
            with self.subTest(invoice=inv["id"]):
                self.assertEqual(sum(line[1] for line in inv["lines"]), inv["total_cents"])
                path = CASE / inv["source_file"]
                text = "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
                self.assertIn(inv["id"], text)
                for transaction in inv["transaction_ids"]:
                    self.assertIn(transaction, rows)
                    self.assertGreaterEqual(abs(rows[transaction]["amount_cents"]), inv["total_cents"])

    def test_emails_and_attachment_integrity(self):
        files = list(CASE.rglob("*.eml"))
        self.assertGreaterEqual(len(files), 25)
        available = defaultdict(list)
        for path in CASE.rglob("*"):
            if path.is_file():
                available[path.name].append(path)
        ids, attached = set(), 0
        for path in files:
            msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
            for key in ("From", "To", "Date", "Subject", "Message-ID"):
                self.assertTrue(msg[key], f"{path}: {key}")
            self.assertNotIn(str(msg["Message-ID"]), ids)
            ids.add(str(msg["Message-ID"]))
            self.assertFalse(msg.defects, str(path))
            for part in msg.iter_attachments():
                attached += 1
                name = part.get_filename()
                self.assertTrue(available[name], name)
                payload = part.get_payload(decode=True)
                self.assertTrue(any(p.read_bytes() == payload for p in available[name]), name)
        self.assertGreaterEqual(attached, 6)

    def test_workbooks_and_native_formats(self):
        paths = list(CASE.rglob("*.xlsx")) + [PLUGIN / "templates/unterlagen-abrechnung.xlsx"]
        self.assertGreaterEqual(len(paths), 3)
        for path in paths:
            wb = load_workbook(path, data_only=True)
            for ws in wb:
                for row in ws:
                    for cell in row:
                        self.assertNotEqual(cell.data_type, "e", f"{path.name}/{ws.title}/{cell.coordinate}: {cell.value}")
        self.assertGreaterEqual(len(list(CASE.rglob("*.docx"))), 6)
        self.assertGreaterEqual(len(list(CASE.rglob("*.png"))) + len(list(CASE.rglob("*.jpg"))), 3)

    def test_skill_prompt_and_unchanged_old_cases(self):
        slug = "unterlagen-auswerten-abrechnung-anschreiben"
        skill = fachinhalt_path(PLUGIN / "skills" / slug / "SKILL.md")
        body = skill.read_text()
        owner = active_owner(PLUGIN, slug)
        active = PLUGIN / "skills" / owner / "SKILL.md"
        self.assertTrue(active.is_file())
        if owner != slug:
            self.assertIn(f"../{slug}/FACHINHALT.md", active.read_text())
        self.assertLessEqual(len(body.splitlines()), 500)
        headings = re.findall(r"^## ([1-6])\. ", body, re.M)
        self.assertEqual(headings, list("123456"))
        for token in ("Times New Roman", "11 pt", "ausformuliert"):
            self.assertIn(token, body)
        md = PLUGIN / "betreuungsrecht-unterlagen-werkstatt.md"
        self.assertEqual(md.read_bytes(), md.with_suffix(".txt").read_bytes())
        self.assertGreater(len(md.read_text().split()), 3000)
        self.assertLessEqual(len((PLUGIN / "betreuungsrecht-schnellstart.md").read_bytes()), 7500)
        for case in ("betreuung-schmalfeld-kontodaten-vertraege", "betreuung-hildegard-sauer"):
            self.assertTrue((ROOT / "testakten" / case / "gesamt-pdf" / f"{case}_gesamt.pdf").is_file())

    def test_version_and_route(self):
        version = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        plugin = next(p for p in marketplace["plugins"] if p["name"] == "betreuungsrecht")
        self.assertEqual(plugin["version"], version)
        validate_plugin_version(plugin, marketplace["version"])
        routes = json.loads((ROOT / "scripts/scoped-release-assets.json").read_text())["assets"]
        expected_url = f'{RELEASE_BASE}/download/{routes["betreuungsrecht.zip"]}/betreuungsrecht.zip'
        self.assertEqual(plugin_asset_url("betreuungsrecht"), expected_url)
        self.assertIn(expected_url, (PLUGIN / "README.md").read_text())

    def test_release_packages(self):
        if DIST is None:
            self.skipTest("Nur bei Paketprüfung")
        # Dieselben Kernprüfungen wie beim Gesamtrelease, auf diese Komponente
        # begrenzt: kein vorgetäuschtes Sammelpaket aller übrigen Akten.
        originals = validator("validate-testakten-release-zips.py")
        singles = validator("validate-testakten-einzelpdf-zips.py")
        original_path = DIST / f"testakte-{SLUG}.zip"
        single_path = DIST / f"testakte-{SLUG}-einzelpdfs.zip"
        originals.assert_same(original_path.name, originals.expected_entries(CASE),
                              originals.zip_entries(original_path, require_notice=True,
                                                    allow_directories=original_zip_preserves_directories(CASE)))
        with zipfile.ZipFile(original_path) as archive:
            for source, name in working_dump_archive_pairs(CASE, include_gesamt_pdf=source_zip_includes_gesamt_pdf(CASE)):
                self.assertEqual(archive.read(name), source.read_bytes(), name)
        singles.assert_same(single_path.name, ["README.txt", *singles.expected_arcnames(CASE)],
                            singles.zip_entries(single_path, expected_suffix=".pdf", allow_directories=original_zip_preserves_directories(CASE)))
        with zipfile.ZipFile(DIST / "betreuungsrecht.zip") as z:
            slug = "unterlagen-auswerten-abrechnung-anschreiben"
            subject = fachinhalt_path(PLUGIN / "skills" / slug / "SKILL.md")
            self.assertIn(subject.relative_to(PLUGIN).as_posix(), z.namelist())
            self.assertIn(f"skills/{active_owner(PLUGIN, slug)}/SKILL.md", z.namelist())
            actual_skills = {name for name in z.namelist() if name.startswith("skills/") and name.endswith("/SKILL.md")}
            expected_skills = {path.relative_to(PLUGIN).as_posix() for path in (PLUGIN / "skills").glob("*/SKILL.md")}
            self.assertEqual(actual_skills, expected_skills)
            self.assertLessEqual(len(actual_skills), 20)
            self.assertIn("templates/unterlagen-abrechnung.xlsx", z.namelist())
            self.assertFalse(any("-werkstatt." in n or n.startswith("testakten/") for n in z.namelist()))
            for name in z.namelist():
                self.assertEqual(z.read(name), (PLUGIN / name).read_bytes(), name)
        for suffix in ("", "-einzelpdfs"):
            with zipfile.ZipFile(DIST / f"testakte-{SLUG}{suffix}.zip") as z:
                self.assertEqual(z.namelist()[0], "README.txt")
                self.assertTrue(z.read("README.txt").startswith(NOTICE_BYTES))
                allow_directories = original_zip_preserves_directories(CASE)
                self.assertTrue(all(safe_archive_name(n, allow_directories=allow_directories) for n in z.namelist()))
                self.assertFalse(any(n.endswith(".md") for n in z.namelist()))
        sums = (DIST / "checksums-sha256.txt").read_text().splitlines()
        for line in sums:
            digest, name = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((DIST / name).read_bytes()).hexdigest(), digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path)
    args, rest = parser.parse_known_args()
    DIST = args.dist
    unittest.main(argv=[__file__, *rest])
