#!/usr/bin/env python3
"""Offline-Tests der Fundstellenerkennung und des datierten Quellenregisters."""

import csv
import json
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
import runpy
import tempfile
import unittest

from insolvenzpraxis_paket import PLUGIN, SCHEME_TAG
from werkstatt_edition import ANKER_PIN, CASELAW_PIN, GVG_PIN, HAERTE_PIN, URTEILE_PIN, preserved_in_release, proof, restore_reviewed, vor_beitraegen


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

    def test_einzelbefunde_und_verwendungen(self):
        def read(path):
            with path.open(encoding='utf-8', newline='') as stream:
                return list(csv.DictReader(stream, delimiter='\t'))

        review = AUDIT.with_name('2026-12-28')
        original = read(AUDIT / 'nachpruefen.tsv')
        decisions = read(review / 'entscheidungen.tsv')
        uses = read(review / 'verwendungen.tsv')
        self.assertEqual(len(original), 86)
        self.assertEqual(len(decisions), len(original))
        self.assertEqual(len(uses), 316)
        self.assertEqual(len({r['Datei'] for r in uses}), 213)
        self.assertEqual(Counter(r['Belegart'] for r in decisions), {
            'Gerichtsvolltext': 12, 'Volltextkopie': 57, 'Pressemitteilung': 4,
            'Terminbericht': 4, 'Kurzdokument': 1, 'Folgezitat': 1,
            'Abweichender Beschluss': 1, 'Fundstelle unbestätigt': 6,
        })
        corrections = proof(ROOT, ANKER_PIN)
        jurisdiction = proof(ROOT, GVG_PIN)['files']
        hardship = proof(ROOT, HAERTE_PIN)['files']
        self.assertEqual(corrections['base'], '14a5f3ae2a2f2ed22a086d2702bd5feecda8f220')
        evidence = proof(ROOT, URTEILE_PIN)
        self.assertEqual(evidence['base'], '427f0740fb4a64ccff3cf42df5d0ed4a56e9e2ca')
        self.assertEqual(len(evidence['files']), 104)
        changed = set()
        for name, row in evidence['files'].items():
            data = vor_beitraegen(ROOT, name, (ROOT / name).read_bytes(), row['plugin'])
            # Die 316 Verwendungen vergleichen die beiden historischen Ausgaben.
            for stage in (hardship, jurisdiction, corrections['files']):
                if name in stage:
                    data = restore_reviewed(name, data, stage[name], row['plugin'])
            previous = restore_reviewed(name, data, row, row['plugin'])
            self.assertNotEqual(data, previous)
            old, new = previous.splitlines(), data.splitlines()
            for tag, start, end, _, _ in SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
                if tag != 'equal':
                    changed.update((name, line) for line in range(start + 1, end + 1))

        expected = []
        for number, (before, after) in enumerate(zip(original, decisions), 1):
            self.assertEqual(int(after['Nr.']), number)
            self.assertEqual(int(after['Ausgangszeile']), number + 1)
            self.assertEqual(after['Gericht'], before['Gericht'])
            self.assertEqual(after['Datum der Liste'], before['Datum'])
            self.assertEqual(MODULE['docket_key'](after['Aktenzeichen']), before['Suchschlüssel'])
            self.assertEqual(after['Stellen'], before['Anzahl'])
            self.assertTrue(after['Befund und Reichweite'] and after['Fundstelle im Text'])
            if after['Belegart'] == 'Fundstelle unbestätigt':
                self.assertEqual(after['Beleg zur Ausgangsangabe'], '–')
                self.assertEqual(after['Ergebnis'], 'Beleg ersetzt')
            else:
                self.assertTrue(after['Beleg zur Ausgangsangabe'].startswith('https://'))
            if after['Ergebnis'] == 'Beleg ersetzt':
                self.assertTrue(after['Zusatz- oder Ersatzbelege'].startswith('https://'))
            locations = []
            for item in before['Datei und Zeilen'].split(' | '):
                filename, numbers = item.rsplit(':', 1)
                locations.extend((filename, int(n)) for n in numbers.split(','))
            self.assertEqual(len(locations), int(before['Anzahl']))
            self.assertEqual(sum(pair in changed for pair in locations), int(after['Davon geändert']))
            for name, line in locations:
                expected.append((number, name, line, 'ja' if (name, line) in changed else 'nein'))
        self.assertEqual(expected, [(int(r['Nr.']), r['Datei'], int(r['Zeile am 26.12.']),
                                     r['Änderung der Zitatzeile']) for r in uses])
        self.assertEqual(sum(r['Änderung der Zitatzeile'] == 'ja' for r in uses), 99)

    def test_korrigierte_belege(self):
        for name in proof(ROOT, URTEILE_PIN)['files']:
            text = (ROOT / name).read_text(encoding='utf-8')
            for citation in ('II R 19/01', 'II ZR 168/79', 'XII ZR 250/03', 'I ZR 4/01',
                             'I ZR 52/95', 'I ZR 322/91', '7 C 36.04', '4 C 16.88', '4 C 30.72'):
                self.assertNotIn(citation, text, name)
        btmg = ROOT / 'fachanwalt-strafrecht/skills/strafrecht-spezial-btmg-30-handeltreiben/FACHINHALT.md'
        text = btmg.read_text(encoding='utf-8')
        self.assertIn('Bande nach § 30 Abs. 1 Nr. 1 BtMG', text)
        self.assertIn('§ 30 Abs. 1 Nr. 4 BtMG | Unerlaubte Einfuhr', text)
        self.assertIn('§ 30a Abs. 2 Nr. 2', text)

    def test_gvg_vorfassungen(self):
        stage = proof(ROOT, GVG_PIN)
        self.assertEqual(stage["base"], "0a54cbaabf16a0d4919c47decf906b28312aacb8")
        for name, row in stage["files"].items():
            with self.subTest(path=name):
                path = Path(name)
                plugin = (path.parts[1] if path.parts[0] == "gerichtsplugins" else
                          path.stem if path.parts[:2] == ("testakten", "megaprompts") else path.parts[0])
                data = vor_beitraegen(ROOT, name, (ROOT / name).read_bytes(), plugin)
                before = restore_reviewed(name, data, row, plugin)
                self.assertNotEqual(before, data)
                with self.assertRaises(ValueError):
                    restore_reviewed(name, data + b" ", row, plugin)

    def test_ankerkorrektur_und_zeilenbindung(self):
        files = proof(ROOT, ANKER_PIN)['files']
        self.assertEqual(len(files), 95)
        bindings = {
            'gesellschaftsrecht/skills/agio-und-kapitalruecklage/FACHINHALT.md':
                [71, 101, 102, *range(157, 163)],
            'fachanwalt-migrationsrecht/skills/aufenthaltstitel-pruefung/FACHINHALT.md': [328],
            'deutsche-rechtsgeschichte/skills/drg-neu-020-historische-verfassungsvergleiche-als-argumentations/FACHINHALT.md': [39],
            'beratungshilfe-prozesskostenhilfe/skills/beduerftigkeit-berechnen/SKILL.md': [42, 46],
        }
        for name, lines in bindings.items():
            with self.subTest(name=name):
                row = files[name]
                data = vor_beitraegen(ROOT, name, (ROOT / name).read_bytes(), row['plugin'])
                old = restore_reviewed(name, data, row, row['plugin']).decode().splitlines()
                new = data.decode().splitlines()
                self.assertEqual(len(new), len(old))
                for n in lines:
                    if name.startswith('deutsche-rechtsgeschichte/'):
                        # Hier ändert sich der Sammlungsnachweis in der Zitatzeile selbst.
                        self.assertIn('BVerfGE 95, 96', new[n - 1])
                        self.assertEqual([key for key, _, _ in MODULE['references']([new[n - 1]])],
                                         [('BVerfG', '2bvr1851/94', '1996-10-24')])
                    else:
                        self.assertEqual(new[n - 1], old[n - 1])
        for name in files:
            if name.startswith('verhaeltnismaessigkeitspruefer/'):
                for line in (ROOT / name).read_text(encoding='utf-8').splitlines():
                    if 'Bestandsdatenauskunft II' in line:
                        self.assertIn('BVerfGE 155, 119', line, name)
            if name.startswith('beratungshilfe-prozesskostenhilfe/') or name.endswith('/beratungshilfe-prozesskostenhilfe.md'):
                # Der Volltext steht auch außerhalb von openJur. Beide Links gehören zusammen.
                text = (ROOT / name).read_text(encoding='utf-8')
                self.assertIn('10 UF 1456/15', text, name)
                self.assertIn('ra.de/olgnuer/beschluss-10-uf-145615-2016-03-07', text, name)
                self.assertIn('openjur.de/u/2285973', text, name)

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
