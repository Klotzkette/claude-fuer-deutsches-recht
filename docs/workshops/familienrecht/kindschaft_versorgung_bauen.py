"""Baut die gestuften Kursunterlagen Essen, Kiel, Hannover und Nürnberg (nur lokal)."""

from datetime import datetime
from email import policy
from email.message import EmailMessage
from io import BytesIO
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from kurseingabe import NOTICE_MARKDOWN, fallprompt

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from pypdf import PdfReader, PdfWriter
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
CASES = {
    "Essen": "familienrecht-sorge-umgang-gewaltschutz-essen",
    "Kiel": "familienrecht-wechselmodell-unterhalt-selbststaendige-kiel",
    "Hannover": "strafrecht-stalking-digitales-kontaktverbot-hannover",
    "Nürnberg": "versausgleich-haerte-bgh-schaefer-nuernberg",
}
FIXED = datetime(2020, 1, 1)
MONEY = '#,##0.00 "€";[Red]-#,##0.00 "€";0.00 "€"'
HEAD = "17384D"


def office(content, path):
    """Normalisiert die ZIP-Metadaten gleicher Word-/Excel-Arbeitsstände."""
    buf = BytesIO()
    with ZipFile(BytesIO(content)) as old, ZipFile(buf, "w", compression=ZIP_DEFLATED) as new:
        for name in old.namelist():
            data = old.read(name)
            if name == "docProps/core.xml":
                data = re.sub(
                    rb"(<dcterms:(?:modified|created)[^>]*>)[^<]+",
                    rb"\g<1>2020-01-01T00:00:00Z",
                    data,
                )
            info = ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            new.writestr(info, data)
    path.write_bytes(buf.getvalue())


def letter(path, issuer, unit, title, date, ref, accent, contact, blocks):
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(3.25), Cm(2)
    s.left_margin, s.right_margin = Cm(2.35), Cm(2.2)
    s.header_distance, s.footer_distance = Cm(1.1), Cm(0.9)
    d.core_properties.author, d.core_properties.title = issuer, title
    d.core_properties.created = d.core_properties.modified = FIXED
    normal = d.styles["Normal"]
    normal.font.name, normal.font.size = "Liberation Serif", Pt(11.5)
    normal.paragraph_format.space_after, normal.paragraph_format.line_spacing = Pt(6), 1.12
    h = s.header.paragraphs[0]
    r = h.add_run(issuer)
    r.bold = True
    r.font.name = "Liberation Sans"
    r.font.size = Pt(17)
    r.font.color.rgb = RGBColor.from_string(accent)
    r = h.add_run("  /  " + unit)
    r.font.name = "Liberation Sans"
    r.font.size = Pt(9)
    rule = OxmlElement("w:pBdr")
    edge = OxmlElement("w:bottom")
    for name, val in (("val", "single"), ("sz", "13"), ("space", "6"), ("color", accent)):
        edge.set(qn("w:" + name), val)
    rule.append(edge)
    h._p.get_or_add_pPr().append(rule)
    f = s.footer.paragraphs[0]
    r = f.add_run(ref + "   ·   " + date + "   |   Blatt ")
    r.font.name = "Liberation Sans"
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor.from_string(accent)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    f._p.append(field)
    p = d.add_paragraph()
    r = p.add_run(ref + "    /    " + date)
    r.font.name = "Liberation Sans"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(accent)
    p = d.add_paragraph()
    r = p.add_run(title)
    r.font.name = "Liberation Serif"
    r.bold = True
    r.font.size = Pt(21)
    r.font.color.rgb = RGBColor.from_string(accent)
    if contact:
        d.add_paragraph(contact)
    for block in blocks:
        if isinstance(block, list):
            t = d.add_table(rows=0, cols=len(block[0]))
            t.autofit = True
            for i, row in enumerate(block):
                cells = t.add_row().cells
                for c, value in zip(cells, row):
                    p = c.paragraphs[0]
                    p.paragraph_format.space_after = Pt(4)
                    p.paragraph_format.space_before = Pt(4)
                    r = p.add_run(value)
                    r.font.size = Pt(9.5)
                    r.font.name = "Liberation Sans"
                    r.bold = i == 0
                    r.font.color.rgb = RGBColor.from_string("FFFFFF" if i == 0 else "162D3A")
                    shade = OxmlElement("w:shd")
                    shade.set(qn("w:fill"), accent if i == 0 else ("EBF1F3" if i % 2 else "F8F9FA"))
                    c._tc.get_or_add_tcPr().append(shade)
            d.add_paragraph().paragraph_format.space_after = Pt(0)
        elif block.startswith("#"):
            p = d.add_paragraph()
            p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1:])
            r.font.name = "Liberation Sans"
            r.bold = True
            r.font.size = Pt(11)
            r.font.color.rgb = RGBColor.from_string(accent)
        else:
            d.add_paragraph(block)
    out = BytesIO()
    d.save(out)
    office(out.getvalue(), path)


def pdfs(files, temp):
    outdir = temp / "export"
    outdir.mkdir(exist_ok=True)
    lo = shutil.which("soffice") or shutil.which("libreoffice")
    profile = (temp / "profile").as_uri()
    subprocess.run(
        [
            lo,
            "-env:UserInstallation=" + profile,
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(outdir),
            *map(str, files),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "LC_ALL": "de_DE.UTF-8", "LANG": "de_DE.UTF-8"},
    )
    for src in files:
        data = PdfReader(outdir / src.with_suffix(".pdf").name)
        writer = PdfWriter()
        writer.append(data)
        writer.add_metadata(
            {
                "/Title": str(data.metadata.title or src.stem),
                "/Author": str(data.metadata.author or "Familienrecht"),
            }
        )
        with src.with_suffix(".pdf").open("wb") as f:
            writer.write(f)
        assert all(p.extract_text().strip() for p in data.pages)


def mail(path, date, sender, recipient, subject, body, attachments=()):
    msg = EmailMessage(policy=policy.SMTP)
    msg["From"] = sender
    msg["To"] = recipient
    msg["Date"] = date
    msg["Subject"] = subject
    msg["Message-ID"] = f"<{path.stem.lower()}@postfach.example>"
    msg.set_content(body.strip() + "\n")
    types = {
        ".xlsx": "vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".docx": "vnd.openxmlformats-officedocument.wordprocessingml.document",
    }
    for attachment in attachments:
        if attachment.suffix == ".png":
            major, sub = "image", "png"
        else:
            major, sub = "application", types[attachment.suffix]
        msg.add_attachment(
            attachment.read_bytes(), maintype=major, subtype=sub, filename=attachment.name
        )
    if attachments:
        msg.set_boundary("----Familienakte-" + path.stem)
    path.write_bytes(msg.as_bytes())


def kursstart(g, title, files, prompt, next_round, follow_up, limits):
    (g / "Kursstart.md").write_text(
        f"# {title}\n\n{NOTICE_MARKDOWN}\n\n**Erster Prompt zum Kopieren**\n\n{prompt}\n\n"
        f"**Belege aus der Kursmappe**\n\n{files}\n\n**Nachlieferung**\n\n{next_round}\n\n"
        f"{NOTICE_MARKDOWN}\n\n**Folgeprompt zum Kopieren**\n\n{follow_up}\n\n**Eigene Entscheidung**\n\n{limits}\n"
    )


