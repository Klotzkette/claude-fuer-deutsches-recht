#!/usr/bin/env python3
"""Prüft die zusammengeführte ModeFuchs-Akte bis zu den herunterladbaren Dateien."""

import argparse
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import unittest
import zipfile

import pdfplumber
from PIL import Image, ImageChops, ImageStat
from docx import Document
from lxml import html
from pypdf import PdfReader
from testakte_disclaimer import NOTICE_BYTES, pdf_content_errors
from testakte_einzelpdf_common import document_arcname_pairs
from testakte_zip_common import safe_archive_name, source_zip_includes_gesamt_pdf, working_dump_archive_pairs

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / 'testakten/inkasso-zahlungsklage-modefuchs'
FIXTURES = ROOT / 'scripts/fixtures/modefuchs'
SOURCES = FIXTURES / 'quellbelege'
ASSETS = None
TRANSFER_SHEET = '28_Uebergabeblatt_Forderungsaufstellung_20250608.docx'
PAYMENT_RECONCILIATION = '29_Buchungsabstimmung_Direktzahlung_20250702.docx'
GROUND_RECORDS = {
    TRANSFER_SHEET: ('08.06.2025', 'R-20250406-3098', '698,00', '5,50', '10,80', '714,30'),
    PAYMENT_RECONCILIATION: ('02.07.2025', 'IZ-MF-2025-1749', '698,00', '797,84', '99,84',
                            '26.06.', '28.06.', '30.06.', '01.07.'),
}
DRAFTS = {
    '23': ('30_Klage_Arbeitsfassung_20250725.docx', 'InkassoZentrale GmbH', 'IZ-MF-2025-1749'),
    '24': ('32_Klageerwiderung_Arbeitsfassung_20250815.docx', 'Kanzlei Brezelmann & Collegen', 'BRZ-2025-447-MF'),
}
ARCHIVED_MAIL = {
    'AW_Zahlungsnachweis_ModeFuchs.eml': '18',
    'Zahlungserinnerung_20_04.eml': '25',
    'DRINGEND_Rechnung_3098.eml': '26',
}
# Belegrollen aus Unterschrift, Absenderfeld und Register, unabhängig vom Satzprogramm.
ISSUERS = {
    'Aktenverzeichnis': {'00'},
    'ModeFuchs GmbH': {'01', '02', '03', '04', '05', '06', '07', '08', '27'},
    'Abtretungserklärung': {'09'},
    'InkassoZentrale GmbH': {'10', '11', '12', '13', '14', '15', '21', '23'},
    'Kanzlei Brezelmann & Collegen': {'16', '17', '20', '22', '24'},
    'Musterbank Nürnberg': {'19'},
}
EMAIL_SENDERS = {
    '18': ('Gottlieb von Altenhausen', 'gottlieb.altenhausen@mustermail.de'),
    '25': ('ModeFuchs GmbH · Rechnungswesen', 'rechnungswesen@modefuchs.de'),
    '26': ('ModeFuchs GmbH · Forderungsmanagement', 'forderungsmanagement@modefuchs.de'),
}

# Jeweils Anfang/Ende des ersetzten Quellenabschnitts und seiner fachlichen Neufassung.
# Die Beträge in den Aufstellungen und der übrige historische Vortrag werden zeichenweise geprüft.
LEGAL_REVISIONS = {
    '10': [('Zusätzlich machen wir gemäß', '7002 VV RVG) und Umsatzsteuer.',
            'Wir machen ferner für unsere außergerichtliche Bearbeitung 83,54 Euro',
            'nach Geschäftsgebühr, Auslagen und Umsatzsteuer auf.')],
    '12': [('Diese Inkassokosten werden zusätzlich', '§ 13e RVG wurde beachtet.',
            'Im Forderungskonto werden 83,54 Euro', 'nach der Abtretung welche Kosten entstanden sind.')],
    '16': [('Nach erster Prüfung ist davon auszugehen', 'im Rahmen von Vergleichsverhandlungen genutzt werden können.',
            'Die Bestellbestätigung knüpft die Zahlungsfrist', 'die 83,54 Euro in eine Vergleichsrechnung einstellen.')],
    '17': [('– Der Verzug ist aufgrund eines', 'als mildernde Faktoren angeführt werden können.',
            '– Zuerst die beim Kauf vereinbarten Zahlungsbedingungen', 'nach ihrem jeweiligen Erstellungszeitpunkt einordnen.')],
    '23': [('Die Erstattungsfähigkeit von Inkassokosten bei berechtigter', 'einer entsprechenden anwaltlichen Geschäftsgebühr gedeckelt.',
            'Sie hält die Zahlungsaufforderungen nach Ablauf', 'einem Rechtsanwalt für dieselbe Tätigkeit nach dem RVG zustünde.')],
    '24': [('Dass die Klägerin gleichwohl Klage erhoben hat', 'hinsichtlich der Hauptforderung gemäß § 93 ZPO.',
            'Die Klägerin konnte den weitergeleiteten Betrag', 'auf die Erfüllung vor Klageerhebung.'),
           ('Die Erstattungsfähigkeit von Inkassokosten setzt', 'an den Voraussetzungen des § 286 BGB.',
            'Der Beklagte bestreitet, dass durch seinen Verzug ein Schaden von 83,54 Euro',
            'den Vortrag zu einer konkreten Kostenbelastung nicht.'),
           ('Kostenentscheidung gemäß § 93 ZPO', 'gemäß § 93 ZPO der Klägerin aufzuerlegen.',
            'Kosten des Rechtsstreits Der Beklagte beantragt', 'und bestreitet die Nebenforderungen.')],
}

