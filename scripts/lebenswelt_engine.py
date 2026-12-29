# -*- coding: utf-8 -*-
"""Lebenswelt-Testakten-Engine:
Erzeugt realistische, heterogene Kanzlei-Eingangsakten ('blühendes Leben') mit:
- DIN-5008-nahen Briefköpfen (Behörde/Pflegekasse, Kanzlei, Medizinischer Dienst,
  Pflegeheim/Pflegedienst, Arztpraxis, Handwerksbetrieb, Unternehmen) in PDF & DOCX
- Echten RFC-5322-E-Mails (.eml) mit eingebetteten MIME-Anhängen + Outlook-Druckansicht
- Smartphone-Chat-Screenshots (WhatsApp / Signal .png) + abfotografierten Handzetteln/Quittungen (.png)
- Unbereinigten Mandanten-/Einrichtungs-Arbeitsmappen (.xlsx mit mehreren Reitern & Gelbmarkierungen) + Roh-Exporten (.csv)
- Zerhackstückten Telefon-/Sekretariatsnotizen (.txt) & Fristenkalendereinträgen (.ics)
- Eingestreuten bearbeitbaren Kanzlei-Formatvorlagen (.docx, .odt, .xlsx) im Ordner Vorlagen/
- Durchgängiger Grundakte/-Struktur SOWOHL im Multi-Format-ZIP ALS AUCH im Einzel-PDF-ZIP
- Konsolidiertem Gesamt-PDF mit Lesezeichenbaum — strikt OHNE 'Testakte'-Erwähnung oder Disclaimer im Dokumentinneren.
"""

from __future__ import annotations

import csv
import hashlib
import io
import mimetypes
import os
import re
import subprocess
import tempfile
from datetime import date, datetime, time
from email.headerregistry import Address
from email.message import EmailMessage
from email.policy import SMTP
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from zoneinfo import ZoneInfo

import reportlab
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image as RLImage,
    KeepTogether,
    LongTable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from testakte_disclaimer import NOTICE_BYTES, NOTICE_FILENAME, NOTICE_MARKDOWN
from testakte_grundakte import check_intake_member
from testakte_file_filter import META_NAME_PARTS

HOUSE_THEMES = {
    "kasse": ("11555F", "Pflege- und Krankenkasse · Leistungsabteilung"),
    "behoerde": ("3B3F45", "Verwaltungsbehörde"),
    "gericht": ("2F3B4C", "Ordentliche Gerichtsbarkeit / Fachgerichtsbarkeit"),
    "md": ("2C5230", "Medizinischer Dienst · Sozialmedizinische Begutachtung"),
    "kanzlei": ("7B2D3B", "Rechtsanwälte · Fachanwälte"),
    "heim": ("1F3864", "Stationäre und ambulante Pflegeeinrichtung"),
    "arzt": ("1B4F72", "Facharztpraxis / Gemeinschaftspraxis"),
    "handwerk": ("8A6A1F", "Meisterbetrieb · Sanitär- und Rehatechnik"),
    "unternehmen": ("284B63", "Geschäftsleitung / Verwaltung"),
}


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def zip_add(zf: ZipFile, arcname: str, data: bytes) -> None:
    info = ZipInfo(arcname, (2026, 10, 15, 8, 0, 0))
    info.compress_type = ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    zf.writestr(info, data)


def stable_office_bytes(doc_or_wb) -> bytes:
    raw, out = io.BytesIO(), io.BytesIO()
    doc_or_wb.save(raw)
    with ZipFile(raw) as src, ZipFile(out, "w") as dst:
        for name in sorted(src.namelist()):
            blob = src.read(name)
            if name == "docProps/core.xml":
                blob = re.sub(
                    rb"(<dcterms:(?:created|modified)\b[^>]*>)[^<]+",
                    rb"\g<1>2026-10-15T08:00:00Z",
                    blob,
                )
            zip_add(dst, name, blob)
    return out.getvalue()


def _docx_border(paragraph, hex_color: str, *, top: bool = False, sz: int = 6) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    edge = OxmlElement("w:top" if top else "w:bottom")
    edge.set(qn("w:val"), "single")
    edge.set(qn("w:sz"), str(sz))
    edge.set(qn("w:space"), "3")
    edge.set(qn("w:color"), hex_color)
    borders.append(edge)
    pPr.append(borders)


def _docx_page_field(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    run.font.name = "Times New Roman"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x5A, 0x5E, 0x62)


