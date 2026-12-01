#!/usr/bin/env python3
"""Setzt Klage und Klageerwiderung als bearbeitbare Entwürfe aus den Aktenbelegen."""

import difflib
import io
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from akteneingang.dokumente import office_bytes
from modefuchs_briefpapier import BRANDS, CONTACTS, STATIONERY, brand_logo_png


ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "testakten/inkasso-zahlungsklage-modefuchs"
FIXTURES = ROOT / "scripts/fixtures/modefuchs"
FILES = {
    "23": CASE / "30_Klage_Arbeitsfassung_20250725.docx",
    "24": CASE / "32_Klageerwiderung_Arbeitsfassung_20250815.docx",
}
FONT = "Times New Roman"
MUTED = RGBColor.from_string("435965")


def configure_styles(doc, ink):
    for border in doc.styles.element.xpath(".//w:pBdr"):
        border.getparent().remove(border)
    for style in doc.styles:
        if style.type not in (1, 2):
            continue
        style.font.name = FONT
        style.font.size = Pt(11)
        style.font.color.rgb = RGBColor(0, 0, 0)
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for name in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.set(qn(f"w:{name}"), FONT)
        for name in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn(f"w:{name}"), None)
    normal = doc.styles["Normal"].paragraph_format
    normal.line_spacing = 1.15
    normal.space_after = Pt(6)
    normal.widow_control = True
    for name in ("Title", "Heading 1", "Heading 2"):
        style = doc.styles[name]
        style.font.bold = True
        style.font.italic = False
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.keep_together = True
        style.paragraph_format.space_before = Pt(11)
        style.paragraph_format.space_after = Pt(11)
    for name, size in (("Title", 20), ("Heading 1", 14), ("Heading 2", 11.5)):
        doc.styles[name].font.size = Pt(size)
        doc.styles[name].font.color.rgb = ink
    language = OxmlElement("w:lang")
    language.set(qn("w:val"), "de-DE")
    doc.styles["Normal"].element.get_or_add_rPr().append(language)


def paragraph(doc, text, *, after=6, before=0, keep=False, align=None):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.keep_with_next = keep
    p.paragraph_format.keep_together = True
    if align is not None:
        p.alignment = align
    return p


def heading(doc, text, level, *, new_page=False):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    p.paragraph_format.page_break_before = new_page
    return p


def stationery_text(p, text="", *, size=8, bold=False):
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.1
    run = p.add_run(text)
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.color.rgb = MUTED
    run.bold = bold
    return run


def page_number_field(p, instruction):
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), instruction)
    run = stationery_text(p)
    field.append(run._r)
    p._p.append(field)


def rule(p, side, accent):
    edges = OxmlElement("w:pBdr")
    edge = OxmlElement(f"w:{side}")
    for key, value in (("val", "single"), ("sz", "5"), ("color", accent), ("space", "5")):
        edge.set(qn(f"w:{key}"), value)
    edges.append(edge)
    p._p.get_or_add_pPr().append(edges)


def add_letterhead(section, sender, reference):
    name, _, accent = BRANDS[sender]
    contact = CONTACTS[sender]
    width = section.page_width - section.left_margin - section.right_margin
    section.different_first_page_header_footer = True
    first = section.first_page_header.paragraphs[0]
    first.style = "Normal"
    first.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    shape = first.add_run().add_picture(brand_logo_png(sender), width=Cm(6.8))
    shape._inline.docPr.set("descr", name)
    stationery_text(first, "\tEntwurf", size=10, bold=True)
    rule(first, "bottom", accent.lstrip("#"))
    address = section.first_page_header.add_paragraph()
    stationery_text(address, contact[0])
    address.paragraph_format.space_before = Pt(6)

    follow = section.header.paragraphs[0]
    follow.style = "Normal"
    follow.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    stationery_text(follow, name, size=9, bold=True)
    stationery_text(follow, f"\tEntwurf · {reference}")
    rule(follow, "bottom", accent.lstrip("#"))

    legal = section.first_page_footer
    line = legal.paragraphs[0]
    line.style = "Normal"
    rule(line, "top", accent.lstrip("#"))
    line.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    stationery_text(line, contact[1], size=7.5)
    stationery_text(line, "\t")
    for text in contact[2:]:
        stationery_text(legal.add_paragraph(), text, size=7.5)
    for p in (line, section.footer.paragraphs[0]):
        if p is not line:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        stationery_text(p, "Seite ")
        page_number_field(p, "PAGE")
        stationery_text(p, " von ")
        page_number_field(p, "NUMPAGES")


