"""Erzeugt die Kursunterlagen zu Krammer, Bergmann, Neumann und Trüffelberch."""
import io
import sys
from datetime import datetime
from email.message import EmailMessage
from email.policy import SMTP
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from xml.sax.saxutils import escape
import re

from kurseingabe import NOTICE_MARKDOWN, fallprompt

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from testakte_office_pdf import render_office_batch

CASES = ROOT / "testakten"
PASSAU = CASES / "familienrecht-zugewinn-kryptowerte-ferienwohnung-passau"
POTSDAM = CASES / "zugewinnausgleich-familie-bergmann-potsdam"
NAUHEIM = CASES / "familienrecht-unterhalt-zugewinn-bad-nauheim"
HANNOVER = CASES / "scheidungsdrama"
MONEY = '#,##0.00 "€";[Red]-#,##0.00 "€";0.00 "€"'
FIXED = datetime(2026, 1, 1, 12)


def office(path, document):
    """Fixiert Bearbeitungsdaten und Archiv-Zeitstempel für identische Wiederholungsbauten."""
    data = io.BytesIO()
    document.save(data)
    with ZipFile(data) as source, ZipFile(path, "w", ZIP_DEFLATED) as target:
        for member in source.namelist():
            value = source.read(member)
            if member == "docProps/core.xml":
                value = re.sub(rb"(<dcterms:(?:modified|created)[^>]*>)[^<]+", rb"\g<1>2026-01-01T12:00:00Z", value)
            target.writestr(ZipInfo(member, (2026, 1, 1, 12, 0, 0)), value, ZIP_DEFLATED)


def email_file(path, sender, to, when, subject, body):
    msg = EmailMessage(policy=SMTP)
    msg["From"], msg["To"], msg["Date"], msg["Subject"] = sender, to, when, subject
    token = path.parent.parent.name + "." + path.stem.lower()
    msg["Message-ID"] = f"<{token}@kursakte.example>"
    msg.set_content(body.strip() + "\n")
    path.write_bytes(msg.as_bytes())


def course(folder, title, files, challenge, next_step, follow_up):
    notice = (
        "> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.\n"
        ">\n> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.\n\n"
    )
    first = notice if ".pdf)" in files else ""
    second = notice if ".pdf)" in next_step else ""
    (folder / "Kursstart.md").write_text(
        f"# {title}\n\n{NOTICE_MARKDOWN}\n\n**Erster Prompt zum Kopieren**\n\n{challenge}\n\n"
        f"{first}**Belege aus der Kursmappe.** {files}\n\n"
        f"{second}**Nachlieferung.** {next_step}\n\n{NOTICE_MARKDOWN}\n\n**Folgeprompt zum Kopieren**\n\n{follow_up}\n",
        encoding="utf-8",
    )


def letter(path, name, department, color, reference, recipient, day, title, blocks, signature):
    ink = colors.HexColor(color)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=23*mm, rightMargin=23*mm,
                            topMargin=42*mm, bottomMargin=24*mm, title=title, author=name)
    def layout(c, document):
        w, h = A4
        c.setFillColor(ink)
        c.rect(0, h-11, w, 11, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 20)
        c.drawString(23*mm, h-58, name)
        c.setFont("Helvetica", 9)
        c.drawString(23*mm, h-75, department)
        c.setStrokeColor(colors.HexColor("#B5C0C3"))
        c.line(23*mm, h-90, w-23*mm, h-90)
        c.line(23*mm, 42, w-23*mm, 42)
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.HexColor("#485761"))
        c.drawString(23*mm, 29, reference)
        c.drawRightString(w-23*mm, 29, f"{day}   /   {document.page}")
    def para(text, size=10.5, bold=False, hue="#26343B", right=False):
        return Paragraph(escape(text).replace("\n","<br/>"), ParagraphStyle(
            "body", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
            leading=size*1.34, spaceAfter=9, textColor=colors.HexColor(hue),
            alignment=TA_RIGHT if right else 0, allowOrphans=0, allowWidows=0))
    story = [para(recipient), para(day, 9, right=True), para(title, 16, True, color)]
    for block in blocks:
        if isinstance(block, list):
            cells = [[para(str(cell), 9, n == 0, "#FFFFFF" if n == 0 else "#24323B")
                      for cell in row] for n, row in enumerate(block)]
            table = Table(cells, colWidths=[doc.width * ratio for ratio in (0.42, 0.58)], repeatRows=1)
            table.setStyle(TableStyle([
                ("VALIGN",(0,0),(-1,-1),"TOP"),("BACKGROUND",(0,0),(-1,0),ink),
                ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#EFF3F2"),colors.white]),
                ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),1)]))
            story.extend([table, Spacer(1,9)])
        else:
            story.append(para(block))
    story.append(para(signature))
    doc.build(story,onFirstPage=layout,onLaterPages=layout,
              canvasmaker=lambda *args, **kwargs: Canvas(*args, **{**kwargs, "invariant":1}))


def sheet(book, name, title, note, headers, rows, widths, currency=()):
    ws = book.create_sheet(name)
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1,start_column=1,end_row=1,end_column=len(headers))
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri",size=16,color="FFFFFF",bold=True)
    ws["A1"].fill = PatternFill("solid",fgColor="163E48")
    ws.row_dimensions[1].height = 30
    ws.merge_cells(start_row=2,start_column=1,end_row=2,end_column=len(headers))
    ws["A2"] = note
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[2].height = 38
    ws.append(headers)
    for c in ws[3]:
        c.fill = PatternFill("solid",fgColor="256975")
        c.font = Font(name="Calibri",bold=True,color="FFFFFF")
    for row in rows:
        ws.append(row)
        r = ws.max_row
        ws.row_dimensions[r].height = 40
        for cell in ws[r]:
            cell.alignment = Alignment(wrap_text=True,vertical="center")
            if r % 2 == 0:
                cell.fill = PatternFill("solid",fgColor="EDF4F5")
            cell.font = Font(name="Calibri", color="006354" if cell.data_type == "f" else "173743",size=11)
            if cell.column in currency:
                cell.number_format = MONEY
    for n,width in enumerate(widths,1):
        ws.column_dimensions[get_column_letter(n)].width=width
    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}{ws.max_row}"
    ws.freeze_panes = "B4"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.print_title_rows = "1:3"
    return ws


def workbook():
    book=Workbook()
    book.remove(book.active)
    book.properties.creator="Kanzlei · Sachbearbeitung"
    book.properties.created = book.properties.modified = FIXED
    return book