def render_din5008_pdf(spec: dict) -> bytes:
    """Erzeugt einen realistischen mehrspaltigen DIN-5008-Brief / Bescheid / Gutachten als A4-PDF."""
    buf = io.BytesIO()
    role = spec.get("house_role", "unternehmen")
    accent_hex, default_sub = HOUSE_THEMES.get(role, HOUSE_THEMES["unternehmen"])
    accent = colors.HexColor("#" + accent_hex)
    muted = colors.HexColor("#555B61")
    ink = colors.HexColor("#1B1F23")
    pale = colors.HexColor("#D4DCE0")

    sender_name = spec["sender_name"]
    sender_sub = spec.get("sender_sub", default_sub)
    sender_lines = spec.get("sender_contact_lines", [])
    return_line = spec.get("return_line", f"{sender_name} · {sender_lines[0] if sender_lines else ''}")
    recipient_lines = spec.get("recipient_lines", [spec.get("an", "")])
    meta_pairs = spec.get("meta_pairs", [])
    footer_cols = spec.get("footer_cols", [])
    doc_date = date.fromisoformat(spec["datum"]).strftime("%d.%m.%Y")

    def on_page(c: Canvas, doc_obj):
        c.saveState()
        # DIN-5008 Falzmarken & Lochmarke links
        c.setStrokeColor(colors.HexColor("#B8C0C4"))
        c.setLineWidth(0.4)
        if doc_obj.page == 1:
            c.line(5 * mm, A4[1] - 105 * mm, 9 * mm, A4[1] - 105 * mm)
            c.line(5 * mm, A4[1] - 210 * mm, 9 * mm, A4[1] - 210 * mm)
        c.line(5 * mm, A4[1] - 148.5 * mm, 11 * mm, A4[1] - 148.5 * mm)

        if doc_obj.page > 1:
            c.setFont("Times-Bold", 9)
            c.setFillColor(accent if role != "behoerde" else ink)
            c.drawString(25 * mm, A4[1] - 14 * mm, sender_name[:65])
            c.setFont("Times-Roman", 8.5)
            c.setFillColor(muted)
            c.drawRightString(190 * mm, A4[1] - 14 * mm, f"{spec.get('aktenzeichen', '')} · Seite {doc_obj.page}")
            c.setStrokeColor(pale)
            c.setLineWidth(0.6)
            c.line(25 * mm, A4[1] - 16.5 * mm, 190 * mm, A4[1] - 16.5 * mm)

        # Fußzeile mit feiner Linie und bis zu 3 Spalten (Anschrift / Bank / Register- oder IK-Daten)
        c.setStrokeColor(accent)
        c.setLineWidth(0.7)
        c.line(25 * mm, 21 * mm, 190 * mm, 21 * mm)
        c.setFont("Times-Roman", 7.5)
        c.setFillColor(muted)
        if footer_cols:
            col_w = (165 * mm) / len(footer_cols)
            max_chars = 105 if len(footer_cols) == 1 else (72 if len(footer_cols) == 2 else 48)
            for idx, col_text in enumerate(footer_cols):
                x = 25 * mm + idx * col_w
                for l_idx, ln in enumerate(col_text.splitlines()[:3]):
                    c.drawString(x, (17.5 - l_idx * 3.2) * mm, ln[:max_chars])
        else:
            c.drawString(25 * mm, 16.5 * mm, sender_name[:95])
        c.drawRightString(190 * mm, 8.5 * mm, f"Seite {doc_obj.page}")
        c.restoreState()

    pdf = BaseDocTemplate(
        buf,
        pagesize=A4,
        title=spec["titel"],
        author=sender_name,
        subject=spec.get("gattung", "Schriftstück"),
        invariant=1,
        pageCompression=1,
    )
    frame = Frame(25 * mm, 24 * mm, 165 * mm, A4[1] - 41 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    pdf.addPageTemplates([PageTemplate(id="DIN5008", frames=[frame], onPage=on_page)])

    st_sender = ParagraphStyle("Sender", fontName="Times-Bold", fontSize=14, leading=16.5, textColor=accent if role != "gericht" else ink)
    st_sub = ParagraphStyle("Sub", fontName="Times-Roman", fontSize=8.6, leading=11.2, textColor=muted)
    st_ret = ParagraphStyle("Ret", fontName="Times-Roman", fontSize=7.5, leading=9.5, textColor=muted)
    st_addr = ParagraphStyle("Addr", fontName="Times-Roman", fontSize=10.5, leading=13.2, textColor=ink)
    st_meta = ParagraphStyle("Meta", fontName="Times-Roman", fontSize=8.8, leading=11.5, textColor=ink)
    st_subj = ParagraphStyle("Subj", fontName="Times-Bold", fontSize=11.2, leading=14.5, textColor=ink, spaceBefore=4, spaceAfter=6, keepWithNext=True)
    st_h2 = ParagraphStyle("H2", fontName="Times-Bold", fontSize=10.8, leading=14, textColor=accent if role in {"kanzlei", "kasse", "md", "heim"} else ink, spaceBefore=7, spaceAfter=3.5, keepWithNext=True)
    st_body = ParagraphStyle("Body", fontName="Times-Roman", fontSize=11, leading=14.5, textColor=ink, spaceAfter=5, allowWidows=0, allowOrphans=0)
    st_th = ParagraphStyle("TH", fontName="Times-Bold", fontSize=9.2, leading=11.8, textColor=colors.white)
    st_td = ParagraphStyle("TD", fontName="Times-Roman", fontSize=9.5, leading=12.2, textColor=ink)
    st_box = ParagraphStyle("Box", fontName="Times-Roman", fontSize=9.6, leading=13, textColor=ink)

    story = []
    # Kopfbereich: Links Absendername + Unterzeile, Rechts Kontaktblock
    left_head = [Paragraph(escape(sender_name.upper() if role == "kanzlei" else sender_name), st_sender), Paragraph(escape(sender_sub), st_sub)]
    right_head = [Paragraph("<br/>".join(escape(x) for x in sender_lines), st_sub)] if sender_lines else [Paragraph("", st_sub)]
    head_tbl = Table([[left_head, right_head]], colWidths=[103 * mm, 62 * mm])
    head_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, 0), 1.1, accent),
    ]))
    story.extend([head_tbl, Spacer(1, 4 * mm)])

    # Anschriftfeld (links 98 mm) + Bezugszeichenblock (rechts 67 mm)
    addr_cell = [
        Paragraph(f"<u>{escape(return_line[:78])}</u>", st_ret),
        Spacer(1, 1.8 * mm),
        Paragraph("<br/>".join(escape(x) for x in recipient_lines), st_addr),
    ]
    meta_rows = list(meta_pairs) + [("Datum", doc_date)]
    meta_html = "<br/>".join(f"<b>{escape(k)}:</b> {escape(v)}" for k, v in meta_rows)
    addr_tbl = Table([[addr_cell, [Paragraph(meta_html, st_meta)]]], colWidths=[98 * mm, 67 * mm])
    addr_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.extend([addr_tbl, Spacer(1, 5 * mm)])

    # Betreff
    story.append(Paragraph(escape(spec["titel"]), st_subj))
    if spec.get("bezug_zeile"):
        story.append(Paragraph(escape(spec["bezug_zeile"]), st_sub))
        story.append(Spacer(1, 2 * mm))

    # Abschnitte / Absätze / Tabellen / Rechtsbehelfsbelehrungskasten
    for block in spec.get("blocks", []):
        btype = block["type"]
        if btype == "new_sheet":
            story.append(PageBreak())
        elif btype == "p":
            story.append(Paragraph(escape(block["text"]).replace("\n", "<br/>"), st_body))
        elif btype == "h":
            story.append(Paragraph(escape(block["text"]), st_h2))
        elif btype == "table":
            headers = block["headers"]
            rows = block["rows"]
            col_widths = block.get("col_widths_mm")
            if col_widths:
                cws = [w * mm for w in col_widths]
            else:
                cws = [165 * mm / len(headers)] * len(headers)
            tdata = [[Paragraph(escape(str(h)), st_th) for h in headers]]
            for r in rows:
                tdata.append([Paragraph(escape(str(c)).replace("\n", "<br/>"), st_td) for c in r])
            t = LongTable(tdata, colWidths=cws, repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), accent),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7F8")]),
                ("GRID", (0, 0), (-1, -1), 0.35, pale),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ]))
            story.extend([Spacer(1, 1.5 * mm), t, Spacer(1, 2.5 * mm)])
        elif btype == "box":
            box_tbl = Table([[Paragraph(f"<b>{escape(block['title'])}</b><br/>{escape(block['text'])}", st_box)]], colWidths=[165 * mm])
            box_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F7F8")),
                ("BOX", (0, 0), (-1, -1), 0.6, accent),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.extend([Spacer(1, 1.5 * mm), KeepTogether([box_tbl]), Spacer(1, 2.5 * mm)])

    # Ein Abstandhalter hinter der letzten Tabelle darf keine leere Folgeseite erzeugen.
    if story and isinstance(story[-1], Spacer):
        story.pop()
    if spec.get("closing"):
        closing_flow = [Spacer(1, 2 * mm), Paragraph(escape(spec["closing"]).replace("\n", "<br/>"), st_body)]
        if story and isinstance(story[-1], Paragraph):
            prev = story.pop()
            story.append(KeepTogether([prev, *closing_flow]))
        else:
            story.extend(closing_flow)

    pdf.build(story)
    return buf.getvalue()


