#!/usr/bin/env python3
"""Nachweis: Aktenverlust, Verfälschung und kaputte Zusammenführung fallen auf."""
import copy
import io
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
import zipfile

from openpyxl import load_workbook

V = runpy.run_path(str(Path(__file__).with_name("validate-plugin-consolidation.py")))


class WorkbookRevisionTests(unittest.TestCase):
    def test_corrected_case_workbooks_expose_formula_results(self):
        examples = (
            ("zwangsverwaltung-zvg-versteigerung-eppendorf-altbau/18_verkehrswert_ermittlung.xlsx",
             "Vergleichswert", {"H23": 621764.900514404, "E28": 479500, "E29": 342500}),
            ("share-deal-familienunternehmen-pellbach-werkzeugbau-passau-nachfolge/xlsx/kaufpreis-bruecke-equity-bridge.xlsx",
             "Equity-Bridge", {"C5": 106.05, "C12": 90.85}),
            ("markenstreit-3d-marke-rosenbluete-gartendeko-leichtenstein/xlsx/schadensberechnung_lizenzanalogie.xlsx",
             "Lizenzanalogie", {"C24": 33012, "C26": 35983.08, "D32": 33012}),
            ("kuendigungsschutzklage-weber-techlogix/annahmeverzug_berechnung.xlsx",
             "Annahmeverzug & Abfindung", {"B28": 5, "B29": 24250 / (4850 * 8.5)}),
            ("cmr-transportschaden-pharma-kuehlkette-spedition-schwarmstedt/xlsx/cmr_haftungsberechnung_szr.xlsx",
             "CMR-Haftungsberechnung", {"C25": 348 * 8.33 * 1.2427}),
            ("gesellschafterstreit-squeeze-out-kuechenkoenig-paderborn/xlsx/ertragswert_bewertung_idw_s1.xlsx",
             "Ertragswert IDW S1", {"I23": 9208.629335133828}),
            ("schriftform-maklervertrag-muenchen-eheleute-haspelbeck/Aufstellung_Provisionsstreitwert.xlsx",
             "Streitwert-Aufstellung", {"G10": 8737.34, "G13": 73.42, "G14": 8810.76, "F39": 2957.4}),
            ("rechtsberatungsstelle-koeln-quartier-kalk-q3-2026-monatsmix-pellbach/xlsx/statistik-quartal-2026.xlsx",
             "Monatstrend Q3", {"E5": 151}),
        )
        for path, sheet, expected in examples:
            with self.subTest(path=path):
                source = V["ROOT"] / "testakten" / path
                formulas = load_workbook(source, read_only=True, data_only=False)
                computed = load_workbook(source, read_only=True, data_only=True)
                self.addCleanup(formulas.close)
                self.addCleanup(computed.close)
                self.assertFalse(any(cell.data_type == "e" for tab in computed for row in tab for cell in row))
                for cell, value in expected.items():
                    self.assertEqual(formulas[sheet][cell].data_type, "f")
                    self.assertAlmostEqual(computed[sheet][cell].value, value, places=6)

    def test_export_labels_are_text_not_formulas(self):
        root = V["ROOT"]
        path = root / "testakten/bu-deckungsklage-pflegekraft-vogelweide-aachen/xlsx/02-rueckkaufswert-vergleich-hdi.xlsx"
        workbook = load_workbook(path, read_only=True)
        self.addCleanup(workbook.close)
        self.assertEqual(workbook["Rückkaufswert-Vergleich"]["B21"].value, "Rückkaufswert (netto)")
        package = root / "projekte/rechtsabteilung-forderungsmanagement-immobilienunternehmen/downloads/testakte-mietrueckstand-meier-wilhelmstrasse.zip"
        with zipfile.ZipFile(package) as archive:
            self.assertIsNone(archive.testzip())
            workbook = load_workbook(io.BytesIO(archive.read("sap__sap-statusauszug.xlsx")), read_only=True)
        self.addCleanup(workbook.close)
        for name in ("A2", "A5", "A74", "A76"):
            self.assertEqual(workbook["Auszug"][name].data_type, "s")
            self.assertEqual(workbook["Auszug"][name].value, "=" * 73)


class PreservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.write(".claude-plugin/marketplace.json", json.dumps({"plugins": [{"name": "ziel", "source": "./ziel"}]}))
        self.write("ziel/.claude-plugin/plugin.json", '{"name":"ziel","version":"1.0.0"}')
        self.write("ziel/skills/auftrag/SKILL.md", "# Auftrag\n")
        self.write("ziel/README.md", "[Akte](../testakten/fall/beleg.pdf)\n")
        self.write("alt/README.md", "[Gemeinsames Plugin](../ziel/README.md)\n")
        self.write("alt/README-bestand.md", "Ursprünglicher Einstieg\n")
        self.write("testakten/fall/beleg.pdf", b"%PDF-1.7\nOriginalbeleg\n%%EOF")
        self.registry = {"schema_version": 1, "version": "1.0.0", "consolidations": [{"legacy": "alt", "canonical": "ziel", "active_skills": 1, "case_entries": ["testakten/fall"]}]}
        self.inventory = {"schema_version": 1, "protected_files": [{"path": "testakten/fall/beleg.pdf", "git_blob": V["git_blob"](self.root / "testakten/fall/beleg.pdf")}], "plugin_source_files": [{"path": "alt/README.md", "git_blob": V["git_blob"](self.root / "alt/README-bestand.md")}]}

    def write(self, name, data):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data.encode() if isinstance(data, str) else data)
        return p

    def check(self):
        return V["check"](self.root, self.registry, self.inventory)

    def commit_baseline(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args], stderr=subprocess.DEVNULL)
        git("init", "-q")
        git("add", ".")
        git("-c", "user.name=Preservation Test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "Baseline")
        self.inventory["baseline_commit"] = git("rev-parse", "HEAD").decode().strip()

    def protect(self, name):
        self.inventory["protected_files"].append({"path": name, "git_blob": V["git_blob"](self.root / name)})

    def test_intact_sources_and_archived_entry_pass(self):
        self.assertEqual(self.check(), [])

    def test_nachtrag_sichert_vollstaendige_akten_und_verwirft_abweichungen(self):
        root = V["ROOT"]
        nachtrag = V["fallnachtrag"](root)
        akten = set(nachtrag["dateien"]) | set(nachtrag["eingangszeilen"])
        self.assertEqual(len(akten), 11)
        bestand = json.loads((root / V["INVENTORY"]).read_bytes())
        blobs = {x["path"]: x["git_blob"] for x in bestand["protected_files"]}
        for name in sorted(akten):
            with self.subTest(name=name):
                expected = blobs[name]
                self.assertTrue(V["same_stored_blob"](root / name, expected, root, name, None))
                geaendert = self.write(name, (root / name).read_bytes() + b"X")
                self.assertFalse(V["same_stored_blob"](geaendert, expected, root, name, None))

    def test_lebensakten_briefkoepfe_erhalten_dokumenttext_und_vorfassung(self):
        from xml.etree import ElementTree
        from akten_erhaltungsfassungen import LEBENSAKTEN, LEBENSAKTEN_SHA256, geprueft, vor_formatvorlagen

        def fließtext(data):
            with zipfile.ZipFile(io.BytesIO(data)) as docx:
                return list(ElementTree.fromstring(docx.read("word/document.xml")).itertext())

        root = V["ROOT"]
        beleg = geprueft(root / LEBENSAKTEN / "bestand.json", LEBENSAKTEN_SHA256)
        self.assertIn("testakten/README.md", beleg["dateien"])
        self.assertIn("pflegerecht-sgb-xi/README.md", beleg["dateien"])
        self.assertTrue(any(name.endswith(".docx") for name in beleg["dateien"]))
        for name in beleg["dateien"]:
            with self.subTest(name=name):
                current = (root / name).read_bytes()
                earlier = vor_formatvorlagen(root, name, current)
                self.assertNotEqual(current, earlier)
                if name.endswith(".docx"):
                    self.assertEqual(fließtext(earlier), fließtext(current))
                with self.assertRaises(ValueError):
                    vor_formatvorlagen(root, name, current + b"X")

    def test_kalenderkorrekturen_bewahren_maildatum_und_altstand(self):
        from email import policy
        from email.parser import BytesParser

        root = V["ROOT"]
        beleg = V["eml_kalender"](root)
        self.assertEqual(len(beleg), 45)
        inventar = json.loads((root / V["INVENTORY"]).read_bytes())
        blobs = {x["path"]: x["git_blob"] for x in inventar["protected_files"]}
        for name, row in beleg.items():
            with self.subTest(name=name):
                aktuell = (root / name).read_bytes()
                alt = V["vor_aktenausgabe"](root, name, aktuell)
                self.assertEqual(V["content_blob"](alt), blobs[name])
                heute = BytesParser(policy=policy.default).parsebytes(aktuell)
                vorher = BytesParser(policy=policy.default).parsebytes(alt)
                self.assertEqual(heute.items(), vorher.items())
                self.assertEqual(heute["Date"].datetime, vorher["Date"].datetime)
                self.assertEqual(aktuell.split(b"\n\n", 1)[1], alt.split(b"\n\n", 1)[1])
                self.assertEqual(len(row["rueckweg"]), 1)
                self.assertTrue(V["same_stored_blob"](root / name, blobs[name], root, name, None))
                geaendert = self.write(name, aktuell + b"x")
                self.assertFalse(V["same_stored_blob"](geaendert, blobs[name], root, name, None))

    def test_sauer_entscheidungsentwurf_unterscheidet_bedarf_und_antrag(self):
        from decimal import Decimal
        from pypdf import PdfReader

        akte = V["ROOT"] / "gerichtsplugins/richter-familiengericht/testakte"
        antrag = (akte / "01-antragsschrift.md").read_text()
        beschluss = (akte / "08-beschlussentwurf.md").read_text()
        tenor, gruende = beschluss.split("## Gruende", 1)
        self.assertIn("monatlich 480 Euro", antrag)
        frueher = Decimal("558.00") - Decimal("259.00") / 2
        mai = Decimal("653.00") - Decimal("259.00") / 2
        self.assertEqual(frueher * 3 + mai, Decimal("1809.00"))
        self.assertEqual(frueher * 3 + min(mai, Decimal("480.00")), Decimal("1765.50"))
        self.assertIn("1.765,50 Euro", tenor)
        self.assertIn("1.809,00 Euro", gruende)
        self.assertIn("§ 308 Abs. 1 ZPO", gruende)
        self.assertIn("§§ 130a und 130d ZPO", gruende)
        self.assertNotIn("§ 14b Abs. 1 FamFG", gruende)
        pdf = PdfReader(akte / "gesamt-pdf/testakte_gesamt.pdf")
        text = " ".join(" ".join(page.extract_text() for page in pdf.pages).split())
        for check in ("1.765,50 Euro", "1.809,00 Euro", "130d ZPO"):
            self.assertIn(check, text)

    def test_beschaedigtes_nachtragsarchiv_faellt_auf(self):
        root = V["ROOT"]
        pfad = "quality/plugin-consolidation/2026-12-15/"
        self.write(pfad + "bestand.json", (root / pfad / "bestand.json").read_bytes())
        self.write(pfad + "urkunden.xz", b"defekt")
        name = next(iter(V["fallnachtrag"](root)["dateien"]))
        with self.assertRaisesRegex(ValueError, "Erhaltungsnachweis beschädigt"):
            V["vor_aktenausgabe"](self.root, name, (root / name).read_bytes())

    def test_missing_or_altered_case_fails(self):
        p = self.root / "testakten/fall/beleg.pdf"
        p.unlink()
        self.assertTrue(any("fehlt" in e for e in self.check()))
        self.write("testakten/fall/beleg.pdf", b"%PDF-1.7\nAusgetauschter Inhalt\n%%EOF")
        self.assertTrue(any("verändert" in e for e in self.check()))

    def test_legacy_and_canonical_cannot_both_remain_active(self):
        self.write(".claude-plugin/marketplace.json", json.dumps({"plugins": [{"name": "ziel", "source": "./ziel"}, {"name": "alt", "source": "./alt"}]}))
        self.assertTrue(any("Marketplace" in e for e in self.check()))

    def test_missing_case_navigation_or_source_archive_fails(self):
        self.write("ziel/README.md", "# Kein Akteneinstieg\n")
        self.write("alt/README-bestand.md", "Gekürzte Ersatzfassung\n")
        errors = self.check()
        self.assertTrue(any("Akteneinstieg fehlt" in e for e in errors))
        self.assertTrue(any("Quellbestand" in e for e in errors))

    def test_extra_active_skill_is_rejected(self):
        self.write("ziel/skills/unerwartet/SKILL.md", "# Zweiter Skill\n")
        self.assertTrue(any("Skill-Auswahl" in e for e in self.check()))

    def test_declared_twenty_one_skills_pass_but_twenty_two_fail(self):
        for number in range(20):
            self.write(f"ziel/skills/fachfrage-{number}/SKILL.md", "# Fachfrage\n")
        self.registry["consolidations"][0]["active_skills"] = 21
        self.assertEqual(self.check(), [])
        self.write("ziel/skills/zusaetzliche-frage/SKILL.md", "# Zusätzliche Frage\n")
        self.registry["consolidations"][0]["active_skills"] = 22
        self.assertTrue(any("überschreitet 21" in e for e in self.check()))

    def test_path_escape_is_rejected(self):
        self.inventory["protected_files"][0]["path"] = "../ausserhalb.pdf"
        with self.assertRaises(ValueError):
            self.check()

    def test_declared_crlf_checkout_passes_but_content_tampering_fails(self):
        self.write("testakten/.gitattributes", "*.eml text eol=crlf\n*.pdf binary\n")
        name = "testakten/fall/nachricht.eml"
        self.write(name, b"Subject: Urspruengliche Nachricht\n\nInhalt\n")
        self.protect(name)
        self.commit_baseline()
        self.write(name, b"Subject: Urspruengliche Nachricht\r\n\r\nInhalt\r\n")
        self.assertEqual(self.check(), [])
        self.write(name, b"Subject: Urspruengliche Nachricht\r\n\r\nManipulierter Inhalt\r\n")
        self.assertTrue(any(name in e and "verändert" in e for e in self.check()))

    def test_only_catalog_row_for_this_case_at_its_table_position_is_allowed(self):
        slug = "akha-wuerzburg-kitaplatz"
        name = f"testakten/{slug}/README.md"
        divider = "| --- | --- | --- |\n"
        original = (
            "# Originalstand\n\n<!-- BEGIN gesamt-pdf-section (autogen) -->\n"
            "| Was | Format | Quelle |\n" + divider + "| Ursprungsakte | PDF | Beleg |\n"
            "<!-- END gesamt-pdf-section (autogen) -->\n\nHistorische Angabe\n"
        )
        row = V["central_row"](slug) + "\n"
        self.write(name, original)
        self.protect(name)
        enhanced = original.replace(divider, divider + row)
        self.write(name, enhanced)
        self.assertEqual(self.check(), [])
        for altered in (
            enhanced.replace("Historische Angabe", "Geänderter Sachverhalt"),
            enhanced.replace(row, row * 2),
            enhanced.replace(row, V["central_row"]("akha-wuerzburg-glatteis") + "\n"),
            enhanced.replace(row, row[:row.rindex("/")+1] + "Falsches-Druckpaket.zip) |\n"),
            original + row,
        ):
            with self.subTest(text=altered):
                self.write(name, altered)
                self.assertTrue(any(name in e and "verändert" in e for e in self.check()))

    def test_binary_and_undeclared_text_remain_byte_exact(self):
        self.write(".gitattributes", "*.pdf binary\n")
        self.write("testakten/fall/notiz.txt", b"Original\n")
        self.protect("testakten/fall/notiz.txt")
        self.commit_baseline()
        # Nachträglich geänderte Attribute dürfen die Ausgangssicherung nicht lockern.
        self.write(".gitattributes", "*.pdf text eol=crlf\n*.txt text eol=crlf\n")
        self.write("testakten/fall/notiz.txt", b"Original\r\n")
        pdf = self.root / "testakten/fall/beleg.pdf"
        pdf.write_bytes(pdf.read_bytes().replace(b"\n", b"\r\n"))
        errors = self.check()
        self.assertTrue(any("notiz.txt" in e and "verändert" in e for e in errors))
        self.assertTrue(any("beleg.pdf" in e and "verändert" in e for e in errors))

    def test_nul_binary_is_not_normalized_even_with_text_attribute(self):
        self.write(".gitattributes", "*.eml text eol=crlf\n")
        name = "testakten/fall/binaer.eml"
        self.write(name, b"binary\0data\n")
        self.protect(name)
        self.commit_baseline()
        self.write(name, b"binary\0data\r\n")
        self.assertTrue(any(name in e and "verändert" in e for e in self.check()))


class ConsolidationEditionTests(unittest.TestCase):
    def test_insolvenzpraxis_links_restore_only_the_two_reviewed_readmes(self):
        from consolidation_editions import PRAXIS_READMES, before_praxismaterial, register, sha

        root = Path(__file__).resolve().parents[1]
        for name in PRAXIS_READMES:
            with self.subTest(name=name):
                current = (root / name).read_bytes()
                original = before_praxismaterial(root, name, current)
                self.assertNotEqual(current, original)
                self.assertEqual(sha(original), register(root)["edition"][name]["after_sha256"])
                self.assertEqual(before_praxismaterial(root, name, original), original)
                for altered in (current + b"X", current.replace(b"<!-- END insolvenzpraxis-material -->",
                                                                b"Fremder Link\n<!-- END insolvenzpraxis-material -->")):
                    with self.assertRaises(ValueError):
                        before_praxismaterial(root, name, altered)

    def test_zitierleitfaden_verbindet_drei_archive_mit_dem_formularbestand(self):
        from akten_erhaltungsfassungen import (ZITIERWEISE, ZITIERWEISE_SHA256,
                                              formular_vorfassung, formularbeleg, geprueft,
                                              vor_formatvorlagen)

        root = Path(__file__).resolve().parents[1]
        ort = root / ZITIERWEISE
        beleg = geprueft(ort / "bestand.json", ZITIERWEISE_SHA256)
        self.assertEqual(len(beleg["dateien"]), 3)
        ref = "references/zitierweise.md"
        for name, row in beleg["dateien"].items():
            with self.subTest(name=name):
                path = root / name
                self.assertEqual(row["vorher"], formularbeleg(root, name)["nachher"])
                zitiert = vor_formatvorlagen(root, name, path.read_bytes())
                alt = formular_vorfassung(ort, beleg, name, zitiert)
                with zipfile.ZipFile(io.BytesIO(alt)) as vorher, zipfile.ZipFile(io.BytesIO(zitiert)) as jetzt:
                    self.assertEqual(vorher.namelist(), jetzt.namelist())
                    self.assertEqual(jetzt.read(ref), (path.parent.parent / ref).read_bytes())
                    self.assertEqual([p for p in jetzt.namelist() if vorher.read(p) != jetzt.read(p)], [ref])

    def test_formularsuche_preserves_catalogues_and_zip_blobs_without_git(self):
        from unittest.mock import patch
        from akten_erhaltungsfassungen import FORMULARE, FORMULARE_SHA256, geprueft, vor_formularsuche

        root = Path(__file__).resolve().parents[1]
        manifest = geprueft(root / FORMULARE / "bestand.json", FORMULARE_SHA256)
        inventory = json.loads((root / V["INVENTORY"]).read_bytes())
        blobs = {row["path"]: row["git_blob"] for row in inventory["protected_files"]}
        self.assertEqual(len(manifest["dateien"]), 11)
        self.assertEqual(sum(name.endswith(".zip") for name in manifest["dateien"]), 9)
        with patch("subprocess.run", side_effect=AssertionError("Git-Aufruf")):
            for name in manifest["dateien"]:
                with self.subTest(name=name):
                    self.assertTrue(V["same_stored_blob"](root / name, blobs[name], root, name, None))
                    data = (root / name).read_bytes()
                    with self.assertRaises(ValueError):
                        vor_formularsuche(root, name, data[:-1] + bytes([data[-1] ^ 1]))
        name = "testakten/README.md"
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / FORMULARE
            directory.mkdir(parents=True)
            register = directory / "bestand.json"
            register.write_bytes((root / FORMULARE / "bestand.json").read_bytes())
            (directory / "urkunden.xz").write_bytes(b"fremde Fassung")
            with self.assertRaises(ValueError):
                vor_formularsuche(Path(tmp), name, (root / name).read_bytes())
            register.write_text("{}")
            with self.assertRaises(ValueError):
                vor_formularsuche(Path(tmp), name, (root / name).read_bytes())

    def test_modefuchs_matches_protected_blobs_without_git_and_rejects_substitution(self):
        from unittest.mock import patch

        from akten_erhaltungsfassungen import geprueft
        import modefuchs_erhaltungsfassungen as modefuchs

        root = Path(__file__).resolve().parents[1]
        manifest = geprueft(root / modefuchs.ORDNER / "bestand.json", modefuchs.REGISTER_SHA256)
        inventory = json.loads((root / V["INVENTORY"]).read_bytes())
        blobs = {row["path"]: row["git_blob"] for row in inventory["protected_files"]}
        self.assertEqual(len(manifest["dateien"]), 48)
        with tempfile.TemporaryDirectory() as tmp, patch("subprocess.run", side_effect=AssertionError("Git-Aufruf")):
            datei = Path(tmp) / "probe"
            for name in [*manifest["dateien"], modefuchs.KATALOG]:
                with self.subTest(name=name):
                    self.assertTrue(V["same_stored_blob"](root / name, blobs[name], root, name, None))
            for name in (modefuchs.KORRESPONDENZ, modefuchs.FALL + "originale/09_Abtretungserklaerung_08-06-2025.pdf"):
                aktuell = (root / name).read_bytes()
                rollback = modefuchs.vorher(root, name, aktuell, geprueft)
                for falsche_bytes in (aktuell + b"X", rollback, (root / modefuchs.FALL / "Dokument1.pdf").read_bytes()):
                    datei.write_bytes(falsche_bytes)
                    self.assertFalse(V["same_stored_blob"](datei, blobs[name], root, name, None), name)
            name = modefuchs.KATALOG
            katalog = (root / name).read_bytes()
            zeile, = [s for s in katalog.splitlines(keepends=True) if s.startswith(modefuchs.ZEILENANFANG)]
            for falsch in (katalog + zeile, katalog.replace(zeile, b""), b"Fremde Fallzeile\n" + katalog):
                datei.write_bytes(falsch)
                self.assertFalse(V["same_stored_blob"](datei, blobs[name], root, name, None))

    def test_neuralis_readmes_reach_the_previously_recorded_editions(self):
        from akten_erhaltungsfassungen import register as aktenregister, vor_neuralis
        from consolidation_editions import register, sha

        root = Path(__file__).resolve().parents[1]
        plugin = "sozialversicherungspflicht-pruefer/README.md"
        fall = "testakten/statusfeststellung-gmbh-geschaeftsfuehrer-minderheit-erlangen/README.md"
        fruehere_hashes = {
            plugin: register(root)["edition"][plugin]["after_sha256"],
            fall: aktenregister(root)["dateien"][fall]["fallausgabe"]["nachher"],
        }
        for name, erwartet in fruehere_hashes.items():
            with self.subTest(name=name):
                aktuell = (root / name).read_bytes()
                frueher = vor_neuralis(root, name, aktuell)
                self.assertEqual(sha(frueher), erwartet)
                for unzulaessig in (aktuell + b"Fremder Zusatz", frueher):
                    with self.assertRaises(ValueError):
                        vor_neuralis(root, name, unzulaessig)

    def test_neuralis_index_preserves_unrelated_edits_for_the_historical_check(self):
        from akten_erhaltungsfassungen import vorher, vor_neuralis

        root = Path(__file__).resolve().parents[1]
        name = "testakten/README.md"
        aktuell = (root / name).read_bytes()
        zurueck = vor_neuralis(root, name, aktuell)
        zusatz = b"Separater Dokumentationsstand\n"
        self.assertEqual(vor_neuralis(root, name, zusatz + aktuell), zusatz + zurueck)
        with self.assertRaises(ValueError):
            vorher(root, name, zusatz + aktuell)
        fall = next(row for row in aktuell.splitlines(keepends=True)
                    if row.startswith(b"| [`neuralis-medtech-erlangen-gestaltungsakte/`"))
        for geaendert in (aktuell.replace(fall, b""), aktuell + fall,
                          aktuell.replace(fall, fall.replace(b"32 Prozent", b"50 Prozent"))):
            with self.assertRaises(ValueError):
                vor_neuralis(root, name, geaendert)

    def test_historisches_register_ist_bytegleich_und_reproduzierbar_gepackt(self):
        import gzip
        from hashlib import sha256

        from akten_erhaltungsfassungen import NACHWEIS, register

        root = Path(__file__).resolve().parents[1]
        paket = (root / NACHWEIS / "bestand.json.gz").read_bytes()
        self.assertEqual(paket[3:8], bytes(5))  # Keine optionalen Namen oder Zeitstempel.
        inhalt = gzip.decompress(paket)
        self.assertEqual(sha256(inhalt).hexdigest(),
                         "f3b1da69d4f7a69de2a2d989100b8c54f5e6624e584bd1f641e6f30899d6bc85")
        self.assertEqual(register(root), json.loads(inhalt))
        self.assertFalse((root / NACHWEIS / "bestand.json").exists())

    def test_aktennavigation_und_historische_urkunde_sind_pfadscharf(self):
        from akten_erhaltungsfassungen import vorher
        root = Path(__file__).resolve().parents[1]
        cases = {
            "testakten/akha-fiktives-verletzungsrisiko/README.md": "cc13060277418101a535c5a8204ef79cde17887c",
            "arbeitsrecht-kuendigungsschutzklagewerkstatt/testakte/downloads/"
            "testakte-arbeitsrecht-muster-uferwerk-berufung-einzelpdfs.zip": "92a0d788d64ccbb8b429dfad0a50fa69ecccce34",
        }
        for name, blob in cases.items():
            with self.subTest(name=name):
                current = (root / name).read_bytes()
                original = vorher(root, name, current)
                self.assertEqual(V["content_blob"](original), blob)
                for altered in (current + b"fremder Zusatz", current[:-1], original):
                    with self.assertRaises(ValueError):
                        vorher(root, name, altered)

    def test_reviewed_skill_restores_original_and_rejects_edits_and_rollback(self):
        from consolidation_editions import previous, register, sha
        root = Path(__file__).resolve().parents[1]
        name = "insolvenzforderungen-checker/skills/forderungen-pruefen-und-tabelle-vorbereiten/SKILL.md"
        current = (root / name).read_bytes()
        original = previous(root, name, current)
        self.assertEqual(sha(original), register(root)["edition"][name]["before_sha256"])
        for changed in (current + b" ", original):
            with self.subTest(rollback=changed == original), self.assertRaises(ValueError):
                previous(root, name, changed)

    def test_preceding_pdf_cannot_roll_back_to_its_valid_november_15_blob(self):
        from consolidation_editions import archived, register
        root = Path(__file__).resolve().parents[1]
        proof = register(root)
        name = "testakten/krankenhausrecht-md-intensivabrechnung-halle/gesamt-pdf/krankenhausrecht-md-intensivabrechnung-halle_gesamt.pdf"
        original = archived(root, proof, proof["preceding"][name]["before_sha256"])
        expected = V["content_blob"](original)
        args = (expected, root, name, proof["preceding_commit"])
        self.assertTrue(V["same_stored_blob"](root / name, *args))
        with tempfile.TemporaryDirectory() as tmp:
            replaced = Path(tmp) / "gesamt.pdf"
            replaced.write_bytes(original)
            self.assertFalse(V["same_stored_blob"](replaced, *args))

    def test_archived_case_fails_when_the_pinned_register_or_archive_is_replaced(self):
        from consolidation_editions import PROOF, archived, register
        root = Path(__file__).resolve().parents[1]
        proof = register(root)
        name = "testakten/README.md"
        key = proof["preceding"][name]["before_sha256"]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / PROOF
            directory.mkdir(parents=True)
            (directory / "bestand.json").write_text("{}")
            with self.assertRaises(ValueError):
                register(Path(tmp))
            (directory / "vorfassungen.zip").write_bytes(b"ersetzt")
            with self.assertRaises(ValueError):
                archived(Path(tmp), proof, key)


if __name__ == "__main__":
    unittest.main()