def book():
    b = Workbook()
    b.remove(b.active)
    b.properties.created = b.properties.modified = FIXED
    return b


def sheet(b, name, title, note, cols, rows, widths, colour=HEAD):
    s = b.create_sheet(name)
    s.sheet_view.showGridLines = False
    s.freeze_panes = "B5"
    last = len(cols)
    s.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last)
    s["A1"] = title
    s.merge_cells(start_row=2, start_column=1, end_row=2, end_column=last)
    s["A2"] = note
    s.row_dimensions[1].height = 30
    s.row_dimensions[2].height = 34
    for line in [1, 2]:
        c = s.cell(line, 1)
        c.font = Font(
            name="Liberation Sans",
            color="FFFFFF" if line == 1 else colour,
            bold=line == 1,
            size=15 if line == 1 else 10,
        )
        c.alignment = Alignment(vertical="center", wrap_text=True, indent=1)
        c.fill = PatternFill("solid", fgColor=colour if line == 1 else "E6EEF1")
    s.append([])
    s.append(cols)
    for row in rows:
        s.append(row)
    for i in range(4, s.max_row + 1):
        s.row_dimensions[i].height = 34 if i == 4 else 46
        for c in s[i]:
            c.font = Font(
                name="Liberation Sans",
                size=10,
                bold=i == 4,
                color="FFFFFF" if i == 4 else ("145D61" if c.data_type == "f" else "192D39"),
            )
            c.fill = PatternFill(
                "solid", fgColor=colour if i == 4 else ("EEF3F5" if i % 2 else "FFFFFF")
            )
            c.alignment = Alignment(vertical="center", wrap_text=True)
    for i, width in enumerate(widths, 1):
        s.column_dimensions[get_column_letter(i)].width = width
    s.auto_filter.ref = f"A4:{get_column_letter(last)}{s.max_row}"
    s.page_setup.orientation = "landscape"
    s.page_setup.paperSize = s.PAPERSIZE_A4
    s.page_setup.fitToWidth = 1
    s.page_setup.fitToHeight = 1
    s.sheet_properties.pageSetUpPr.fitToPage = True
    s.print_area = f"A1:{get_column_letter(last)}{s.max_row}"
    s.sheet_properties.pageSetUpPr.autoPageBreaks = False
    s.oddFooter.left.text = title
    s.oddFooter.right.text = "Seite &P"
    return s


