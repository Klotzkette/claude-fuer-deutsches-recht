"""Reproduzierbare Lernakte aus zwei strikt getrennten Erlanger Verfahrensverläufen."""
from datetime import datetime
from email.message import EmailMessage
from email.policy import SMTP
from email.utils import format_datetime
from io import BytesIO
from pathlib import Path
import argparse
import re
import hashlib
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASE = ROOT / 'testakten/neuralis-medtech-erlangen-gestaltungsakte'
COMPARISON = ROOT / 'testakten/statusfeststellung-gmbh-geschaeftsfuehrer-minderheit-erlangen'
OUTPUT = ROOT / 'docs/downloads/neuralis-bescheid'
WARNING = ('Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.\n\n'
           'This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.\n\n')
# Jeder Beleg gehört genau einer Stufe an. Der Archivfund bleibt bis Juli unter Verschluss.
GROUPS = (
    ('01_Grundakte', 'Bescheid und ursprüngliche Verträge',
     'M01 A03 A02 A16 A04 A24 A14 B04 B05'),
    ('02_Belege', 'Antrag, Anhörung und Unternehmensalltag',
     'B01 B02 B03 A01 A05 A06 A07 A08 A09 A10 A11 A12 A13 A15 A19 A20 A21 A22 A23'),
    ('03_Aenderung', 'Widerspruch, Urkunde und Registervollzug',
     'M02 B05a B06 B07 B08 B09 B10 B11 B12 B13 B14'),
    ('04_Vorschlaege', 'Am Verhandlungstisch',
     'M03 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 A17 A18'),
    ('05_Gegenprobe', 'Anwaltsbrief und Verfahrensunterlagen',
     'G01 P00 P01 P02 P03'),
    ('06_Archiv', 'Registerarchiv und Juliversammlung',
     'R01 R02 R03 R04'),
)
NAMES = {
    'A03': 'Urspruenglicher_Geschaeftsfuehrervertrag_27-02-2023',
    'A02': 'Alte_Satzung_eingetragen_06-03-2023',
    'A16': 'Beiratsordnung_06-03-2023',
    'B04': 'DRV_Ausgangsbescheid_09-02-2026',
    'B08': 'Geaenderte_Satzung_UVZ_126-2026',
    'G11': 'Dienstvertrag_Entwurf_17-04-2026',
    'R02': 'Vorgaengersatzung_2021_Archivabschrift',
}
MAIL = {
    'M01': ('2026-02-12T08:17:00+01:00', 'Die Post von gestern und mein Vertrag', [
        'Sehr geehrter Herr Dr. Rehbogen,',
        'ich schreibe Ihnen für mich persönlich. Gestern Morgen kam der Bescheid an meine Privatanschrift. In der Firma liegt ein zweites Exemplar. Caroline hat die Eingänge getrennt festgehalten. Ich möchte vor dem Gespräch mit den Investoren am Dienstag wissen, was ich selbst bis wann tun muss. Wer das für die Gesellschaft übernimmt, klären wir gesondert.',
        'Bitte nehmen Sie den Vertrag mit den beiden Namen unter dem Datum vom 27. Februar. Das ist der, nach dem ich seit März 2023 bezahlt werde. Eine Word-Datei mit Bearbeitungshinweisen würde ich zum Vergleich erst später heranziehen. Bei der Satzung habe ich Ihnen die ganze Fassung geschickt, die wir im Gesellschaftsbüro unter 2023 abgelegt haben. Die Geschäftsordnung des Beirats lag in einem anderen Ordner.',
        'Mir geht ein Punkt nicht aus dem Kopf. Bei der Budgetrunde ist der Fonds mit seinem Antrag an mir gescheitert. In derselben Sitzung habe ich den Wochenbericht nicht verhindern können. Miriam war dabei. Wie erklärt sich das, wenn meine 32.000 Stimmen beide Male gezählt haben? Ich würde das gern am Protokoll verstehen.',
        'Ich habe für den Bankkredit persönlich unterschrieben. Muss ich jetzt privat etwas an die Rentenversicherung überweisen? Falls Ihnen Belege fehlen, sagen Sie mir bitte genau, welche. Die Antragsunterlagen und die Mails aus dem Labor kann Caroline nachreichen.',
        'Freundliche Grüße', 'Dr. Henrik Vogt']),
    'M02': ('2026-03-20T08:36:00+01:00', 'Was hat sich durch den Notartermin geändert?', [
        'Sehr geehrter Herr Dr. Rehbogen,',
        'für meine Unterlagen schicke ich Ihnen die Eingangsbestätigung aus Berlin. In dem Schreiben sind die beiden Widersprüche unter einem Zeichen erfasst. Bitte halten Sie meine eigene Erklärung und das, was ich als Geschäftsführer für die GmbH unterschrieben habe, in Ihrer Zeitliste auseinander.',
        'Beim Notar saßen wir am 24. Februar. Die Mitteilung aus Fürth ist vom 9. März. Ich hatte erwartet, dass ich die laufenden Arbeiten für die Prüfzentren danach selbst freigeben kann. Nun kam gestern früh der Beschluss über die externen Beratungsleistungen. Im Freigabefach blieb mein Häkchen stehen, der Auftrag ging aber nicht raus. Die Mail von Eva und den Ausschnitt aus dem System finden Sie dabei.',
        'Die Übersetzung kostet 21.600 Euro netto. Damit bleibe ich doch weit unter den 50.000 Euro aus meinem Vertrag. Bitte erklären Sie mir, welche Freigabe der Einkauf trotzdem verlangen kann und wer das letzte Wort hat. Wenn die neue Klausel an dieser Stelle nichts ändert, möchte ich den Grund vor der nächsten Verhandlung kennen.',
        'Was würden Sie davon jetzt noch nach Berlin schicken? Bitte entwerfen Sie mir eine kurze Ergänzung in meinem Namen und kennzeichnen Sie die Punkte, für die Sie zunächst eine Urkunde brauchen.',
        'Beste Grüße aus Erlangen', 'Henrik Vogt']),
    'M03': ('2026-04-17T17:28:00+02:00', 'Vier Papiere auf meinem Tisch', [
        'Sehr geehrter Herr Dr. Rehbogen,',
        'heute kam der Vorschlag der Gesellschaft für meinen Anstellungsvertrag. Mir gefällt, wie genau mein Ressort beschrieben ist. Ich möchte aber vor einer Unterschrift wissen, was beim nächsten Übersetzungsauftrag tatsächlich anders laufen würde.',
        'Ich habe die Entwürfe für die Satzung und die Stimmbindung daneben gelegt. Für die Besprechung reicht mir zunächst eine konkrete Probe. Torben stimmt für eine neue Freigabegrenze, ich dagegen. Bitte spielen Sie das einmal mit Miriam auf seiner Seite und einmal mit ihrer Enthaltung durch. Was geschieht, wenn ich bei einem Kliniktermin bin und die Sitzung ohne mich wiederholt wird?',
        'Beim Kauf eines Teils der Fondsbeteiligung reden wir über 360.000 Euro. Miriam fragt zu Recht, was nach einem solchen Kauf in der Kasse der Gesellschaft ankommt. Nehmen Sie die Rechenblätter dazu und stellen Sie uns eine Kapitalerhöhung gegenüber. Ich will meine private Finanzierung und den Mittelbedarf des Labors getrennt sehen.',
        'Bitte schicken Sie mir zwei bearbeitbare Texte. Im ersten möchte ich die Vertragsänderung im Wortlaut lesen. Der zweite soll die Beschlusspunkte für das Notariat enthalten. Lassen Sie alles offen, wozu der Fonds oder Miriam noch keine Erklärung abgegeben haben. Bitte vorerst nichts an die anderen Beteiligten versenden.',
        'Mit freundlichen Grüßen', 'Dr. Henrik Vogt']),
}


