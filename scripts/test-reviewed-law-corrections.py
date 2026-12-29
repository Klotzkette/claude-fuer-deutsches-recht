#!/usr/bin/env python3
"""Regressionen der PR-Prüfung 650–652; ersetzt keine juristische Vollprüfung.

Sichert besonders folgenschwere Verfahrenshinweise mit positiven Ankern und
Gegenbeispielen aus dem früheren Stand. Historische Grenzen und technische
Skill-Slugs bleiben ausdrücklich zulässig.
"""
from pathlib import Path
import re
import unittest
from skill_sources import fachinhalt_path

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "mahn": "forderungsmanagement-klagewerkstatt/skills/mahnbescheid-online/SKILL.md",
    "vollstreckung": "urteilsbauer-relationsmacher/skills/vorlaeufige-vollstreckbarkeit/SKILL.md",
    "berufung": "urteilsbauer-relationsmacher/skills/rechtsmittelbelehrung-zivil-relation/SKILL.md",
    "marken": "fachanwalt-strafrecht/skills/strafrecht-spezial-markenrecht-143-markeng/SKILL.md",
    "qualifikation": "fachanwalt-strafrecht/skills/strafrecht-spezial-markenrecht-143a-markeng-bandenmaessig/SKILL.md",
    "erbschein": "docs/experimentell/vorlagensammlung-recht/erbrecht/beschwerde-nachlassgericht-erbschein/beschwerde-nachlassgericht-erbschein.md",
    "medizin": "fachanwalt-medizinrecht/skills/behandlungsvertrag-630a/SKILL.md",
}
# (Kennung, erforderliches Muster). Die Regeln verlangen Informationen, keine
# exakte Formulierung; zusätzliche Beispiele und Visualisierungen bleiben frei.
REQUIRED = {
    "mahn": [
        ("Hessen-Huenfeld", r"Hessen\s*\|\s*AG Hünfeld"),
        ("Bremen-Bremen", r"\| Bremen\s*\|\s*AG Bremen"),
        ("NRW-geteilte-Zustaendigkeit", r"Düsseldorf und Hamm[^\n]*Hagen"),
        ("Antragsteller-ohne-Inland", r"Fehlt dem Antragsteller[^\n]*Wedding"),
    ],
    "vollstreckung": [
        ("Hauptsachegrenze", r"Hauptsacheverurteilung[^\n]*1[.]?250 EUR"),
        ("Kostengrenze", r"Kostenentscheidung[^\n]*1[.]?500 EUR"),
        ("713-keine-Grundlage", r"§ 713 ersetzt weder § 708 noch § 709"),
        ("711-von-Amts-wegen", r"§ 711[^\n]*von Amts wegen"),
        ("Verhandlung-Uebergang", r"mündliche Verhandlung[^\n]*geschlossen"),
        ("Schriftverfahren-Uebergang", r"Einreichungsschluss"),
    ],
    "berufung": [
        ("Uebergangsnorm", r"§ 47 EGZPO"),
        ("Verhandlung-Uebergang", r"geschlossener mündlicher Verhandlung"),
        ("Schriftverfahren-Uebergang", r"Einreichungsschluss"),
        ("Form", r"anwaltliche[nr]? Berufungsschrift"),
        ("Fristbeginn-spaetestens", r"fünf Monaten"),
    ],
    "marken": [
        ("Antragsnorm", r"§ 143 Abs[.] 4"),
        ("Unionsmarken-Verweisung", r"§ 144 Abs[.] 2"),
        ("Privatklagenorm", r"§ 374 Abs[.] 1 Nr[.] 8"),
        ("Vergehen", r"Qualifikation[^\n]*Vergehen"),
    ],
    "qualifikation": [("Vergehen", r"Vergehen"), ("Qualifikationsnorm", r"§ 143 Abs[.] 2")],
    "erbschein": [("FamFG-Uebergang", r"493 Abs[.] 6 FamFG"), ("Aktuelle-Grenze", r"1[.]?000 EUR")],
    "medizin": [("LG-Sonderzustaendigkeit", r"71 Abs[.] 2 Nr[.] 9 GVG"), ("GVG-Uebergang", r"44 EGGVG")],
}
FORBIDDEN = {
    "mahn": [("Hessen-falsches-Gericht", r"Hessen\s*\|\s*AG (?:Frankfurt|Kassel)")],
    "vollstreckung": [("1500-als-Hauptsachegrenze", r"Hauptsacheverurteilung darf deren Gegenstand 1[.]?500 EUR")],
    "berufung": [("Berufung-zu-Protokoll", r"schriftlich oder zu Protokoll der\s+Geschäftsstelle einzulegen"),
                  ("Begruendung-ein-Monat", r"binnen einer weiteren Frist von einem Monat[^.]*zu begründen")],
    "marken": [("144-keine-Antragsnorm", r"(?:Paragraph|§) 144 Abs[.]? 1 MarkenG:\s*Antragsdelikt")],
    "qualifikation": [("Qualifikation-kein-Verbrechen", r"(?:ist|handelt es sich um) ein Verbrechen")],
}


def validate_text(group: str, text: str) -> list[str]:
    errors = [label for label, pattern in REQUIRED[group] if not re.search(pattern, text)]
    errors.extend(label for label, pattern in FORBIDDEN.get(group, []) if re.search(pattern, text))
    return errors