def render_din5008_docx_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt ein echtes bearbeitbares Word-Dokument (.docx) mit edlem Briefkopf + passendes A4-PDF."""
    role = spec.get("house_role", "kanzlei")
    accent_hex, default_sub = HOUSE_THEMES.get(role, HOUSE_THEMES["kanzlei"])
    accent_rgb = RGBColor.from_string(accent_hex)
    grey_rgb = RGBColor(0x5A, 0x5E, 0x62)
    ink_rgb = RGBColor(0x1B, 0x1F, 0x23)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin, sec.right_margin = Mm(25), Mm(20)
    sec.top_margin, sec.bottom_margin = Mm(20), Mm(22)
    sec.different_first_page_header_footer = True

    norm = doc.styles["Normal"]
    norm.font.name = "Times New Roman"
    norm.font.size = Pt(11)
    norm.font.color.rgb = ink_rgb
    norm.paragraph_format.space_after = Pt(6)
    norm.paragraph_format.line_spacing = 1.15

    sender_name = spec["sender_name"]
    sender_sub = spec.get("sender_sub", default_sub)
    doc.core_properties.title = spec["titel"]
    doc.core_properties.author = sender_name

    # Erste Seite Kopfzeile (zweispalitge Briefkopftabelle ohne Rahmen)
    fh = sec.first_page_header
    fh.is_linked_to_previous = False
    fh.paragraphs[0].text = ""
    htab = fh.add_table(rows=1, cols=2, width=Mm(165))
    htab.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_left, c_right = htab.rows[0].cells
    c_left.width, c_right.width = Mm(105), Mm(60)
    p_l1 = c_left.paragraphs[0]
    r_l1 = p_l1.add_run(sender_name.upper() if role == "kanzlei" else sender_name)
    r_l1.font.name = "Times New Roman"
    r_l1.font.size = Pt(13)
    r_l1.font.bold = True
    r_l1.font.color.rgb = accent_rgb
    p_l2 = c_left.add_paragraph()
    r_l2 = p_l2.add_run(sender_sub)
    r_l2.font.name = "Times New Roman"
    r_l2.font.size = Pt(8.5)
    r_l2.font.color.rgb = grey_rgb

    p_r = c_right.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_r = p_r.add_run("\n".join(spec.get("sender_contact_lines", [])))
    r_r.font.name = "Times New Roman"
    r_r.font.size = Pt(8)
    r_r.font.color.rgb = grey_rgb

    p_rule = fh.add_paragraph()
    _docx_border(p_rule, accent_hex, sz=8)

    # Folgeseiten-Kopfzeile
    sh = sec.header
    sh.is_linked_to_previous = False
    p_sh = sh.paragraphs[0]
    r_sh = p_sh.add_run(f"{sender_name}   ·   {spec.get('aktenzeichen', spec['titel'][:40])}")
    r_sh.font.name = "Times New Roman"
    r_sh.font.size = Pt(8.5)
    r_sh.font.color.rgb = grey_rgb
    _docx_border(p_sh, "D4DCE0", sz=4)

    # Fußzeile für Seite 1 und Folgeseiten
    footer_line = "   ·   ".join(x.replace("\n", " ") for x in spec.get("footer_cols", [sender_name]))[:115]
    for ftr in (sec.first_page_footer, sec.footer):
        ftr.is_linked_to_previous = False
        fp = ftr.paragraphs[0]
        fp.paragraph_format.tab_stops.add_tab_stop(Mm(165), WD_TAB_ALIGNMENT.RIGHT)
        _docx_border(fp, accent_hex, top=True, sz=6)
        r_f = fp.add_run(footer_line + "\tSeite ")
        r_f.font.name = "Times New Roman"
        r_f.font.size = Pt(8)
        r_f.font.color.rgb = grey_rgb
        _docx_page_field(fp)

    # Anschrift + Metadaten im Hauptteil
    if spec.get("recipient_lines") or spec.get("meta_pairs"):
        atab = doc.add_table(rows=1, cols=2)
        atab.alignment = WD_TABLE_ALIGNMENT.CENTER
        al, ar = atab.rows[0].cells
        al.width, ar.width = Mm(98), Mm(67)
        if spec.get("return_line"):
            pr = al.paragraphs[0]
            rr = pr.add_run(spec["return_line"])
            rr.font.size = Pt(7.5)
            rr.font.underline = True
            rr.font.color.rgb = grey_rgb
            pa = al.add_paragraph("\n".join(spec.get("recipient_lines", [])))
        else:
            pa = al.paragraphs[0]
            pa.text = "\n".join(spec.get("recipient_lines", []))
        for r in pa.runs:
            r.font.size = Pt(10.5)
        pm = ar.paragraphs[0]
        meta_rows = list(spec.get("meta_pairs", []))
        if spec.get("datum"):
            meta_rows.append(("Datum", date.fromisoformat(spec["datum"]).strftime("%d.%m.%Y")))
        for idx, (mk, mv) in enumerate(meta_rows):
            if idx:
                pm.add_run("\n")
            rk = pm.add_run(f"{mk}: ")
            rk.font.bold = True
            rk.font.size = Pt(9)
            rv = pm.add_run(mv)
            rv.font.size = Pt(9)
        doc.add_paragraph()

    # Betreff / Titel
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(8)
    p_title.paragraph_format.keep_with_next = True
    rt = p_title.add_run(spec["titel"])
    rt.font.bold = True
    rt.font.size = Pt(12)

    for block in spec.get("blocks", []):
        btype = block["type"]
        if btype == "h":
            ph = doc.add_paragraph()
            ph.paragraph_format.space_before = Pt(8)
            ph.paragraph_format.space_after = Pt(4)
            ph.paragraph_format.keep_with_next = True
            rh = ph.add_run(block["text"])
            rh.font.bold = True
            rh.font.size = Pt(11)
            rh.font.color.rgb = accent_rgb
        elif btype == "p":
            doc.add_paragraph(block["text"])
        elif btype == "box":
            pb = doc.add_paragraph()
            rb1 = pb.add_run(block["title"] + "\n")
            rb1.font.bold = True
            pb.add_run(block["text"])
        elif btype == "table":
            headers = block["headers"]
            rows = block["rows"]
            t = doc.add_table(rows=1 + len(rows), cols=len(headers))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for ci, h in enumerate(headers):
                cell = t.rows[0].cells[ci]
                p = cell.paragraphs[0]
                run = p.add_run(str(h))
                run.font.bold = True
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                shd = OxmlElement("w:shd")
                shd.set(qn("w:fill"), accent_hex)
                cell._tc.get_or_add_tcPr().append(shd)
            for ri, rdata in enumerate(rows, start=1):
                for ci, val in enumerate(rdata):
                    cell = t.rows[ri].cells[ci]
                    p = cell.paragraphs[0]
                    run = p.add_run(str(val))
                    run.font.size = Pt(9.5)
                    if ri % 2 == 0:
                        shd = OxmlElement("w:shd")
                        shd.set(qn("w:fill"), "F4F7F8")
                        cell._tc.get_or_add_tcPr().append(shd)
            doc.add_paragraph()

    if spec.get("closing"):
        doc.add_paragraph(spec["closing"])

    docx_bytes = stable_office_bytes(doc)
    pdf_bytes = render_din5008_pdf(spec)
    return docx_bytes, pdf_bytes


def render_odt_from_docx(docx_bytes: bytes) -> bytes:
    """Konvertiert eine bearbeitbare DOCX-Vorlage per LibreOffice sauber nach ODT."""
    with tempfile.TemporaryDirectory() as tmp:
        in_p = Path(tmp) / "vorlage.docx"
        in_p.write_bytes(docx_bytes)
        subprocess.run(
            [(os.environ.get("SOFFICE") or "soffice"), f"-env:UserInstallation={(Path(tmp) / 'profile').as_uri()}", "--headless", "--convert-to", "odt", "--outdir", tmp, str(in_p)],
            check=True,
            capture_output=True,
            timeout=60,
        )
        output = io.BytesIO()
        with ZipFile(Path(tmp) / "vorlage.odt") as src, ZipFile(output, "w") as dst:
            for name in src.namelist():
                data = src.read(name)
                if name == "meta.xml":
                    data = re.sub(rb"(<dc:date>)[^<]*", rb"\g<1>2026-10-15T08:00:00", data)
                if name == "settings.xml":
                    # Sitzungsabhängige Ansichtsgröße und Bearbeitungs-IDs entfallen.
                    data = re.sub(
                        rb'<config:config-item config:name="(?:ViewAreaWidth|ViewAreaHeight|RsidRoot|Rsid)" '
                        rb'config:type="(?:long|int)">-?\d+</config:config-item>', b"", data,
                    )
                if name == "mimetype":
                    dst.writestr(ZipInfo(name), data)
                else:
                    zip_add(dst, name, data)
        return output.getvalue()


def render_chat_png_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt einen realistischen WhatsApp-/Signal-Gruppen- oder Einzelchat-Screenshot + durchsuchbares PDF."""
    font_dir = Path(reportlab.__file__).parent / "fonts"
    f_reg = ImageFont.truetype(str(font_dir / "Vera.ttf"), 20)
    f_bold = ImageFont.truetype(str(font_dir / "VeraBd.ttf"), 19)
    f_small = ImageFont.truetype(str(font_dir / "Vera.ttf"), 15)
    f_head = ImageFont.truetype(str(font_dir / "VeraBd.ttf"), 23)
    dummy = ImageDraw.Draw(Image.new("RGB", (1, 1)))

    def wrap(txt: str, font, max_w: int) -> list[str]:
        out: list[str] = []
        for raw_line in txt.splitlines():
            cur = ""
            for w in raw_line.split():
                cand = f"{cur} {w}".strip()
                if cur and dummy.textlength(cand, font=font) > max_w:
                    out.append(cur)
                    cur = w
                else:
                    cur = cand
            if cur:
                out.append(cur)
        return out or [""]

    app = spec.get("app", "WhatsApp")
    is_signal = app.lower() == "signal"
    bg_col = "#ECE5DD" if not is_signal else "#EEF2F8"
    top_col = "#075E54" if not is_signal else "#2C467A"
    out_bubble = "#DCF8C6" if not is_signal else "#D8E4FF"

    msgs = spec["messages"]  # list of (sender, clock_str, text, is_me)
    rendered = []
    total_h = 138
    for sender, clk, body, is_me in msgs:
        w_lines = wrap(body, f_reg, 505)
        bh = (24 if not is_me else 6) + len(w_lines) * 27 + 28
        rendered.append((sender, clk, w_lines, is_me, bh))
        total_h += bh + 14

    img = Image.new("RGB", (740, total_h + 24), bg_col)
    d = ImageDraw.Draw(img)
    # Status bar + App bar
    d.rectangle((0, 0, 740, 30), fill="#054C44" if not is_signal else "#1F335A")
    d.text((22, 6), "08:42  ·  LTE  84%", font=f_small, fill="#E0E8E6")
    d.rectangle((0, 30, 740, 98), fill=top_col)
    d.text((24, 42), spec["chat_title"][:44], font=f_head, fill="white")
    d.text((24, 71), spec.get("chat_subtitle", f"{app}-Chatverlauf · Exportiert vom Mobiltelefon"), font=f_small, fill="#D4ECE8")

    # Date pill
    date_lbl = date.fromisoformat(spec["datum"]).strftime("%d.%m.%Y")
    d.rounded_rectangle((285, 108, 455, 134), 10, fill="#D4DFDC")
    d.text((370, 121), date_lbl, font=f_small, fill="#334148", anchor="mm")

    y = 146
    for sender, clk, w_lines, is_me, bh in rendered:
        x = 164 if is_me else 24
        d.rounded_rectangle((x, y, x + 552, y + bh), 14, fill=out_bubble if is_me else "#FFFFFF")
        cy = y + 10
        if not is_me:
            d.text((x + 16, cy), sender, font=f_bold, fill="#1F5C6E")
            cy += 24
        for ln in w_lines:
            d.text((x + 16, cy), ln, font=f_reg, fill="#1B2126")
            cy += 27
        if is_me:
            d.text((x + 512, y + bh - 10), clk, font=f_small, fill="#68767E", anchor="rb")
            # Vector double-check read receipt (no font glyph tofu!)
            cx, cy_tk = x + 518, y + bh - 16
            for dx in (0, 6):
                d.line([(cx + dx, cy_tk), (cx + dx + 4, cy_tk + 4), (cx + dx + 11, cy_tk - 5)], fill="#2B93D5", width=2)
        else:
            d.text((x + 536, y + bh - 10), clk, font=f_small, fill="#68767E", anchor="rb")
        y += bh + 14

    png_buf = io.BytesIO()
    img.save(png_buf, format="PNG", optimize=True)
    png_bytes = png_buf.getvalue()

    doc = SimpleDocTemplate_or_Base(spec["titel"], png_bytes, [f"[{clk}] {s}: {b}" for s, clk, b, _ in msgs])
    return png_bytes, doc


