#!/usr/bin/env python3
"""Offline-Tests der Fundstellenerkennung und des datierten Quellenregisters."""

import csv
import json
from collections import Counter
from pathlib import Path
import runpy
import tempfile
import unittest

from insolvenzpraxis_paket import PLUGIN, SCHEME_TAG
from werkstatt_edition import CASELAW_PIN, preserved_in_release, proof, restore_reviewed


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'quality/source-audits/2026-12-26'
MODULE = runpy.run_path(str(ROOT / 'scripts/audit-rechtsprechungs-metadaten.py'))


class Fundstellen(unittest.TestCase):
    def test_schreibweisen(self):
        lines = [
            'BVerwG, Urteil vom 10. Oktober 2019 – 4 CN 6.18',
            'BVerwG, Urt. v. 10.10.2019, Az. 4 CN 6/18',
            '| EuGH | C‑34/21 | 30.03.2023 | EuGH, Urteil vom 30.04.2024 – C−670/22 |',
            'BGH, Urteil vom 31.02.2026 – VIII ZR 36/25',
            'BAG, Teilurteil vom 18.06.2025, Az. 2 AZR 96/24',
            'BSG, Beschluss vom 27.09.2023 – B 2 U 1/23 R',
            'BGH, Termin am 15.12.2026 – VIII ZR 36/25',
        ]
        self.assertEqual([(key, n) for key, n, _ in MODULE['references'](lines)], [
            (('BVerwG', '4cn6/18', '2019-10-10'), 1),
            (('BVerwG', '4cn6/18', '2019-10-10'), 2),
            (('EuGH', 'c-34/21', '2023-03-30'), 3),
            (('EuGH', 'c-670/22', '2024-04-30'), 3),
            (('BAG', '2azr96/24', '2025-06-18'), 5),
            (('BSG', 'b2u1/23r', '2023-09-27'), 6),
        ])

    def test_mehrere_dokumente(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'index.xml'
            path.write_text('<items>' + ''.join(
                f'<item><gericht>BVerwG 4. Senat</gericht><entsch-datum>{day}</entsch-datum>'
                f'<aktenzeichen>4 CN 6/18</aktenzeichen><link>http://example.org/{i}</link></item>'
                for i, day in enumerate(['20191010', '20191010', '20191011'])
            ) + '</items>')
            dates = MODULE['federal_index'](path)['BVerwG', '4cn6/18']
            self.assertEqual(len(dates), 2)
            self.assertEqual(dates['2019-10-10'], {'https://example.org/0', 'https://example.org/1'})

    def test_veroeffentlichter_insolvenzstand(self):
        scope = json.loads((ROOT / f'scripts/data/{SCHEME_TAG}-scope.json').read_bytes())
        filename = f'{PLUGIN}-werkstatt.md'
        source = ROOT / PLUGIN / filename
        expected = scope['plugins'][0]['preserved_prompts'][filename]
        self.assertTrue(preserved_in_release(ROOT, scope, source, expected, PLUGIN))
        self.assertFalse(preserved_in_release(ROOT, scope, source, '0' * 64, PLUGIN))
        self.assertFalse(preserved_in_release(ROOT, dict(scope, title='Geändert'), source, expected, PLUGIN))
        name = source.relative_to(ROOT).as_posix()
        row = proof(ROOT, CASELAW_PIN)['files'][name]
        with self.assertRaises(ValueError):
            restore_reviewed(name, source.read_bytes() + b'X', row, PLUGIN)
        with self.assertRaises(ValueError):
            restore_reviewed(name, source.read_bytes(), row, 'fremdes-plugin')

    def test_register(self):
        def read(name):
            with (AUDIT / name).open(encoding='utf-8', newline='') as stream:
                return list(csv.DictReader(stream, delimiter='\t'))

        def keys(rows):
            return {(r['Gericht'], r['Suchschlüssel'], r['Datum']) for r in rows}

        citations = read('fundstellen.tsv')
        self.assertEqual(len(keys(citations)), len(citations))
        self.assertEqual(sum(int(r['Anzahl']) for r in citations), 7516)
        self.assertEqual(Counter(r['Art'] for r in read('bestand.tsv')), {
            'Skill': 3214, 'Weiterer Skill': 54, 'Werkstatt': 337, 'Weitere Werkstatt': 10})
        self.assertEqual(keys(read('nachpruefen.tsv')), keys([
            r for r in citations if r['Status'] in
            {'Offen', 'Texttreffer', 'Vorprüfung', 'Pressemitteilung', 'Zulassung', 'Terminbericht'}]))
        docs = {(r['Suchschlüssel'], r['Datum']): r['Quelle'] for r in citations}
        self.assertIn('KORE310642026', docs['viiizr36/25', '2026-12-15'])
        self.assertIn('2bvr068422', docs['2bvr684/22', '2024-11-01'])
        self.assertIn('6_StR_137-21', docs['6str137/21', '2021-05-04'])
        self.assertIn('62021CJ0034', docs['c-34/21', '2023-03-30'])
        self.assertIn('2-azr-96-24-b', docs['2azr96/24', '2025-06-18'])


if __name__ == '__main__':
    unittest.main()