def savebook(b, path):
    out = BytesIO()
    b.save(out)
    with tempfile.TemporaryDirectory(prefix="fam-kurs-calc-") as t:
        base = Path(t)
        original = base / path.name
        result = base / "berechnet"
        result.mkdir()
        original.write_bytes(out.getvalue())
        exe = shutil.which("soffice") or shutil.which("libreoffice")
        subprocess.run(
            [
                exe,
                "-env:UserInstallation=" + (base / "profil").as_uri(),
                "--headless",
                "--convert-to",
                "xlsx",
                "--outdir",
                str(result),
                str(original),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        cached = load_workbook(result / path.name, data_only=True)
        filled = BytesIO()
        with ZipFile(BytesIO(out.getvalue())) as old, ZipFile(filled, "w") as new:
            for entry in old.namelist():
                data = old.read(entry)
                match = re.fullmatch(r"xl/worksheets/sheet([0-9]+)\.xml", entry)
                if match:
                    ws = b.worksheets[int(match.group(1)) - 1]
                    for row in ws:
                        for cell in row:
                            if cell.data_type != "f":
                                continue
                            value = cached[ws.title][cell.coordinate].value
                            if not isinstance(value, (int, float)):
                                raise ValueError(f"Rechenwert fehlt: {ws.title}!{cell.coordinate}")
                            position = cell.coordinate.encode()
                            pattern = rb'(<c r="' + position + rb'"[^>]*><f>[^<]+</f><v>)(</v>)'
                            data, count = re.subn(
                                pattern,
                                lambda m: m.group(1) + repr(value).encode() + m.group(2),
                                data,
                            )
                            if count != 1:
                                raise ValueError(
                                    f"Formelzelle nicht eindeutig: {ws.title}!{cell.coordinate}"
                                )
                new.writestr(entry, data)
        cached.close()
        office(filled.getvalue(), path)


def screenshots(items):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=shutil.which("chromium"), args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        for path, kind in items:
            phone = kind == "telefon"
            sz = {"width": 430, "height": 660} if phone else {"width": 900, "height": 570}
            page = browser.new_page(viewport=sz, device_scale_factor=1.5)
            css = """*{box-sizing:border-box}body{margin:0;font-family:'Liberation Sans',sans-serif;color:#173849;background:#f1f5f6}.bar{padding:22px 36px;color:white;background:#114c54;font-size:22px}.bar b{float:right;font-size:14px}.panel{margin:32px 40px;background:white;padding:24px 30px;border:1px solid #cfdbdb;border-radius:8px}h1{margin:12px 0;font-weight:600}small{color:#496b73;font-size:15px}.record{display:flex;justify-content:space-between;padding:16px 0;border-top:1px solid #d9e3e6}.note{padding:12px;background:#f5f0de;border-left:4px solid #937734;line-height:1.45}.foot{color:#496b73;font-size:13px;margin:0 40px}"""
            if phone:
                css += """body{background:#f9faf9;color:#202b33}.device{background:#133f4c;color:white;padding:12px 22px;font-size:14px}.device b{float:right}.pane{padding:30px 23px}.tab{border-radius:18px;padding:7px 13px;background:#e5eeed;color:#245148;font-size:13px;display:inline-block}.call{padding:18px 3px;border-bottom:1px solid #d5dddd;display:flex;gap:12px;align-items:center}.call strong{color:#873d37}.icon{font-size:18px;background:#f3e4e3;padding:10px;border-radius:24px}.call small{display:block;font-size:13px;margin-top:3px}.time{margin-left:auto;font-size:16px}.bottom{margin-top:52px;color:#49727a;border-top:1px solid #d5dddd;padding-top:15px}"""
                body = (
                    """<div class="device">07:28 <b>LTE &nbsp; 82 %</b></div><div class="pane"><small>Telefon</small><h1>Anrufliste</h1><span class="tab">Entgangen</span><p>Donnerstag, 16. Juli 2026</p>"""
                    + "".join(
                        '<div class="call"><span class="icon">×</span><div><strong>Unbekannt</strong><small>Nummer unterdrückt</small></div><span class="time">'
                        + t
                        + "</span></div>"
                        for t in ["07:24", "07:17", "07:11"]
                    )
                    + """<div class="bottom">Anrufe &nbsp; · &nbsp; Kontakte</div></div>"""
                )
            else:
                body = """<div class="bar">Schulbüro &nbsp; / &nbsp; Essen <b>Nachrichteneingang</b></div><div class="panel"><small>Freitag, 3. Juli 2026 · 09:08</small><h1>Abholung am Montag</h1><p>Mitteilung des Sekretariats an Derya Aydin</p><div class="record"><span>Betroffene Kinder</span><b>Leila und Emir Aydin</b></div><div class="record"><span>Schriftliche gemeinsame Abholregel</span><b>Keine hinterlegt</b></div><div class="record"><span>Rückmeldung erbeten</span><b>Montag, 6. Juli · 10:00 Uhr</b></div><div class="note">Bitte lassen Sie uns nur die Personen und den vereinbarten Übergabeweg mitteilen. Für die Nachrichten zwischen Erwachsenen verwenden wir die Elternpostfächer.</div></div><div class="foot">Elternpostfach · Gelesen 03.07.2026, 09:16</div>"""
            page.set_content(
                '<!doctype html><html lang="de"><meta charset="utf-8"><style>'
                + css
                + "</style>"
                + body
                + "</html>"
            )
            page.screenshot(path=path)
            page.close()
        browser.close()


def essen(g, n):
    doc = g / "02_Abholblatt.docx"
    picture = g / "03_Schulportal.png"
    letter(
        doc,
        "Derya Aydin",
        "Elternunterlagen",
        "Was ich der Schule für Montag mitteilen kann",
        "03.07.2026",
        "Leila und Emir · Rückfrage Sekretariat",
        "21656A",
        "Für meine Anwältin Ayla Yilmaz · eigener Stand, Freitagvormittag",
        [
            "Frau Behrendt hat nachgefragt, wer die Kinder am Montag nach der Betreuung abholt. Ich habe am Telefon gesagt, dass ich das selbst machen möchte. Eine von uns beiden unterschriebene Regelung habe ich nicht. In der Schule soll niemand mit den Kindern aushandeln, wer gehen darf.",
            "#1   Was bislang besprochen wurde",
            [
                ["Vorgang", "Mein Kenntnisstand", "Was bei mir fehlt"],
                [
                    "Samstag, 4. Juli",
                    "Im Hilfeplan vom 27. Juni ist eine begleitete Übergabe über das Familienzentrum Süd vorgesehen.",
                    "Verbindliche Bestätigung, wer am Termin die Übergabe übernimmt.",
                ],
                [
                    "Montag, 6. Juli",
                    "Cem hat nach Nachricht des Sekretariats Emirs Abholung angekündigt. Ich habe für beide Kinder angefragt.",
                    "Bestätigung von Cem oder eine gerichtliche Regelung zur Abholung.",
                ],
                [
                    "Kontakt zur Schule",
                    "Leila möchte über ihr Tablet keine Elternnachrichten weitergeben. Ich bin mit einem eigenen Elternpostfach erreichbar.",
                    "Wer das zweite Elternpostfach überwacht, weiß ich nicht.",
                ],
            ],
            "#2   Wo wir gerade wohnen",
            "Seit dem 19. Juni wohnen die Kinder vorläufig mit mir bei meiner Schwester. Die Namen der Ansprechpartnerinnen in den Schul- und Kanzleiunterlagen sind nicht einheitlich. Bitte lassen Sie mich zuerst die Abholberechtigten selbst bestätigen. Meine Schwester hat heute keine unterschriebene Vollmacht von uns beiden.",
            "Meine Idee ist ein verlässlicher Übergabeort. Eine Entscheidung über einen dauerhaften Lebensmittelpunkt oder einen Schulwechsel haben Cem und ich nicht getroffen. Die geplante Reise zum Geburtstag meiner Mutter ist bislang nicht gebucht.",
            "Derya Aydin",
        ],
    )
    mail(
        g / "01_Derya_an_Kanzlei.eml",
        "Fri, 3 Jul 2026 10:12:00 +0200",
        "Derya Aydin <derya@elternpost.example>",
        "RAin Ayla Yilmaz <yilmaz@familienbuero.example>",
        "Montag an der Schule – welche Nachricht kann ich heute freigeben?",
        """Guten Morgen Frau Yilmaz,

Leila hat vor dem Unterricht gefragt: „Muss ich Emir sagen, wer kommt?“ Das will ich ihr abnehmen. Im Elternpostfach steht Montag, zehn Uhr. Können wir der Schule heute schon eine kurze Antwort für beide Kinder schicken? Das Abholblatt und den Ausschnitt aus meinem Elternpostfach hänge ich an.

Cem möchte Emir nach der Betreuung abholen. Zugleich steht für Samstag die Übergabe am Familienzentrum im Plan. Ob dort tatsächlich eine Fachkraft Zeit hat, ist mir noch nicht bestätigt worden. Ich will, dass die Kinder ihren Vater sehen und die Erwachsenen eine ruhige Lösung finden. An der Schule möchte ich ihm nach dem Abend im Flur nicht überraschend begegnen. Eine gerichtliche Entscheidung habe ich bislang nicht in der Hand.

Bitte sagen Sie mir auch, was Sie für einen Eilantrag und für die Frage brauchen, wie lange wir bei meiner Schwester bleiben können. Medizinische Unterlagen sollen nicht an das Sekretariat gehen. Ich genehmige noch keinen Versand in meinem Namen.

Viele Grüße
Derya""",
        [doc, picture],
    )
    mail(
        n / "04_Wohnangebot_und_Rueckfrage.eml",
        "Thu, 9 Jul 2026 18:21:00 +0200",
        "Derya Aydin <derya@elternpost.example>",
        "RAin Ayla Yilmaz <yilmaz@familienbuero.example>",
        "WG: Wohnungsangebot – was bedeutet die Annahme für Leila und Emir?",
        """Guten Abend Frau Yilmaz,

die Hausverwaltung schreibt mir heute, dass ich bis Mittwoch, den 15. Juli, Interesse an einer Wohnung in Gelsenkirchen bestätigen kann. Es ist keine Reservierungsgebühr fällig. Meine Schwester kann uns im August nicht mehr so lange beherbergen. Ich habe weder einen Mietvertrag unterschrieben noch die Kinder umgemeldet. Montag reden wir ohnehin bei Gericht. Ist das automatisch mitentschieden, wenn über die Wohnung oder die Übergaben gesprochen wird?

Ich könnte die Kinder in Essen zur Schule lassen. Eine verlässliche Fahrzeit nach der Betreuung habe ich noch nicht ausprobiert. Über den Vorschlag habe ich mit Cem noch nicht gesprochen. Eine verlässliche Verständigung über die Anwälte wäre mir lieber als eine Nachricht in der Familiengruppe. Bitte sagen Sie mir, welche Angaben zu Schule, Weg und Kontakten fehlen und welche Entscheidung wir getrennt vorbereiten müssten. Der Wunsch, das Wohnungsangebot zu prüfen, ist meiner.

Derya Aydin

Weitergeleitete Nachricht · Hausverwaltung Westufer · 09.07.2026, 16:40
Frau Aydin, nach Ihrer Besichtigung können wir Ihnen die Dreizimmerwohnung grundsätzlich ab dem 1. August anbieten. Eine formlose Interessensbekundung bis 15. Juli genügt für unsere weitere Auswahl. Ein Mietverhältnis kommt erst mit beiderseitiger Unterschrift zustande.""",
    )
    kursstart(
        g,
        "Aydin in Essen · Wer darf die Kinder abholen?",
        "Öffnen Sie 01_Derya_an_Kanzlei.eml und die beiden Anlagen 02 und 03. Für die erste Runde reichen diese drei Stücke. In der Bestandsakte folgen der Hilfeplan vom 27. Juni, die anwaltliche Gegendarstellung und die gerichtliche Zwischennachricht vom 8. Juli.",
        fallprompt(
            g,
            "Derya Aydin wohnt mit Leila und Emir vorläufig bei ihrer Schwester. Cem kündigt an, Emir am Montag von der Schule abzuholen. Derya möchte beide Kinder abholen. Eine beiderseits unterschriebene Abholregel kennt sie nicht.",
            "Formuliere für Derya eine neutrale Rückmeldung ans Sekretariat und zwei Fragen, die ihre Anwältin vor einer verbindlichen Abholregel klären muss. Berücksichtige die Sicherheit der Übergabe.",
            "Ich vertrete Derya. Erstelle für Montag eine höchstens sechszeilige Antwort an das Sekretariat und ein separates Blatt für die Akte. Ordne jeder Tatsachenbehauptung Quelle, Datum und Vorbehalt zu. Welche Regel ist vereinbart, was ist nur gewünscht, welche Unterlage muss ich vor Versand sehen? Trenne Gewaltschutz, Umgang, Herausgabe von Informationen und Aufenthalt der Kinder. Gib weder die Wohnanschrift noch Gesundheitsdaten weiter.",
        ),
        "Öffnen Sie erst jetzt 04_Wohnangebot_und_Rueckfrage.eml.",
        fallprompt(
            g,
            "Derya Aydin lebt mit Leila und Emir vorläufig bei ihrer Schwester. Sie kann bis 15. Juli Interesse an einer Wohnung in Gelsenkirchen bekunden. Ein Mietvertrag ist noch nicht unterschrieben. Am 13. Juli steht eine Anhörung zu den Eilsachen an.",
            "Trenne die Wohnentscheidung der Mutter vom Lebensmittelpunkt und Schulweg der Kinder. Ordne die beiden Termine und formuliere drei Fragen für das Gespräch mit Derya.",
            "Prüfe, welche Gegenstände die Ladung und die Eilverfahren umfassen und was das Wohnangebot tatsächlich bindet. Entwirf eine kurze Handlungsnotiz zur Zustimmung oder gegebenenfalls erforderlichen gerichtlichen Entscheidung.",
        ),
        "Vor einer Abholregel sind Sorgelage, Einverständnis, tatsächliche Schutzanordnung und Kindeswohl zu prüfen. Der gerichtliche Anhörungstermin liefert noch keinen Beschluss.",
    )
    return [doc]


def kiel(g, n):
    x = g / "02_Foerde_Abgleich.xlsx"
    d = n / "03_Zahlungsavis.docx"
    b = book()
    b.properties.creator = "Förde Familienrecht"
    sheet(
        b,
        "Kalender",
        "Henning · Juni 2026 / Stand 18. Juli",
        "Vaternächte je Herkunft. Aussagen beziehen sich teils auf beide Kinder zusammen. Ein Nachmittag ist keine Nacht.",
        ["Fundstelle", "Bezugsgröße", "Wert", "Einheit", "Abgleich"],
        [
            [
                "Chat Rieke, 30.06., 21:15",
                "beide Kinder, nach Erinnerung",
                9,
                "Nächte",
                "Kein Einzeldatum zugeordnet.",
            ],
            [
                "Chat Malte, 30.06., 21:31",
                "beide Kinder, nach Erinnerung",
                12,
                "Nächte",
                "Nachmittage zusätzlich genannt.",
            ],
            [
                "Alte Arbeitsdatei, Betreuung / Juni",
                "Haushaltszählung",
                14,
                "Nächte",
                "Keine Trennung zwischen Nora und Jasper.",
            ],
            [
                "Übergabeprotokoll 05.07. / Juni",
                "Vater laut Zwischenabgleich",
                11,
                "Nächte",
                "Zusätzlich 18 Mutter, 1 streitig; 7 Nachmittage gesondert.",
            ],
            [
                "12.06., Übergabeprotokoll",
                "Nora / Jasper getrennt",
                "offen",
                "Einzelfall",
                "Abends Übergabe behauptet; keine Bestätigung im Chat.",
            ],
        ],
        [35, 34, 13, 15, 57],
        "1E5969",
    )
    s = sheet(
        b,
        "Praxis",
        "Einkommen aus der Physiotherapiepraxis",
        "Arbeitsstand aus Aufstellung Hansen & Reimer, 01.07.2026. Werte in Euro; Nachweisqualität separat würdigen.",
        ["Periode", "Umsatz", "Gewinn", "Privatentnahme", "bezeichnete Grundlage"],
        [
            [
                "2023",
                684200,
                148600,
                52800,
                "Aufstellung der Steuerkanzlei; EÜR nachgereicht laut Gegenseite.",
            ],
            [
                "2024",
                731500,
                162900,
                57600,
                "Aufstellung; Jahresabschluss von Gegenseite noch angekündigt.",
            ],
            [
                "2025",
                758100,
                154400,
                61200,
                "Aufstellung; Abschlussunterlagen nach Schreiben 16.07. unvollständig.",
            ],
            [
                "Jahresmittel 2023–25",
                "=AVERAGE(B5:B7)",
                "=AVERAGE(C5:C7)",
                "=AVERAGE(D5:D7)",
                "Unbereinigt. Kein Monatsnetto des Unterhaltspflichtigen.",
            ],
            [
                "Januar–Juni 2026",
                348600,
                61800,
                24600,
                "Vorläufige Halbjahreszahlen; kein viertes volles Jahr.",
            ],
        ],
        [28, 21, 21, 23, 69],
        "1E5969",
    )
    for row in s.iter_rows(min_row=5, min_col=2, max_col=4):
        for c in row:
            c.number_format = MONEY
    s = sheet(
        b,
        "Zahlungen",
        "Zahlungen / Quellenabgleich",
        "Unvereinbare Einträge nebeneinander. Keine automatische Verrechnung von Barunterhalt und direkten Auslagen.",
        ["Vorgang", "Quelle 1", "EUR 1", "Quelle 2", "EUR 2", "Differenz 1–2", "Beleganforderung"],
        [
            [
                "Laufender Unterhalt Juni",
                "Rieke / CSV",
                420,
                "Kanzleichronik 06.07.",
                520,
                "=C5-E5",
                "Valuta und Buchungstext im Kontoauszug prüfen.",
            ],
            [
                "Klassenfahrt Juli",
                "Anzahlung fällig",
                180,
                "im Chat am 14.07. bestätigt",
                90,
                "=C6-E6",
                "Noras Anzahlung laut Elternchat; widersprechende Kindzuordnung in Erstmail.",
            ],
            [
                "Kieferorthopädie",
                "Plan / Eigenanteil",
                1240,
                "Kassenerstattung",
                None,
                None,
                "Kasse und Höhe offen; Differenz erst nach Erstattungsbescheid.",
            ],
        ],
        [27, 27, 15, 29, 15, 18, 52],
        "1E5969",
    )
    for i in range(5, 8):
        for j in [3, 5, 6]:
            s.cell(i, j).number_format = MONEY
    savebook(b, x)
    mail(
        g / "01_Rieke_Kalenderabgleich.eml",
        "Sat, 18 Jul 2026 10:26:00 +0200",
        "Rieke Henning <rieke@foerdepost.example>",
        "Kanzlei Förde Familienrecht <akte@foerdefamilie.example>",
        "Juni: vier verschiedene Kalenderzahlen und die Praxisunterlagen",
        """Liebe Frau Rechtsanwältin,

Nora ist zwölf, Jasper acht. Wenn Nora nach der Musikschule bei Malte bleibt, ist Jasper manchmal längst bei mir. Deshalb möchte ich ungern unterschreiben, dass beide im Juni gleich oft dort waren. Ich hatte im Chat neun Übernachtungen genannt. Malte schrieb zwölf. In der Bürotabelle stehen vierzehn. In dem Abgleich vom 5. Juli finde ich elf beim Vater, die übrigen Tage bei mir und einen offenen Tag. Bei den Nachmittagen hat Malte wirklich geholfen.

Sie hatten uns gebeten, die verschiedenen Listen nicht übereinanderzuschreiben. Ich schicke Ihnen die Vergleichsdatei zurück. Welche Termine sollen wir für jedes Kind einzeln mit einer Nachricht oder Abholbestätigung belegen? Am Anfang der Woche haben wir die Zahlungen offenbar mit den Kinderkosten vermischt. Für die Reise will ich den Kontoauszug noch einmal ordentlich herausnehmen.

Den Jahresgewinn von Maltes Praxis kann ich aus den drei Zeilen nicht in einen Zahlbetrag übersetzen. Was können wir mit den vorliegenden Zahlen schon ausrechnen, und welche Steuer-, Vorsorge- und Kreditunterlagen fehlen Ihnen? Bitte schreiben Sie mir eine kurze Liste für das Gespräch. Ein Zahlungsschreiben an Malte möchte ich vorher sehen.

Viele Grüße
Rieke""",
        [x],
    )
    letter(
        d,
        "Fördebank · Kundenpostfach",
        "Kontoinformation",
        "Zwei Buchungen aus dem Umsatzabruf",
        "20.07.2026",
        "Export der Kontoinhaberin · Auszug 7/26",
        "204F72",
        "Von Rieke Henning bereitgestellte Auswahl. Die übrigen privaten Umsätze sind ausgeblendet.",
        [
            [
                ["Wertstellung", "Auftraggeber", "Verwendungszweck", "Gutschrift"],
                ["01.06.2026", "Malte Henning", "Laufend Juni Kinder", "420,00 EUR"],
                ["14.07.2026", "Malte Henning", "Nora / Klassenfahrt Anzahlung", "90,00 EUR"],
            ],
            "Die Kontoinhaberin hat für diesen Auszug zwei bereits gebuchte Gutschriften ausgewählt. Die vollständige Kontonummer und weitere Umsätze sind in dieser Ansicht nicht enthalten.",
            "#Vermerk der Kontoinhaberin · 20. Juli, 09:15 Uhr",
            "Die Juni-Zahlung auf diesem Konto ist die Gutschrift von 420 Euro. Ich kann aus diesem Blatt nicht ausschließen, dass Malte Rechnungen direkt bezahlt hat. Die 90 Euro waren sein Anteil an Noras Anzahlung. In meiner ersten E-Mail hatte ich Jasper genannt; für ihn liegt mir zu dieser Fahrt keine Zahlungsaufforderung vor.",
            "Das Geld für die Behandlung beim Kieferorthopäden steht nicht auf diesem Auszug. Die Nachricht der Krankenkasse zur Erstattung fehlt weiterhin. Bitte die beiden Zahlungen in der Besprechung getrennt zeigen.",
            "Rieke Henning",
        ],
    )
    kursstart(
        g,
        "Henning in Kiel · Elf, zwölf oder vierzehn Nächte?",
        "Laden Sie die E-Mail 01 und deren Arbeitsmappe 02. Das erste Tabellenblatt hält die widersprechenden Stimmen zum Juni offen. Die beiden anderen Blätter enthalten die Praxis- und Zahlungswerte samt Fundstellen.",
        fallprompt(
            g,
            "Rieke und Malte Henning streiten über die Betreuung von Nora und Jasper. Für Juni 2026 stehen neun, zwölf oder vierzehn Nächte beim Vater im Raum. Malte erzielt Einkommen aus einer Physiotherapiepraxis.",
            "Baue ein kleines Kalenderraster mit einer Zeile je Kind und Nacht. Zeige anhand eines streitigen Tages, wie die Gruppe einen bloßen Plan von einer tatsächlichen Übernachtung unterscheiden könnte. Welche zwei Angaben fehlen vor einer Unterhaltsrechnung?",
            "Erstelle eine Excel-Arbeitskopie mit einem Blatt je Kind und dokumentiere, welche Nacht oder Abholung noch keinen Beleg hat. Rechne das Jahresmittel aus den drei vollen Praxisjahren nach, halte Privatentnahmen, Gewinn und Zahlung getrennt. Nenne die Unterlagen, die für ein bereinigtes Nettoeinkommen fehlen. Gib zwei Varianten für den weiteren Prüfweg und kennzeichne, an welchen Stellen überhaupt noch kein Zahlbetrag bestimmbar ist.",
        ),
        "Öffnen Sie 03_Zahlungsavis.",
        fallprompt(
            g,
            "Rieke und Malte Henning streiten über Betreuungsumfang und Zahlungen für Nora und Jasper. Ein Auszug nennt für Juni 420 Euro laufenden Unterhalt und für Juli weitere 90 Euro für Noras Klassenfahrt. Die Eltern zählen die Übernachtungen weiter unterschiedlich.",
            "Erfasse beide Zahlungen nach Kind, Zweck und Monat. Nenne eine Frage zum Betreuungsumfang und eine zum Einkommen, die das Zahlungsavis offenlässt.",
            "Berichtige die Zahlungszeilen anhand der Buchungstexte. Zeige, welche Kalenderangaben weiter streitig sind. Entwirf ein sachliches Auskunftsschreiben zu den noch fehlenden Einkommensbelegen.",
        ),
        "Betreuungsverantwortung, Belegqualität, Einkommensbereinigung und Behandlung einzelner Kinderkosten beurteilt die bearbeitende Person. Eine monatliche Unterhaltsquote lässt sich aus einer einzigen Zahl der Nächte nicht ablesen.",
    )
    return [x, d]


def hannover(g, n):
    d = g / "02_Ereignisblatt.docx"
    picture = g / "03_Anrufliste.png"
    letter(
        d,
        "Clara Wienholt",
        "Unterlagen für Rechtsanwältin Hagedorn",
        "Zwei Einträge für das Gespräch am Freitag",
        "17.07.2026",
        "CW · persönliches Ereignisblatt",
        "754752",
        "Aktenzeichen der Kanzleiakte: AG Hannover 612 F 1180/26 · StA Hannover 312 Js 5020/26",
        [
            "Ich habe die zwei Tage auseinandergeschrieben. Mir ist wichtig, dass mein Arbeitgeber und meine Schwester nicht in Schreiben mit unnötigen Adressangaben auftauchen.",
            "#1   Mittwoch, 15. Juli",
            "Gegen 21:40 Uhr habe ich an dem abgestellten Fahrzeug bei meiner Schwester einen gefalteten Zettel gesehen. Auf ihm stand „ICH WARTE“. Ich habe nicht beobachtet, wer ihn hingelegt hat. Das Original habe ich am selben Abend bei der Polizei abgegeben. Der Beamte sprach von einem Zusatz zu K42. Eine schriftliche Eingangsbestätigung finde ich bei mir nicht.",
            "#2   Donnerstag, 16. Juli",
            "Beim Aufstehen sah ich drei entgangene Anrufe. Auf dem Display stand dreimal „Unbekannt“. Ich habe kein Gespräch geführt und keine Stimme gehört. Die drei Einträge habe ich um 07:28 Uhr als Bild aus meiner Anrufliste gespeichert. Das Bild zeigt nur diesen Ausschnitt.",
            [
                ["Eigene Wahrnehmung", "Wo der Beleg ist", "Offene Zuordnung"],
                [
                    "Zettel am Fahrzeug gefunden",
                    "Original bei der Polizei, Foto bei mir",
                    "Person, Zeitpunkt des Ablegens und Urheber der Schrift unbekannt.",
                ],
                [
                    "Drei Einträge auf meinem Telefon",
                    "Foto der Anrufliste aus meinem Gerät",
                    "Keine angezeigte Nummer, kein Gesprächsinhalt.",
                ],
            ],
            "Ich habe Angst, dass es weitergeht. Ich will der Polizei nachliefern, was ich selbst weiß. Ich möchte nicht als sicher behaupten, dass Tobias eine bestimmte Nummer benutzt hat. Meine geänderten Schichten sind bis Ende August vereinbart.",
            "Clara Wienholt",
        ],
    )
    mail(
        g / "01_Wienholt_an_Hagedorn.eml",
        "Fri, 17 Jul 2026 13:02:00 +0200",
        "Clara Wienholt <cw@briefpost.example>",
        "RAin Nora Hagedorn <hagedorn@anwaltsbuero.example>",
        "Nach dem Telefonat: zwei Tage, ein Schriftstück und drei Anrufe",
        """Liebe Frau Hagedorn,

hier sind mein Blatt und der Bildausschnitt. Sie hatten vorhin gefragt, ob ich jemanden gehört oder gesehen habe. Bei den Anrufen ist das mit gutem Gewissen nicht zu sagen. Ich habe auch niemanden beim Ablegen des Zettels gesehen. Ich kenne den Namen Marion Kessler nicht. Bitte stimmen Sie mit mir ab, bevor Sie meine Schwester als Zeugin zu etwas benennen, das sie selbst gar nicht erlebt hat.

In der Gerichts-E-Mail vom 3. Juni steht das Verbot von Kontakten und der Abstand von 100 Metern zur Wohnung und zur Arbeitsstelle. Ich habe nur die Nachricht an Ihre Kanzlei gesehen. Können Sie nachsehen, wann und wie der Beschluss Tobias zugestellt wurde? Was kann heute schon sachlich an die Polizei und an das Familiengericht gehen? Was brauchen Sie für einen gesonderten Antrag?

Meine aktuelle Anschrift und die Uhrzeiten meiner Schichten sollen in dem Entwurf nicht stehen. Bei einer akuten Bedrohung rufe ich die Polizei. Bitte verdoppeln Sie die Nachrichten nicht dadurch, dass wir Tobias um eine Erklärung bitten.

Clara""",
        [d, picture],
    )
    mail(
        n / "04_Geschaeftsstelle_Zustellung.eml",
        "Fri, 24 Jul 2026 09:46:00 +0200",
        "Geschäftsstelle Familiengericht <service@familiengericht.example>",
        "RAin Nora Hagedorn <hagedorn@anwaltsbuero.example>",
        "612 F 1180/26 · Auskunft zum Zustellungsnachweis",
        """Sehr geehrte Frau Rechtsanwältin Hagedorn,

auf Ihre Bitte um Abgleich des Zustellvorgangs teilen wir nach Einsicht in die elektronische Akte mit: Die bei Gericht eingegangene Zustellungsurkunde bezeichnet Herrn Tobias Mertens als Adressaten und den Beschluss vom 3. Juni 2026 als zugestelltes Dokument. Vermerkt ist persönliche Übergabe an ihn am Donnerstag, 4. Juni 2026. Die E-Mail vom 3. Juni an Ihre Kanzlei ist als gesonderter Ausgang gespeichert.

Die Urkunde kann im Rahmen der Akteneinsicht eingesehen werden. Diese Auskunft betrifft den Zustellvorgang. Eine Entscheidung über spätere Vorfälle ist mit dieser Nachricht nicht verbunden. Bei einer Eingabe bitten wir um Angabe des familiengerichtlichen Aktenzeichens und Bezeichnung desjenigen Ausspruchs, dessen Vollstreckung begehrt wird.

Mit freundlichen Grüßen
Geschäftsstelle Familiengericht Hannover""",
    )
    kursstart(
        g,
        "Wienholt in Hannover · Schutz mit belastbaren Tatsachen begründen",
        "Lesen Sie das Mandantinnenanschreiben 01, ihr persönliches Ereignisblatt 02 und die Anrufliste 03. Ergänzen Sie den in der Fallakte vorhandenen Wortlaut der gerichtlichen Mitteilung vom 3. Juni für die genaue Reichweite der Anordnung.",
        fallprompt(
            g,
            "Clara Wienholt berichtet trotz eines gerichtlichen Kontaktverbots von einem Zettel am Auto am 15. Juli und drei anonymen Anrufen am 16. Juli. Sie sah niemanden beim Ablegen und hörte am Telefon keine Stimme.",
            "Ordne die Ereignisse für eine Mitteilung an das Familiengericht und die Staatsanwaltschaft. Formuliere zwei Sätze, die Clara aus eigener Wahrnehmung vertreten kann, und nenne die entscheidenden Beleglücken.",
            "Ich vertrete Clara. Erstelle eine zweispurige Chronologie für das Familiengericht und die Staatsanwaltschaft mit Datum, eigener Wahrnehmung, Beleg und offener Urheberschaft. Entwirf je eine knappe Mitteilung. Welche Bedeutung haben der genaue Tenor, der Zugang an den Antragsgegner, die Androhung und die Zuordnung zum Betroffenen für weitere Schritte? Verwende keine ungesicherten Identifizierungen oder privaten Aufenthaltsdaten.",
        ),
        "Öffnen Sie die Nachlieferung 04 der Geschäftsstelle.",
        fallprompt(
            g,
            "Clara Wienholt hat einen Zettel am Auto gefunden und anonyme Anrufe erhalten. Die Geschäftsstelle berichtet, dass der Verbotsbeschluss vom 3. Juni 2026 am 4. Juni Tobias Mertens persönlich übergeben wurde. Die Urheberschaft der Julivorfälle ist ungeklärt.",
            "Ergänze die Chronologie. Erkläre Clara, welche Voraussetzung durch die Zustellinformation greifbarer wird und welche Frage zu den Vorfällen offenbleibt.",
            "Gleiche Gerichtsauskunft, genauen Tenor und Julibelege ab. Benenne die noch im Verfahren anzufordernde Urkunde und formuliere die getrennten nächsten Schritte für Schutz und Strafverfahren.",
        ),
        "Die anwaltliche Bearbeitung entscheidet über Schutzmaßnahmen, getrennte Verfahrenswege, tragfähige Anträge und das sichere weitere Vorgehen. Telefonnummernanzeige und räumliche Nähe liefern für sich keinen Urhebernachweis.",
    )
    return [d]


def nuernberg(g, n):
    x = g / "02_Anrechte_und_Quellen.xlsx"
    d = n / "03_Eingangskontrolle.docx"
    b = book()
    b.properties.creator = "Söll Rödelsteiner und Partner"
    s = sheet(
        b,
        "Trägerabgleich",
        "Schäfer ./. Schäfer | Anrechte nach Auskunft",
        "Stand 21.11.2022 · Ehezeit 01.09.1987 bis 30.04.2021 · Einzelpositionen in der jeweils bezeichneten Einheit.",
        [
            "Inhaber",
            "Versorgungsträger",
            "Einheit",
            "Ehezeitanteil",
            "Vorschlag Träger / Bestand",
            "½ rechnerisch",
            "Unterlage / Klärung",
        ],
        [
            [
                "Maximilian",
                "Bayerische Ärzteversorgung",
                "EUR je Monat",
                4127.42,
                2063.71,
                "=D5/2",
                "Auskunft 17.08.2021; Kapitalwerte ergänzen die Monatsangabe.",
            ],
            [
                "Maximilian",
                "DRV Nordbayern",
                "Entgeltpunkte",
                2.1834,
                1.0917,
                "=D6/2",
                "Mail 14.07.2021; genannte Versicherungsjahre mit Ehezeit abgleichen.",
            ],
            [
                "Maximilian",
                "Allianz Riester",
                "EUR Kapital",
                18473.42,
                8736.71,
                "=D7/2",
                "Mail 19.07.2021; Abzug und vorgeschlagenen Ausgleich gesondert prüfen.",
            ],
            [
                "Maximilian",
                "Württembergische",
                "EUR Kapital",
                44831.77,
                22165.89,
                "=D8/2",
                "Mail 02.08.2021; Begründung des Abzugs und Teilungsform prüfen.",
            ],
            [
                "Leonie",
                "BayLfF Beamtenversorgung",
                "EUR je Monat",
                1850,
                925,
                "=D9/2",
                "Die Auskunft vom 22.09. bezeichnet die Teilung als intern und nennt Paragraf 16. Teilungsordnung und Gesetz abgleichen.",
            ],
            [
                "Leonie",
                "DRV Bund",
                "Entgeltpunkte",
                5.2,
                2.6,
                "=D10/2",
                "Bestandsrechnung; Versicherungsverlauf und formelle Trägerauskunft beiziehen.",
            ],
        ],
        [22, 32, 22, 19, 23, 20, 68],
        "4F4962",
    )
    for row in range(5, 11):
        for col in (4, 5, 6):
            s.cell(row, col).number_format = "0.0000" if row in [6, 10] else "#,##0.00"
    sheet(
        b,
        "Vermögen",
        "Was die Erbschaft für den Härteeinwand belegt",
        "Angaben laut OLG-Beschluss vom 14.11.2022, Abschnitt 3.1. Herkunft, Wert, Verfügbarkeit und Ertrag sind unterschiedliche Fragen.",
        ["Position", "Betrag EUR", "Bezugsgröße", "Beleg / Auswertungsgrenze"],
        [
            [
                "Drei vermietete Immobilien",
                4800000,
                "Verkehrswert laut Senat",
                "Gutachten, Lasten, Verwertbarkeit und Zeitbedarf abgleichen.",
            ],
            [
                "Depot",
                1200000,
                "angenommener Marktwert",
                "Stichtag der Bewertung und mögliche Bindungen.",
            ],
            ["Festgelder", 450000, "Bestand", "Laufzeiten und Verfügungsmöglichkeit offen."],
            [
                "Zwischensumme ausgewiesener Positionen",
                "=SUM(B5:B7)",
                "einmalige Kapitalbeträge",
                "Nur die bezifferten Einzelpositionen.",
            ],
            [
                "Reinvermögen laut Senat",
                6900000,
                "Näherungsangabe",
                "Die Einzelbeträge sind ebenfalls gerundet; ergänzende Bestandteile prüfen.",
            ],
            [
                "Betragsdifferenz",
                "=B9-B8",
                "Abgleichposition",
                "Ohne Beleg kein weiteres liquides Guthaben ansetzen.",
            ],
            [
                "Mieten",
                23300,
                "brutto je Monat",
                "Kein frei verfügbarer Monatsbetrag; Kosten, Steuern und Belastung ermitteln.",
            ],
        ],
        [41, 24, 32, 78],
        "4F4962",
    )
    for i in range(5, 12):
        b["Vermögen"].cell(i, 2).number_format = MONEY
    savebook(b, x)
    mail(
        g / "01_Leonie_an_Soell.eml",
        "Mon, 21 Nov 2022 08:52:00 +0100",
        "Leonie Schäfer <leonie@winterstein.example>",
        "RAin Helene Söll-Rödelsteiner <soell@kanzlei.example>",
        "Nach dem OLG-Beschluss: Was bleibt von meinem Versorgungsanrecht?",
        """Liebe Frau Söll-Rödelsteiner,

seit dem Telefonat am Freitag lese ich die Auskünfte noch einmal. Bei der Ärzteversorgung stehen 4.127,42 Euro und daneben 2.063,71 Euro im Monat. In derselben Tabelle gibt es Beträge in Entgeltpunkten und Kapital. Was davon ist ein Vorschlag des Trägers und was hat das Gericht jetzt tatsächlich entschieden?

Ich habe die beigefügte Übersicht mit Ihren Fundstellen wiedergefunden. Der Beschluss hält meine Immobilien offenbar für ohne weiteres nutzbar. Mieten gehen ein, aber nicht jeder Euro davon bleibt verfügbar. Beim Notartermin am 11. November letzten Jahres war mir wichtig, dass die Versorgung offenbleibt. Bitte helfen Sie mir, die Urkunde und mein geerbtes Vermögen für das Gespräch mit der Kollegin oder dem Kollegen in Karlsruhe auseinanderzuhalten.

Welche Unterlagen brauchen Sie zuerst, was muss sofort fristwahrend veranlasst werden und welche Fragen gehören zur rechtlichen Würdigung statt in eine bloße Rentensumme? Sie hatten die Zustellung des Beschlusses am 18. November genannt. Bitte sagen Sie mir auch, wer vor dem Bundesgerichtshof für mich auftreten kann.

Herzliche Grüße
Leonie Schäfer""",
        [x],
    )
    letter(
        d,
        "Söll Rödelsteiner und Partner",
        "Fristen und Rechtsmittel",
        "Rückmeldung aus Karlsruhe zur Handakte",
        "16.12.2022",
        "0918-2021/VA · 7 UF 743/22",
        "56465F",
        "An Rechtsanwältin Helene Söll-Rödelsteiner · Wiedervorlage nach Eingang der Nachricht der BGH-Kanzlei",
        [
            "Heute um 15:37 Uhr teilte das Sekretariat Ehrlinger die unten verzeichneten Übermittlungen mit. Die Beteiligtenübersicht in unserer Handakte führt Leonie Schäfer als Rechtsbeschwerdeführerin. Das OLG hat die Rechtsbeschwerde zugelassen. Die Bearbeitung vor dem Bundesgerichtshof liegt bei der dort zugelassenen Verfahrensbevollmächtigten.",
            [
                ["Bezeichnung", "Angabe der BGH-Kanzlei", "Kontrolle in unserer Akte"],
                [
                    "Einlegung",
                    "12.12.2022 per beA beim BGH",
                    "Mit Frist ab Zustellung des Beschlusses am 18.11.2022 abgleichen.",
                ],
                [
                    "Begründung",
                    "15.12.2022, 16:52 Uhr per beA",
                    "Begründung und Einlegung sind getrennt zu kontrollierende Vorgänge.",
                ],
                [
                    "Gerichtliches Zeichen",
                    "XII ZB 587/22 laut Nachricht",
                    "Fiktives Aktenzeichen dieses Vorgangs. Eine Sachentscheidung liegt uns nicht vor.",
                ],
            ],
            "Die Absenderin berichtet von automatisierten Eingangsbestätigungen und kündigt die Abschrift der Begründung mit eigener Nachricht an. Beim Öffnen der hier abgelegten Nachricht ist zu kontrollieren, welche Anhänge tatsächlich vorliegen. Fehlende Bestätigungen oder Abschriften werden bei der Korrespondenzkanzlei angefordert.",
            "Für die Mandantin genügt heute eine verständliche Nachricht zu Einlegung, Begründung und weiterem Ablauf. Ob der Ausschluss nach Paragraf 27 VersAusglG Bestand hat, bleibt offen. Eine Rentenhöhe nach Abschluss des Verfahrens wurde nicht festgesetzt.",
            "Handakte · Eingang Rechtsmittelkorrespondenz",
        ],
    )
    kursstart(
        g,
        "Schäfer in Nürnberg · Anrechte, Erbschaft und zugelassene Rechtsbeschwerde",
        "Beginnen Sie mit E-Mail 01 und der Arbeitsmappe 02. Ziehen Sie für eine zweite Sicht die Trägerauskünfte und den OLG-Beschluss vom 14. November 2022 sowie § 8 der notariellen Vereinbarung aus der Bestandsakte bei.",
        fallprompt(
            g,
            "Das OLG Nürnberg hat bei Leonie Schäfer den Versorgungsausgleich wegen grober Unbilligkeit ausgeschlossen. Der Beschluss wurde laut Mandantin am 18. November 2022 zugestellt, die Rechtsbeschwerde zugelassen. Die Trägerauskünfte verwenden Entgeltpunkte, Monatsrenten und Kapitalwerte.",
            "Entwirf zum 21. November ein Raster mit je einer Zeile pro Anrecht und eine kurze Fristennotiz. Welche Gründe des Gerichts und welche Nachweise über das geerbte Vermögen brauchst du vor der materiellen Würdigung?",
            "Ich vertrete Leonie am 21. November 2022. Baue eine Anrechtsmatrix aus Ehezeitanteil, Bezugsgröße, vorgeschlagenem Ausgleichswert, Teilungsform und Primärbeleg. Addiere keine Monatsrenten, Kapitalwerte und Entgeltpunkte. Entwirf eine Übergabe an die BGH-Anwaltschaft. Welche Gründe tragen den vollständigen Ausschluss nach § 27 VersAusglG im Beschluss, welche tragen dagegen, und welches rechtlich erhebliche Vorbringen findet in den Datensätzen bislang keinen Beleg? Trenne Tatsachen, Rechtsfehler, Zulassung und Fristen.",
        ),
        "Öffnen Sie 03_Eingangskontrolle.",
        fallprompt(
            g,
            "Das OLG Nürnberg hat im Fall Schäfer den Versorgungsausgleich ausgeschlossen und die Rechtsbeschwerde zugelassen. Zustellung war am 18. November 2022. Die BGH-Kanzlei berichtet von Einlegung am 12. Dezember und Begründung am 15. Dezember.",
            "Trenne Einlegung und Begründung in einer Fristennotiz und benenne zu beiden den erforderlichen Eingangsnachweis. Formuliere eine kurze Nachricht an Leonie über den berichteten Stand.",
            "Prüfe die Übermittlungsangaben gegen die wirklich vorliegenden Empfangsbelege. Weise offene Nachweise und die materiellen Fragen zu § 27 VersAusglG getrennt aus.",
        ),
        "Prüfen Sie Einheiten, Trägerrecht, § 27 und die Rechtsbeschwerdevoraussetzungen am einschlägigen Rechtsstand. Eine Fundstelle in einer fiktiven Gerichtsentscheidung muss unabhängig verifiziert werden.",
    )
    return [x, d]


def link_material(g, originals):
    """Verknüpft den Kurszettel mit den Originalunterlagen und dem Originalpfad."""
    f = g / "Kursstart.md"
    text = f.read_text()
    text += "\n**Unterlagen öffnen**\n\n"
    entries = sorted(p for p in g.iterdir() if p.stem[:2].isdigit() and p.suffix != ".pdf")
    entries += (
        sorted(
            p
            for p in (g.parent / "Nachlieferung").iterdir()
            if p.stem[:2].isdigit() and p.suffix != ".pdf"
        )
        + originals
    )
    for p in entries:
        rel = os.path.relpath(p, g)
        text += f"- [{p.name}]({rel})\n"
    f.write_text(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT / "testakten")
    args = ap.parse_args()
    roots = {name: args.root / slug for name, slug in CASES.items()}
    with tempfile.TemporaryDirectory(prefix="fam-kinder-") as t:
        temp = Path(t)
        for path in roots.values():
            (path / "Grundakte").mkdir(parents=True, exist_ok=True)
            (path / "Nachlieferung").mkdir(exist_ok=True)
        screenshots(
            [
                (roots["Essen"] / "Grundakte/03_Schulportal.png", "portal"),
                (roots["Hannover"] / "Grundakte/03_Anrufliste.png", "telefon"),
            ]
        )
        files = []
        old = {
            "Essen": [
                "10b_jugendamt_vorlaeufiger_hilfeplan_2026-06-27.docx",
                "04_gegenseite_standpunkt.docx",
                "12_amtsgericht_zwischennachricht_2026-07-08.docx",
            ],
            "Kiel": [
                "07_betreuungskalender_uebergabeprotokoll.docx",
                "06_einkommen_und_mehrbedarf.docx",
                "11_chatverlauf_eltern_juni_juli.txt",
            ],
            "Hannover": [
                "eml/03_familiengericht_kontaktverbot_2026-06-03.eml",
                "13_telefonvermerk_mandantin_2026-07-17.docx",
                "eml/05_sta_zwischennachricht_plattformdaten_2026-07-22.eml",
            ],
            "Nürnberg": [
                "docx/OLG_Nuernberg_Beschluss_14_11_2022.docx",
                "docx/Notarielle_Vereinbarung_11_11_2021.docx",
                "pdfs/Auskunft_BVZ_Bayer_Aerzteversorgung_17_08_2021.pdf",
                "pdfs/Auskunft_BayLfF_Beamtenversorgung_22_09_2021.pdf",
                "emails/2022-12-16_ehrlinger_einlegung_bgh_aktenzeichen.eml",
            ],
        }
        for name, fn in [
            ("Essen", essen),
            ("Kiel", kiel),
            ("Hannover", hannover),
            ("Nürnberg", nuernberg),
        ]:
            g, n = roots[name] / "Grundakte", roots[name] / "Nachlieferung"
            files += fn(g, n)
            link_material(g, [roots[name] / p for p in old[name]])
        pdfs(files, temp)


if __name__ == "__main__":
    main()