def screenshot(path):
    img = Image.new("RGB", (1200,760), "#EEF3F7")
    draw = ImageDraw.Draw(img)
    def font(size, bold=False):
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf",size)
    def label(x,y,text,size=22,fill="#223846",bold=False):
        draw.text((x,y),text,font=font(size,bold),fill=fill)
    draw.rectangle((0,0,1200,88),fill="#132E3E")
    draw.ellipse((39,23,78,62),fill="#79DABB")
    label(48,23,"N",22,"#153B44",True)
    label(95,23,"Nordstern Digital",30,"white",True)
    label(929,31,"Kundenkonto  •  4190",19,"#C6D8DF")
    label(57,119,"Vermögen    /    Historische Ansicht",19,"#526F7D")
    label(54,163,"Bestand zum Tagesende",39,"#162F3E",True)
    label(56,227,"20. Dezember 2025, 23:59 MEZ",23,"#425B69")
    draw.rounded_rectangle((53,291,1147,560),radius=18,fill="white",outline="#CEDAE0",width=2)
    label(83,314,"HANDELSKONTO",18,"#52737D",True)
    draw.line((83,365,1118,365),fill="#C7D6DC",width=2)
    label(86,385,"Bitcoin",26,bold=True); label(854,385,"1,610000 BTC",25)
    draw.line((83,443,1118,443),fill="#D4DEE2",width=2)
    label(86,468,"Ether",26,bold=True); label(855,468,"31,6000 ETH",25)
    label(56,603,"Ansicht für Konto ND-884190  •  Währungseinheiten des Handelskontos",20)
    label(56,650,"Auszug erstellt am 02.07.2026 um 09:41 MESZ (Ortszeit Berlin)",17,"#536D7B")
    img.save(path)


def passau():
    g,n=PASSAU/"Grundakte",PASSAU/"Nachlieferung"
    screenshot(g/"02_Plattformbild.png")
    email_file(g/"01_Mail_Krammer.eml","Dr. Milena Krammer <milena@krammer.example>","Kanzlei Donau Familienrecht <mandat@donau-familienrecht.example>","Thu, 2 Jul 2026 11:32:00 +0200","Konto 4190 – was kommt tatsächlich in unsere Liste?","""Guten Morgen Herr Auer,

Sebastians Anwalt hat mir heute den Ausdruck aus seinem Handelskonto zur Weitergabe an Sie freigegeben. Das ist ein anderer Beleg als die drei namenlosen Bilder auf dem Familienrechner. Der Ausdruck zeigt den Dezember. Im Februar sehe ich davon nur einen Teil wieder. Sebastian sagt, er habe etwas für sich selbst umgebucht. Ich möchte ihm im Schreiben nichts Falsches unterstellen.

Im Ordner liegt die Arbeitsmappe Ihrer Mitarbeiterin. Ich habe 2018 von meiner Mutter 95.000 Euro erhalten, und 2022 habe ich 80.000 Euro auf das Notaranderkonto gezahlt. Beide Beträge tauchen in meinen alten Notizen als „Erbe“ auf. Beim Ferienappartement gehört uns je die Hälfte. Bitte sagen Sie mir, auf welchen Tag ich die Bank- und Börsenunterlagen bestellen soll und welche meiner Zahlen Sie als belegt verwenden. Für den offenen Teil brauche ich einen konkreten Entwurf an die Gegenseite. Ich habe keine Zugangsdaten zu Sebastians Konten.

Herzliche Grüße
Milena Krammer""")
    wb=workbook()
    sheet(wb,"Stichtagsinventar","Krammer · Erfassung nach Person und Stichtag",
          "Arbeitsbestand, Stand 2. Juli. Wertfelder ohne belegte Grundlage bleiben leer. Grün gesetzte Ergebnisse rechnen nur die jeweilige Zeile. Keine Gesamtausgleichsrechnung.",
          ["Person","Zeitpunkt / Zweck","Position","Wert gesamt EUR","Anteil","Ansatz EUR","Beleg / Prüfstatus"],
          [["Milena","01.06.2018 · Erwerb","Erbschaft der Mutter",95000,1,'=IF(COUNT(D4:E4)=2,D4*E4,"")',"Erklärung 03 Abs. 1; Erbschein, Zahlbeleg und Nachlassschulden anfordern. Eigener Erwerbsstichtag."],
           ["Milena","15.04.2022 · Verwendung","Kaufpreisanteil aus Einzelkonto",80000,None,None,"UR 322/2022 und Erklärung 03. Zahlungsweg, keine zweite Erbschaft."],
           ["Milena","12.02.2026 · Endvermögen","Ferienwohnung Bodenmais",638000,.5,'=IF(COUNT(D6:E6)=2,D6*E6,"")',"Maklerkurzbewertung BW-2026-184, vorläufiger Arbeitswert; Stichtagstauglichkeit prüfen."],
           ["Sebastian","12.02.2026 · Endvermögen","Ferienwohnung Bodenmais",638000,.5,'=IF(COUNT(D7:E7)=2,D7*E7,"")',"Notarvertrag, hälftiges Eigentum. Wertspanne 610.000–667.000 EUR."],
           ["beide","12.02.2026 · Kreditsaldo","Wohnungsdarlehen gesamt",-274911.62,None,None,"08 Bankbestätigung. Internen Ausgleich und Tilgungsabrede ermitteln; Haftung und Quote gesondert prüfen."],
           ["Sebastian","12.02.2026 · Endvermögen","Börse und externe Ziele",None,None,None,"Siehe Blatt Digitalwerte. Keine Summierung über Zeitpunkte oder unbestätigte Fremdadressen."],
           ["Milena","12.02.2026 · Endvermögen","Zahnarztpraxis",None,None,None,"Bewertungspaket 10: Forderungen, Verbindlichkeiten, Inhaberlohn und Bewertungsumfang offen."],
           ["beide","19.02.2026 · Nachlauf","Sondertilgung aus Depot",74000,None,None,"Nach Zustellung. Wertstellung und Mittelweg prüfen; kein weiterer Abzug am 12. Februar."]],
          [16,27,34,21,12,22,76],currency=(4,6))
    for c in ("E4","E6","E7"):wb["Stichtagsinventar"][c].number_format="0%"
    sheet(wb,"Digitalwerte","Kundenkonto ND-884190 · Bestandsabgleich",
          "Nur Beträge zum passenden Zeitpunkt bewerten. Bei späterem Nachweis Betrag und EUR-Kurs als neue Zeile eintragen und die tatsächliche Herkunft bezeichnen. Eigentransfer und wirtschaftliche Berechtigung getrennt prüfen.",
          ["Datum / Zeit","Asset / Teilbestand","Menge","EUR je Einheit","Indikationswert EUR","Beleg / offene Zuordnung"],
          [["20.12.2025 · 23:59","BTC · Handelskonto",1.61,None,None,"Bild 02 und Auskunft 07. Trennungsdatum, anderer Zeitpunkt als die Zustellung."],
           ["20.12.2025 · 23:59","ETH · Handelskonto",31.6,None,None,"Bild 02. Handelsbestand zu diesem Zeitpunkt."],
           ["22.12.2025","BTC · externe Auszahlung",.75,None,None,"Auskunft 07. Zielinhaber und späterer Bestand offen."],
           ["27.12.2025","ETH · externe Auszahlung",12,None,None,"Auskunft 07. Zielinhaber und Bestand am 12. Februar offen."],
           ["29.12.2025","BTC · Umbuchung",.4,None,None,"Auskunft 07 nennt internes Sicherungsdepot. Bestand dort zum 12. Februar gesondert anfordern."],
           ["12.02.2026 · 23:59","BTC · Handelskonto",.46,68420,'=IF(COUNT(C9:D9)=2,C9*D9,"")',"Plattformauskunft 07 zum ausgewiesenen Konto. Börsenpreis, Tagesendwert."],
           ["12.02.2026 · 23:59","BTC · Sicherungsdepot",None,68420,'=IF(COUNT(C10:D10)=2,C10*D10,"")',"Stichtagsnachweis und Abgrenzung zum Handelskonto fehlen in der Grundakte."],
           ["12.02.2026 · 23:59","ETH · Handelskonto",None,3140,'=IF(COUNT(C11:D11)=2,C11*D11,"")',"Bestand am Zustellungstag fehlt. Keine Fortschreibung allein aus den Dezemberbuchungen."]],
          [23,34,14,17,24,73],currency=(4,5))
    office(g/"03_Stichtagsverzeichnis.xlsx",wb)
    letter(n/"04_Plattformabgleich.pdf","Nordstern Digital Exchange","KUNDENSERVICE DEUTSCHLAND   /   ARCHIVAUSKÜNFTE","#164D58","ND-884190 · Archiv / 07-221","Herrn Sebastian Krammer\nWeiterleitung an die Bevollmächtigten auf Ihren Auftrag","7. Juli 2026","Auszug aus den Teilkonten zum 12. Februar",
           ["Sehr geehrter Herr Krammer, Sie haben uns um Erläuterung der Umbuchung vom 29. Dezember gebeten. Wir haben dazu zusätzlich das Nebenbuch des Sicherungsdepots abgerufen. Die in unserer Auskunft vom 1. Juli bezeichneten 0,46 BTC stammen aus dem Handelskonto.",
            [["Teilbuch / Datenstand","BTC am 12.02.2026, 23:59 MEZ"],["Handelskonto · handelbar","0,460000 BTC"],["Sicherungsdepot · gesonderte Verwahrung","0,400000 BTC"]],
            "Der Zugang im Sicherungsdepot wurde am 29. Dezember 2025 gegen das Handelskonto gebucht. Bis zum angefragten Stichtag gab es dort keine weitere Buchung. Beide Teilbücher führen wir auf Ihren Namen. Der Wert von 68.420 Euro je BTC ist der in der Erstauskunft genannte Plattformkurs.",
            "Bei der Auszahlung von 0,75 BTC am 22. Dezember und von 12 ETH am 27. Dezember enden unsere Buchungsdaten am Ausgang der Plattform. Die wirtschaftlich berechtigte Person der externen Ziele lässt sich aus unserem System nicht bestimmen. Die Auskunft umfasst keine Bestätigung für die weitere Verwahrung dieser Beträge."],"Mit freundlichen Grüßen\nJana Söllner · Archivservice")
    course(g,"Passau · Wem gehört der Bestand?","Öffnen Sie [Milenas Auftrag](01_Mail_Krammer.eml), das [Plattformbild](02_Plattformbild.png) und das [Stichtagsverzeichnis](03_Stichtagsverzeichnis.xlsx). Das Bild stammt aus dem Handelskonto zum Trennungsdatum. Zum Nachschlagen dienen die [Erklärung zum Erbe](../03_sachverhalt_aus_mandantensicht.docx) und die [erste Plattformauskunft](../07_wallet_boersen_transaktionsauskunft.docx).",
           fallprompt(
               g,
               "Milena Krammer berichtet von 9.500 Euro, die an einen Zahlungsdienst überwiesen wurden, und einem Bildschirmfoto von Sebastians Kryptokonto. Er erklärt den Rückgang seines Börsenbestands mit einer Umbuchung. Beiden gehört je die Hälfte einer finanzierten Ferienwohnung.",
               "Entwirf drei Zeilen für ein Vermögensverzeichnis. Ordne Überweisung, behauptete Umbuchung und Wohnung den Ehegatten und noch benötigten Stichtagen zu. Was würde einen Bestand in Bitcoin belegen?",
               "Erstelle aus diesen Unterlagen ein Stichtagsverzeichnis für beide Ehegatten. Unterscheide Erwerb, Verwendung, rechtliches Eigentum und bewertbaren Endbestand. Welche Aussagen sind über die Bitcoin des Ehemanns belegt, für welche gibt es zwei plausible Erklärungen? Gib Zellbezug, Datenstand, Beleg und offene Rückfrage an. Entwirf ein Auskunftsschreiben für die anwaltliche Prüfung.",
           ),
           "Lesen Sie die [Plattformantwort vom 7. Juli](../Nachlieferung/04_Plattformabgleich.pdf).",
           fallprompt(
               g,
               "Milena Krammer prüft Sebastians Kryptovermögen zum 12. Februar 2026. Die Plattform nennt zum selben Stichtag 0,46 BTC im Handelskonto und 0,40 BTC im Sicherungsdepot, jeweils auf seinen Namen. Der Kurs beträgt 68.420 Euro je BTC. Der Inhaber externer Ziele ist offen.",
               "Rechne den Wert der beiden ausgewiesenen Teilbestände nach. Erkläre Milena, welche Frage zu den externen Auszahlungen weiterhin offen ist.",
               "Führe das Stichtagsverzeichnis fort. Gib die alte und neue Belegung der betroffenen Zellen an. Weise für sichere und offene Positionen jeweils die belegte Grundlage aus.",
           ))