def archive(files):
    stream = BytesIO()
    with ZipFile(stream, 'w') as bundle:
        for name, data in files.items():
            entry = ZipInfo(name, (2026, 7, 16, 12, 0, 0))
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, data, compress_type=ZIP_DEFLATED)
    return stream.getvalue()


def office(doc):
    if hasattr(doc, 'core_properties'):
        doc.core_properties.author = 'Neuralis · Fallwerkstatt'
    stream = BytesIO()
    doc.save(stream)
    with ZipFile(stream) as z:
        entries = {name: z.read(name) for name in z.namelist()}
    entries['docProps/core.xml'] = re.sub(
        rb'(<dcterms:modified[^>]*>).*?(</dcterms:modified>)',
        lambda m: m[1] + b'2026-07-16T12:00:00Z' + m[2], entries['docProps/core.xml'])
    return archive(entries)


def mail(key):
    when, title, paragraphs = MAIL[key]
    dt = datetime.fromisoformat(when)
    msg = EmailMessage(policy=SMTP)
    msg['Date'] = format_datetime(dt)
    msg['Subject'] = title
    msg['Message-ID'] = f'<vogt.{dt:%Y%m%d%H%M}@neuralis.example>'
    msg['From'] = 'Dr. Henrik Vogt <h.vogt@neuralis.example>'
    msg['To'] = 'Dr. Fabian Rehbogen <kanzlei@rehbogen.example>'
    msg.set_content('\n\n'.join(paragraphs), cte='quoted-printable')
    buf = BytesIO()
    pdf = Canvas(buf, pagesize=A4, invariant=True)
    pdf.setAuthor('Neuralis MedTech · Fallwerkstatt')
    pdf.setTitle(title)
    def write(x, y, text, size, colour, strong=False):
        pdf.setFillColor(HexColor(colour))
        pdf.setFont('BriefBold' if strong else 'Brief', size)
        pdf.drawString(x, y, text)
    pdf.setFillColor(HexColor('#12304B'))
    pdf.rect(0, 768, 596, 76, stroke=0, fill=1)
    pdf.setFillColor(HexColor('#36C9BC'))
    pdf.roundRect(44, 790, 28, 29, 6, stroke=0, fill=1)
    write(50, 797, 'N', 17, '#12304B', True)
    write(83, 798, 'NEURALIS', 16, '#FFFFFF', True)
    write(184, 798, 'MEDTECH', 16, '#93DDD4')
    write(420, 800, 'ERLANGEN   /   E-MAIL', 8, '#B1C9D8')
    write(46, 733, title, 15, '#12304B', True)
    write(46, 706, 'VON', 8, '#20716E', True)
    write(96, 706, 'Dr. Henrik Vogt   ·   h.vogt@neuralis.example', 9.5, '#18354D')
    write(46, 689, 'AN', 8, '#20716E', True)
    write(96, 689, 'Dr. Fabian Rehbogen   ·   kanzlei@rehbogen.example', 9.5, '#18354D')
    write(437, 706, dt.strftime('%d.%m.%Y  ·  %H:%M'), 9, '#18354D')
    pdf.setStrokeColor(HexColor('#BBCFD5'))
    pdf.line(46, 673, 548, 673)
    y = 654
    style = ParagraphStyle('Mail', fontName='Brief', fontSize=10.6, leading=15.3, textColor=HexColor('#162D3F'))
    for paragraph in paragraphs:
        para = Paragraph(paragraph, style)
        _, height = para.wrap(496, 750)
        y -= height
        para.drawOn(pdf, 46, y)
        y -= 11
    if y < 53:
        raise ValueError(f'{key}: Text läuft über den Seitenfuß')
    pdf.line(46, 48, 548, 48)
    write(46, 30, 'Vertraulich   /   Korrespondenz Dr. Vogt   ·   Fiktive Testakte', 8, '#436578')
    write(489, 30, key + '   /   1', 8, '#436578')
    pdf.save()
    return msg.as_bytes(), buf.getvalue()