def render_handnote_photo_png_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt ein realistisches Smartphone-Foto eines linierten Handzettels / einer Quittung (.png + durchsuchbares PDF)."""
    font_dir = Path(reportlab.__file__).parent / "fonts"
    f_title = ImageFont.truetype(str(font_dir / "VeraBd.ttf"), 19)
    f_hand = ImageFont.truetype(str(font_dir / "VeraIt.ttf"), 17)
    f_small = ImageFont.truetype(str(font_dir / "Vera.ttf"), 15)
    dummy = ImageDraw.Draw(Image.new("RGB", (1, 1)))

    def wrap_line(txt: str, font, max_w: int) -> list[str]:
        out: list[str] = []
        cur = ""
        for w in txt.split():
            cand = f"{cur} {w}".strip()
            if cur and dummy.textlength(cand, font=font) > max_w:
                out.append(cur)
                cur = w
            else:
                cur = cand
        if cur:
            out.append(cur)
        return out or [""]

    # Expand raw lines with wrapping + inline ~struck~ handling
    visual_rows: list[tuple[list[tuple[str, bool]], int]] = []  # segments [(text, is_struck)]
    clean_transcript: list[str] = [spec["note_header"]]
    header_wrapped = wrap_line(spec["note_header"], f_title, 608)

    for ln in spec["lines"]:
        m = re.match(r"^~([^~]+)~\s*(.*)$", ln.strip())
        if m:
            struck_part, rest_part = m.group(1).strip(), m.group(2).strip()
            clean_transcript.append(
                f"(Durchgestrichen: {struck_part})" + (f" {rest_part}" if rest_part else "")
            )
            for sl in wrap_line(struck_part, f_hand, 605):
                visual_rows.append(([(sl, True)], 0))
            if rest_part:
                for rl in wrap_line(rest_part, f_hand, 605):
                    visual_rows.append(([(rl, False)], 0))
        else:
            clean_transcript.append(ln)
            for rl in wrap_line(ln, f_hand, 605):
                visual_rows.append(([(rl, False)], 0))

    paper_h = max(540, 86 + len(header_wrapped) * 26 + len(visual_rows) * 31 + 92)
    bg = Image.new("RGB", (820, paper_h + 100), "#D6CFC4")
    paper = Image.new("RGBA", (720, paper_h), (252, 249, 238, 255))
    pd = ImageDraw.Draw(paper)
    for ly in range(74, paper_h - 18, 31):
        pd.line((0, ly, 720, ly), fill=(195, 212, 230, 255), width=1)
    pd.line((68, 0, 68, paper_h), fill=(226, 155, 155, 255), width=2)
    pd.ellipse((545, paper_h - 175, 685, paper_h - 35), outline=(198, 174, 138, 95), width=4)

    hy = 28
    for hl in header_wrapped:
        pd.text((84, hy), hl, font=f_title, fill=(28, 42, 78, 255))
        hy += 25

    y = max(80, hy + 14)
    for segs, _ in visual_rows:
        cx = 84
        for seg_txt, is_struck in segs:
            col = (92, 98, 112, 255) if is_struck else (24, 38, 82, 255)
            pd.text((cx, y), seg_txt, font=f_hand, fill=col)
            w = pd.textlength(seg_txt, font=f_hand)
            if is_struck:
                pd.line((cx - 2, y + 10, cx + w + 3, y + 9), fill=(40, 52, 90, 255), width=2)
            cx += int(w) + 8
        y += 31

    if spec.get("footer_stamp"):
        sy = paper_h - 84
        pd.rectangle((430, sy, 692, sy + 64), outline=(130, 48, 48, 200), width=2)
        pd.text((442, sy + 10), spec["footer_stamp"], font=f_small, fill=(130, 48, 48, 220))

    rotated = paper.rotate(1.2, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", rotated.size, (40, 35, 30, 90)).filter(ImageFilter.GaussianBlur(6))
    bg_rgba = bg.convert("RGBA")
    bg_rgba.alpha_composite(shadow, (48, 52))
    bg_rgba.alpha_composite(rotated, (42, 44))
    final_img = bg_rgba.convert("RGB")

    png_buf = io.BytesIO()
    final_img.save(png_buf, format="PNG", optimize=True)
    png_bytes = png_buf.getvalue()
    pdf_bytes = SimpleDocTemplate_or_Base(spec["titel"], png_bytes, clean_transcript)
    return png_bytes, pdf_bytes


def SimpleDocTemplate_or_Base(title: str, png_bytes: bytes, searchable_lines: list[str]) -> bytes:
    """Bettet ein Bild auf A4 ein und führt darunter den les- und durchsuchbaren Volltexttranskriptblock."""
    buf = io.BytesIO()
    pdf = BaseDocTemplate(buf, pagesize=A4, title=title, invariant=1, pageCompression=1)
    frame = Frame(22 * mm, 20 * mm, 166 * mm, A4[1] - 38 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    pdf.addPageTemplates([PageTemplate(id="ImgPage", frames=[frame])])

    st_t = ParagraphStyle("ImgT", fontName="Times-Bold", fontSize=11.5, leading=14.5, spaceAfter=6)
    st_s = ParagraphStyle("ImgS", fontName="Times-Roman", fontSize=9.2, leading=12.5, textColor=colors.HexColor("#2C353D"), spaceAfter=3)

    ir = ImageReader(io.BytesIO(png_bytes))
    iw, ih = ir.getSize()
    max_w, max_h = 152 * mm, 145 * mm
    scale = min(max_w / iw, max_h / ih)
    story = [
        Paragraph(escape(title), st_t),
        RLImage(io.BytesIO(png_bytes), width=iw * scale, height=ih * scale),
        Spacer(1, 4 * mm),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CFD8DC"), spaceAfter=4),
    ]
    for ln in searchable_lines:
        story.append(Paragraph(escape(ln), st_s))
    pdf.build(story)
    return buf.getvalue()


def render_eml_and_pdf(spec: dict, attachment: tuple[str, bytes] | None = None) -> tuple[bytes, bytes]:
    """Erzeugt eine echte RFC-5322-E-Mail (.eml) inkl. optionalem MIME-Anhang + realistischem E-Mail-Ausdruck (.pdf)."""
    msg = EmailMessage(policy=SMTP)
    msg["From"] = Address(display_name=spec["from_name"], addr_spec=spec["from_addr"])
    msg["To"] = Address(display_name=spec["to_name"], addr_spec=spec["to_addr"])
    if spec.get("cc_addr"):
        msg["Cc"] = Address(display_name=spec.get("cc_name", ""), addr_spec=spec["cc_addr"])
    dt = datetime.combine(
        date.fromisoformat(spec["datum"]),
        time.fromisoformat(spec.get("uhrzeit", "09:18")),
        tzinfo=ZoneInfo("Europe/Berlin"),
    )
    msg["Date"] = format_datetime(dt)
    msg["Subject"] = spec["titel"]
    msg["Message-ID"] = f"<{sha256_hex((spec['titel'] + spec['datum']).encode())[:24]}@mandantenpost.example>"
    if spec.get("in_reply_to"):
        msg["In-Reply-To"] = spec["in_reply_to"]
        msg["References"] = spec["in_reply_to"]

    body_txt = "\n\n".join(spec["paragraphs"])
    msg.set_content(body_txt, charset="utf-8")

    att_label = "Keine"
    if attachment is not None:
        att_name, att_bytes = attachment
        att_label = att_name
        mtype = mimetypes.guess_type(att_name)[0] or "application/octet-stream"
        maintype, subtype = mtype.split("/", 1)
        msg.add_attachment(att_bytes, maintype=maintype, subtype=subtype, filename=att_name)
        msg.set_boundary("aktenpost-" + sha256_hex(att_bytes)[:32])

    eml_bytes = msg.as_bytes()

    # PDF-Druckansicht im realistischen E-Mail-Client-Layout
    buf = io.BytesIO()
    pdf = BaseDocTemplate(buf, pagesize=A4, title=spec["titel"], author=spec["from_name"], invariant=1, pageCompression=1)
    frame = Frame(22 * mm, 22 * mm, 166 * mm, A4[1] - 42 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    pdf.addPageTemplates([PageTemplate(id="Mail", frames=[frame])])

    st_subj = ParagraphStyle("MSubj", fontName="Helvetica-Bold", fontSize=12.5, leading=16, spaceAfter=6)
    st_hdr = ParagraphStyle("MHdr", fontName="Helvetica", fontSize=9.2, leading=13, textColor=colors.HexColor("#222A30"))
    st_body = ParagraphStyle("MBody", fontName="Times-Roman", fontSize=10.8, leading=14.8, spaceAfter=6)
    st_quote = ParagraphStyle("MQuote", fontName="Times-Italic", fontSize=9.8, leading=13.5, leftIndent=10, textColor=colors.HexColor("#455058"), spaceAfter=5)

    hdr_lines = [
        f"<b>Von:</b> {escape(spec['from_name'])} &lt;{escape(spec['from_addr'])}&gt;",
        f"<b>Gesendet:</b> {dt.strftime('%d.%m.%Y %H:%M')} Uhr",
        f"<b>An:</b> {escape(spec['to_name'])} &lt;{escape(spec['to_addr'])}&gt;",
    ]
    if spec.get("cc_addr"):
        hdr_lines.append(f"<b>Cc:</b> {escape(spec.get('cc_name', ''))} &lt;{escape(spec['cc_addr'])}&gt;")
    hdr_lines.append(f"<b>Betreff:</b> {escape(spec['titel'])}")
    if attachment is not None:
        hdr_lines.append(f"<b>Anlagen:</b> {escape(att_label)}")

    hdr_box = Table([[Paragraph("<br/>".join(hdr_lines), st_hdr)]], colWidths=[166 * mm])
    hdr_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F2F5F7")),
        ("LINEBELOW", (0, 0), (-1, -1), 0.8, colors.HexColor("#344D69")),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    story = [Paragraph(escape(spec["titel"]), st_subj), hdr_box, Spacer(1, 5 * mm)]
    for p in spec["paragraphs"]:
        style = st_quote if p.lstrip().startswith((">", "--- Ursprüngliche Nachricht", "Von:")) else st_body
        story.append(Paragraph(escape(p).replace("\n", "<br/>"), style))
    pdf.build(story)
    return eml_bytes, buf.getvalue()


def render_xlsx_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt eine mehrblättrige Arbeitsmappe (.xlsx) inkl. realistischer Notizspalten/Gelbmarkierungen + A4-PDF."""
    wb = Workbook()
    wb.remove(wb.active)
    thin = Side(border_style="thin", color="CFD8DC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    pdf_blocks = []
    for s_idx, sheet in enumerate(spec["sheets"]):
        ws = wb.create_sheet(title=sheet["name"][:31])
        ws.append([sheet["title"]])
        ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="1F3864")
        ws.append([sheet.get("subtitle", "")])
        ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="5A5E62")
        ws.append([])

        headers = sheet["headers"]
        ws.append(headers)
        for col_i in range(1, len(headers) + 1):
            c = ws.cell(4, col_i)
            c.fill = PatternFill("solid", fgColor="1F3864")
            c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            c.alignment = Alignment(vertical="top", wrap_text=True)

        highlight_rows = set(sheet.get("highlight_rows", []))
        for r_idx, row in enumerate(sheet["rows"], start=1):
            ws.append(list(row))
            excel_r = 4 + r_idx
            for col_i, val in enumerate(row, start=1):
                cell = ws.cell(excel_r, col_i)
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.font = Font(name="Calibri", size=10)
                if isinstance(val, float):
                    cell.number_format = "#,##0.00"
                if r_idx in highlight_rows:
                    cell.fill = PatternFill("solid", fgColor="FFF8CC")

        for col_i in range(1, len(headers) + 1):
            max_len = max(len(str(ws.cell(r, col_i).value or "")) for r in range(4, ws.max_row + 1))
            ws.column_dimensions[get_column_letter(col_i)].width = min(46, max(14, max_len + 3))
        ws.freeze_panes = "A5"

        if s_idx and spec.get("separate_sheet_pages"):
            pdf_blocks.append({"type": "new_sheet"})
        pdf_blocks.append({"type": "h", "text": f"{s_idx + 1}. Tabellenblatt „{sheet['name']}“ — {sheet['title']}"})
        if sheet.get("subtitle"):
            pdf_blocks.append({"type": "p", "text": sheet["subtitle"]})
        fmt_rows = [
            [f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(v, float) else str(v) for v in r]
            for r in sheet["rows"]
        ]
        pdf_blocks.append({"type": "table", "headers": headers, "rows": fmt_rows})

    xlsx_bytes = stable_office_bytes(wb)
    pdf_bytes = render_din5008_pdf({
        "house_role": spec.get("house_role", "unternehmen"),
        "sender_name": spec["von"],
        "sender_sub": "Tabellenauswertung / Mandantenaufstellung",
        "recipient_lines": [spec.get("an", "Zur Akte")],
        "datum": spec["datum"],
        "titel": spec["titel"],
        "blocks": pdf_blocks,
    })
    return xlsx_bytes, pdf_bytes