def add_attachments(doc, rows, sender):
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Cm(2.7)
    table.columns[1].width = Cm(13.5)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{side}")
        for key, value in (("val", "single"), ("sz", "4"), ("color", "D9D9D9")):
            border.set(qn(f"w:{key}"), value)
        borders.append(border)
    table._tbl.tblPr.append(borders)
    for number, values in enumerate(rows, 1):
        row = table.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for col, (cell, text, width) in enumerate(zip(row.cells, values, (2.7, 13.5), strict=True)):
            cell.width = Cm(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            margins = OxmlElement("w:tcMar")
            for side, value in (("top", "85"), ("bottom", "85"), ("left", "100"), ("right", "100")):
                margin = OxmlElement(f"w:{side}")
                margin.set(qn("w:w"), value)
                margin.set(qn("w:type"), "dxa")
                margins.append(margin)
            cell._tc.get_or_add_tcPr().append(margins)
            if col == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "E4EEF0" if sender == "inkasso" else "F4EDEB")
                cell._tc.get_or_add_tcPr().append(shade)
            p = cell.paragraphs[0]
            run = p.add_run(text)
            if col == 0:
                run.bold = True
                run.font.color.rgb = RGBColor.from_string(BRANDS[sender][1][1:])
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.keep_together = True
            p.paragraph_format.keep_with_next = number < len(rows)
    return table


def pleading_blocks(number):
    layout = json.loads((FIXTURES / "satz-verfahren.json").read_text(encoding="utf-8"))[number]
    additions = json.loads((FIXTURES / "belegtexte-verfahren.json").read_text(encoding="utf-8"))[number]
    if sum(kind == "ergaenzung" for kind, _ in layout) != 1:
        raise ValueError(f"Einfügestelle für ergänzenden Vortrag in Beleg {number} prüfen")
    blocks = []
    for kind, value in layout:
        if kind == "ergaenzung":
            for index, (title, content) in enumerate(additions, 10):
                heading = f"2.{index} {title}" if number == "23" else title
                blocks.extend([("abschnitt", heading), ("text", content)])
        else:
            blocks.append((kind, value))
    return blocks


