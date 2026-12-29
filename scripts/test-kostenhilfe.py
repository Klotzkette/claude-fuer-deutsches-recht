#!/usr/bin/env python3
"""Prüft Referenzkonsistenz und die deterministischen Kostenhilfe-Gegenproben."""
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import runpy
import shutil
from tempfile import TemporaryDirectory
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BUILD = runpy.run_path(str(ROOT / "scripts/build-kostenhilfe-release.py"))
REGELN = runpy.run_path(str(BUILD["PLUGIN"] / "scripts/kostenhilfe_regeln.py"))
FIXTURES = ROOT / "quality/source-audits/kostenhilfe/eingaben.json"


class KostenhilfeTests(unittest.TestCase):
    def test_release_contains_complete_navigable_references(self):
        plugin, name = BUILD["PLUGIN"], BUILD["NAME"]
        refs = sorted((plugin / "references").glob("*.md"))
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "dist"
            BUILD["build"](dest)
            path = dest / f"{name}-referenzen.md"
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"{name} {BUILD['version']()}", text)
            self.assertIn(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}",
                          (dest / "checksums-sha256.txt").read_text())
            ids = re.findall(r'<a id="([^"]+)"></a>', text)
            self.assertEqual(len(ids), len(set(ids)))
            local = [url for url in re.findall(r"\]\(([^)]+)\)", text)
                     if not url.startswith(("https://", "http://", "mailto:"))]
            self.assertTrue(local)
            self.assertFalse(set(local) - {"#" + anchor for anchor in ids})
            sections = text.split("\nQuelle im Plugin · `references/")[1:]
            self.assertEqual([s.split("`")[0] for s in sections], [p.name for p in refs])
            with zipfile.ZipFile(dest / f"{name}.zip") as package:
                for source, section in zip(refs, sections):
                    with self.subTest(file=source.name):
                        raw = source.read_text(encoding="utf-8")
                        self.assertEqual(package.read(f"references/{source.name}"), source.read_bytes())
                        # Alle Textzeilen außer umgeschriebenen Querverweisen unverändert.
                        lines = section.splitlines()[2:]
                        for i, line in enumerate(raw.rstrip().splitlines()):
                            if line.startswith('<a id="') or re.search(r"\]\((?!https?://)", line):
                                continue
                            self.assertEqual(lines[i], line)
                        for url in re.findall(r"\]\((https?://[^)]+)\)", raw):
                            self.assertIn(url, section)
                        for anchor in re.findall(r'<a id="([^"]+)">', raw):
                            self.assertIn(f"ref-{source.stem}--{anchor}", ids)
            self.assertIn("Vollprüfung, Skill `beduerftigkeit-berechnen`", text)
            self.assertIn(path.name, (plugin / "README.md").read_text())

    def test_reference_regeneration_and_broken_fragment(self):
        render = BUILD["reference_bundle"]
        with TemporaryDirectory() as tmp:
            copy = Path(tmp) / BUILD["NAME"]
            for part in ("references", "skills"):
                shutil.copytree(BUILD["PLUGIN"] / part, copy / part)
            before = render(copy, "test")
            self.assertEqual(before, render(copy, "test"))
            added = copy / "references/probe.md"
            added.write_text("# Probe\n\n[Quelle](quellen.md#insolvenz)\n")
            after = render(copy, "test")
            self.assertNotEqual(before, after)
            self.assertIn("[Quelle](#ref-quellen--insolvenz)", after)
            added.write_text("# Probe\n\n[Quelle](quellen.md#unbekannt)\n")
            with self.assertRaisesRegex(ValueError, "unbekanntes Verweisziel"):
                render(copy, "test")

    def test_declared_policy_without_hardship_statement(self):
        plugin = BUILD["PLUGIN"]
        decision = (plugin / "skills/bewilligungsentscheidung-entwerfen/SKILL.md").read_text()
        self.assertIn("Gelegenheit, Umstände einer Härte", decision)
        self.assertIn("schon im Formular ausgewiesene Position bleibt offengelegt", decision)
        form = (plugin / "references/formular-ausfuellhilfe.md").read_text()
        for condition in ("objektiv unrichtigen Angaben", "Absicht oder grobe Nachlässigkeit",
                          "soll das Gericht", "§ 120a Abs. 1 Satz 3"):
            self.assertIn(condition, form)
        self.assertNotIn("führen zur Aufhebung", form)

    def test_crypto_classification_and_realizable_proceeds(self):
        rule = (BUILD["PLUGIN"] / "references/vermoegen-und-haerte.md").read_text()
        crypto = rule.split('id="kryptowerte"')[1].split("## 2.")[0]
        for term in ("Betriebsvermögen", "§ 20 EStG", "mehr als ein Jahr", "nicht steuerbar",
                     "keine Abgeltungsteuer", "Tausch", "Sperre", "STRE202310057"):
            self.assertIn(term, crypto)
        self.assertNotIn("STRE202310089", crypto)
        # 1.500 EUR Anschaffungskosten sind kein zweiter Abzug beim Verkauf.
        for tax, expected in ((Decimal(0), Decimal(2970)), (Decimal(130), Decimal(2840)), (None, None)):
            self.assertEqual(REGELN["nettozufluss"](erloes=Decimal(3000), gebuehren=Decimal(30),
                                                   mehrsteuer=tax), expected)
        self.assertIsNone(REGELN["nettozufluss"](erloes=None, gebuehren=Decimal(30), mehrsteuer=Decimal(0)))

    def test_granted_leave_is_not_legal_aid(self):
        plugin = BUILD["PLUGIN"]
        text = (plugin / "skills/pkh-ablehnung-angreifen/SKILL.md").read_text()
        block = text.split("**Rechtsbeschwerde zum BGH")[1].split("\n2. ")[0]
        for term in ("Die Zulassung bindet", "Sonstige Zulässigkeit", "Erfolgsaussicht des eigenen",
                     "Übrige PKH-Voraussetzungen", "BGH-Anwaltszwang", "nicht vorab",
                     "II ZA 12/19", "§ 119 Abs. 1 Satz 2", "garantiert keine PKH"):
            self.assertIn(term, block)
        for path in (plugin / f"{plugin.name}-werkstatt.md", plugin / f"{plugin.name}-kompakt.md",
                     ROOT / f"testakten/megaprompts/{plugin.name}.md"):
            self.assertIn("II ZA 12/19", path.read_text())

    def test_notice_alternative_calculation(self):
        check = REGELN["kostengrenze"]
        for v, expected in (("800", True), ("750", True), ("749.99", False), ("740", False), (None, None)):
            contribution = None if v is None else Decimal(v)
            self.assertEqual(check(Decimal(950), 50, contribution), (Decimal(750), expected))
        self.assertEqual(check(Decimal(200), 50, None), (Decimal(0), True))
        skill = (BUILD["PLUGIN"] / "skills/prozesskostenhilfe-beantragen/SKILL.md").read_text()
        for term in ("feststehend, streitig oder hypothetisch", "Folgefrage", "Beweisgrenze",
                     "Kein Tatsachenzugeständnis", "Selbst wenn", "K − 4 × R"):
            self.assertIn(term, skill)

    def test_applicant_guidance_and_pension_scenarios(self):
        plugin = BUILD["PLUGIN"]
        for path in [plugin / f"{plugin.name}-{s}.md" for s in ("werkstatt", "schnellstart", "kompakt")] + [
                plugin / "skills/beduerftigkeit-berechnen/SKILL.md"]:
            text = path.read_text().lower()
            for term in ("verschenken", "verschieben", "verschleiern", "verbrauch", "tilgung"):
                self.assertIn(term, text, path)
        text = (plugin / "references/vermoegen-und-haerte.md").read_text()
        estimate = text.split('id="vorsorgevergleich"')[1].split('id="gesundheitsangaben')[0]
        for term in ("Durchschnittsentgelt", "Zugangsfaktor", "Rentenartfaktor", "Rentenwert",
                     "Nettoeinkünfte", "keine Rentenauskunft", "Weder ein rechnerischer Fehlbetrag",
                     "ergeben einen Freibetrag",
                     "§ 851c Abs. 2 ZPO", "Härtevermutung"):
            self.assertIn(term, estimate)
        # Gegenprobe im Referenztext, keine fest hinterlegten amtlichen Rentenwerte.
        example = estimate.split("**Gegenprobe.**")[1].split("\n")[0]
        base, share, full, reduced, delta = [
            Decimal(n.replace(",", ".")) for n in re.findall(r"\d+(?:,\d+)?", example)
        ]
        self.assertEqual(full, base + 4 * share / 100)
        self.assertEqual(reduced, base + 2 * share / 100)
        self.assertEqual(delta, full - reduced)

    def test_strittige_abzuege_in_kombination(self):
        # Beispiel aus dem Rechenskill. Die einzelnen Kürzungen verdecken hier den Sprung.
        plugin = BUILD["PLUGIN"]
        skill = (plugin / "skills/beduerftigkeit-berechnen/SKILL.md").read_text()
        self.assertIn("**Zwei streitige Abzüge.**", skill)
        line = skill.split("**Zwei streitige Abzüge.**")[1].splitlines()[0]
        start, a, b, einzel_a, einzel_b, zusammen, rate = map(
            Decimal, re.findall(r"(\d+) Euro", line))
        self.assertEqual((start + a, start + b, start + a + b), (einzel_a, einzel_b, zusammen))
        self.assertEqual([REGELN["monatsrate"](e) for e in (start, einzel_a, einzel_b, zusammen)],
                         [0, 0, 0, 10])
        self.assertEqual(rate, 10)
        for kosten, beitrag, sperre in ((41, 0, False), (41, 1, True), (40, 0, True)):
            self.assertEqual(REGELN["kostengrenze"](Decimal(kosten), int(rate),
                                                     Decimal(beitrag))[1], sperre)
        for text in (skill, (plugin / f"{plugin.name}-werkstatt.md").read_text()):
            self.assertIn("gleichzeitig", text)
            self.assertIn("§ 115 Abs. 4", text)

    def test_angelegenheit_und_versand(self):
        plugin = BUILD["PLUGIN"]
        def skill(slug):
            return (plugin / "skills" / slug / "SKILL.md").read_text()
        werkstatt = (plugin / f"{plugin.name}-werkstatt.md").read_text()
        for text in (skill("andere-hilfe-und-mutwilligkeit-pruefen"), werkstatt):
            for term in ("anhängig ist oder war", "§ 4 Abs. 3", "Güteverfahren", "dieselben Beteiligten"):
                self.assertIn(term, text)
        for text in (skill("antrag-und-rechtsbehelf-vor-absenden-pruefen"), werkstatt):
            for term in ("Vorlage", "Randnummer", "Summen", "Versanddatei",
                         "Eingangsbestätigung", "§ 130a Abs. 5", "Hilfsantrag"):
                self.assertIn(term, text)

    def test_wohngebaeude_nur_szenario(self):
        plugin = BUILD["PLUGIN"]
        text = (plugin / "references/vermoegen-und-haerte.md").read_text()
        self.assertIn('id="erhaltungsszenario"', text)
        model = text.split('id="erhaltungsszenario"')[1].split('id="vorsorgevergleich"')[0]
        for term in ("22 U 125/04", "Indexierung", "keinen Freibetrag",
                     "Gemeinschaftsvermögen", "Sonderumlage"):
            self.assertIn(term, model)
        # Rechenprobe aus der Referenz, ohne eine gesetzliche Freigrenze zu unterstellen.
        example = model.split("**Modellrechnung.**")[1].splitlines()[0]
        kosten, anteil, schluessel, jahr, monat, beitrag, differenz = [
            Decimal(n.replace(".", "").replace(",", "."))
            for n in re.findall(r"[\d.]+(?:,\d+)?(?= Euro| Prozent)", example)
        ]
        self.assertEqual(kosten * Decimal("1.5") / 80 * anteil / 100 * schluessel / 100, jahr)
        self.assertEqual(jahr / 12, monat)
        self.assertEqual(monat - beitrag, differenz)

    def test_first_pass_and_deadline_scope(self):
        plugin = BUILD["PLUGIN"]
        for kind in ("schnellstart", "kompakt"):
            text = (plugin / f"{plugin.name}-{kind}.md").read_text()
            self.assertIn("ohne Netz", text)
            self.assertIn("Ausland", text)
            self.assertIn("ein Monat", text)
            self.assertIn("Freigabe", text)
        limits = json.loads((ROOT / "scripts/prompt-limits.json").read_text())
        mini = plugin / f"{plugin.name}-schnellstart.md"
        self.assertLessEqual(len(mini.read_bytes()), limits["mini_max_bytes"])

    def test_reference_consistency(self):
        BUILD["check_reference"]()
        plugin = BUILD["PLUGIN"]
        for manifest in ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            self.assertEqual(json.loads((plugin / manifest).read_text())["version"], BUILD["version"]())

    def test_short_prompts_offline_until_requested(self):
        plugin = BUILD["PLUGIN"]
        for kind in ("schnellstart", "kompakt"):
            text = (plugin / f"{plugin.name}-{kind}.md").read_text()
            opening = text.split("## 1.")[0].split("## 1 ")[0]
            with self.subTest(kind=kind):
                self.assertIn("ohne Netz", opening)
                self.assertIn("Links", opening)
                self.assertIn("nur auf Wunsch", opening)
                self.assertIn("vor Einreichung", text)
                self.assertIn("C oder D", text)
                self.assertNotIn("Teste die tatsächlich verfügbaren Funktionen", text)
                self.assertIn("überwiegend unterhalten", text)
                self.assertIn("Geldrente", text)

    def test_allowances_by_year_and_residence(self):
        plugin = BUILD["PLUGIN"]
        for kind in ("schnellstart", "kompakt", "werkstatt"):
            text = (plugin / f"{plugin.name}-{kind}.md").read_text()
            with self.subTest(kind=kind):
                rows = text.split("| Freibetrag | Bund |")[-1].split("\n\n")[0].splitlines()
                self.assertEqual(len(rows), 8)
                self.assertIn("LK Fürstenfeldbruck nur 2026 | Stadt München | LK München", rows[0])
                self.assertIn("Fürstenfeldbruck 2026 eigene Spalte, 2027 Bund", text)
                if kind != "schnellstart":
                    self.assertIn("nur auf Antrag und nur bei vollständigem Wegfall der Monatsrate", text)
                self.assertIn("14–17 Jahre", rows[5])
                self.assertIn("6–13 Jahre", rows[6])
                self.assertIn("0–5 Jahre", rows[7])
                values = [[int(cell.split()[0]) for cell in row.split("|")[2:-1]]
                          for row in rows[2:]]
                # PKHB 2026 Nr. 1 und PKHB 2027 Nr. 1–2. Die Altspalte gilt nur für 2026.
                self.assertEqual(values, [
                    [282, 295, 296, 290], [619, 649, 650, 637], [496, 520, 519, 510],
                    [518, 540, 541, 534], [429, 443, 446, 441], [393, 408, 407, 404],
                ])
                for year, columns, expected in (
                    (2026, [0, 1, 2, 3], [95, 66, 64, 76]),
                    (2027, [0, 0, 2, 3], [95, 95, 64, 76]),
                ):
                    # Rest nach sonstigen Abzügen. Erwerbstätig, Kind 6, ohne Eigenmittel oder Geldrente.
                    base = [1520 - sum(values[row][col] for row in (0, 1, 4)) for col in columns]
                    self.assertEqual(base[1], {2026: 133, 2027: 190}[year])
                    self.assertEqual([REGELN["monatsrate"](Decimal(v)) for v in base], expected)
                if kind != "werkstatt":
                    self.assertIn("10 000 Euro", text)
                    self.assertIn("500 Euro", text)

    def test_verfassungswege_und_belegkontrolle(self):
        plugin = BUILD["PLUGIN"]
        skill = plugin / "skills/rechtsschutzgleichheit-verfassungsrechtlich-ruegen/SKILL.md"
        full = ROOT / "testakten/megaprompts" / (plugin.name + ".md")
        for path in (skill, full):
            text = path.read_text()
            self.assertNotIn("vollständige Begründung mit Anlagen.", text)
            self.assertIn("oder gib ihren wesentlichen Inhalt", text)
            for term in ("Lesetest", "selbständig tragenden Grund", "2 BvR 1042/07",
                         "2 BvR 1382/09", "§ 51 Abs. 1", "§ 47 Abs. 1", "keine umgekehrte Bundessperre",
                         "während des Landesverfahrens", "Zweiwochenfrist", "Rücknahme der Bundesbeschwerde"):
                self.assertIn(term, text)
            self.assertGreaterEqual(text.count("Das PKH-Gesuch hemmt die Frist nicht"), 2)
        sources = (plugin / "references/quellen.md").read_text()
        for term in ("rk20120320_2bvr138209", "rk20070620_2bvr104207", "verfggbbg",
                     "media/download/11251", "artikel.265306.php",
                     "2026/420/", "2025/360/"):
            self.assertIn(term, sources)

    def test_release_stops_for_stale_values_even_with_matching_txt(self):
        plugin = BUILD["PLUGIN"]
        with TemporaryDirectory() as tmp:
            copy = Path(tmp) / plugin.name
            shutil.copytree(plugin / "references", copy / "references")
            for entry in plugin.glob(f"{plugin.name}-*.*"):
                shutil.copyfile(entry, copy / entry.name)
            for kind in ("schnellstart", "kompakt"):
                md = copy / f"{plugin.name}-{kind}.md"
                original = md.read_text()
                for value in ("282 Euro", "446 Euro", "10 000 Euro", "500 Euro", "BGBl. 2025 I Nr. 360",
                              "BGBl. 2026 I Nr. 420", "2027 Bund", "649 Euro"):
                    with self.subTest(kind=kind, value=value):
                        self.assertIn(value, original)
                        for file in (md, md.with_suffix(".txt")):
                            file.write_text(original.replace(value, "veraltet"))
                        with self.assertRaises(ValueError):
                            BUILD["check_reference"](copy)
                for file in (md, md.with_suffix(".txt")):
                    file.write_text(original)
            BUILD["check_reference"](copy)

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

    def test_befristete_mehrmonatszulage_und_getrennter_wegfall(self):
        note = REGELN["mitteilung_noetig"]
        # Dreimonatige Zulage, keine dauerhafte Gehaltserhöhung.
        self.assertTrue(note(Decimal("150"), Decimal(0), nicht_nur_einmalig=True,
                             anschrift_geaendert=False, vor_ablauf_von_vier_jahren=True))
        self.assertFalse(note(Decimal("150"), Decimal(0), False, False, True))
        self.assertFalse(note(Decimal("100"), Decimal(150), True, False, True,
                              belastung_nicht_nur_einmalig_entfallen=False))
        self.assertTrue(note(Decimal("100"), Decimal("100.01"), False, False, True,
                             belastung_nicht_nur_einmalig_entfallen=True))

    def test_consumed_assets_require_culpable_causation(self):
        check = REGELN["fiktiver_vermoegensansatz"]
        # XII ZB 636/17, Rn. 12, amount after the historical allowance.
        historical_net = Decimal("11281.76") - Decimal("5000")
        cases = (
            (True, True, True, historical_net, historical_net),
            (False, True, True, historical_net, Decimal(0)),
            (True, False, None, historical_net, Decimal(0)),
            (True, True, False, historical_net, Decimal(0)),
            (True, True, True, Decimal(0), Decimal(0)),
            (True, True, None, historical_net, None),
            (True, True, True, None, None),
        )
        for foreseeable, avoidable, culpable, net, expected in cases:
            with self.subTest(foreseeable=foreseeable, avoidable=avoidable, culpable=culpable, net=net):
                self.assertEqual(check(
                    kosten_absehbar=foreseeable,
                    ausgabe_vermeidbar=avoidable,
                    leistungsunfaehigkeit_vorwerfbar_verursacht=culpable,
                    einsetzbarer_kausaler_betrag=net,
                ), expected)

    def test_consumed_assets_rule_present_in_each_cost_aid_workflow(self):
        plugin, name = BUILD["PLUGIN"], BUILD["NAME"]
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
                self.assertIn("Aufschiebbarkeit", text)
                self.assertIn("XII ZB 636/17", text)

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