def render_csv_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt einen echten Semikolon-CSV-Rohdatenexport + lesbares A4-PDF."""
    sio = io.StringIO(newline="")
    writer = csv.writer(sio, delimiter=";", lineterminator="\n")
    writer.writerow(spec["headers"])
    writer.writerows(spec["rows"])
    csv_bytes = sio.getvalue().encode("utf-8-sig")

    pdf_bytes = render_din5008_pdf({
        "house_role": spec.get("house_role", "unternehmen"),
        "sender_name": spec["von"],
        "sender_sub": "CSV-Rohdatenexport",
        "recipient_lines": [spec.get("an", "Buchhaltung / Akte")],
        "datum": spec["datum"],
        "titel": spec["titel"],
        "blocks": [
            {"type": "p", "text": spec.get("hinweis", "Unveränderter Systemexport (Trennzeichen Semikolon).")},
            {"type": "table", "headers": spec["headers"], "rows": [[str(x) for x in r] for r in spec["rows"]]},
        ],
    })
    return csv_bytes, pdf_bytes


def render_txt_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt eine knappe, realistische Sekretariats-/Telefonnotiz (.txt) + A4-PDF."""
    txt_content = "\n".join(spec["lines"]).strip() + "\n"
    txt_bytes = txt_content.encode("utf-8")
    pdf_bytes = render_din5008_pdf({
        "house_role": "kanzlei",
        "sender_name": spec["von"],
        "sender_sub": "Telefon- und Eingangsnotiz (unredigiert)",
        "recipient_lines": [spec["an"]],
        "datum": spec["datum"],
        "titel": spec["titel"],
        "blocks": [{"type": "p", "text": ln} for ln in spec["lines"] if ln.strip()],
    })
    return txt_bytes, pdf_bytes