def potsdam():
    g,n=POTSDAM/"Grundakte",POTSDAM/"Nachlieferung"
    email_file(g/"01_Mail_Bergmann.eml","Mara Bergmann <mara@bergmann.example>","Dr. Lukas Feldkamp <kanzlei@feldkamp.example>","Tue, 15 Sep 2026 09:18:00 +0200","Wittbrietzen – zweimal Schulden in Jonas’ Zettel?","""Guten Morgen Herr Dr. Feldkamp,

Jonas hat mir gestern noch einmal erklärt, warum sein Vater ihm „eigentlich nur das Stück Land“ hinterlassen habe. In den Papieren stehen aber ein Guthaben, ein Kredit und noch seine Überweisung aus dem März. Ich würde gern verstehen, ob er damit zweimal denselben Kredit abzieht. Er hat mir das Bankblatt zur Weitergabe mitgegeben.

Das Grundstück gibt es heute noch. Jonas sagt, es sei inzwischen fast Bauland. Mir reicht für den nächsten Brief zu wissen, welche Beträge wir sicher zuordnen können und welchen wir widersprechen sollten. Wir haben am 1. April 2025 schon nicht mehr zusammengewohnt. Der gelbe Umschlag mit meinem Scheidungsantrag kam laut Gericht später. Bitte schreiben Sie die drei Daten nebeneinander. Ich möchte vermeiden, dass die Einschätzung von heute auf den Tod seines Vaters zurückgerechnet wird.

Freundliche Grüße
Mara Bergmann""")
    letter(g/"02_Nachlassbewegungen.pdf","Havelbogen Bank eG","NACHLASSSERVICE   /   ARCHIV POTSDAM","#234E68","HB-N-19-083 · Kontorecherche","Herrn Jonas Bergmann\nFeuerbachstraße 9 · 14471 Potsdam","14. September 2026","Nachweis der beiden Buchungsseiten",
        ["Sehr geehrter Herr Bergmann, auf Ihre Bitte haben wir die Ablösung des Darlehens GD-2012-118 erneut nach Auftraggeber und Herkunft aufgeschlüsselt. Stichtag des Nachlassbestands war der 12. Februar 2019. Die beiden folgenden Zuführungen sind erst am 25. März 2019 wertgestellt worden.",
         [["Tag und Buchungsart","Betrag und Bezug"],["12.02.2019 · Nachlasskonto 5903","4.200,00 EUR Habensaldo des Erblassers"],["12.02.2019 · Darlehen GD-2012-118","8.500,00 EUR ausstehende Darlehensvaluta"],["25.03.2019 · interne Verrechnung","4.200,00 EUR aus Konto 5903 auf GD-2012-118"],["25.03.2019 · Überweisung","4.300,00 EUR aus Ihrem Privatkonto 4402 auf GD-2012-118"]],
         "Nach den beiden Eingängen betrug die Restvaluta null Euro. Der erste Zahlungsteil wurde nicht über Ihr Privatkonto geleitet. Gebühren oder zusätzliche Kredite wurden nicht in die Ablösung einbezogen. Das Grundstück und eine Bestattungsrechnung waren weder Gegenstand der Kontobuchungen noch der Bewertung durch die Bank."],
        "Freundliche Grüße aus Potsdam\nEike Sander · Kontenservice")
    wb=workbook()
    sheet(wb,"Erwerb 2019","Bergmann · Eingangsblatt Nachlass Horst Bergmann",
        "Belegaufnahme zum Todestag. Nominale Arbeitswerte. Die Einbeziehung einer Position, eine Indexreihe und das vollständige Anfangsvermögen sind gesondert zu prüfen.",
        ["Datum","Position","Betrag EUR","Quelle","Bearbeitungsfrage"],
        [["12.02.2019","Flurstück 118/7",31000,"Maklereinschätzung LW-19-118 vom 12.04.2019","Lastenfreie Bewertung ohne Bauzusage. Verkehrswert bei Erwerb?"],
         ["12.02.2019","Nachlasskonto 5903",4200,"02_Nachlassbewegungen.pdf","Guthaben am Todestag eindeutig?"],
         ["12.02.2019","Nachlassdarlehen GD-2012-118",-8500,"02_Nachlassbewegungen.pdf","Die Ablösung auf zwei Buchungsseiten zusätzlich prüfen."],
         ["28.02.2019","Bestattung Horst Bergmann",-4820,"Rechnung B-190228-17, bezahlt am 08.03.","Rechtliche Zurechnung als Nachlassverbindlichkeit prüfen."],
         ["","Zwischenstand vor Kosten",'=IF(COUNT(C4:C6)=3,SUM(C4:C6),"")',"Addition C4:C6","Nur nominaler Nettoerwerb dieser erfassten Positionen."],
         ["","Variante mit Bestattung",'=IF(COUNT(C4:C7)=4,SUM(C4:C7),"")',"Addition C4:C7","Keine Indexierung und keine Abschlusssumme für beide Ehegatten."]],
        [20,40,22,58,64],currency=(3,))
    sheet(wb,"Verlauf","Grundstück und Geldfluss · Zeitachse",
        "Saldospiegel und Buchungen in getrennten Zeilen. Zur Fortschreibung nur Werte zum passenden Bewertungszeitpunkt ergänzen.",
        ["Datum","Vorgang","Betrag EUR","Zuordnung","Offene Frage / Beleg"],
        [["25.03.2019","Kreditablösung aus Nachlassguthaben",4200,"Verwendung des geerbten Guthabens","02_Nachlassbewegungen.pdf / identischer Kredit"],
         ["25.03.2019","Kreditablösung von Jonas’ Privatkonto",4300,"Restzahlung des Darlehens","Privatkonto_Jonas_Archiv_2019.pdf"],
         ["01.04.2025","Grundstück bei Trennung",None,"kein eigener Schätzwert eingetragen","Trennungsbestand gesondert von der Zustellung erfassen."],
         ["08.07.2026","Grundstück bei Zustellung",None,"Wertangabe auf Stichtag prüfen","Spätere Besichtigung und damaliger planungsrechtlicher Zustand?"],
         ["08.07.2026","Privatkonto 4402",27345.64,"Jonas, Kontrollposition","Saldenbestaetigung_2026-07-08.pdf. Keine Fortschreibung des Nachlasskontos."]],
        [20,45,22,51,77],currency=(3,))
    office(g/"03_Nachlassinventar.xlsx",wb)
    letter(n/"04_Grundstuecksantwort.pdf","Landwert Märkische Zauche","SABINE LINDAU   /   GRUNDSTÜCKSBEWERTUNG","#66543A","LW-26-118 · Rückfrage zum Bewertungsstichtag","Herrn Jonas Bergmann\nFeuerbachstraße 9 · 14471 Potsdam","17. September 2026","Wittbrietzen, Flur 3 · Zuordnung unserer Wertangaben",
           ["Sehr geehrter Herr Bergmann, Sie fragen, ob die Feststellungen bei unserer Besichtigung im August einem Wert im Februar 2019 oder im Juli 2026 zuzuordnen sind. Es handelt sich um zwei unterschiedliche Aufträge.",
            [["Auftrag / Bewertungsbezug","Indikation"],["LW-19-118 · 12. Februar 2019","31.000 EUR für das Grundstück, lastenfrei bewertet"],["LW-26-118 · 8. Juli 2026","50.000 EUR als stichtagsbezogene Indikation; Spanne nach der Besichtigung im August 47.000 bis 53.000 EUR"]],
            "Die Differenz ist eine Veränderung der Bodenwertindikation. Wir haben weder Ihren damaligen Eigenanteil bei der Kreditablösung vom Grundstückswert abgezogen noch einen Kreditbetrag in den heutigen Wert eingerechnet. Die Unterlagen geben keine verbindliche schriftliche Auskunft zur Bebaubarkeit her. Soll Bauland angesetzt werden, benötigen wir die hierfür am jeweiligen Datum bestehende Grundlage.",
            "Für die Bandbreite sprachen die erschwerte Zufahrt und die ungeklärte Erschließung. Einen erzielten Kaufpreis können wir nicht bestätigen. Das Grundstück wurde nach Ihren Angaben nicht verkauft."],"Mit freundlichen Grüßen\nSabine Lindau · Grundstücksbewertung")
    course(g,"Potsdam · Was hat Jonas von seinem Vater erhalten?",
           "Laden Sie [Maras E-Mail](01_Mail_Bergmann.eml), die [Bankauskunft](02_Nachlassbewegungen.pdf) und das [Excel-Inventar](03_Nachlassinventar.xlsx). Für Rückfragen liegen [Erbschein](../aktenstuecke/13_erbschein_archivabschrift_2019-03-07.docx), [Bestattungsrechnung](../belege/Bestattung_Horst_2019.pdf) und [Zustellung](../aktenstuecke/03_zustellungsmitteilung_2026-07-13.docx) vor.",
           fallprompt(
               g,
               "Jonas Bergmann erbte 2019 ein Grundstück, 4.200 Euro Kontoguthaben und ein mit 8.500 Euro valutierendes Darlehen. Er löste das Darlehen später aus dem Guthaben und 4.300 Euro eigenem Geld ab. Mara fragt nach der Auswirkung auf den Zugewinn.",
               "Zeige die zwei Zeitpunkte in einer kleinen Tabelle. Was wäre doppelt erfasst, wenn der Kredit am Todestag und die volle Ablösung am Zahlungstag abgezogen würden? Benenne die fehlenden Werte für eine Bezifferung.",
               "Rekonstruiere den nominalen Erwerb am Todestag in einer Excel-Tabelle. Zeige die Variante mit und ohne die noch rechtlich zuzuordnenden Bestattungskosten. Trenne Kreditbestand und Ablösezahlungen. Welche Angaben zu Stichtag, Wertentwicklung und Index fehlen für die Zugewinnrechnung? Führe jede Zahl auf ihren Beleg zurück.",
           ),
           "Öffnen Sie die [Antwort zur Grundstücksbewertung](../Nachlieferung/04_Grundstuecksantwort.pdf).",
           fallprompt(
               g,
               "Jonas Bergmann hat ein Grundstück geerbt. Für den Todestag am 12. Februar 2019 nennt die Bewerterin 31.000 Euro. Zum 8. Juli 2026 schätzt sie es auf 50.000 Euro, bei einer Spanne von 47.000 bis 53.000 Euro. Zur Bebaubarkeit fehlt eine verbindliche Auskunft.",
               "Ordne die Werte für Mara dem jeweiligen Stichtag zu. Zeige die nominale Wertdifferenz und erkläre, was für Indexierung und Bewertung des privilegierten Erwerbs noch fehlt.",
               "Verknüpfe die Werte mit Bewertungsunterlage, Nachlasskonto und Darlehensnachweis. Aktualisiere das Inventar und schreibe Mara drei Sätze zu Bandbreite und offenem Nachweis.",
           ))


