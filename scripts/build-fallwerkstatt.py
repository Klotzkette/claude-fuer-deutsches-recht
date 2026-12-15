#!/usr/bin/env python3
"""Baut Grundakten und Nachlieferungen aus den redaktionellen Falltexten.

python3 scripts/build-fallwerkstatt.py [--check]
Für den Bytevergleich werden ReportLab 4.4.9 und openpyxl 3.1.5 verwendet.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from email import policy
from email.headerregistry import Address
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import format_datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from unicodedata import normalize
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from zoneinfo import ZoneInfo

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

from aktenarbeit_einstiege import mit_verweisen
from testakte_disclaimer import NOTICE_BYTES, NOTICE_FILENAME, NOTICE_MARKDOWN, NOTICE_DE, NOTICE_EN
from testakte_download_notices import missing_notice_positions
from testakte_grundakte import check_intake_member
from testakte_zip_common import safe_archive_name

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/fallwerkstatt"
DATA = ROOT / "scripts/data/fallwerkstatt.json"
COLORS = ("#005E63", "#273F67", "#934136", "#146346", "#653155", "#315369")
INK = "#162E40"
SHEET = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def moment(item):
    return datetime.fromisoformat(item["zeit"]).replace(tzinfo=ZoneInfo("Europe/Berlin"))


def pack(entries, *, internal=False):
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        if not internal:
            entries = {NOTICE_FILENAME: NOTICE_BYTES, **entries}
        for filename, content in entries.items():
            if not safe_archive_name(filename, allow_directories=True):
                raise ValueError(filename)
            info = ZipInfo(filename, (2026, 11, 20, 12, 0, 0))
            archive.writestr(info, content, compress_type=ZIP_DEFLATED)
    data.seek(0)
    with ZipFile(data) as archive:
        if archive.testzip() or archive.namelist() != list(entries):
            raise ValueError("ZIP beschädigt")
        for name, content in entries.items():
            if archive.read(name) != content:
                raise ValueError(name)
    return data.getvalue()


def value(text, header):
    if re.fullmatch(r"[0-9]+(,[0-9]+)?", text) and re.search(
        r"EUR|Menge|Temperatur|Anzahl|Stimmen|kW|Monate|Liter", header
    ):
        return float(text.replace(",", ".")) if "," in text else int(text)
    return text


def spreadsheet(case):
    book = Workbook()
    book.properties.creator = case["eingang"]["absender"]
    book.properties.created = moment(case["eingang"]).replace(tzinfo=None)
    sheet = book.active
    sheet.title = case["blatt"]
    sheet.freeze_panes = "A2"
    sheet.sheet_view.showGridLines = False
    rows = case["liste"]
    values = []
    for i, row in enumerate(rows, 1):
        if len(row) != len(rows[0]):
            raise ValueError(case["blatt"])
        values.append(tuple(value(t, h) for t, h in zip(row, rows[0])))
        sheet.append(values[-1])
        sheet.row_dimensions[i].height = 29
        for cell, raw in zip(sheet[i], row):
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.font = Font(name="Calibri", size=11, bold=i == 1, color="FFFFFF" if i == 1 else "223E48")
            color = "104D60" if i == 1 else ("EAF2F4" if i % 2 == 0 else "F7FAFC")
            cell.fill = PatternFill("solid", fgColor=color)
            if isinstance(cell.value, float):
                cell.number_format = "0." + "0" * len(raw.split(",")[1])
    for j, column in enumerate(zip(*rows), 1):
        sheet.column_dimensions[get_column_letter(j)].width = max(17, 7 + max(map(len, column)))
    sheet.auto_filter.ref = sheet.dimensions
    sheet.print_options.horizontalCentered = True
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 1
    data = BytesIO()
    book.save(data)
    # openpyxl setzt die Änderungszeit beim Speichern auf die Systemzeit.
    with ZipFile(data) as z:
        files = {path: z.read(path) for path in z.namelist()}
    files["docProps/core.xml"] = re.sub(
        b"(<dcterms:modified[^>]*>)[^<]+", rb"\g<1>2026-11-20T12:00:00Z", files["docProps/core.xml"]
    )
    native = pack(files, internal=True)
    loaded = load_workbook(BytesIO(native))
    if list(loaded.active.values) != values:
        raise ValueError("Zellabweichung " + case["blatt"])
    return native


def login(name):
    plain = normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").lower()
    return ".".join(re.findall("[a-z]+", plain))


def mail(item, case, slug, attachments):
    m = EmailMessage(policy=policy.SMTP)
    domain = case["domain"] + ".example"
    sender = login(item["absender"].split(" · ")[0])
    recipient = case["empfaenger"]
    m["From"] = Address(item["absender"], sender, domain)
    m["To"] = Address(recipient, "eingang", login(recipient) + ".example")
    m["Date"] = format_datetime(moment(item))
    m["Subject"] = item["titel"]
    variant = "eingang" if item == case["eingang"] else "nachricht"
    m["Message-ID"] = f"<{slug}.{variant}@{domain}>"
    m.set_content("\n\n".join(item["text"]), charset="utf-8")
    for name, payload in attachments.items():
        mime = SHEET if name.endswith(".xlsx") else "application/pdf"
        m.add_attachment(payload, maintype="application", subtype=mime.split("/", 1)[1], filename=name)
    m.set_boundary("=_post_" + sha256(m["Message-ID"].encode()).hexdigest()[:20])
    raw = m.as_bytes()
    check = BytesParser(policy=policy.default).parsebytes(raw)
    actual = {part.get_filename(): part.get_payload(decode=True) for part in check.iter_attachments()}
    if check.defects or actual != attachments or check["Subject"] != item["titel"]:
        raise ValueError("Mail oder Anlagen beschädigt")
    if check.get_body().get_content().split() != " ".join(item["text"]).split():
        raise ValueError("Abweichender Nachrichtentext")
    details = [f"Von {m['From']}", f"An {m['To']}", "Anlagen  " + ", ".join(attachments)]
    return raw, details


def paragraph(text, font, size, color, leading=None):
    style = ParagraphStyle("f", fontName=font, fontSize=size, leading=leading or size * 1.41,
                           textColor=HexColor(color))
    return Paragraph(escape(text), style)


def draw(page, item, *, details=None, rows=None):
    x, width = 54, 487
    sender = item["absender"]
    when = moment(item).strftime("%d.%m.%Y  ·  %H:%M")
    color = COLORS[sum(sender.encode()) % len(COLORS)]
    mark = "".join(t[0] for t in sender.split(" · ")[0].split()[:2])
    if details:
        mark, color = "@", "#315369"
    if rows:
        mark, color = "XL", "#146346"
    page.setFillColor(HexColor(color))
    page.roundRect(x, 742, 45, 45, 6, stroke=0, fill=1)
    page.setFillColor(HexColor("#FFFFFF"))
    page.setFont("Helvetica-Bold", 17)
    page.drawCentredString(x + 22, 758, mark)
    page.setFillColor(HexColor(color))
    page.setFont("Helvetica-Bold", 11)
    page.drawString(113, 771, "Posteingang" if details else sender)
    page.setFont("Helvetica", 9)
    page.drawString(113, 752, when)
    page.setStrokeColor(HexColor(color))
    page.line(x, 722, x + width, 722)
    page.setFont("Helvetica", 9)
    page.drawString(x, 47, sender)
    page.drawRightString(x + width, 47, "1 / 1")
    page.setStrokeColor(HexColor("#CCDADD"))
    page.line(x, 67, x + width, 67)
    y = 688

    def add(block, pad=13):
        nonlocal y
        _, height = block.wrap(width, 600)
        y -= height
        if y < 82:
            raise ValueError("Textüberlauf " + item["titel"])
        block.drawOn(page, x, y)
        y -= pad

    add(paragraph(item["titel"], "Helvetica-Bold" if details else "Times-Bold", 19, INK), 24)
    if details:
        for field in details:
            add(paragraph(field, "Helvetica", 9.5, color), 5)
        y -= 18
    for part in item["text"]:
        add(paragraph(part, "Times-Roman", 11, INK, 16))
    if rows:
        cells = [[paragraph(val, "Helvetica" if i else "Helvetica-Bold", 9.5,
                            INK if i else "#FFFFFF") for val in row] for i, row in enumerate(rows)]
        table = Table(cells, colWidths=[width / len(rows[0])] * len(rows[0]))
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HexColor(color)),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#EDF5F3"), HexColor("#FAFCFA")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ]))
        add(table)
    page.showPage()


def pdf(documents):
    data = BytesIO()
    writer = Canvas(data, pagesize=A4, invariant=True, pageCompression=1)
    writer.setTitle(documents[0][0]["titel"])
    writer.setAuthor(documents[0][0]["absender"] if len(documents) == 1 else "Dokumentenablage")
    for item, kwargs in documents:
        draw(writer, item, **kwargs)
    writer.save()
    result = data.getvalue()
    pages = PdfReader(BytesIO(result)).pages
    if len(pages) != len(documents):
        raise ValueError("Seitenzahl")
    for page, (item, kwargs) in zip(pages, documents):
        contents = re.sub(r"\s", "", page.extract_text())
        parts = [item["titel"], *item["text"], *kwargs.get("details", ())]
        parts.extend(val for row in kwargs.get("rows", ()) for val in row)
        for part in parts:
            if re.sub(r"\s", "", part) not in contents:
                raise ValueError("PDF-Text weicht ab: " + part)
        if any(re.sub(r"\s", "", term) in contents for term in (NOTICE_DE, NOTICE_EN)):
            raise ValueError("Hinweis in Lesefassung")
    return result


def assets(slug, case):
    when = [moment(case[key]) for key in ("beleg", "eingang", "nachricht")]
    if when != sorted(when) or moment(case["anlage"]) > when[-1]:
        raise ValueError("Chronologie " + slug)
    sheet = dict(case["eingang"], titel=case["blatt"], text=[])
    first = {"02_Unterlage.pdf": pdf([(case["beleg"], {})]), "03_Liste.xlsx": spreadsheet(case)}
    last = {"05_Anlage.pdf": pdf([(case["anlage"], {})])}
    start, mail1 = mail(case["eingang"], case, slug, first)
    follow, mail2 = mail(case["nachricht"], case, slug, last)
    initial = {"01_Auftrag.eml": start, **first}
    for path, data in initial.items():
        check_intake_member(path, data)
    originals = {"Grundakte/" + k: v for k, v in initial.items()}
    originals.update({"04_Nachlieferung.eml": follow, **last})
    docs = [
        (case["eingang"], {"details": mail1}), (case["beleg"], {}), (sheet, {"rows": case["liste"]}),
        (case["nachricht"], {"details": mail2}), (case["anlage"], {}),
    ]
    singles = {Path(path).stem + ".pdf": pdf([doc]) for path, doc in zip(originals, docs)}
    name = "downloads/testakte-fallwerkstatt-" + slug
    return {
        f"{name}.zip": pack(originals),
        f"{name}-einzelpdfs.zip": pack(singles),
        f"gesamt-pdf/{slug}_gesamt.pdf": pdf(docs),
    }


def entry(slug, case, plugins):
    page = OUT / slug / "README.md"
    routes = []
    for key, assignment in case["wege"].items():
        target = plugins[key].relative_to(ROOT)
        routes.append(f"| [{key}](../../../{target.as_posix()}/README.md) | {assignment} |")
    text = f"""# {case["titel"]}