ROLE_REVISIONS = {
    '10': [('Betreff: Außergerichtliche Zahlungsaufforderung', 'Rechnung R-20250406-3098',
            'Zahlungsaufforderung aus abgetretenem Recht', 'Rechnung R-20250406-3098'),
           ('die InkassoZentrale GmbH ist aufgrund Abtretung', '24.06.2025 auf unser Konto zu überweisen.',
            'die ModeFuchs GmbH hat uns als Verkäuferin', 'in diesem Übernahmesaldo noch nicht berücksichtigt.')],
    '11': [('Betreff: Letzte Zahlungsaufforderung', 'Rechnung R-20250406-3098',
            'Letzte Zahlungsaufforderung aus abgetretenem Recht', 'Rechnung R-20250406-3098'),
           ('trotz mehrfacher Mahnungen', 'Verzugszinsen und Inkassokosten) sind offen.',
            'die ModeFuchs GmbH hat uns die Kaufpreisforderung', 'sowie Mahngebühren, Verzugszinsen und Inkassokosten.')],
    '13': [('Uns wurde am heutigen Tage', 'gegen Herrn Gottlieb von Altenhausen übermittelt.',
            'Wir haben am 08.06.2025 per E-Mail', 'abgetretene Forderung gegen Herrn Gottlieb von Altenhausen.'),
           ('Die Forderung ist seit dem 17.04.2025 fällig', 'als unzustellbar liegt nicht vor.',
            'Die Zedentin ModeFuchs GmbH gibt den 17.04.2025', 'als unzustellbar liegt nicht vor.'),
           ('Dieser Vermerk dient der internen Dokumentation', 'Schritte im Rahmen des Mandats.',
            'Dieser Vermerk hält fest', 'für den Einzug im eigenen Namen vorsehen.')],
    '15': [('Am 01.07.2025 wurde eine Zahlung des Schuldners', 'aus der Rechnung R-20250406-3098.',
            'Am 01.07.2025 haben wir die Weiterleitung', 'aus der Rechnung R-20250406-3098.')],
    '16': [('Der Mandant, Herr Gottlieb von Altenhausen, erschien heute', 'und der Tätigkeit der InkassoZentrale.',
            'Herr Gottlieb von Altenhausen erschien heute', 'die sich auf die Abtretung beruft.')],
    '20': [('Betreff: Forderung ModeFuchs GmbH', 'Zurückweisung der Nebenforderungen',
            'Ihre Forderung aus abgetretenem Recht', 'Zurückweisung der Nebenforderungen'),
           ('wir zeigen an, dass wir Herrn Gottlieb von Altenhausen', 'Bevollmächtigung wird anwaltlich versichert.',
            'wir vertreten Herrn Gottlieb von Altenhausen', 'Bevollmächtigung wird anwaltlich versichert.')],
}
# Die gekürzte Tabellenbezeichnung steht für die Verkäuferin vor dem Forderungsübergang.
ASSIGNMENT_FIELDS = {
    '12': ('Gläubigerin: ModeFuchs GmbH', 'Gläubigerin: InkassoZentrale GmbH'),
    '13': ('Gläubigerin: ModeFuchs GmbH', 'Gläubigerin: InkassoZentrale GmbH'),
    '14': ('Sache: ModeFuchs GmbH ./. Gottlieb von Altenhausen', 'Sache: InkassoZentrale GmbH gegen Gottlieb von Altenhausen'),
    '15': ('Sache: ModeFuchs GmbH ./. Gottlieb von Altenhausen', 'Sache: InkassoZentrale GmbH gegen Gottlieb von Altenhausen'),
    '16': ('Gegner: ModeFuchs GmbH / InkassoZentrale GmbH', 'Gegnerin: InkassoZentrale GmbH'),
    '17': ('Gegner: ModeFuchs GmbH / InkassoZentrale GmbH', 'Gegnerin: InkassoZentrale GmbH'),
}
SELLER_FIELD = 'Verkäuferin und Zedentin: ModeFuchs GmbH'


def fixture_documents(prefix):
    texts = {}
    for name in ('handel', 'verfahren'):
        entries = json.loads((FIXTURES / f'{prefix}-{name}.json').read_bytes())
        if texts.keys() & entries.keys():
            raise ValueError('Ein Beleg wird in beiden Textquellen geführt')
        texts.update(entries)
    return texts


def typeset_text(text):
    return ''.join(unicodedata.normalize('NFC', text).split())


def word_body(doc):
    parts = []
    for block in doc.iter_inner_content():
        if hasattr(block, 'rows'):
            parts.extend(cell.text for row in block.rows for cell in row.cells)
        else:
            parts.append(block.text)
    return '\n'.join(parts)