def render_ics_and_pdf(spec: dict) -> tuple[bytes, bytes]:
    """Erzeugt einen echten iCalendar-Fristen-/Termineintrag (.ics) + A4-PDF."""
    uid = sha256_hex((spec["titel"] + spec["datum"]).encode())[:20] + "@fristenkalender.example"
    dt_str = spec["datum"].replace("-", "")
    def calendar_text(value: str) -> str:
        return (value.replace("\\", "\\\\").replace(",", "\\,")
                .replace(";", "\\;").replace("\n", "\\n"))

    def fold(line: str):
        part = ""
        for char in line:
            if len((part + char).encode()) > 75:
                # Das führende Leerzeichen der Folgezeile entfällt beim Entfalten.
                prefix = part.rstrip(" ") or part
                yield prefix
                part = " " + part[len(prefix):]
            part += char
        yield part

    ics_lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Kanzlei Fristenbuch//DE",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{spec['erstellt']}T080000Z",
        f"DTSTART;VALUE=DATE:{dt_str}",
        f"SUMMARY:{calendar_text(spec['summary'])}",
        f"DESCRIPTION:{calendar_text(spec['description'])}",
        "END:VEVENT",
        "END:VCALENDAR",
        "",
    ]
    ics_bytes = "\r\n".join(piece for line in ics_lines for piece in fold(line)).encode("utf-8")
    pdf_bytes = render_din5008_pdf({
        "house_role": "kanzlei",
        "sender_name": spec["von"],
        "sender_sub": "Kalender- und Fristeneintrag (.ics)",
        "recipient_lines": [spec["an"]],
        "datum": spec["datum"],
        "titel": spec["titel"],
        "blocks": [
            {"type": "p", "text": f"Kalendereintrag zum {date.fromisoformat(spec['datum']).strftime('%d.%m.%Y')}: {spec['summary']}"},
            {"type": "p", "text": spec["description"]},
        ],
    })
    return ics_bytes, pdf_bytes