{case["auftrag"]} Wählen Sie eine Rolle und bearbeiten Sie den Vorgang in zwei Durchgängen.

## 1. Unterlagen

Die Beteiligten und der Vorgang sind fiktiv. Adressen mit der Endung `.example` sind für Beispiele reserviert.

<!-- reserved-example-contacts -->

{NOTICE_MARKDOWN}

| [Akten-ZIP](downloads/testakte-fallwerkstatt-{slug}.zip) | [Gesamt-PDF](gesamt-pdf/{slug}_gesamt.pdf) | [Einzel-PDF-ZIP](downloads/testakte-fallwerkstatt-{slug}-einzelpdfs.zip) |
| --- | --- | --- |
| E-Mails mit Anlagen und separat abgelegten Dateien | Alle fünf Unterlagen in Reihenfolge | Jedes Stück als eigene Datei |

## 2. Erstes Gespräch

Öffnen Sie nur `Grundakte` oder die Seiten 1 bis 3. Lesen Sie die Nachricht „{case["eingang"]["titel"]}“, dann „{case["beleg"]["titel"]}“ und die Tabelle „{case["blatt"]}“. Die separat abgelegten Anlagen sind jeweils mit denen in der E-Mail identisch.

Kopieren Sie den Auftrag aus einer Zeile. Für eine andere Seite des Vorgangs beginnen Sie einen getrennten Chat und geben nur die Unterlagen weiter, die der jeweiligen Seite vorliegen.