def source_text(group: str) -> str:
    """Den erhaltenen Fachtext prüfen, nicht dessen neues Auswahlmenü."""
    return fachinhalt_path(ROOT / FILES[group]).read_text()


class ReviewedLawCorrections(unittest.TestCase):
    def test_veroeffentlichung_und_individualkommunikation(self):
        # Der Hauptskill und die eigenständig eingesetzten Fassungen müssen
        # auch bei kleinen Forderungen die Ausnahme vor der Wertgrenze prüfen.
        for plugin in ("prozessrecht", "meinungspruefer", "selbstvertreter-amtsgericht",
                       "fachanwalt-urheber-medienrecht", "urheberrecht-de-eu",
                       "gerichtsplugins/richter-amtsgericht-zivil",
                       "gerichtsplugins/richter-landgericht-zivilkammer"):
            slug = Path(plugin).name
            for path in (ROOT / plugin / "skills/juristischer-argumentationskern/SKILL.md",
                         ROOT / plugin / f"{slug}-werkstatt.md",
                         ROOT / plugin / f"{slug}-schnellstart.md",
                         ROOT / "testakten/megaprompts" / f"{slug}.md"):
                with self.subTest(path=path):
                    text = path.read_text(encoding="utf-8")
                    self.assertIn("71 Abs. 2 Nr. 7 GVG", text)
                    if path.name.endswith("-schnellstart.md"):
                        continue
                    self.assertIn("44 EGGVG", text)
                    self.assertIn("10.000", text)
                    if slug == "urheberrecht-de-eu":
                        self.assertIn("105 UrhG", text)
                        self.assertIn("Bildverwertung", text)
                    else:
                        self.assertRegex(text, r"(?:öffentlich|Öffentlich)")
                        self.assertRegex(text, r"Direktnachricht|Individualkommunikation|abgrenzbar")

    def test_foto_ist_keine_entscheidung_ueber_eine_rezension(self):
        path = ROOT / "prozessrecht/references/veroeffentlichungen-und-zustaendigkeit.md"
        text = path.read_text(encoding="utf-8")
        for case in ("14 O 113/26", "6 U 116/26", "11 UH 25/26", "Mittelbarer Nachweis",
                     "§ 281 ZPO", "§ 105 Abs. 2 UrhG", "§ 44 EGGVG", "BT-Drs. 21/1849"):
            self.assertIn(case, text)
        self.assertRegex(text, r"Facebook[^\n]*ausschließlich LG")
        self.assertRegex(text, r"Elternchat[^\n]*500 Euro AG[^\n]*12.000 Euro LG")
        self.assertRegex(text, r"800 Euro Lizenzschaden[^\n]*AG nach Wert")
        self.assertIn("Die folgenden Urheberrechtsbeschlüsse entscheiden diese Beispiele nicht", text)

    def test_selbstvertretung_keine_pauschale_wertregel(self):
        directory = ROOT / "selbstvertreter-amtsgericht/skills"
        for name in ("sachliche-zustaendigkeit-amtsgericht-23-gvg",
                     "ausnahmen-streitwertgrenze-23-nr-2-gvg"):
            text = (directory / name / "FACHINHALT.md").read_text(encoding="utf-8")
            with self.subTest(name=name):
                self.assertIn("71 Abs. 2 Nr. 7 GVG", text)
                self.assertIn("78 Abs. 1 ZPO", text)
                self.assertIn("43 Abs. 2 WEG", text)
                self.assertNotRegex(text, r"LG-Zuständigkeit .*ab 10.000|bei jedem Anspruch aus einem Pauschalreisevertrag")

    def test_current_working_documents(self):
        for group, relative in FILES.items():
            with self.subTest(file=relative):
                self.assertEqual([], validate_text(group, source_text(group)))

    def test_old_mahn_assignment_is_rejected(self):
        text = source_text("mahn").replace("| Hessen | AG Hünfeld |", "| Hessen | AG Frankfurt |")
        self.assertIn("Hessen-falsches-Gericht", validate_text("mahn", text))

    def test_cost_limit_cannot_replace_main_claim_limit(self):
        text = source_text("vollstreckung").replace("deren Gegenstand 1.250 EUR", "deren Gegenstand 1.500 EUR")
        self.assertIn("1500-als-Hauptsachegrenze", validate_text("vollstreckung", text))

    def test_decision_date_alone_is_not_enough(self):
        text = source_text("vollstreckung")
        text = "\n".join(line for line in text.splitlines() if "Nach § 47 EGZPO" not in line)
        self.assertIn("Verhandlung-Uebergang", validate_text("vollstreckung", text))

    def test_old_appeal_form_is_rejected(self):
        text = source_text("berufung") + "\nschriftlich oder zu Protokoll der\nGeschäftsstelle einzulegen"
        self.assertIn("Berufung-zu-Protokoll", validate_text("berufung", text))

    def test_old_request_norm_is_rejected(self):
        text = source_text("marken") + "\nParagraph 144 Abs 1 MarkenG: Antragsdelikt."
        self.assertIn("144-keine-Antragsnorm", validate_text("marken", text))

    def test_historical_600_euros_and_technical_slug_are_allowed(self):
        self.assertEqual([], validate_text("vollstreckung", source_text("vollstreckung")))
        self.assertEqual([], validate_text("qualifikation", source_text("qualifikation")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