def assemble_case_bundle(case_spec: dict, testakten_root: Path, dist_root: Path) -> dict:
    """Baut für eine Testakte den kompletten Repo-Ordner unter testakten/<slug>/ sowie beide Release-ZIPs unter dist/:
    1. <dist_root>/testakte-<slug>.zip            ('blühendes Leben' in heterogenen Formaten: Grundakte/ + Nachreichungen/ + Vorlagen/)
    2. <dist_root>/testakte-<slug>-einzelpdfs.zip ('PDF-Sammlung' mit exakt derselben Grundakte/-Ordnerstruktur!)
    3. <testakten_root>/<slug>/gesamt-pdf/<slug>_gesamt.pdf (konsolidiertes, mit Lesezeichen versehenes Gesamt-PDF ohne Disclaimer-Seite)
    4. <testakten_root>/<slug>/{Grundakte,Nachreichungen,Vorlagen}/... + README.md (direkt repo-kompatibel)
    """
    slug = case_spec["slug"]
    case_dir = testakten_root / slug
    (case_dir / "gesamt-pdf").mkdir(parents=True, exist_ok=True)
    dist_root.mkdir(parents=True, exist_ok=True)

    native_files: dict[str, bytes] = {}
    pdf_files: dict[str, bytes] = {}
    ordered_pdfs: list[tuple[str, str, bytes]] = []  # (folder, bookmark_title, pdf_bytes)

    # First pass: non-EML items so EML items can embed any generated native file as real MIME attachment!
    built_items: dict[str, tuple[str, bytes, bytes, str]] = {}
    for item in case_spec["items"]:
        if item["kind"] == "eml":
            continue
        folder = item["folder"]  # Grundakte | Nachreichungen | Vorlagen
        stem = item["stem"]
        kind = item["kind"]
        if kind == "pdf_doc":
            pdf_b = render_din5008_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.pdf", pdf_b, pdf_b, item["titel"])
        elif kind == "docx_doc":
            docx_b, pdf_b = render_din5008_docx_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.docx", docx_b, pdf_b, item["titel"])
            if item.get("also_odt"):
                odt_b = render_odt_from_docx(docx_b)
                odt_spec = {**item, "sender_sub": "Bearbeitbare LibreOffice-Formatvorlage (.odt) · Times New Roman 11 pt"}
                odt_pdf_b = render_din5008_pdf(odt_spec)
                built_items[item["id"] + "_odt"] = (f"{folder}/{stem}.odt", odt_b, odt_pdf_b, item["titel"] + " (ODT-Vorlage)")
        elif kind == "chat_png":
            png_b, pdf_b = render_chat_png_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.png", png_b, pdf_b, item["titel"])
        elif kind == "photo_note_png":
            png_b, pdf_b = render_handnote_photo_png_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.png", png_b, pdf_b, item["titel"])
        elif kind == "xlsx":
            xlsx_b, pdf_b = render_xlsx_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.xlsx", xlsx_b, pdf_b, item["titel"])
        elif kind == "csv":
            csv_b, pdf_b = render_csv_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.csv", csv_b, pdf_b, item["titel"])
        elif kind == "txt":
            txt_b, pdf_b = render_txt_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.txt", txt_b, pdf_b, item["titel"])
        elif kind == "ics":
            ics_b, pdf_b = render_ics_and_pdf(item)
            built_items[item["id"]] = (f"{folder}/{stem}.ics", ics_b, pdf_b, item["titel"])
        else:
            raise ValueError(f"Unknown kind: {kind}")

    # Second pass: EML items (with optional real MIME attachment from built_items)
    for item in case_spec["items"]:
        if item["kind"] != "eml":
            continue
        folder = item["folder"]
        stem = item["stem"]
        att = None
        if item.get("attach_id"):
            att_rel, att_bytes, _, _ = built_items[item["attach_id"]]
            att = (Path(att_rel).name, att_bytes)
        eml_b, pdf_b = render_eml_and_pdf(item, attachment=att)
        built_items[item["id"]] = (f"{folder}/{stem}.eml", eml_b, pdf_b, item["titel"])

    # Assemble in exact chronological / item order (Grundakte -> Nachreichungen -> Vorlagen)
    stage_order = {"Grundakte": 0, "Nachreichungen": 1, "Vorlagen": 2}
    ordered_keys = []
    for item in case_spec["items"]:
        ordered_keys.append(item["id"])
        if item["id"] + "_odt" in built_items:
            ordered_keys.append(item["id"] + "_odt")
    ordered_keys.sort(key=lambda k: (stage_order[built_items[k][0].split("/", 1)[0]], built_items[k][0]))

    for k in ordered_keys:
        rel_native, nat_b, pdf_b, bmark = built_items[k]
        # Avoid identical binary duplicates inside case_dir when attach_id embeds an existing file:
        # native_files holds each source file once on disk and in ZIP
        if rel_native.startswith("Grundakte/"):
            check_intake_member(rel_native, nat_b)
        if rel_native in native_files or any(part in Path(rel_native).stem.lower() for part in META_NAME_PARTS):
            raise ValueError(rel_native)
        native_files[rel_native] = nat_b
        out_disk = case_dir / rel_native
        out_disk.parent.mkdir(parents=True, exist_ok=True)
        out_disk.write_bytes(nat_b)

        # In PDF-Sammlung: exakt dieselbe Grundakte/ Nachreichungen/ Vorlagen/-Ordnerstruktur!
        p_rel = Path(rel_native)
        rel_pdf = p_rel.with_suffix(".pdf").as_posix()
        if sum(Path(val[0]).with_suffix(".pdf") == Path(rel_pdf) for val in built_items.values()) > 1:
            rel_pdf = p_rel.with_name(p_rel.name + ".pdf").as_posix()
        pdf_files[rel_pdf] = pdf_b
        ordered_pdfs.append((p_rel.parts[0], f"{p_rel.parts[0]} · {p_rel.stem}: {bmark}", pdf_b))

    native_zip_path = dist_root / f"testakte-{slug}.zip"
    with ZipFile(native_zip_path, "w") as zf:
        zip_add(zf, NOTICE_FILENAME, NOTICE_BYTES)
        for name, blob in native_files.items():
            zip_add(zf, name, blob)

    einzelpdf_zip_path = dist_root / f"testakte-{slug}-einzelpdfs.zip"
    with ZipFile(einzelpdf_zip_path, "w") as zf:
        zip_add(zf, NOTICE_FILENAME, NOTICE_BYTES)
        for name, blob in pdf_files.items():
            zip_add(zf, name, blob)

    # Build consolidated Gesamt-PDF (with stage & document outlines, ZERO disclaimer inside PDF!)
    writer = PdfWriter()
    writer.add_metadata({"/Aktenbestand": inventory(native_files), "/Title": case_spec["titel"], "/Subject": case_spec.get("rechtsgebiet", "Arbeitsakte")})
    total_pages = 0
    stage_parents = {}
    for folder, bmark, pdf_b in ordered_pdfs:
        reader = PdfReader(io.BytesIO(pdf_b))
        first_page = total_pages
        for pg in reader.pages:
            writer.add_page(pg)
        total_pages += len(reader.pages)
        if folder not in stage_parents:
            stage_parents[folder] = writer.add_outline_item(folder, first_page)
        writer.add_outline_item(bmark[:90], first_page, parent=stage_parents[folder])

    gesamt_buf = io.BytesIO()
    writer.write(gesamt_buf)
    gesamt_bytes = gesamt_buf.getvalue()
    gesamt_pdf_path = case_dir / "gesamt-pdf" / f"{slug}_gesamt.pdf"
    gesamt_pdf_path.write_bytes(gesamt_bytes)

    # Write case README.md with reserved-example-contacts + exact bilingual disclaimer right above table
    readme_md = f"""# {case_spec['titel']}

<!-- reserved-example-contacts -->

{download_section(slug, total_pages)}

## 1. Sachverhalt

{case_spec['kurzbeschreibung']}

## 2. Mit der Grundakte beginnen

**Arbeitsauftrag** {case_spec['auftrag']}

## 3. Nachreichungen und Formatvorlagen

{case_spec['fortsetzung']}
"""
    from aktenarbeit_einstiege import mit_verweisen
    readme_md = mit_verweisen(readme_md, f"testakten/{slug}/README.md", [slug])
    (case_dir / "README.md").write_text(readme_md, encoding="utf-8")

    return {
        "slug": slug,
        "titel": case_spec["titel"],
        "native_files": len(native_files),
        "pdf_files": len(pdf_files),
        "pages": total_pages,
        "formats": sorted({Path(k).suffix.lower() for k in native_files}),
        "sha256": {
            native_zip_path.name: sha256_hex(native_zip_path.read_bytes()),
            einzelpdf_zip_path.name: sha256_hex(einzelpdf_zip_path.read_bytes()),
            gesamt_pdf_path.name: sha256_hex(gesamt_bytes),
        },
    }


