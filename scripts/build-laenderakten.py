"""Erzeugt die 16 offenen Ländervorgänge. Arbeitsvermerke liegen außerhalb der Akten."""
from pathlib import Path
from datetime import datetime
from email.message import EmailMessage
from email.policy import SMTP
from io import BytesIO
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import csv
import json
import io
import argparse

from docx import Document
from docx.shared import Pt, RGBColor, Mm
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from testakte_disclaimer import NOTICE_BYTES, NOTICE_MARKDOWN

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "landesverfassungsrecht" / "testakten"
CASES = json.loads((ROOT / "scripts/data/landesverfassungsrecht/faelle.json").read_text())
INK, BLUE, GREEN = "#162C42", "#215A88", "#00695D"


def zip_bytes(items):
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for name, payload in items:
            info = ZipInfo(name, (2026, 5, 6, 14, 0, 0))
            archive.writestr(info, payload, compress_type=ZIP_DEFLATED)
    return output.getvalue()


def word(r, ref):
    doc = Document()
    stamp = datetime(2026, 5, 4, 17, 58)
    doc.core_properties.created = doc.core_properties.modified = stamp
    doc.core_properties.author = r['stelle']
    doc.core_properties.title = r['vermerk']
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    style = doc.styles["Normal"]
    style.font.name, style.font.size = "Times New Roman", Pt(11)
    header = section.header.paragraphs[0].add_run(r["stelle"].upper())
    header.bold = True
    header.font.color.rgb = RGBColor.from_string(BLUE[1:])
    doc.add_paragraph(f"{r['ort']}, 4. Mai 2026     /     {ref}")
    title = doc.add_paragraph().add_run(r["vermerk"])
    title.bold, title.font.size = True, Pt(19)
    title.font.color.rgb = RGBColor.from_string(INK[1:])
    for s in r["text"].split(". "):
        doc.add_paragraph(s.rstrip(".") + ".")
    doc.add_paragraph("Zur Wiedervorlage am 6. Mai. Zahlenstand siehe gesonderten Tabellenauszug.")
    section.footer.paragraphs[0].text = f"{ref}    /    Interne Ablage    /    Blatt 1"
    buf = BytesIO()
    doc.save(buf)
    with ZipFile(buf) as archive:
        return zip_bytes((name, archive.read(name)) for name in archive.namelist())


def mail(r, second):
    m = EmailMessage(policy=SMTP)
    m["From"] = (r["absender"] if second else r["name"]) + " <" + (
        "ruecklauf" if second else "buero") + "@" + r["id"] + ".example>"
    m["To"] = "Prüfstelle <post@juristenhaus.example>"
    m["Date"] = "Wed, 06 May 2026 10:37:00 +0200" if second else "Tue, 05 May 2026 08:24:00 +0200"
    m["Subject"] = ("Rückruf · " if second else "") + r["titel"]
    m["Message-ID"] = f"<post-{int(second)}@{r['id']}.example>"
    if second:
        m["In-Reply-To"] = f"<anfrage@juristenhaus.example>"
        body = f"Guten Morgen,\n\nzu Ihrer telefonischen Bitte von gestern habe ich noch einmal nachgesehen. {r['nachtrag']}\n\nViele Grüße\n{r['absender']}"
    else:
        body = f"Guten Tag,\n\n{r['auftrag']}\n\nDen Vermerk und den Tabellenauszug habe ich separat im Mandatsordner abgelegt. Sie erreichen mich heute ab 14 Uhr.\n\nBeste Grüße\n{r['name']}\n{r['rolle']}"
    m.set_content(body, charset="utf-8")
    return m


def pdf(title, author, meta, text, ref, rows=None):
    buf = BytesIO()
    c = Canvas(buf, pagesize=A4, invariant=True)
    c.setTitle(title)
    c.setAuthor(author)
    color = GREEN if "@" in author else BLUE
    c.setFillColor(colors.HexColor(color))
    c.rect(0, 833, 595.3, 9, fill=1, stroke=0)
    y = 767

    def para(s, font, size, leading, tint):
        nonlocal y
        item = Paragraph(escape(s), ParagraphStyle("zeile", fontName=font, fontSize=size,
                         leading=leading, textColor=colors.HexColor(tint)))
        _, h = item.wrap(462, 730)
        y -= h
        item.drawOn(c, 65, y)
        y -= 13

    para(author, "Helvetica-Bold", 12, 16, color)
    para(meta, "Helvetica", 10, 14, INK)
    y -= 42
    para(title, "Times-Bold", 22, 26, INK)
    y -= 12
    for p in text.split("\n\n"):
        for line in p.splitlines():
            para(line, "Times-Roman", 12, 17, INK)
    if rows:
        cw = [175] + [284 / (len(rows[0])-1)] * (len(rows[0])-1)
        table = Table([[Paragraph(escape(cell), ParagraphStyle("feld",fontName="Helvetica",fontSize=9,
             leading=12,textColor=colors.white if i==0 else colors.HexColor(INK))) for cell in row]
                       for i,row in enumerate(rows)], colWidths=cw)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(color)),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#E8F0F5"), colors.white]),
            ("TOPPADDING",(0,0),(-1,-1),10),("BOTTOMPADDING",(0,0),(-1,-1),10)]))
        y -= table.wrap(462, 400)[1]
        table.drawOn(c,65,y)
    if y < 78:
        raise ValueError(f"Überlauf {ref}")
    c.setStrokeColor(colors.HexColor(color))
    c.line(65,65,527,65)
    c.setFont("Helvetica",9)
    c.drawString(65,47,ref)
    c.drawRightString(527,47,"1 / 1")
    c.save()
    return buf.getvalue()