def nauheim():
    g,n=NAUHEIM/"Grundakte",NAUHEIM/"Nachlieferung"
    email_file(g/"01_Mail_Neumann.eml","Dr. Elena Neumann <elena@neumann.example>","Katharina Feldmann <post@kanzlei-feldmann.example>","Mon, 29 Jun 2026 07:54:00 +0200","Paulas Förderung – soll ich alles vorstrecken?","""Guten Morgen Frau Feldmann,

die Zahlen zum Lernzentrum habe ich Ihnen am Sonntag abgegeben. Anbei der Beleg zu Paulas Paket. Wenn sie nach den ersten Terminen in die schulische Förderung wechseln kann, brauche ich nicht unbedingt alle Einzelstunden. Martin will sich erst festlegen, wenn klar ist, wer sonst zahlt. Bis dahin könnte ich die Diagnostik vorstrecken. Soll ich ihm schon die Hälfte des ganzen Betrags in Rechnung stellen?

Die Mitteilung über Martins Jahresbonus nennt 18.600 Euro brutto. In den Unterlagen zum März kann ich nicht erkennen, welcher Nettobetrag bei ihm blieb. Martin sagt außerdem, er hätte mit dem Verkauf aus dem Depot nur seine Steuern bezahlt. Den Zielkontoauszug für die 42.000 Euro habe ich nicht. Ich möchte nicht, dass das im nächsten Brief zu einem Einkommen neben dem Bonus wird. Können Sie mir die drei Fragen für die Besprechung auseinanderhalten?

Viele Grüße
Elena Neumann""")
    letter(g/"02_Lernfoerderung.pdf","Lernzentrum Wetterau","INDIVIDUELLE LERNBEGLEITUNG   /   BAD NAUHEIM","#5B456F","LW-26-188 · Paula Neumann","Frau Dr. Elena Neumann\nBad Nauheim","28. Juni 2026","Mathematikförderung · Auftrags- und Betragsübersicht",
           ["Guten Tag Frau Dr. Neumann, zum Rechnungsbeleg für Paula erhalten Sie die vereinbarte Aufstellung. Die Diagnostik ist für den 1. Juli vorgesehen. Die ersten Fördertermine planen wir für den 8. und 15. Juli. Weitere Termine stimmen wir nach dem Auswertungsgespräch ab.",
            [["Leistung","Betrag"],["1 Eingangsdiagnostik","84,00 EUR einmalig"],["12 Einheiten Einzelförderung","12 × 58,00 EUR = 696,00 EUR"],["Auftragsrahmen","780,00 EUR einschließlich Diagnostik"]],
            "Das Feld für geleistete Zahlungen ist bei Erstellung leer. Über eine Kostenübernahme durch Schule, Förderverein oder Dritte liegt uns keine Zusage vor. Eine Liste der besuchten Einheiten stellen wir nach Abschluss des jeweiligen Monats bereit. Sie erhalten getrennte Buchungsnachweise für die eingegangenen Zahlungen.",
            "Wenn sich der Förderumfang nach den ersten Stunden ändert, bitten wir um eine Nachricht vor der nächsten Terminvereinbarung. Für Stunden nach einem Wechsel in das schulische Angebot rechnen wir nur ausdrücklich vereinbarte Einzeltermine ab."],"Herzliche Grüße\nSina März · Kursverwaltung")
    letter(n/"03_Abrechnungsmitteilung.pdf","Lernzentrum Wetterau","KURSVERWALTUNG   /   ABRECHNUNGEN","#5B456F","LW-26-188 · Abschlussvermerk bis 31.07.","Frau Dr. Elena Neumann\nBad Nauheim","3. August 2026","Paulas Teilnahme und Zahlungseingänge im Juli",
           ["Guten Tag Frau Dr. Neumann, Sie baten um den Stand, weil für das kommende Schulhalbjahr ein Gruppenangebot im Gespräch ist. Die weitere Einzelbegleitung ruht auf Ihren Wunsch. Für August ist noch kein Termin gebucht.",
            [["Leistung bzw. Zahlung","Buchungsstand 31. Juli"],["Diagnostik am 01.07.","84,00 EUR, durchgeführt"],["Einzeltermine am 08.07. und 15.07.","2 × 58,00 EUR = 116,00 EUR, beide besucht"],["Zahlung Elena Neumann am 02.07.","84,00 EUR, Verwendungszweck Diagnostik"],["Zuschuss Förderverein am 28.07.","58,00 EUR, zweckgebunden für eine Einzelstunde"],["Offen bei uns","58,00 EUR"]],
            "Das Gespräch am 22. Juli war eine kurze telefonische Rückmeldung an Sie und wurde nicht berechnet. Für die zehn zunächst vorgesehenen weiteren Einheiten besteht nach unserer Absprache derzeit keine Zahlungsverpflichtung. Die Schule hat uns keine verbindliche Übernahme der Förderung bestätigt.",
            "Aus unserer Buchführung geht nicht hervor, wie Sie die bereits aufgebrachten oder noch offenen Beträge innerhalb Ihrer Familie verteilen."],"Mit freundlichen Grüßen\nSina März · Kursverwaltung")
    course(g,"Bad Nauheim · Kindesbedarf, Bonus und Depotverkauf","Beginnen Sie mit [Elenas E-Mail](01_Mail_Neumann.eml) und dem [Auftragsbeleg des Lernzentrums](02_Lernfoerderung.pdf). Für die Gegenprobe stehen die [Kostenliste der Kinder](../csv/kinder_mehrbedarf_2026.csv) und der [Posteingangsvermerk](../99_nachtrag_depot_bonus_kindesmehrbedarf.docx) bereit.",
           fallprompt(
               g,
               "Elena Neumann möchte von Martin die Hälfte von 780 Euro für Paulas Lernförderung. Der Auftragsrahmen umfasst 84 Euro Diagnostik und zwölf Stunden zu je 58 Euro. Ob alle stattfinden, ist offen. Daneben streiten die Eltern über Martins Bonus und einen Depotverkauf.",
               "Zeige, welcher Betrag verabredet ist und welche Ausgaben oder Erstattungen erst geklärt werden müssen. Formuliere Elena zwei Fragen zur Kostenbeteiligung.",
               "Lege getrennte Arbeitsblätter zu Paulas Förderung, zum Jahresbonus des Vaters und zum Depotverkauf an. Erfasse Soll, Ist, Zahlungsdatum, Quelle und offene Anforderung. Was muss vor einer Quote, einer Unterhaltsberechnung oder einem Vorwurf zur Vermögensverwendung geklärt werden? Entwirf dazu eine kurze Antwort an Elena.",
           ),
           "Öffnen Sie die [Abrechnungsmitteilung für Juli](../Nachlieferung/03_Abrechnungsmitteilung.pdf).",
           fallprompt(
               g,
               "Für Paula Neumann waren 780 Euro Lernförderung eingeplant. Tatsächlich fanden die Diagnostik zu 84 Euro und zwei Stunden zu je 58 Euro statt. Elena zahlte 84 Euro, der Förderverein weitere 58 Euro.",
               "Ermittle den Leistungswert, den ungedeckten Familienaufwand und die noch offene Rechnung. Erkläre, welche dieser Zahlen für die interne Kostenteilung überhaupt in Betracht kommt.",
               "Gleiche jeden Betrag mit der Juliabrechnung ab, dokumentiere den Zahlungsweg und aktualisiere die Tabelle. Begründe gesondert, wovon Martins Anteil am Bedarf abhängt.",
           ))