def write_block(doc, kind, value, sender):
    if kind == "tabelle":
        add_attachments(doc, value, sender)
        return
    text = value.replace("§§", "Paragrafen").replace("§", "Paragraf")
    if kind == "titel":
        doc.add_paragraph(text, style="Title").alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif kind == "abschnitt":
        number = text.split()[0]
        new_page = number in {"2", "2.5", "2.10"} if sender == "inkasso" else text == "Umfang des Teilwiderspruchs"
        heading(doc, text, 2 if "." in number or not number.isnumeric() else 1, new_page=new_page)
    elif kind == "bezug" and text.startswith("Unser Zeichen:"):
        reference, date = text.split("\n")
        p = paragraph(doc, reference, after=1, keep=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
        p.runs[0].font.color.rgb = MUTED
        paragraph(doc, date, after=10, keep=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    elif kind == "anschrift":
        paragraph(doc, text, after=0, keep=True)
    elif kind == "gruss":
        paragraph(doc, text, before=18)
    elif kind in ("text", "bezug"):
        if text in {"– Klägerin –", "– Beklagter –", "gegen"}:
            align = WD_ALIGN_PARAGRAPH.CENTER if text == "gegen" else WD_ALIGN_PARAGRAPH.RIGHT
            paragraph(doc, text, align=align, keep=True)
        elif text.startswith("1."):
            number, request = text.split(" ", 1)
            p = paragraph(doc, f"{number}\t{request}")
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.first_line_indent = Cm(-0.8)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(0.8))
        elif text.startswith("Beweis: "):
            p = paragraph(doc, "")
            p.add_run("Beweis: ").bold = True
            p.add_run(text.removeprefix("Beweis: "))
        else:
            p = paragraph(doc, text)
            if text.startswith("– "):
                p.paragraph_format.left_indent = Cm(0.3)
                p.paragraph_format.first_line_indent = Cm(-0.3)
                p.paragraph_format.space_after = Pt(2)
    else:
        raise ValueError(f"Unbekannter Satzblock im Schriftsatz: {kind}")


def verify_content(doc, blocks, sender, reference):
    section = doc.sections[0]
    names = section.first_page_header._element.xpath(".//wp:docPr/@descr")
    address = section.first_page_header.paragraphs[1].text
    details = [p.text.split("\t")[0] for p in section.first_page_footer.paragraphs]
    if [*names, address, *details] != [BRANDS[sender][0], *CONTACTS[sender]]:
        raise ValueError("Geschäftsangaben im Word-Briefpapier unvollständig")
    first_label = section.first_page_header.paragraphs[0].text.strip()
    if first_label != "Entwurf" or section.header.paragraphs[0].text != f"{BRANDS[sender][0]}\tEntwurf · {reference}":
        raise ValueError("Entwurfsstatus, Absender oder Geschäftszeichen im Kopf prüfen")
    expected = []
    for kind, value in blocks:
        if kind == "tabelle":
            expected.extend(cell for row in value for cell in row)
        else:
            expected.append(value.replace("§§", "Paragrafen").replace("§", "Paragraf"))
    actual = []
    for block in doc.iter_inner_content():
        if hasattr(block, "rows"):
            actual.extend(cell.text for row in block.rows for cell in row.cells)
        else:
            actual.append(block.text)
    actual_text = "\n".join(actual)
    if "§" in actual_text:
        raise ValueError("Legal symbols must be spelled out")
    expected_words = " ".join(expected).split()
    if expected_words != actual_text.split():
        diff = "\n".join(difflib.unified_diff(expected_words, actual_text.split(), fromfile="Belegtext", tofile="DOCX", lineterm=""))
        raise ValueError(f"Textabweichung beim Setzen des Schriftsatzes:\n{diff}")


def build_pleading(number, path):
    sender, _ = STATIONERY[number]
    blocks = pleading_blocks(number)
    reference_line = next(value for kind, value in blocks if kind == "bezug" and value.startswith("Unser Zeichen:"))
    reference = reference_line.splitlines()[0].removeprefix("Unser Zeichen:").strip()
    doc = Document()
    configure_styles(doc, RGBColor.from_string(BRANDS[sender][1][1:]))
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin, section.bottom_margin = Cm(3.25), Cm(2.5)
    section.left_margin, section.right_margin = Cm(2.4), Cm(2.4)
    section.header_distance, section.footer_distance = Cm(1.05), Cm(0.85)
    add_letterhead(section, sender, reference)
    props = doc.core_properties
    title = next(value for kind, value in blocks if kind == "titel")
    props.title = f"Entwurf {title} · InkassoZentrale GmbH gegen Gottlieb von Altenhausen"
    props.subject = "Kaufpreisforderung nebst Nebenforderungen"
    props.author = BRANDS[sender][0]
    props.last_modified_by = ""
    props.comments = ""

    for kind, value in blocks:
        write_block(doc, kind, value, sender)

    payload = office_bytes(doc)
    verify_content(Document(io.BytesIO(payload)), blocks, sender, reference)
    path.write_bytes(payload)
    print(path)


def build():
    for number, path in FILES.items():
        build_pleading(number, path)
    print("Anträge, Vortrag, Ergänzungen, Anlagen und Absender geprüft.")


if __name__ == "__main__":
    build()