| Plugin | Arbeitsauftrag |
| --- | --- |
{chr(10).join(routes)}

> Beginne mit einer kurzen Einschätzung. Trenne Unterlagen und mündliche Angaben. Nenne Termine mit ihrem Auslöser, prüfe entscheidende Quellen und weise offene Punkte aus. Erstelle den bestellten Entwurf, ohne etwas zu versenden.

## 3. Zweite Runde

Öffnen Sie die Dateien 04 und 05 neben dem Ordner oder die Seiten 4 und 5.

> {case["rueckfrage"]} Überarbeite nur die davon betroffenen Stellen. Nenne jeweils den Beleg, bei Tabellen auch Blatt und Zelle. Lege offen, was ungeklärt bleibt.

[Zur Fallauswahl](../README.md)
"""
    return mit_verweisen(text, page.relative_to(ROOT), ["fallwerkstatt-" + slug])


def addenda(export):
    """Ergänzt bestehende Akten, ohne die veröffentlichten Originalpakete umzuschreiben."""
    additions = json.loads(DATA.with_name("fallwerkstatt-nachlieferungen.json").read_text(encoding="utf-8"))
    catalog = [
        "# Nachlieferungen aus der Praxis", "",
        "Bearbeiten Sie zuerst die verlinkte Ausgangsakte. Die zusätzliche Nachricht mit der "
        "Excel-Anlage gehört erst in die zweite Runde. Die Beteiligten und Vorgänge sind fiktiv. "
        "Die Endung `.example` kennzeichnet reservierte Adressen.", "",
        "Die Originaldateien enthalten die Nachricht und ihre zusätzlich einzeln abgelegte Anlage. "
        "Das Gesamt-PDF zeigt beide Stücke in Lesereihenfolge. Der Ordner der Ausgangsakte bleibt getrennt.", "",
        "> Lies die Nachlieferung und vergleiche sie mit dem genannten Ausgangsbeleg. "
        "Ändere nur die betroffenen Aussagen des ersten Entwurfs. Gib die Fundstelle "
        "und bei Zahlen den Rechenweg mit Blatt und Zelle an. Markiere ungelöste Widersprüche.", "",
        "<!-- reserved-example-contacts -->", "",
        NOTICE_MARKDOWN, "",
        "| Ausgangsakte und Beleg | Nachlieferung | Arbeitsfrage |", "| --- | --- | --- |",
    ]
    for slug, case in additions.items():
        if not re.fullmatch("[a-z][a-z0-9-]+", slug):
            raise ValueError(slug)
        for key in ("akte", "ausgang"):
            if not safe_archive_name(case[key], allow_directories=False):
                raise ValueError(case[key])
        current = ROOT / "testakten" / case["akte"]
        original = current / case["ausgang"]
        if not (current / "README.md").is_file() or case["stelle"] not in original.read_text(encoding="utf-8-sig"):
            raise ValueError(f"{slug} hat keinen belegten Anschluss an die Ausgangsakte")
        document = case["eingang"]
        file = f"{slug}.xlsx"
        attachment = spreadsheet(case)
        eml, headers = mail(document, case, slug, {file: attachment})
        pages = [
            (document, {"details": headers}),
            (dict(document, titel=case["blatt"], text=[]), {"rows": case["liste"]}),
        ]
        prefix = "nachlieferungen/" + slug
        native = f"{prefix}.zip"
        single = f"{prefix}-einzelpdfs.zip"
        combined = f"{prefix}.pdf"
        export(OUT / native, pack({f"{slug}.eml": eml, file: attachment}))
        export(OUT / single, pack({"01_Nachricht.pdf": pdf(pages[:1]), "02_Anlage.pdf": pdf(pages[1:])}))
        export(OUT / combined, pdf(pages))
        path = f"../../testakten/{case['akte']}"
        catalog.append(
            f"| [{case['titel']}]({path}/README.md) · [Beleg „{case['stelle']}“]({path}/{original.name}) "
            f"| [Originale]({native}) · [Gesamt-PDF]({combined}) · [Einzel-PDFs]({single}) | {case['frage']} |"
        )
    catalog.extend(["", "[Zur Fallwerkstatt](README.md)"])
    export(OUT / "Nachlieferungen.md", ("\n".join(catalog) + "\n").encode())
    print(f"{len(additions)} Nachlieferungen mit Verweisen auf vorhandene Ausgangsunterlagen.")


def main(check):
    cases = json.loads(DATA.read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    plugins = {p["name"]: ROOT / p["source"] for p in catalog["plugins"]}
    index = [
        "# Fallwerkstatt", "",
        "Bearbeiten Sie denselben Vorgang aus verschiedenen Perspektiven. Jede Fallseite bietet "
        "kopierbare Aufträge und drei Downloadformate. Beginnen Sie mit dem Ordner `Grundakte` "
        "und halten Sie die Nachricht 04 mit Anlage 05 bis zum zweiten Durchgang zurück.", "",
        "[Nachlieferungen zu weiteren Akten](Nachlieferungen.md) enthalten jeweils eine E-Mail mit "
        "einer bearbeitbaren Excel-Anlage und dem direkten Bezug zum Ausgangsbeleg.", "",
        "| Fall und Unterlagen | Ausgangslage | Arbeitsaufträge |", "| --- | --- | ---: |",
    ]

    def export(path, data):
        if not path.resolve().is_relative_to(OUT.resolve()):
            raise ValueError(f"Unerwartetes Ziel: {path}")
        if path.suffix == ".md" and missing_notice_positions(data.decode("utf-8"), case_readme=True):
            raise ValueError(f"Hinweis vor dem Download fehlt: {path}")
        if check:
            if not path.is_file() or path.read_bytes() != data:
                raise ValueError(f"Fehlende oder abweichende Datei: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    addenda(export)
    for slug, case in cases.items():
        if not re.fullmatch("[a-z][a-z0-9-]+", slug):
            raise ValueError(slug)
        for key in case["wege"]:
            if not (plugins[key] / "README.md").is_file():
                raise ValueError(f"Fachzugang fehlt: {key}")
        for path, data in assets(slug, case).items():
            export(OUT / slug / path, data)
        export(OUT / slug / "README.md", entry(slug, case, plugins).encode())
        index.append(f"| [{case['titel']}]({slug}/README.md) | {case['auftrag']} | {len(case['wege'])} |")
    export(OUT / "README.md", ("\n".join(index) + "\n").encode())
    print(f"{len(cases)} Fälle mit je fünf Originalen, zwei ZIPs und einer Lesefassung. "
          f"{sum(len(c['wege']) for c in cases.values())} Fachzugänge.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Alle Dateien neu berechnen und bytegenau prüfen")
    main(cli.parse_args().check)