def settlement(path):
    doc = Document()
    doc.core_properties.title = "Vereinbarung zur Trennung und zu den Folgen der Scheidung"
    doc.core_properties.author = "Franz Trüffelberch"
    doc.core_properties.subject = "Trüffelberch · Verhandlungsfassung, 1. Oktober 2025"
    s=doc.sections[0]
    s.page_width,s.page_height = Cm(21),Cm(29.7)
    s.top_margin,s.bottom_margin,s.left_margin,s.right_margin=Cm(3.3),Cm(2.5),Cm(2.45),Cm(2.45)
    s.header_distance,s.footer_distance=Cm(.85),Cm(1.05)
    for name,size in [("Normal",11),("Title",24),("Heading 1",17),("Heading 2",13)]:
        style=doc.styles[name]
        style.font.name="Liberation Serif"
        style.font.size=Pt(size)
        style.font.color.rgb=RGBColor.from_string("242827" if name=="Normal" else "603E36")
        style.paragraph_format.space_after=Pt(6)
        style.paragraph_format.line_spacing=1.12
    hdr=s.header.paragraphs[0]
    h=hdr.add_run("F. TRÜFFELBERCH    /    HANNOVER")
    h.bold=True;h.font.name="Liberation Sans";h.font.color.rgb=RGBColor.from_string("744C43");h.font.size=Pt(10)
    hdr.add_run("\nVerhandlungsunterlage   ·   01.10.2025").font.size=Pt(8)
    borders=OxmlElement("w:pBdr");line=OxmlElement("w:bottom")
    for attr,value in [("val","single"),("color","C5ABA2"),("sz","8"),("space","6")]:line.set(qn("w:"+attr),value)
    borders.append(line);hdr._p.get_or_add_pPr().append(borders)
    foot=s.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    foot.add_run("Trüffelberch   ·   Gesprächsfassung   /   Blatt ").font.size=Pt(9)
    fld=OxmlElement("w:fldSimple");fld.set(qn("w:instr"),"PAGE");foot._p.append(fld)
    def section(title,*paras):
        doc.add_heading(title,level=2)
        for p in paras:doc.add_paragraph(p)
    doc.add_heading("Vereinbarung zur Trennung und zu den Folgen der Scheidung",0)
    doc.add_paragraph("Gesprächsfassung zur Unterzeichnung · Hannover, 1. Oktober 2025")
    doc.add_paragraph("Zwischen Hanna Trüffelberch, geborene Ürgelheim, und Franz Trüffelberch. Die Eheleute sind seit dem 12. August 2008 verheiratet. Seit dem 14. November 2024 führen sie getrennte Haushalte. Die gemeinsamen Kinder Mara, Jonas und Lina leben überwiegend bei Hanna im bisherigen Familienhaus.")
    section("1   Zweck und Überbrückung",
            "Die Eheleute wünschen eine verlässliche Regelung bis zur Scheidung und für die Zeit danach. Hanna soll mit den Kindern im Haus bleiben können. Franz benötigt Planungssicherheit für die Finanzierung seiner Werkstatt. Die Parteien behandeln die folgenden Bestimmungen als einheitliche, abschließende Gesamtverständigung.",
            "Bis zum Ende des Schulhalbjahres trägt Hanna die laufenden Kosten des Familienhauses. Die Kinder behalten ihre eigenen Zimmer. Franz erhält seine Werkzeuge, den Schreibtisch aus dem Dachgeschoss und nach Absprache seine privaten Ordner. Die Abholung soll an einem schulfreien Vormittag erfolgen.")
    section("2   Haushaltszahlungen bis zur Scheidung",
            "Vom Monat der Unterzeichnung an trägt jeder den eigenen Lebensunterhalt selbst. Beide verzichten endgültig auf Trennungsunterhalt für die noch verbleibende Trennungszeit, auch wenn einer seine Arbeitszeit wegen der Betreuung verkürzen muss. Frühere Haushaltsüberweisungen gelten als vollständig abgerechnet.")
    doc.add_page_break()
    doc.add_heading("Haus, Darlehen und Betriebe",1)
    section("3   Familienhaus in Hannover-Linden",
            "Hanna übernimmt den Anteil von Franz an dem im Grundbuch von Linden, Blatt 7741, verzeichneten Familienhaus Lindener Hofstraße 47. Für die Verrechnung setzen die Eheleute 920.000 Euro an. Sie legen den Darlehensstand vom 14. September 2025 von 281.340,18 Euro zugrunde. Der Betrag von 12.000 Euro, den die Architekturpartnerschaft am 23. September als Sondertilgung angewiesen hat, mindert den Anteil von Franz an der Ausgleichszahlung in voller Höhe.",
            "Mit beiderseitiger Unterschrift geht das Alleineigentum auf Hanna über. Hanna übernimmt die Darlehensverbindlichkeit gegenüber der Volksbank Hannover-Land eG. Franz ist ab dem Tag der Unterschrift gegenüber der Bank aus jeder persönlichen Haftung entlassen. Die Beteiligten übersenden der Bank eine Abschrift und beantragen die Berichtigung des Grundbuchs.",
            "Zur Abgeltung aller Ansprüche aus dem Haus zahlt Hanna einmalig 260.000 Euro binnen acht Wochen. Die Zahlung ist auch dann fällig, wenn der Grundbuchvollzug oder eine Anschlussfinanzierung noch ausstehen. Für Reparaturen und Rücklagen kommt ab Unterzeichnung Hanna allein auf.")
    section("4   Unternehmen und Wertausgleich",
            "Hanna behält ihre Beteiligung an der Architekturpartnerschaft, Franz seine Holzwerkstatt samt Maschinen und laufenden Aufträgen. Die gegenseitigen Auskünfte zum Wert der Unternehmen gelten mit dem Austausch der vorläufigen Jahreszahlen als abgeschlossen. Wertzuwächse und stille Reserven werden nicht gesondert ausgeglichen.",
            "Mit Zahlung der Pauschale nach Ziffer 3 sind sämtliche Ansprüche auf Zugewinnausgleich erledigt. Die Parteien sehen von einer vollständigen Aufstellung des jeweiligen Anfangs- und Endvermögens ab.")
    doc.add_page_break()
    doc.add_heading("Unterhalt, Altersversorgung und Kinder",1)
    section("5   Unterhalt nach der Scheidung",
            "Beide verzichten wechselseitig auf jeden nachehelichen Unterhalt. Der Verzicht umfasst die Betreuung gemeinsamer Kinder sowie Krankheit und Erwerbslosigkeit. Die Regelung ist in der Hauszahlung berücksichtigt. Eine Aufteilung der Pauschale auf einzelne Unterhaltsrisiken erfolgt nicht.")
    section("6   Altersversorgung",
            "Der Versorgungsausgleich wird insgesamt ausgeschlossen. Hanna behält ihre Anrechte als Architektin. Franz behält seine gesetzlichen und privaten Anrechte. Grundlage ist die bislang vorliegende vorläufige Auskunft des Versorgungswerks. Weitere Versorgungsauskünfte werden vor der Unterzeichnung nicht eingeholt.",
            "Die Parteien werden dem Familiengericht diese unterschriebene Vereinbarung einreichen und auf die Durchführung des Versorgungsausgleichs verzichten.")
    section("7   Aufenthalt, Betreuung und Kinderkosten",
            "Ab dem ersten Montag nach Unterzeichnung wechseln die Kinder wochenweise zwischen beiden Haushalten. Die Übergabe erfolgt montags nach Schulschluss an der Schule. Bei schulfreien Montagen erfolgt sie um 10 Uhr am Familienhaus. Diese Regelung entscheidet den Aufenthalt verbindlich bis zur Volljährigkeit auch bei einem späteren Wohnortwechsel.",
            "Jeder Elternteil trägt die Kosten seiner Betreuungswoche. Hanna verzichtet im Namen der Kinder auf jeden darüber hinausgehenden künftigen Barunterhalt. Damit sind auch Klassenfahrten, Brillen und Förderunterricht für die Zukunft abgegolten. Eine Anpassung an die tatsächlichen Betreuungszeiten oder Einkommen erfolgt nicht.",
            "Beide Eltern informieren einander bei Erkrankung der Kinder am selben Tag. Schulunterlagen und Gesundheitskarten werden am Wechseltag mitgegeben. Bei einer beruflich bedingten Verspätung verständigt der betroffene Elternteil den anderen, bevor er die Kinder abholt.")
    doc.add_page_break()
    doc.add_heading("Abwicklung und Unterzeichnung",1)
    section("8   Abwicklung",
            "Hanna informiert die Bank binnen einer Woche über diese Vereinbarung. Franz bereitet die Übergabe der Hausunterlagen vor und reicht vorhandene Versicherungsnachweise nach. Die Parteien stimmen bis zum 30. November einen Termin zur Abholung von Werkzeug und persönlichen Sachen ab. Auf ein gemeinsames Gespräch mit einer beratenden Stelle können sie sich gesondert verständigen.")
    section("9   Abschluss",
            "Die Parteien halten die Gesamtregelung mit beiderseitiger Unterzeichnung für verbindlich. Eine notarielle Bestätigung kann später nachgeholt werden. Sie soll weder Voraussetzung für die Wirksamkeit der getroffenen Regelung noch für die Fälligkeit der Hauszahlung sein. Änderungen bedürfen der Schriftform.",
            "Sollte eine Bestimmung nicht durchführbar sein, gelten die übrigen Abreden einschließlich der Pauschalzahlung unverändert fort. Zusagen Dritter ergeben sich aus gesonderten Erklärungen. Jede Partei erhält eine von beiden unterzeichnete Ausfertigung.")
    doc.add_paragraph("Hannover, den __________________")
    doc.add_paragraph("\n____________________________        ____________________________\nHanna Trüffelberch                                       Franz Trüffelberch")
    office(path,doc)
    result=render_office_batch([path])
    if path not in result:
        raise RuntimeError("LibreOffice-Druckfassung des Vertrags konnte nicht erzeugt werden.")
    path.with_suffix(".pdf").write_bytes(result[path])