def inventory(originals: dict[str, bytes]) -> str:
    """Bindet die Druckfassungen an die Originaldateien und ihre Ablage."""
    return sha256_hex("".join(
        f"{sha256_hex(data)}  {name}\n" for name, data in sorted(originals.items())
    ).encode())


def case_prints(case: Path, pairs: list[tuple[Path, str]]):
    """Erhält Chat-Transkripte, Druckbereiche und Briefköpfe beim zentralen ZIP-Bau."""
    pdf = PdfReader(case / "gesamt-pdf" / f"{case.name}_gesamt.pdf")
    files = {path.relative_to(case).as_posix(): path.read_bytes() for path, _ in pairs}
    if pdf.metadata.get("/Aktenbestand") != inventory(files):
        raise ValueError(f"{case.name}: Lesefassung und Originale neu erstellen")
    items = [item for level in pdf.outline if isinstance(level, list) for item in level]
    starts = [pdf.get_destination_page_number(item) for item in items] + [len(pdf.pages)]
    if not items or starts[0] != 0:
        raise ValueError(f"{case.name}: Anfang der Lesefassung fehlt")
    for i, ((path, arc), item) in enumerate(zip(pairs, items, strict=True)):
        if not item.title.startswith(f"{path.parent.name} · {path.stem}: "[:90]) or starts[i] >= starts[i+1]:
            raise ValueError(f"Unpassendes Lesezeichen für {arc}")
        writer = PdfWriter()
        for page in pdf.pages[starts[i]:starts[i+1]]:
            writer.add_page(page)
        out = io.BytesIO()
        writer.write(out)
        yield arc, out.getvalue()


def download_section(slug: str, total_pages: int) -> str:
    """Gemeinsamer Block für den Aktenbau und den zentralen README-Generator."""
    from release_routing import case_asset_url

    return f"""<!-- BEGIN gesamt-pdf-section (autogen) -->
## Akte komplett herunterladen

[Testakten-Übersicht](../README.md) · [Repository-Start](../../README.md) · [Plugin-Katalog](../../README.md#was-ist-drin) · [Download-Index](../../ASSET_INDEX.md)

Entpacken Sie das Akten-ZIP oder die Einzel-PDF-Sammlung und laden Sie für den ersten Arbeitsauftrag ausschließlich den Ordner `Grundakte/`. Dort liegen die ungefilterten Eingangsunterlagen zu Mandatsbeginn. Später hinzutretende Belege liegen getrennt unter `Nachreichungen/`; passende bearbeitbare Kanzlei-Formatvorlagen stehen als Kopie unter `Vorlagen/` bereit.

{NOTICE_MARKDOWN}

| Fassung | Inhalt und Ordnerstruktur | Quelle |
| --- | --- | --- |
| **Akten-ZIP mit Originalformaten** | Heterogene Originaldateien (`.eml` mit Anhängen, `.docx`, `.xlsx`, `.csv`, `.pdf`, `.png`, `.txt`, `.ics`, `.odt`) gegliedert in `Grundakte/`, `Nachreichungen/` und `Vorlagen/` | [`testakte-{slug}.zip`]({case_asset_url(slug)}) |
| **PDF-Sammlung (Einzel-PDF-ZIP)** | Jedes Aktenstück als einzeln durchsuchbare A4-PDF — ebenfalls gegliedert in `Grundakte/`, `Nachreichungen/` und `Vorlagen/` | [`testakte-{slug}-einzelpdfs.zip`]({case_asset_url(slug, "-einzelpdfs")}) |
| **Gesamt-PDF** | Konsolidierte Lese- und Druckfassung sämtlicher Aktenstufen mit Lesezeichenbaum (`{total_pages}` Seiten) | [`gesamt-pdf/{slug}_gesamt.pdf`](gesamt-pdf/{slug}_gesamt.pdf) |

English: Start with the `Grundakte/` folder in either the original-format ZIP or the individual-PDF ZIP. Later supplementary records are stored separately under `Nachreichungen/`, and editable law-firm templates are provided under `Vorlagen/`.
<!-- END gesamt-pdf-section (autogen) -->"""
