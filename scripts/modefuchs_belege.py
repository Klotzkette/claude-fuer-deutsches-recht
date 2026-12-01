#!/usr/bin/env python3
"""Setzt die 28 Aktenstücke mit dem Briefpapier ihres jeweiligen Ausstellers."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Table, TableStyle

from modefuchs_briefpapier import BRANDS, SPECIAL, STATIONERY, draw_letterhead

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'scripts/fixtures/modefuchs'
ORIGINALE = ROOT / 'testakten/inkasso-zahlungsklage-modefuchs/originale'
PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 54
TEXT_WIDTH = PAGE_WIDTH - 2 * MARGIN

BODY = ParagraphStyle("Text", fontName="Times-Roman", fontSize=11, leading=14,
                      textColor="#273237", spaceAfter=6, allowWidows=0, allowOrphans=0)
STYLES = {
    "text": BODY,
    "anschrift": ParagraphStyle("Anschrift", parent=BODY, fontName="Helvetica", fontSize=10,
                                leading=12.5, spaceAfter=8),
    "bezug": ParagraphStyle("Bezug", parent=BODY, fontName="Helvetica", fontSize=9,
                            leading=11.5, textColor="#394E59", spaceAfter=8),
    "titel": ParagraphStyle("Titel", parent=BODY, fontName="Times-Bold", fontSize=17,
                            leading=19.5, spaceBefore=4, spaceAfter=9, keepWithNext=True),
    "abschnitt": ParagraphStyle("Abschnitt", parent=BODY, fontName="Times-Bold", fontSize=11.5,
                                spaceBefore=3, spaceAfter=3, keepWithNext=True),
    "gruss": ParagraphStyle("Zeichnung", parent=BODY, spaceBefore=6),
}


def paragraph(value, style):
    return Paragraph(escape(value).replace("\n", "<br/>"), style)


def document_table(rows, number, accent):
    first = rows[0][0]
    is_register = first == "Nr."
    widths = {
        "Nr.": (.07, .44, .16, .33), "Buchungstag": (.17, .17, .48, .18),
        "Pos.": (.07, .48, .15, .30) if number == "01" else (.07, .42, .11, .19, .21),
    }
    has_header = first in widths
    amounts = len(rows[0]) == 2 and rows[0][-1].startswith("€")
    fractions = widths.get(first, (.77, .23) if amounts else (.27, .73))
    if any(len(row) != len(fractions) for row in rows):
        raise ValueError(f"Ungleiche Tabellenspalten im Beleg {number}")
    cell = ParagraphStyle("Zelle", fontName="Helvetica", fontSize=8.5 if is_register else 9.3,
                          leading=10 if is_register else 12, textColor="#203039")
    col_heading = ParagraphStyle("Spaltentitel", parent=cell, fontName="Helvetica-Bold", textColor="white")
    numeric = ParagraphStyle("Zahl", parent=cell, alignment=TA_RIGHT)
    data = []
    for index, row in enumerate(rows):
        cells = []
        for value in row:
            style = col_heading if has_header and index == 0 else cell
            if "€" in value and len(value) < 16:
                style = numeric
            cells.append(paragraph(value, style))
        data.append(cells)
    padding = 1.5 if is_register else 4
    if amounts:
        padding = 3
    table = Table(data, colWidths=[TEXT_WIDTH * fraction for fraction in fractions],
                  repeatRows=int(has_header), hAlign="LEFT", spaceBefore=2, spaceAfter=8)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.HexColor("#F0F3F3"), colors.white]),
        ("LINEBELOW", (0, -1), (-1, -1), .6, colors.HexColor(accent)),
    ]
    if has_header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(accent)))
    table.setStyle(TableStyle(commands))
    return table


def render(source, digest, blocks, additions):
    number = source.name[:2]
    branded = STATIONERY.get(number)
    author, accent = (BRANDS[branded[0]][0], BRANDS[branded[0]][1]) if branded else (SPECIAL[number][0], "#435D67")
    if number == "09":
        author = "ModeFuchs GmbH"
    out = BytesIO()
    doc = BaseDocTemplate(out, pagesize=A4, invariant=True, title=source.stem, author=author)
    for first in (True, False):
        top = (107 if number in SPECIAL else 123) if first else 78
        frame = Frame(MARGIN, 63, TEXT_WIDTH, PAGE_HEIGHT - top - 63,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        doc.addPageTemplates(PageTemplate(
            id="Erste" if first else "Weitere", frames=[frame], autoNextPageTemplate="Weitere",
            onPage=lambda canvas, _: draw_letterhead(canvas, number, A4),
        ))
    if sum(kind == "ergaenzung" for kind, _ in blocks) != 1:
        raise ValueError(f"Einfügestelle der Ergänzungen im Beleg {number} prüfen")
    story = []
    indexed = iter(enumerate(blocks))
    for position, (kind, value) in indexed:
        next_kind, next_value = blocks[position + 1] if position + 1 < len(blocks) else (None, None)
        if kind == "anschrift" and next_kind == "bezug":
            address, reference = value, next_value
            next(indexed)
            info = Table([[paragraph(address, STYLES["anschrift"]), paragraph(reference, STYLES["bezug"])]],
                         colWidths=[TEXT_WIDTH * .53, TEXT_WIDTH * .47], hAlign="LEFT", spaceAfter=9,
                         style=[("VALIGN", (0, 0), (-1, -1), "TOP"),
                                ("LEFTPADDING", (0, 0), (-1, -1), 0)])
            story.append(info)
            continue
        if kind == "ergaenzung":
            for index, (heading, body) in enumerate(additions):
                if number == "23":
                    heading = f"2.{10 + index} {heading}"
                group = [paragraph(heading, STYLES["abschnitt"])] if heading else []
                passage = paragraph(body, BODY)
                if index == len(additions) - 1:
                    # Gruß und Anlagenverzeichnis sollen nicht allein auf die Folgeseite rutschen.
                    if next_kind == "gruss" or (next_kind == "abschnitt" and "Anlagenverzeichnis" in next_value):
                        passage.keepWithNext = True
                story.extend([*group, passage])
        elif kind == "tabelle":
            story.append(document_table(value, number, accent))
        else:
            story.append(paragraph(value, STYLES[kind]))
    doc.build(story)
    writer = PdfWriter(clone_from=PdfReader(out))
    writer.add_metadata({"/SourceFile": source.name, "/SourceSHA256": digest})
    result = BytesIO()
    writer.write(result)
    return result.getvalue()


def load_parts(prefix):
    result = {}
    for group in ("handel", "verfahren"):
        items = json.loads((FIXTURE / f"{prefix}-{group}.json").read_text(encoding="utf-8"))
        if items.keys() & result.keys():
            raise ValueError(f"Belegnummer doppelt vergeben: {prefix}")
        result.update(items)
    return result


def build_originals(*, check=False):
    manifest = json.loads((FIXTURE / 'originale-sha256.json').read_text(encoding='utf-8'))
    sources = sorted((FIXTURE / 'quellbelege').glob('*.pdf'))
    if {p.name for p in sources} != set(manifest):
        raise ValueError('Der Bestand an Quellbelegen weicht vom SHA-256-Verzeichnis ab')
    numbers = {path.name[:2] for path in sources}
    texts = load_parts("satz")
    additions = load_parts("belegtexte")
    if not numbers == texts.keys() == additions.keys() == (STATIONERY.keys() | SPECIAL.keys()):
        raise ValueError("Satzvorlagen, Absender und Belegnummern sind unvollständig")
    generated = {}
    for path in sources:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != manifest[path.name]:
            raise ValueError(f'Veränderter Quellbeleg: {path.name}')
        nr = path.name[:2]
        generated[ORIGINALE / path.name] = render(path, digest, texts[nr], additions[nr])
    if check:
        changed = [p.name for p, data in generated.items() if not p.is_file() or p.read_bytes() != data]
        if changed:
            raise ValueError('Abweichende Ausgabe: ' + ', '.join(changed))
    else:
        ORIGINALE.mkdir(parents=True, exist_ok=True)
        for destination, data in generated.items():
            destination.write_bytes(data)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Ausgaben byteweise prüfen, ohne zu schreiben')
    build_originals(check=cli.parse_args().check)