def hannover():
    g,n=HANNOVER/"Grundakte",HANNOVER/"Nachlieferung"
    email_file(g/"01_Mail_Trueffelberch.eml","Hanna Trüffelberch <hanna@trueffelberch.example>","Dr. Friederike Pohl-Krauss <kanzlei@pohl-krauss.example>","Thu, 2 Oct 2025 08:14:00 +0200","Franz hat den Ordner mit dem Hausvertrag vor die Tür gestellt","""Liebe Frau Dr. Pohl-Krauss,

Franz will am Montag beim Abholen der Kinder mit mir unterschreiben. Den Entwurf hat er selbst aus seinen Notizen zusammengestellt. Beim Haus schwebt ihm eine einzige Summe vor. Ich brauche schon jetzt die Sicherheit, dass die Kinder hierbleiben können. Die Wochen im Wechsel haben wir aber bisher gar nicht ausprobiert. Und dann dieser Satz, ich solle für alle drei auf Unterhalt verzichten. Können Sie mir sagen, worauf ich mich damit einlasse und welche Teile sich überhaupt sinnvoll trennen lassen?

Die Zahl von 920.000 Euro stammt aus dem Papier mit unserer Anschrift. Auf dem Deckblatt steht im Auftrag aber eine Frau Wagenknecht. Auch bei der Versorgungsauskunft sehe ich ihren Namen. Ich habe keine Erklärung dafür. Die Bank dagegen hat eindeutig an Franz und mich geschrieben. Eine unterschriebene Entlassung aus dem Darlehen ist mir nicht bekannt. Die Architekturpartnerschaft hat zuletzt 12.000 Euro überwiesen. Anne will wissen, wie das mit unserem Büro verrechnet wird.

Bitte bereiten Sie mir für Freitag ein kurzes Gesprächspapier und konkrete Ersatzformulierungen vor. Eigene Exemplare mit Unterschriften gibt es bisher nicht. Franz’ Anwalt ist nicht mein Anwalt.

Hanna""")
    settlement(g/"02_Scheidungsfolgenvereinbarung_Entwurf.docx")
    letter(n/"03_Bankantwort.pdf","Volksbank Hannover-Land eG","BAUFINANZIERUNG   /   BESTANDSKUNDEN","#244B66","Baufi 44-7719 / Sa · Darlehen 77201488","Hanna und Franz Trüffelberch\nLindener Hofstraße 47 · Hannover","6. Oktober 2025","Ihre Anfrage zur Übernahme der Finanzierung",
           ["Sehr geehrte Frau Trüffelberch, sehr geehrter Herr Trüffelberch, vielen Dank für die übersandte Gesprächsfassung. Nach Prüfung der Akte besteht für beide Darlehensnehmer die persönliche Haftung fort. Eine Schuldhaftentlassung haben wir weder erklärt noch zugesagt.",
            [["Aktenstand","Einzelangabe"],["Darlehensvaluta am 14.09.2025","281.340,18 EUR laut unserer Auskunft vom 25. September"],["Sondertilgung","12.000,00 EUR angewiesen am 23. September; Wertstellung 30. September"],["Grundschuld","420.000,00 EUR eingetragener Sicherungsbetrag"]],
            "Sie können eine Prüfung auf Übernahme durch Frau Trüffelberch beantragen. Hierzu benötigen wir ihre persönlichen Einkommens- und Belastungsnachweise sowie eine Darlegung zur Finanzierung der vorgesehenen Auszahlung an Herrn Trüffelberch. Nach Eingang der vollständigen Unterlagen entscheiden wir über das weitere Vorgehen und die Erfordernisse für eine schriftliche Vertragsänderung.",
            "Die Verbuchung der Sondertilgung beantwortet weder die Eigentumsfrage noch die Frage, ob die Architekturpartnerschaft von einem der Ehegatten Erstattung beansprucht. Darüber liegen uns keine Vereinbarungen vor. Bitte rechnen Sie die Sondertilgung bei Vergleich unterschiedlicher Salden nur einmal ein."],"Mit freundlichen Grüßen\nHenrike Sandvoß · Baufinanzierung")
    course(g,"Hannover · Würden Sie Hanna zur Unterschrift raten?",
           "Laden Sie [Hannas E-Mail](01_Mail_Trueffelberch.eml) und den [bearbeitbaren Vertragsentwurf](02_Scheidungsfolgenvereinbarung_Entwurf.docx). Die [Druckfassung](02_Scheidungsfolgenvereinbarung_Entwurf.pdf) zeigt denselben Entwurf. Zum Abgleich dienen die [frühere Bankauskunft](../10_bankauskunft_immobilienfinanzierung.docx) und der [Vermerk zum früheren Vertragsstand](../03_ehevertrag_oder_kein_ehevertrag.docx).",
           fallprompt(
               g,
               "Hanna Trüffelberch soll nach der Trennung einen von Franz verfassten Vertrag unterschreiben. Er sieht vor, dass sie das Haus übernimmt, Franz aus dem Darlehen ausscheidet und sie im Namen der Kinder auf künftigen Barunterhalt verzichtet. Eine Erklärung der Bank liegt Hanna nicht vor.",
               "Benenne die drei Fragen, die Hanna vor der Unterschrift klären sollte. Trenne die Interessen der Kinder von den Ansprüchen der Ehegatten. Lass den genauen Inhalt der einzelnen Klauseln offen.",
               "Gehe den Entwurf Klausel für Klausel durch. Zitiere jeweils den Wortlaut. Trenne Form, zulässigen Regelungsgegenstand, Wirkung gegenüber Kindern und Dritten, Kontrolle beim Abschluss und mögliche spätere Ausübungskontrolle. Markiere belastbare Abreden und nenne erforderliche Belege. Überarbeite drei kritische Klauseln als Word-Gegenentwurf mit offenen Entscheidungen für das Mandantengespräch. Behaupte keine Gesamtunwirksamkeit ohne Prüfung des Zusammenhangs.",
           ),
           "Prüfen Sie die [Rückmeldung der Bank](../Nachlieferung/03_Bankantwort.pdf).",
           fallprompt(
               g,
               "Hanna und Franz Trüffelberch wollen das Haus auf Hanna übertragen. Ihr Entwurf bezeichnet Franz nach Unterschrift als schuldenfrei. Die Bank bestätigt am 6. Oktober, dass beide weiterhin persönlich haften und eine Haftentlassung bislang weder erklärt noch zugesagt wurde.",
               "Erkläre Hanna, wer gegenüber wem haftet. Entwirf für Hannas Beratung einen Vollzugsmechanismus mit Fälligkeit, Kreditentscheidung und einer Lösung für den Fall, dass die Bank ablehnt.",
               "Vergleiche die Klausel mit den Schreiben der Bank. Bezeichne das betroffene Vertragsstück genau und führe die 12.000 Euro Sondertilgung auf einen einzigen Zahlungsvorgang zurück.",
           ))


def main():
    for folder in (PASSAU,POTSDAM,NAUHEIM,HANNOVER):
        for phase in ("Grundakte","Nachlieferung"):
            (folder/phase).mkdir(exist_ok=True)
    passau()
    potsdam()
    nauheim()
    hannover()
    for case, filename, content_type in [
        (PASSAU, "02_Plattformbild.png", "image/png"),
        (POTSDAM, "02_Nachlassbewegungen.pdf", "application/pdf"),
        (NAUHEIM, "02_Lernfoerderung.pdf", "application/pdf"),
        (HANNOVER, "02_Scheidungsfolgenvereinbarung_Entwurf.docx",
         "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    ]:
        folder = case / "Grundakte"
        path, = folder.glob("01_*.eml")
        msg = BytesParser(policy=SMTP).parsebytes(path.read_bytes())
        main_type, sub_type = content_type.split("/")
        msg.add_attachment((folder/filename).read_bytes(), maintype=main_type,
                           subtype=sub_type, filename=filename)
        msg.set_boundary("kursfamilienrecht-" + filename.split(".")[0])
        path.write_bytes(msg.as_bytes())


if __name__ == "__main__":
    main()