def matrix():
    book = Workbook()
    book.remove(book.active)
    book.properties.creator = 'Neuralis · Fallwerkstatt'
    book.properties.created = datetime(2026, 7, 16, 12)
    tabs = {
        'Zeitstrahl': ['Vorgang', 'Dokument vom', 'Bekanntgabe', 'Wirksam ab', 'Bis', 'Parteien', 'Beleg · Seite', 'Offene Frage'],
        'Rechtsmacht': ['Zeitraum', 'Vorgang', 'Organ', 'Stimmrecht', 'Bezugsgröße', 'Mehrheit', 'Veto', 'Klausel · Seite', 'Gegenargument'],
        'Abstimmungen': ['Szenario', 'Ja · Stimmen', 'Nein · Stimmen', 'Enthaltung · Stimmen', 'Abgegeben · Stimmen', 'Ja-Anteil der abgegebenen Stimmen', 'Erforderliche Quote', 'Ergebnis mit Begründung', 'Beleg'],
        'Fristen': ['Beteiligter', 'Bescheid', 'Zugang', 'Nachweis', 'Fristbeginn', 'Fristende', 'Form', 'Eingang', 'Verantwortlich'],
        'Entwürfe': ['Variante', 'Stand', 'Betroffene Klausel', 'Änderung im Wortlaut', 'Beschluss', 'Vollzug', 'Geldfluss · EUR', 'Offene Frage'],
    }
    for name, headings in tabs.items():
        sheet = book.create_sheet(name)
        sheet.freeze_panes = 'B2'
        sheet.sheet_view.showGridLines = False
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.orientation = 'landscape'
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 1
        sheet.append(headings)
        sheet.row_dimensions[1].height = 48
        for cell in sheet[1]:
            cell.font = Font(name='Calibri', bold=True, color='FFFFFF', size=11)
            cell.fill = PatternFill('solid', fgColor='12304B')
            cell.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
            sheet.column_dimensions[cell.column_letter].width = 28 if cell.column == 1 else 22
        for r in range(2, 20):
            sheet.row_dimensions[r].height = 34
            for col in range(1, len(headings) + 1):
                cell = sheet.cell(r, col)
                cell.fill = PatternFill('solid', fgColor='EAF3F8' if r % 2 == 0 else 'F7FAFC')
                cell.alignment = Alignment(wrap_text=True, vertical='center')
                if headings[col - 1] in {'Dokument vom', 'Bekanntgabe', 'Wirksam ab', 'Bis', 'Zugang', 'Fristbeginn', 'Fristende', 'Eingang'}:
                    cell.number_format = 'DD.MM.YYYY'
            if name == 'Abstimmungen':
                sheet[f'E{r}'] = f'=IF(AND(COUNT(B{r}:D{r})=3,MIN(B{r}:D{r})>=0),SUM(B{r}:C{r}),"")'
                sheet[f'F{r}'] = f'=IF(AND(ISNUMBER(E{r}),E{r}>0),B{r}/E{r},"")'
                sheet[f'F{r}'].number_format = '0.00%'
                for col in ('E', 'F'):
                    sheet[f'{col}{r}'].fill = PatternFill('solid', fgColor='D6EEE9')
        if name == 'Abstimmungen':
            rule = DataValidation(type='whole', operator='greaterThanOrEqual', formula1='0', allow_blank=True)
            rule.error = 'Bitte ganze, nicht negative Stimmen eintragen.'
            rule.showErrorMessage = True
            sheet.add_data_validation(rule)
            rule.add('B2:D19')
    return office(book)