def material(r, i):
    slug = "landesrecht-" + r["id"]
    ref = f"{r['ort']}   /   26-05-{i:02d}"
    start, reply = mail(r, False), mail(r, True)
    csvbuf = io.StringIO(newline="")
    csv.writer(csvbuf, delimiter=";").writerows(r["liste"])
    originals = [("Grundakte/01-Anfrage.eml", start.as_bytes()),
                 ("Grundakte/02-Vermerk.docx", word(r, ref)),
                 ("Grundakte/03-Auszug.csv", csvbuf.getvalue().encode("utf-8-sig")),
                 ("Nachlieferung/04-Rueckruf.eml", reply.as_bytes())]

    def letter(m):
        return pdf(str(m["Subject"]), str(m["From"]), f"{m['Date']}   /   An {m['To']}",
                   m.get_content().strip(), ref)
    sheets = [letter(start), pdf(r["vermerk"], r["stelle"], "4. Mai 2026    /    Interne Ablage",
              r["text"]+"\n\nZur Wiedervorlage am 6. Mai. Zahlenstand siehe gesonderten Tabellenauszug.",ref),
              pdf("Tabellenauszug", r["stelle"], "Stand 4. Mai 2026    /    Auszug aus der Arbeitsdatei",
                  r["vermerk"], ref, r["liste"]), letter(reply)]
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    parts = []
    notice = [("README.txt", NOTICE_BYTES)]
    for (name, data), payload in zip(originals, sheets):
        yield name, data
        parts.append((Path(name).stem + ".pdf", payload))
        writer.append(PdfReader(BytesIO(payload)), outline_item=name)
    full = BytesIO()
    writer.write(full)
    yield f"gesamt-pdf/{slug}_gesamt.pdf", full.getvalue()
    yield f"downloads/testakte-{slug}.zip", zip_bytes(notice+originals)
    yield f"downloads/testakte-{slug}-einzelpdfs.zip", zip_bytes(notice+parts)
    yield "README.md", f"""# {r['titel']} · {r['ort']}

{r['rolle']} bittet um eine Einschätzung. {r['frage']}

Öffnen Sie zuerst [Anfrage](Grundakte/01-Anfrage.eml), [Vermerk](Grundakte/02-Vermerk.docx) und [Tabellenauszug](Grundakte/03-Auszug.csv). Die CSV verwendet Semikolons als Feldtrenner. Die Beteiligten und der Vorgang sind fiktiv. Die Adressen unter .example dienen nur der Darstellung.

<!-- reserved-example-contacts -->

## 1. Erster Durchgang

> Bearbeite die Anfrage für {'das Saarland' if r['land']=='Saarland' else r['land']}. Zeige zuerst, was vor dem nächsten Termin geschehen muss. Ordne jeder entscheidenden Aussage eine Fundstelle zu. Lege offen, wo nur eine Erinnerung oder ein Entwurf vorliegt. Formuliere den bestellten Text aus.

## 2. Zweiter Durchgang

Geben Sie erst jetzt den [Rückruf](Nachlieferung/04-Rueckruf.eml) hinzu.

> Stelle die veränderten Passagen meiner Erstfassung mit Begründung und Beleg gegenüber. Prüfe, welche Schlussfolgerung auch bei gegenteiliger Lesart bestehen bleibt. Gib mir dann die bereinigte Fassung.

## 3. Gesamte Akte mit Rückruf

{NOTICE_MARKDOWN}

[Gesamt-PDF](gesamt-pdf/{slug}_gesamt.pdf) · [Akten-ZIP](downloads/testakte-{slug}.zip) · [Einzel-PDF-ZIP](downloads/testakte-{slug}-einzelpdfs.zip)

[Zum Länderskill](../../skills/{r['id']}-verfassung-pruefen/SKILL.md) · [Alle Länder](../../README.md)
""".encode()


if __name__ == "__main__":
    from aktenarbeit_einstiege import mit_verweisen
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for i, row in enumerate(CASES, 1):
        for name, data in material(row, i):
            folder = "landesrecht-" + row["id"]
            path = FOLDER / folder / name
            if name == "README.md":
                data = mit_verweisen(data.decode(), str(path.relative_to(ROOT)), [folder]).encode()
            if args.check:
                if data != path.read_bytes():
                    raise ValueError(f"Abweichung in {path}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    print(f"{len(CASES)} Vorgänge mit je vier Einzelbelegen und drei Downloadformaten.")