class ModefuchsCase(unittest.TestCase):
    def test_28_archived_source_pdfs_are_preserved(self):
        hashes = json.loads((FIXTURES / 'originale-sha256.json').read_text())
        self.assertEqual(len(hashes), 28)
        self.assertEqual({p.name for p in SOURCES.iterdir()}, set(hashes))
        for name, digest in hashes.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((SOURCES / name).read_bytes()).hexdigest(), digest)

    def mark_documented_change(self, text, start, end):
        pattern = re.escape(typeset_text(start)) + '.*?' + re.escape(typeset_text(end))
        result, count = re.subn(pattern, '«Berichtigung»', text)
        self.assertEqual(count, 1, (start, end))
        return result

    def test_editable_body_retains_the_archived_evidence(self):
        records = fixture_documents('satz')
        self.assertEqual(set(records), {f'{nr:02}' for nr in range(28)})
        for path in sorted(SOURCES.glob('*.pdf')):
            with self.subTest(dokument=path.name):
                nr = path.name[:2]
                pdf = PdfReader(path)
                # Der neutrale Registertitel und die Urkundenüberschrift stehen jetzt im Seitenkopf.
                skip = {'00': 0, '18': 1, '19': 2, '25': 1, '26': 1}.get(nr, 5)
                lines = pdf.pages[0].extract_text().splitlines()[skip:]
                original = '\n'.join([*lines, *(p.extract_text() for p in pdf.pages[1:])])
                if nr == '00':
                    original = original.replace('\nAktenverzeichnis\n', '\n').replace('Bankauszug', 'Musterbank Nürnberg')
                    original = original.replace('Akte ModeFuchs GmbH ./. Gottlieb von Altenhausen',
                                                'InkassoZentrale GmbH ./. Gottlieb von Altenhausen\nKaufvertrag: ModeFuchs GmbH')
                elif nr == '09':
                    original = original.replace(' Abtretungserklärung\n', '')
                elif nr in {'11', '21'}:
                    original = re.sub(r'(?m)^[ \t]*– (?=Hauptforderung|Mahngebühren|Verzugszinsen|Inkassokosten)', '', original)
                elif nr in {'22', '24'}:
                    original = re.sub(r'(Geschäfts-Nr\.|Az\.): \[wird vom Gericht vergeben\]', '', original)
                blocks = records[nr]
                self.assertEqual(sum(kind == 'ergaenzung' for kind, _ in blocks), 1)
                canonical = []
                for kind, value in blocks:
                    if kind == 'tabelle':
                        canonical.extend(cell for row in value for cell in row)
                    elif kind != 'ergaenzung':
                        canonical.append(value)
                edited = '\n'.join(canonical)
                if nr in {'16', '20', '23', '24'}:
                    # Dezimale Abschnitts- und Antragsnummern, ohne Änderungen an den Beträgen.
                    prefix = r'(?m)^[ \t]*(?:[IV]{1,3}\.|[a-c]\)|[1-9](?:\.[1-9])?\.?)[ \t]+'
                    original = re.sub(prefix, '', original)
                    edited = re.sub(prefix, '', edited)
                source = typeset_text(original)
                if nr == '24':
                    source = source.replace(typeset_text('Bestätigung Nachsendeauftrag Deutsche Post'),
                                            typeset_text('Bestätigung Nachsendeauftrag Deutsche Post (angekündigt, noch nachzureichen)'))
                    source = source.replace(typeset_text('mithin einen Tag vor Einreichung der Klage am '
                                            '25.07.2025 und nahezu einen Monat vor deren Zustellung'),
                                            typeset_text('und damit vor der Klageschrift vom 25.07.2025'))
                revised = typeset_text(edited)
                if nr in ASSIGNMENT_FIELDS:
                    old, new = ASSIGNMENT_FIELDS[nr]
                    self.assertEqual(source.count(typeset_text(old)), 1)
                    source = source.replace(typeset_text(old), typeset_text(new + SELLER_FIELD))
                for old_start, old_end, new_start, new_end in (*LEGAL_REVISIONS.get(nr, ()), *ROLE_REVISIONS.get(nr, ())):
                    source = self.mark_documented_change(source, old_start, old_end)
                    revised = self.mark_documented_change(revised, new_start, new_end)
                self.assertEqual(source, revised)
                self.assertNotIn('VIII ZR 95/18', edited)
                self.assertNotIn('13e RVG', edited)
                if nr in {'12', '17', '23', '24'}:
                    self.assertIn('§ 13e Abs. 1 RDG', edited)
                if nr == '24':
                    self.assertIn('§ 91 Abs. 1 ZPO', edited)

    def test_register_separates_the_claimant_and_the_original_seller(self):
        path = next((CASE / 'originale').glob('00_*.pdf'))
        page = PdfReader(path).pages[0].extract_text()
        self.assertIn(typeset_text('InkassoZentrale GmbH ./. Gottlieb von Altenhausen '
                                   'Kaufvertrag: ModeFuchs GmbH'), typeset_text(page))
        self.assertNotIn('ModeFuchs GmbH ./. Gottlieb von Altenhausen', page)

    def test_post_assignment_claims_and_subjects_name_the_current_holder(self):
        evidence = {
            '10': ('Zahlungsaufforderung aus abgetretenem Recht zur Rechnung R-20250406-3098',
                   'Die InkassoZentrale GmbH macht diese Forderung nun im eigenen Namen geltend.',
                   '€ 714,30', '€ 797,84 bis spätestens 24.06.2025'),
            '11': ('Letzte Zahlungsaufforderung aus abgetretenem Recht zur Rechnung R-20250406-3098',
                   'die ModeFuchs GmbH hat uns die Kaufpreisforderung als Verkäuferin abgetreten.',
                   'Zahlungsempfängerin: InkassoZentrale GmbH'),
            '20': ('Ihre Forderung aus abgetretenem Recht gegen Gottlieb von Altenhausen',
                   'von der Verkäuferin ModeFuchs GmbH ausgestellten Rechnung R-20250406-3098'),
            '21': ('Antragstellerin: InkassoZentrale GmbH',),
            '23': ('Klage der InkassoZentrale GmbH',),
            '24': ('In dem Rechtsstreit InkassoZentrale GmbH ./. Gottlieb von Altenhausen',),
        }
        for nr in ASSIGNMENT_FIELDS.keys() | evidence.keys():
            with self.subTest(beleg=nr):
                pdf = PdfReader(next((CASE / 'originale').glob(nr + '_*.pdf')))
                body = typeset_text(''.join(page.extract_text() for page in pdf.pages))
                if nr in ASSIGNMENT_FIELDS:
                    old, new = ASSIGNMENT_FIELDS[nr]
                    self.assertNotIn(typeset_text(old), body)
                    self.assertIn(typeset_text(new + SELLER_FIELD), body)
                for phrase in evidence.get(nr, ()):
                    self.assertIn(typeset_text(phrase), body)
                if nr in {'10', '11'}:
                    self.assertNotIn(typeset_text('– Forderung der ModeFuchs GmbH'), body)

    def test_assignment_and_demands_track_the_same_principal_through_the_objection(self):
        references = {
            '09': ('Friedrich-Heinrich von Streithofen, Geschäftsführer', 'Bonitäts- als auch Veritätsrisiko',
                   '714,30', '710,30', '10,80', '6,80', '5,50', 'Einlieferungsbeleg'),
            '10': ('InkassoZentrale GmbH', 'IZ-R-20250610-88291', '714,30', '83,54', '797,84',
                   'Musterbank Nord AG', 'Zahlungsempfängerin InkassoZentrale GmbH'),
            '15': ('01.07.2025', 'Weiterleitung der ModeFuchs GmbH', '698,00', '99,84'),
            '21': ('05.07.2025', 'Hauptforderung: € 698,00', 'Gesamtforderung: € 797,84'),
            '22': ('18.07.2025', 'Der erklärte Teilwiderspruch', '99,84', '5,50', '10,80', '83,54'),
        }
        for nr, phrases in references.items():
            with self.subTest(beleg=nr):
                pdf = PdfReader(next((CASE / 'originale').glob(nr + '_*.pdf')))
                text = typeset_text(' '.join(page.extract_text() for page in pdf.pages))
                for phrase in phrases:
                    self.assertIn(typeset_text(phrase), text)

    def test_stationery_identifies_the_issuer_on_every_page(self):
        by_number = {nr: owner for owner, numbers in ISSUERS.items() for nr in numbers}
        self.assertEqual(set(by_number) | set(EMAIL_SENDERS), {f'{i:02}' for i in range(28)})
        for path in sorted((CASE / 'originale').glob('*.pdf')):
            nr = path.name[:2]
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    with self.subTest(dokument=path.name, seite=page.page_number):
                        # Das Empfängerfenster und spätere Parteibezeichnungen gehören nicht zum Briefkopf.
                        region = page.crop((0, 0, page.width, 77))
                        masthead = region.extract_text()
                        if nr in EMAIL_SENDERS:
                            sender, address = EMAIL_SENDERS[nr]
                            self.assertIn(sender, masthead)
                            self.assertIn('E-Mail-Ausdruck', masthead)
                            if page.page_number == 1:
                                self.assertIn(address, page.extract_text())
                        else:
                            self.assertIn(by_number[nr], masthead)
                        # Der kupferfarbene Fuchskopf darf auch als reine Grafik nur auf Shopbriefpapier stehen.
                        fills = [curve['non_stroking_color'] for curve in region.curves if curve['fill']]
                        fox_copper = any(isinstance(color, (list, tuple)) and
                                         tuple(round(v * 255) for v in color) == (171, 81, 47) for color in fills)
                        self.assertEqual(fox_copper, nr in ISSUERS['ModeFuchs GmbH'])
                        if nr not in ISSUERS['ModeFuchs GmbH'] and nr not in {'09', '25', '26'}:
                            self.assertNotIn('ModeFuchs GmbH', masthead)
                        if nr in ISSUERS['Kanzlei Brezelmann & Collegen']:
                            self.assertNotIn('Fachanwalt für Zivilrecht', page.extract_text())
                        for char in page.chars:
                            if char['text'].strip():
                                self.assertGreaterEqual(min(char['x0'], char['top']), 0)
                                self.assertLessEqual(char['x1'], page.width)
                                self.assertLessEqual(char['bottom'], page.height)

    def test_all_issued_documents_include_the_extended_texts(self):
        extra, records = fixture_documents('belegtexte'), fixture_documents('satz')
        self.assertEqual(set(extra), {f'{nr:02}' for nr in range(28)})
        self.assertEqual({p.name for p in (CASE / 'originale').iterdir()},
                         {p.name for p in SOURCES.iterdir()})
        for issued in sorted((CASE / 'originale').glob('*.pdf')):
            with self.subTest(dokument=issued.name):
                source = SOURCES / issued.name
                nr = issued.name[:2]
                pdf = PdfReader(issued)
                self.assertNotEqual(source.read_bytes(), issued.read_bytes())
                self.assertEqual(pdf.metadata['/SourceSHA256'], hashlib.sha256(source.read_bytes()).hexdigest())
                expected = []
                for kind, value in records[nr]:
                    if kind == 'ergaenzung':
                        self.assertTrue(extra[nr])
                        for index, (heading, paragraph) in enumerate(extra[nr]):
                            if heading:
                                expected.append(f'2.{10 + index} {heading}' if nr == '23' else heading)
                            expected.append(paragraph)
                    elif kind == 'tabelle':
                        expected.extend(cell for row in value for cell in row)
                    else:
                        expected.append(value)
                pages = []
                for number, page in enumerate(pdf.pages, 1):
                    # ReportLab schreibt das Briefpapier einschließlich Seitenzahl vor den Textfluss.
                    text = page.extract_text()
                    marker = f'\nSeite {number}\n'
                    self.assertEqual(text.count(marker), 1)
                    pages.append(text.partition(marker)[2])
                self.assertEqual(typeset_text(''.join(expected)), typeset_text(''.join(pages)))

    def test_checked_in_documents_match_the_build(self):
        subprocess.run([sys.executable, str(ROOT / 'scripts/modefuchs_belege.py'), '--check'], check=True)

    def test_modefuchs_ist_einmal_der_klagewerkstatt_zugeordnet(self):
        self.assertFalse((ROOT / 'testakten/inkasso-modefuchs-cowork-sonderfall').exists())
        spec = importlib.util.spec_from_file_location('direct', ROOT / 'scripts/inject-direkt-loslegen-section.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        marketplace = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        mapping = module.discover_testakten_mapping(marketplace['plugins'])
        cases = mapping['forderungsmanagement-klagewerkstatt']
        self.assertEqual([slug for slug in cases if 'modefuchs' in slug], [CASE.name])
        self.assertIn('fintech-darlehen-vertragsuebernahme-bremen', cases)
        self.assertIn('fintech-darlehen-vertragsuebernahme-bremen', mapping['schriftsatz-versandwerkstatt'])

    def test_native_messages_have_matching_embedded_originals(self):
        records = json.loads((FIXTURES / 'korrespondenz.json').read_text())
        dates = {row['id']: parsedate_to_datetime(row['date']) for row in records}
        working = {path for path, _ in working_dump_archive_pairs(CASE, include_gesamt_pdf=False)}
        self.assertEqual(len(list(CASE.glob('*.eml'))), 11)
        self.assertEqual(sum(len(row['attachments']) for row in records), 16)
        self.assertEqual(sum(row.get('mailer') == 'ShopMailer 7.4' for row in records), 3)
        for row in records:
            with self.subTest(message=row['file']):
                path = CASE / row['file']
                self.assertIn(path, working)
                message = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
                for header in ('From', 'To', 'Date', 'Subject', 'Message-ID', 'MIME-Version'):
                    self.assertTrue(message.get(header), header)
                self.assertFalse(message.defects)
                self.assertEqual(message['Message-ID'], row['id'])
                self.assertEqual(parsedate_to_datetime(message['Date']), dates[row['id']])
                body = message.get_body(preferencelist=('plain',)).get_content().replace('\r\n', '\n')
                if row.get('quote_message'):
                    original = next(item for item in records if item['id'] == row['quote_message'])
                    self.assertTrue(body.startswith(row['body']))
                    self.assertTrue(body.endswith(original['body']))
                    self.assertIn('-----Ursprüngliche Nachricht-----', body)
                elif row['file'] in ARCHIVED_MAIL:
                    for _, paragraph in fixture_documents('belegtexte')[ARCHIVED_MAIL[row['file']]]:
                        self.assertIn(paragraph, body)
                    for paragraph in row['body'].strip().split('\n\n'):
                        self.assertIn(paragraph, body)
                else:
                    self.assertEqual(body, row['body'])
                rich = message.get_body(preferencelist=('html',))
                if row.get('mailer') == 'ShopMailer 7.4':
                    self.assertIsNotNone(rich)
                    self.assertEqual(message['From'].addresses[0].domain, 'modefuchs.de')
                    page = html.document_fromstring(rich.get_content())
                    # Der visuelle Briefkopf wiederholt Absender und Betreff aus dem Umschlag.
                    self.assertEqual(typeset_text(page.body.text_content()),
                                     typeset_text('ModeFuchs' + row['subject'] + body))
                    images = page.xpath('//img/@src')
                    self.assertEqual(len(images), 1)
                    self.assertTrue(images[0].startswith('cid:'))
                    self.assertEqual({link for _, _, link, _ in page.iterlinks()}, set(images))
                    inline = [part for part in message.walk() if part.get_content_disposition() == 'inline']
                    self.assertEqual(len(inline), 1)
                    self.assertEqual(str(inline[0]['Content-ID']), f'<{images[0][4:]}>')
                    self.assertEqual(inline[0].get_content_type(), 'image/png')
                    with Image.open(io.BytesIO(inline[0].get_payload(decode=True))) as image:
                        self.assertEqual(image.format, 'PNG')
                        image.verify()
                else:
                    self.assertIsNone(rich)
                if row.get('reply_to'):
                    self.assertLess(dates[row['reply_to']], dates[row['id']])
                parts = list(message.iter_attachments())
                self.assertEqual(len(parts), len(row['attachments']))
                attachments = {part.get_filename(): part.get_payload(decode=True) for part in parts}
                display = row.get('attachment_names', {})
                self.assertEqual(set(attachments), {display.get(name, Path(name).name) for name in row['attachments']})
                for name in row['attachments']:
                    self.assertIn(CASE / name, working)
                    self.assertEqual(attachments[display.get(name, Path(name).name)], (CASE / name).read_bytes())

    def test_payment_dates_and_identity_are_consistent(self):
        records = json.loads((FIXTURES / 'korrespondenz.json').read_text())
        payment = next(row for row in records if row['file'].startswith('10_email_'))
        self.assertIn('am 01.07. auf unserem Konto verbucht', payment['body'])
        self.assertIn('weitergeleitete Direktzahlung', payment['body'])
        self.assertIn('IZ-MF-2025-1749', payment['subject'])
        self.assertNotIn('IZ-2025-08841', json.dumps(records, ensure_ascii=False))
        self.assertNotIn('g.von.altenhausen@altenhausen-privat.de', json.dumps(records))

    def test_email_bodies_match_issued_printouts(self):
        for mail, nr in ARCHIVED_MAIL.items():
            with self.subTest(mail=mail):
                message = BytesParser(policy=policy.default).parsebytes((CASE / mail).read_bytes())
                body = message.get_body(preferencelist=('plain',)).get_content()
                pages = PdfReader(next((CASE / 'originale').glob(nr + '_*.pdf'))).pages
                printed = '\n'.join(page.extract_text() for page in pages)
                normalize = lambda text: typeset_text(text.replace('§', 'Paragraf'))
                self.assertIn(normalize(body), normalize(printed))

    def test_scan_copies_and_screen_images_exist(self):
        scans = {'Scan007.pdf': '08', 'Scan_20250610_113247.pdf': '07', 'Dokument1.pdf': '09'}
        for name, nr in scans.items():
            scan = PdfReader(CASE / name)
            with pdfplumber.open(next((CASE / 'originale').glob(nr + '_*.pdf'))) as original:
                self.assertEqual(len(scan.pages), len(original.pages), name)
                for page, printed in zip(scan.pages, original.pages):
                    with self.subTest(scan=name, seite=printed.page_number):
                        self.assertFalse(page.extract_text().strip())
                        self.assertEqual(len(page.images), 1)
                        raster = page.images[0].image.convert('RGB')
                        reference = printed.to_image(resolution=100, antialias=True).original.convert('RGB')
                        # Poppler beim Scannen und PDFium beim Kontrolllesen können anders glätten.
                        for top, bottom in ((0, 0.14), (0.14, 1)):
                            a, b = (im.crop((0, top * im.height, im.width, bottom * im.height))
                                    .resize((160, 90), Image.Resampling.LANCZOS) for im in (reference, raster))
                            difference = ImageStat.Stat(ImageChops.difference(a, b)).mean
                            self.assertLess(max(difference), 3, 'Scan und gesetzter Beleg weichen sichtbar ab')
        for name in ('Bildschirmfoto_2025-06-27_1817.png', 'Bildschirmfoto_Postausgang_20250701.png'):
            with Image.open(CASE / name) as image:
                self.assertEqual(image.size, (1536, 1080))
        self.assertTrue((CASE / 'IMG_2047.jpg').is_file())

    def test_working_documents_exclude_editorial_answers(self):
        pairs = working_dump_archive_pairs(CASE, include_gesamt_pdf=False)
        self.assertEqual(len(pairs), 50)
        names = [name for _, name in pairs]
        self.assertEqual(sum(name.startswith('Grundakte/') for name in names), 37)
        self.assertTrue(all('/' not in name for name in names if not name.startswith('Grundakte/')))
        self.assertIn('Grundakte/originale/01_Bestellbestaetigung_03-04-2025.pdf', names)
        self.assertFalse(any(name.startswith('Grundakte/') and 'klage' in name.lower() for name in names))
        self.assertTrue(all(Path(name).suffix not in {'.md', '.json', '.yaml'} for name in names))
        for term in ('claim_gate', 'anspruchsmatrix', 'klagefreigabe', 'fehleranalyse', 'mahnlauf_modefuchs'):
            self.assertFalse(any(term in name for name in names), term)
        for name in GROUND_RECORDS:
            self.assertIn('Grundakte/' + name, names)
            self.assertNotIn(name, names)
        for name, _, _ in DRAFTS.values():
            self.assertIn(name, names)
            self.assertFalse(any(n.startswith('Grundakte/') and Path(n).name == name for n in names))
        self.assertTrue((CASE / '31_Forderungskonto_Arbeitsstand_20250705.xlsx').is_file())

    def test_transfer_and_reconciliation_are_independent_editable_evidence(self):
        for name, fragments in GROUND_RECORDS.items():
            with self.subTest(grundakte=name):
                doc = Document(CASE / name)
                author = 'ModeFuchs GmbH' if name == TRANSFER_SHEET else 'InkassoZentrale GmbH'
                self.assertIn(author, doc.sections[0].header._element.xpath('.//wp:docPr/@descr'))
                body = typeset_text(word_body(doc))
                for fragment in fragments:
                    self.assertIn(typeset_text(fragment), body)
                for term in ('Klageentwurf', 'Klageerwiderung', 'Musterlösung'):
                    self.assertNotIn(term, body)

    def test_word_drafts_cover_opposing_requests_and_match_the_published_pleadings(self):
        for nr, (name, author, reference) in DRAFTS.items():
            with self.subTest(entwurf=name):
                doc = Document(CASE / name)
                body = typeset_text(word_body(doc))
                issued = PdfReader(next((CASE / 'originale').glob(nr + '_*.pdf')))
                printed_body = []
                for number, page in enumerate(issued.pages, 1):
                    page_text = page.extract_text()
                    prefix, marker, text = page_text.partition(f'\nSeite {number}\n')
                    self.assertTrue(marker, prefix)
                    printed_body.append(text)
                printed = ''.join(printed_body).replace('§§', 'Paragrafen').replace('§', 'Paragraf')
                self.assertEqual(body, typeset_text(printed))
                section = doc.sections[0]
                self.assertIn(author, section.first_page_header._element.xpath('.//wp:docPr/@descr'))
                for header in (section.first_page_header, section.header):
                    self.assertIn('entwurf', ' '.join(p.text for p in header.paragraphs).lower())
                self.assertIn(reference, body)
                prefix, count = ('K', 12) if nr == '23' else ('B', 2)
                self.assertEqual([row.cells[0].text for row in doc.tables[-1].rows],
                                 [f'Anlage {prefix} {i}' for i in range(1, count + 1)])
                if nr == '24':
                    self.assertIn('noch nachzureichen', doc.tables[-1].rows[-1].cells[1].text)
                for phrase in (('1.1 € 698,00 nebst Zinsen', '1.2 Mahngebühren in Höhe von € 5,50',
                                '1.3 vorgerichtliche Inkassokosten in Höhe von € 83,54',
                                '1.4 Verzugszinsen in Höhe von € 10,80')
                               if nr == '23' else
                               ('die Klage abzuweisen', 'Kosten des Rechtsstreits',
                                '698,00 Euro', 'Anlage B 2', 'liegt der Kanzlei bislang nicht vor')):
                    self.assertIn(typeset_text(phrase), body)

    def test_aggregate_has_new_documents_without_editorial_answers(self):
        path = CASE / 'gesamt-pdf/inkasso-zahlungsklage-modefuchs_gesamt.pdf'
        pages = [page.extract_text() for page in PdfReader(path).pages]
        text = '\n'.join(pages)
        for name in ('Bildschirmfoto_2025-06-27_1817.png', 'Rechnung_April.eml', '31_Forderungskonto_Arbeitsstand_20250705.xlsx',
                     *GROUND_RECORDS, *(name for name, _, _ in DRAFTS.values())):
            self.assertTrue(name in text, f"Fehlender Dokumenttrenner in der Gesamtakte: {name}")
        for term in ('Erwartetes Testergebnis', 'Anspruchs-Gatekeeper-Output', 'Hauptforderung: ROT', 'Erwartete Antwort'):
            self.assertNotIn(term, text)
        self.assertEqual(pdf_content_errors(path.read_bytes()), [])
        collected = [typeset_text(page) for page in pages]
        for issued in sorted((CASE / 'originale').glob('*.pdf')):
            with self.subTest(dokument=issued.name):
                expected = [typeset_text(page.extract_text()) for page in PdfReader(issued).pages]
                self.assertTrue(any(collected[i:i + len(expected)] == expected for i in range(len(collected))),
                                'Gestaltete Seiten fehlen oder stehen nicht zusammen in der Gesamt-PDF')

    def test_release_archives_have_the_same_working_set(self):
        if ASSETS is None:
            self.skipTest('--assets für den vollständigen Archivvergleich angeben')
        slug = CASE.name
        with zipfile.ZipFile(ASSETS / f'testakte-{slug}.zip') as archive:
            expected = working_dump_archive_pairs(CASE, include_gesamt_pdf=source_zip_includes_gesamt_pdf(CASE))
            self.assertEqual(set(archive.namelist()), {'README.txt', *(name for _, name in expected)})
            self.assertEqual(archive.read('README.txt'), NOTICE_BYTES)
            for path, name in expected:
                self.assertEqual(archive.read(name), path.read_bytes(), name)
        with zipfile.ZipFile(ASSETS / f'testakte-{slug}-einzelpdfs.zip') as archive:
            expected = document_arcname_pairs(CASE)
            self.assertEqual(set(archive.namelist()), {'README.txt', *(name for _, name in expected)})
            self.assertEqual(archive.read('README.txt'), NOTICE_BYTES)
            for name in archive.namelist():
                if name.endswith('.pdf'):
                    self.assertTrue(safe_archive_name(name, allow_directories=name.startswith('Grundakte/')), name)
                    self.assertTrue(PdfReader(io.BytesIO(archive.read(name))).pages)
            for path, name in expected:
                if path.suffix.lower() == '.pdf':
                    self.assertEqual(archive.read(name), path.read_bytes(), name)
                if path.suffix.lower() == '.eml':
                    message = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
                    pdf = PdfReader(io.BytesIO(archive.read(name)))
                    text = typeset_text(pdf.pages[0].extract_text())
                    self.assertIn(typeset_text('Von' + str(message['From'])), text, name)
            for name, fragments in GROUND_RECORDS.items():
                with self.subTest(grundaktendruck=name):
                    pdf = PdfReader(io.BytesIO(archive.read('Grundakte/' + Path(name).with_suffix('.pdf').name)))
                    printed = typeset_text(' '.join(page.extract_text() for page in pdf.pages))
                    for fragment in fragments:
                        self.assertIn(typeset_text(fragment), printed)
            for nr, (name, author, reference) in DRAFTS.items():
                with self.subTest(druckfassung=name):
                    pdf = PdfReader(io.BytesIO(archive.read(Path(name).with_suffix('.pdf').name)))
                    self.assertGreater(len(pdf.pages), 1)
                    for index, page in enumerate(pdf.pages):
                        printed = page.extract_text()
                        self.assertIn('entwurf', printed.lower())
                        self.assertIn(reference, printed)
                        if index:
                            self.assertIn(typeset_text(author), typeset_text(printed))
                    combined = typeset_text(' '.join(page.extract_text() for page in pdf.pages))
                    fragments = (('den Beklagten zu verurteilen', '698,00 nebst Zinsen', 'Anlage K 12')
                                 if nr == '23' else
                                 ('die Klage abzuweisen', 'Kosten des Rechtsstreits', 'Anlage B 2'))
                    for fragment in fragments:
                        self.assertIn(typeset_text(fragment), combined)
            konto = PdfReader(io.BytesIO(archive.read('31_Forderungskonto_Arbeitsstand_20250705.pdf')))
            self.assertEqual(len(konto.pages), 2, 'Pro Tabellenblatt wird eine zusammenhängende Druckseite erwartet')
            ledger, receipts = (page.extract_text() for page in konto.pages)
            for term in ('Forderungskonto', 'Summen und Buchsaldo', 'Verfahrensnotiz', 'Mahnbescheidsantrag'):
                self.assertIn(term, ledger)
            self.assertIn('Zahlungsbelege', receipts)

    def test_full_archive_contains_the_current_incoming_letters_and_prints(self):
        slug = CASE.name
        dist = ROOT / 'docs/downloads/modefuchs'
        if ASSETS is not None and (ASSETS / f'lebensakte-{slug}.zip').is_file():
            dist = ASSETS
        entries = json.loads((ROOT / 'scripts/data/grundakten-lebenswelt/g-q.json').read_bytes())
        incoming = entries[slug]['unterlagen']
        with zipfile.ZipFile(dist / f'lebensakte-{slug}.zip') as archive:
            paths = sorted(n for n in archive.namelist() if n.startswith('Grundakte/00_Posteingang/'))
            self.assertEqual(len(paths), len(incoming))
            for path, source in zip(paths, incoming):
                with self.subTest(post=path):
                    data = io.BytesIO(archive.read(path))
                    if path.endswith('.eml'):
                        msg = BytesParser(policy=policy.default).parse(data)
                        self.assertIn(source['von'], str(msg['From']))
                        self.assertIn(source['an'], str(msg['To']))
                        issued = msg.get_body().get_content()
                    else:
                        issued = ' '.join(p.text for p in Document(data).paragraphs)
                    for paragraph in source['text']:
                        self.assertIn(typeset_text(paragraph), typeset_text(issued))
        with zipfile.ZipFile(dist / f'druckakte-{slug}.zip') as bundle:
            issued = PdfReader(io.BytesIO(bundle.read(slug + '/Gesamtakte.pdf')))
            with zipfile.ZipFile(io.BytesIO(bundle.read(slug + '/Einzel-PDFs.zip'))) as archive:
                for path, source in zip(paths, incoming):
                    name = str(Path(path).with_suffix('.pdf')).replace('/', '__')
                    pdf = PdfReader(io.BytesIO(archive.read(name)))
                    printed = typeset_text(' '.join(p.extract_text() for p in pdf.pages))
                    for line in (source['von'], source['an'], *source['text']):
                        self.assertIn(typeset_text(line), printed, name)
                pages = [typeset_text(page.extract_text()) for n in archive.namelist() if n.endswith('.pdf')
                         for page in PdfReader(io.BytesIO(archive.read(n))).pages]
                self.assertEqual([typeset_text(p.extract_text()) for p in issued.pages], pages,
                                 'Die Druck-Gesamtakte enthält abweichende Seiten oder eine falsche Reihenfolge')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--assets', type=Path)
    arguments, remaining = parser.parse_known_args()
    ASSETS = arguments.assets
    unittest.main(argv=[__file__, *remaining])
