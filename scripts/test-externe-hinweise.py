#!/usr/bin/env python3
"""Konkrete Rückfallbeispiele und zulässige Altjahre der Eigenprüfung."""
import importlib.util
import runpy
import sys
import unittest
from pathlib import Path

path = Path(__file__).with_name('validate-current-law-sentinels.py')
spec = importlib.util.spec_from_file_location('eigenpruefung_sentinels', path)
law = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = law
spec.loader.exec_module(law)


class RechtsstandRegressionen(unittest.TestCase):
    def test_sammlungsseiten_in_beschreibungen(self):
        for root in (law.REPO, law.REPO / 'vergaberecht-werkstatt'):
            fix = runpy.run_path(str(root / 'scripts/fix-comma-numbers-in-descriptions.py'))['fix_text']
            for name in ('BGHZ', 'BGHSt', 'BVerfGE', 'BVerwGE', 'BAGE', 'BSGE', 'BFHE'):
                with self.subTest(root=root.name, name=name):
                    source = f'{name} 42, 17 Rn. 5'
                    result = fix(source)
                    self.assertEqual(result, f'{name} 42 S. 17 Rn. 5')
                    self.assertEqual(fix(result), result)

    def test_rechtsprechungsanker_einschliesslich_vorfilter(self):
        def gesperrt(text):
            return any(any(h in text.casefold() for h in hints)
                       and law.actionable_sentinel_match(rule, text, 'beispiel.md')
                       for rule, hints in zip(law.SENTINELS, law.SENTINEL_HINTS, strict=True))

        for name in ('BVerfGE', 'BGHZ', 'BGHSt', 'BVerwGE', 'BAGE', 'BSGE', 'BFHE'):
            with self.subTest(name=name):
                self.assertTrue(gesperrt(f'{name} Band 42 Rn 17'))
                self.assertTrue(gesperrt(f'{name} 42 Rn. 17'))
                self.assertFalse(gesperrt(f'{name} 42, 17 Rn. 5'))
                self.assertFalse(gesperrt(f'{name} 42 S. 17'))
        for text in (*law.FEHLANKER, 'BVerfG' + ' E 7, 377', 'BVerfGE' + ' 7 / 377'):
            with self.subTest(text=text):
                self.assertTrue(gesperrt(text))
        self.assertFalse(gesperrt('BFH, Beschluss vom 12.07.2017 - X B 16/17'))

    def test_fehler_und_zulaessige_abgrenzung(self):
        examples = (
            ('Geschenke an Nichtarbeitnehmer',
             'Geschenke an Nichtarbeitnehmer: Freigrenze 35 Euro',
             'Geschenke: Altgrenze bis 2023 35 Euro; ab 2024 50 Euro.'),
            ('nicht vorhandener Absatz',
             'Paragraf 3 Abs. 1 Nr. 16 EStG', 'Paragraf 3 Nummer 16 EStG'),
            ('aktuelle Lizenzschranke',
             'Paragraf 4j EStG: Lizenzschranke prüfen',
             'Paragraf 4j EStG a.F.: Lizenzschranke letztmals VZ 2024.'),
            ('Drei-Jahres-Laufzeit',
             'BZSt-Freistellungsbescheinigung gilt drei Jahre.',
             'Paragraf 50c EStG: Freistellungsbescheinigung höchstens fünf Jahre.'),
            ('DAC8-Gesetzesabkürzung',
             'KryptoStG', 'Kryptowerte-Steuertransparenz-Gesetz (KStTG)'),
            ('Cloud-Wechselrecht',
             'Data Act Art. 17: Wechselrecht',
             'Artikel 17 betrifft behördliche Datenverlangen; Kapitel VI betrifft Cloud-Wechsel.'),
        )
        for label, wrong, correct in examples:
            sentinel = next(item for item in law.SENTINELS if label in item.label)
            with self.subTest(label=label):
                self.assertIsNotNone(sentinel.pattern.search(wrong))
                self.assertIsNone(sentinel.pattern.search(correct))

    def test_andere_freistellungen_bleiben_ausgenommen(self):
        sentinel = next(item for item in law.SENTINELS if 'Drei-Jahres-Laufzeit' in item.label)
        self.assertIsNone(sentinel.pattern.search('Paragraf 48b: BZSt-Freistellungsbescheinigung drei Jahre'))
        self.assertIsNone(sentinel.pattern.search('BZSt-Freistellungsbescheinigung galt früher drei Jahre'))

    def test_entlastungsverfahren_und_missbrauchspruefung_bleiben_getrennt(self):
        sentinel = next(item for item in law.SENTINELS if 'Entlastungsverfahren unter 50d' in item.label)
        for text in (
            '| Paragraf 50d EStG | Erstattungs-/Freistellungsverfahren beim BZSt |',
            '§ 50d Abs. 1 EStG: Freistellungsverfahren beim BZSt',
        ):
            with self.subTest(text=text):
                self.assertIsNotNone(sentinel.pattern.search(text))
        for text in (
            '| Paragraf 50c EStG | Erstattungs-/Freistellungsverfahren beim BZSt |',
            '§ 50d Abs. 3 EStG: Missbrauchsprüfung im Freistellungsverfahren',
            '§ 50d EStG a.F.: Freistellungsverfahren bis 2021',
            'Früher: § 50d EStG: Freistellungsverfahren beim BZSt',
            '§ 50d EStG: kein Freistellungsverfahren; dieses steht in § 50c EStG.',
        ):
            with self.subTest(text=text):
                self.assertIsNone(sentinel.pattern.search(text))

    def test_unbekannte_nutzungsarten_mit_richtigem_gesetzeskuerzel(self):
        sentinel = next(item for item in law.SENTINELS if '31a UhG' in item.label)
        self.assertIsNotNone(sentinel.pattern.search('Paragraf 31a UhG – unbekannte Nutzungsarten'))
        self.assertIsNotNone(sentinel.pattern.search('§ 31a UhG'))
        self.assertIsNone(sentinel.pattern.search('Paragraf 31a UrhG – unbekannte Nutzungsarten'))
        self.assertIsNone(sentinel.pattern.search('Projektname UhG ohne Normzitat'))

    def test_muster_und_vorfilter_sind_vollstaendig(self):
        self.assertEqual(len(law.SENTINELS), len(law.SENTINEL_HINTS))


if __name__ == '__main__':
    unittest.main()