def memo():
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.4)
    header = section.header.paragraphs[0].add_run('K A N Z L E I     /     M A N D A T S A R B E I T                      V O G T     •     E R L A N G E N')
    header.font.color.rgb = RGBColor.from_string('146E6D')
    header.font.size = Pt(9)
    doc.add_heading('Besprechung mit Dr. Vogt', 0)
    doc.add_paragraph('Bearbeitungsstand     ___________________      Mandat für     ___________________')
    for title, question in [
        ('1   Die nächste Entscheidung', 'Was muss die vertretene Person heute tun? Wer braucht eine eigene Beratung?'),
        ('2   Welche Fassung gilt?', 'Ordnen Sie Urkunde, Registereintragung und Tätigkeitsbeginn ein. Nennen Sie den Fundort und die Lücke.'),
        ('3   Gegenprobe am konkreten Beschluss', 'Welches Organ durfte was beschließen? Wer konnte mit welchem Stimmverhalten eine Weisung verhindern?'),
        ('4   Schreiben an den Mandanten', 'Formulieren Sie die Antwort auf die erste Nachricht in höchstens zehn Sätzen. Trennen Sie feststehende Folgen von offenen Fragen.'),
        ('5   Nachlieferung und Änderungsvorschlag', 'Erst nach Freigabe der Entwürfe. Welche Klausel würden Sie wie ändern? Was muss vor dem Wirksamwerden noch geschehen?'),
    ]:
        doc.add_heading(title, level=2)
        doc.add_paragraph(question)
        doc.add_paragraph('__________________________________________________________________')
    section.footer.paragraphs[0].text = 'C 25/8146-NM     ·     Arbeitsvorlage     /     Fiktive Testakte'
    return office(doc)


def documents():
    for style, suffix in (('Brief', ''), ('BriefBold', '-Bold')):
        pdfmetrics.registerFont(TTFont(style, f'/usr/share/fonts/truetype/dejavu/DejaVuSans{suffix}.ttf'))
    sources = {p.name.split('_')[0]: p for p in CASE.glob('*/*') if re.match(r'^[ABGPR]\d\d[a]?_', p.name)}
    ids = [key for _, _, group in GROUPS for key in group.split()]
    if len(sources) != 58 or len(ids) != len(set(ids)) or set(ids) != set(sources) | set(MAIL):
        raise ValueError('Aktenstand oder Zuordnung prüfen')
    for key in ids:
        if key in MAIL:
            native, pdf = mail(key)
            yield key, key + '_Mandantenmail_' + MAIL[key][0][:10] + '.eml', native, pdf
            continue
        p = sources[key]
        folder = 'gestaltung' if p.parent.name == '02_Gestaltungsvorschlaege' else p.parent.name
        pdf = p if p.suffix == '.pdf' else HERE / 'lesefassungen' / folder / p.with_suffix('.pdf').name
        name = key + '_' + NAMES[key] + p.suffix if key in NAMES else p.name
        yield key, name, p.read_bytes(), pdf.read_bytes()


def combine(records, title):
    writer = PdfWriter()
    writer.add_metadata({'/Title': title, '/Author': 'Neuralis MedTech · Fallwerkstatt'})
    for name, data in records:
        reader = PdfReader(BytesIO(data))
        writer.append(reader, outline_item=Path(name).stem.replace('_', ' '), import_outline=False)
    buf = BytesIO()
    writer.write(buf)
    return buf.getvalue()


def build():
    records = {key: (name, data, pdf) for key, name, data, pdf in documents()}
    files = {'README.txt': (WARNING + 'Neuralis MedTech GmbH  /  C 25/8146-NM\n\n'
             'Beginnen Sie mit 01_Grundakte/Lesefassung.pdf. Der Auftrag steht in der ersten E-Mail. '
             'Geben Sie die weiteren Ordner einzeln frei. Die Lesefassungen zeigen dieselben Belege wie die Originaldateien. '
             'Die drei Nachrichten M01 bis M03 ergänzen den fiktiven Fall für die Besprechung.\n\n'
             '02   Anlagen auf Nachfrage\n03   Registervollzug und Einkauf\n04   Vorschläge zur Verhandlung\n'
             '05   Gegenprobe und Prozess\n06   Archivfund im Juli\n\n'
             'Die Tabelle berechnet den Ja-Anteil ausschließlich an den abgegebenen Ja- und Nein-Stimmen. '
             'Alle drei Stimmenfelder ausfüllen, auch eine belegte Null. Stimmverbote, Beschlussfähigkeit, Bezugsgröße '
             'und erforderliche Mehrheit sind je Beschluss selbst zu prüfen.\n').encode()}
    out = {}
    for folder, title, group in GROUPS:
        parts = []
        for i, key in enumerate(group.split(), 1):
            name, data, pdf = records[key]
            files[f'{folder}/Belege/{i:02d}_{name}'] = data
            parts.append((name, pdf))
        files[folder + '/Lesefassung.pdf'] = combine(parts, title)
        if folder.startswith('01'):
            out['Neuralis-Grundakte.pdf'] = files[folder + '/Lesefassung.pdf']
            out['Neuralis-Grundakte.zip'] = archive({k: v for k, v in files.items() if k != 'README.txt'} |
                {'README.txt': (WARNING + 'Dr. Henrik Vogt · C 25/8146-NM\nBeginnen Sie mit der ersten E-Mail in der Lesefassung.\n').encode()})
    files['Arbeitsmittel/Pruefbogen.xlsx'] = matrix()
    files['Arbeitsmittel/Besprechung.docx'] = memo()
    out['Neuralis-Arbeitsakte.zip'] = archive(files)
    # Der Vergleichsfall folgt ausdrücklich einem anderen Verfahren. Keine Vermischung der Inhalte.
    other = {'README.txt': (WARNING + 'Eigenständiger Vergleichsfall · SV-2023-771402-VOGT\n'
             'Die Satzungsänderung gehört hier ins Jahr 2025. Nicht mit C 25/8146-NM verbinden. '
             'Prüfen Sie die Daten und die Reichweite der Verfügung anhand der Originaltexte.\n').encode()}
    for folder, keys in [('01_Grundakte', '03 02 12 11 15 16 17'), ('02_Aenderung_2025', '13 27 28 10 14 04'),
                         ('03_Widerspruch', '18 19 20'), ('04_Gegenprobe', '08 09 21 22 23 24 25 26')]:
        for n, key in enumerate(keys.split(), 1):
            p, = COMPARISON.glob(key + '_*.docx')
            other[f'{folder}/{n:02d}_{p.name}'] = p.read_bytes()
    out['Neuralis-Vergleichsfall-2025.zip'] = archive(other)
    out['SHA256SUMS.txt'] = ''.join(hashlib.sha256(data).hexdigest() + '  ' + name + '\n' for name, data in sorted(out.items())).encode()
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    for name, data in build().items():
        target = OUTPUT / name
        if options.check:
            if target.read_bytes() != data:
                raise SystemExit(f'Abweichung in {name}')
        else:
            OUTPUT.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        print(name, len(data))
