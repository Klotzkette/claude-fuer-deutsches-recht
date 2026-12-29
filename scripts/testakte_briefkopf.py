#!/usr/bin/env python3
"""Briefkopf, Hausfarbe und Fusszeile fuer DOCX-Aktenstuecke (DIN-5008-Aufwertung).

Aktenstuecke sollen aussehen wie echte Post aus der Akte: eine Kanzlei hat
einen anderen Briefkopf als ein Landgericht, eine Pflegekasse oder der
Medizinische Dienst einen anderen als ein Seniorenstift, eine Arztpraxis oder
ein Handwerksbetrieb. Dieses Modul erkennt den Absender aus dem Dokument,
waehlt eine stabile, gedeckte Hausfarbe und setzt einen mehrspaltigen
DIN-5008-nahen Briefkopf auf Seite 1, eine dezente Folgeseiten-Kopfzeile sowie
eine strukturierte Fusszeile mit Seitenzahl.

Grundsaetze:
- Der Fliesstext bleibt Times New Roman 11 pt und schwarz.
- Gerichte und Behoerden werden nuechtern gesetzt, ohne bunte Akzentfarbe auf dem Namen.
- Die Hausfarbe wird deterministisch aus dem Absendernamen abgeleitet, damit
  dieselbe Institution ueber alle Aktenstuecke hinweg konsistent erscheint.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

PALETTE: tuple[tuple[str, str], ...] = (
    ("Dunkelblau", "1F3864"),
    ("Bordeaux", "7B2D3B"),
    ("Petrol", "11555F"),
    ("Waldgruen", "2C5230"),
    ("Anthrazit", "3B3F45"),
    ("Ocker", "8A6A1F"),
)
NEUTRAL = "3B3F45"
GREY = RGBColor(0x6B, 0x6B, 0x66)

KANZLEI = re.compile(
    r"(Rechtsanw[äa]lt\w*|Kanzlei|PartG|PartmbB|mbB|Anwaltskanzlei|Rechtsanwaltsgesellschaft|"
    r"Fachanw[äa]lt\w*\s+f[üu]r|Patentanw[äa]lt\w*|Steuerberat\w+|Wirtschaftspr[üu]f\w+)",
    re.IGNORECASE,
)
GERICHT = re.compile(
    r"((?:Amts|Land|Ober|Verwaltungs|Sozial|Arbeits|Finanz|Verfassungs|Patent)?gericht\w*"
    r"|Bundesgerichtshof|Bundesverfassungsgericht|Oberlandesgericht|Landgericht|Amtsgericht"
    r"|Staatsanwaltschaft|Notariat|Nachlassgericht|Insolvenzgericht|Registergericht)",
    re.IGNORECASE,
)
MD_DIENST = re.compile(
    r"(Medizinische[rn]?\s+Dienst(?:es)?\b|MD\s+(?:Bund|Nord|Westfalen|Rheinland|Hessen|Bayern|Niedersachsen|Berlin|Sachsen))",
    re.IGNORECASE,
)
BEHOERDE = re.compile(
    r"(Beh[öo]rde|Bundesamt|Landesamt|Versorgungsamt|Finanzamt|Jobcenter|Agentur f[üu]r Arbeit"
    r"|Ministerium|Senatsverwaltung|Stadtverwaltung|Landkreis|Gemeinde|Bauamt|Ordnungsamt"
    r"|Veterin[äa]ramt|Aufsichtsbeh[öo]rde|Regierungspr[äa]sidium|Bundesnetzagentur|BaFin"
    r"|Rentenversicherung|Berufsgenossenschaft|Datenschutzbeh[öo]rde|Landesverb[äa]nde)",
    re.IGNORECASE,
)
KASSE = re.compile(
    r"(Krankenkasse|BKK|AOK|Barmer|\b(?:TK|DAK|IKK)\b|Pflegekasse|Versicherung\w*|Versicherer|Krankenversicherung"
    r"|Unfallkasse|Zusatzversorgungskasse)",
    re.IGNORECASE,
)
PFLEGEEINRICHTUNG = re.compile(
    r"(Seniorenstift|Pflegeheim|Seniorenzentrum|Pflegedienst|Sozialstation|Tagespflege|Kurzzeitpflege|Residenz)",
    re.IGNORECASE,
)
ARZTPRAXIS = re.compile(
    r"(Praxis\s+(?:Dr\.|med\.|Dipl\.)|Gemeinschaftspraxis|Facharzt\w*|Hausarzt\w*|MVZ\b|Klinikum|Krankenhaus)",
    re.IGNORECASE,
)
NOTAR = re.compile(r"(Notar(?:in|iat)?\b|Urkundenrolle)", re.IGNORECASE)
SACHVERSTAENDIG = re.compile(
    r"(Sachverst[äa]ndig\w+|Gutachter\w*|Ingenieurb[üu]ro|Pr[üu]finstitut|Dipl\.-Ing\.|Sanit[äa]tshaus|Haustechnik|Meisterbetrieb)",
    re.IGNORECASE,
)
UNTERNEHMEN = re.compile(r"\b(GmbH|AG|KG|OHG|SE|e\.?\s?V\.?|gGmbH|UG)\b")

TYP_STIL = {
    "kanzlei": ("Rechtsanwaltskanzlei", True, True),
    "notariat": ("Notariat", True, True),
    "md": ("Sozialmedizinische Begutachtung und Qualitätsprüfung", True, False),
    "pflegeeinrichtung": ("Pflegeeinrichtung", True, False),
    "arztpraxis": ("Ärztliche Praxis / Medizinische Versorgung", True, False),
    "sachverstaendig": ("Sachverständigen- und Fachbetrieb", True, False),
    "unternehmen": ("Geschäftsleitung · Verwaltung", True, False),
    "kasse": ("Versicherungsträger", True, False),
    "gericht": ("Gericht", False, False),
    "behoerde": ("Verwaltungsbehörde", False, False),
    "neutral": ("Aktenstück", False, False),
}


@dataclass(frozen=True)
class Absender:
    name: str
    typ: str
    zusatz: str = ""

    @property
    def farbe(self) -> str:
        _label, farbig, _caps = TYP_STIL[self.typ]
        if not farbig:
            return NEUTRAL
        if self.typ == "md":
            return "2C5230"
        if self.typ == "kasse":
            return "11555F"
        digest = hashlib.sha256(self.name.lower().encode("utf-8")).hexdigest()
        return PALETTE[int(digest[:8], 16) % len(PALETTE)][1]

    @property
    def kapitaelchen(self) -> bool:
        return TYP_STIL[self.typ][2]


def classify(text: str) -> str:
    if NOTAR.search(text):
        return "notariat"
    if GERICHT.search(text):
        return "gericht"
    if MD_DIENST.search(text):
        return "md"
    if KANZLEI.search(text):
        return "kanzlei"
    if PFLEGEEINRICHTUNG.search(text):
        return "pflegeeinrichtung"
    if ARZTPRAXIS.search(text):
        return "arztpraxis"
    if BEHOERDE.search(text):
        return "behoerde"
    if KASSE.search(text):
        return "kasse"
    if SACHVERSTAENDIG.search(text):
        return "sachverstaendig"
    if UNTERNEHMEN.search(text):
        return "unternehmen"
    return "neutral"


def detect_absender(paragraphs: list[str]) -> Absender | None:
    kandidaten = [p.strip() for p in paragraphs[:8] if p.strip()]
    for zeile in kandidaten:
        if re.match(r"^(?:an|ans|zu Händen|Empfänger|Adressat)\b", zeile, re.I):
            break
        if len(zeile) > 160:
            continue
        typ = classify(zeile)
        if typ == "neutral":
            continue
        teile = [t.strip() for t in zeile.split(",") if t.strip()]
        kern = extract_entity(zeile, typ, teile)
        if not kern or not (3 <= len(kern) <= 90):
            continue
        zusatz = ", ".join(t for t in teile[1:] if t.lower() not in kern.lower())[:120]
        return Absender(name=kern, typ=typ, zusatz=zusatz)
    return None


FIRMA_NAME = re.compile(
    r"([A-ZÄÖÜ][\w.\-äöüß]*(?:\s+(?:&|und)\s+[A-ZÄÖÜ][\w.\-äöüß]*|\s+[A-ZÄÖÜ0-9][\w.\-äöüß]*){0,5}\s+"
    r"(?:gGmbH|GmbH\s*&\s*Co\.?\s*KG|GmbH|AG|SE|KGaA|KG|OHG|UG|mbH|PartG\s*mbB|PartG|mbB|KdöR|"
    r"Rechtsanwälte|Rechtsanwaltskanzlei|Steuerberater|Partnerschaft))"
)
NOTAR_NAME = re.compile(
    r"(Notar(?:in)?\s+(?:Dr\.\s+)?[A-ZÄÖÜ][\wäöüß-]+(?:\s+[A-ZÄÖÜ][\wäöüß-]+)?)"
)
ANWALT_SOLO = re.compile(
    r"((?:Rechtsanwalt|Rechtsanwältin|Fachanwalt|Fachanwältin|Patentanwalt|Patentanwältin"
    r"|Steuerberater|Steuerberaterin|Praxis\s+Dr\.\s+med\.)\s+(?:Dr\.\s+|Prof\.\s+Dr\.\s+)?"
    r"[A-ZÄÖÜ][\wäöüß-]+(?:\s+[A-ZÄÖÜ][\wäöüß-]+)?)"
)
GERICHT_NAME = re.compile(
    r"((?:Amts|Land|Ober(?:landes|verwaltungs)?|Verwaltungs|Sozial|Arbeits|Finanz|Bundesarbeits|"
    r"Bundessozial|Bundesfinanz|Bundesverwaltungs)gerichts?\w*\s+[A-ZÄÖÜ][\wäöüß-]+"
    r"|Bundesgerichtshof|Bundesverfassungsgericht"
    r"|Staatsanwaltschaft\s+[A-ZÄÖÜ][\wäöüß-]+)"
)
NUR_KENNUNG = re.compile(
    r"^(?:Urkundenrolle|Aktenzeichen|Az\.|Geschäftszeichen|Tgb\.|Js-Az|Beschluss:|Bruttovergütung)\b",
    re.IGNORECASE,
)


def extract_entity(zeile: str, typ: str, teile: list[str]) -> str:
    if NUR_KENNUNG.match(zeile.strip()):
        return ""
    if typ == "notariat":
        m = NOTAR_NAME.search(zeile)
        return m.group(1).strip() if m else ""
    if typ == "gericht":
        m = GERICHT_NAME.search(zeile)
        if m:
            name = m.group(1).strip()
            return re.sub(r"gerichts\s", "gericht ", name)
    if typ in {"unternehmen", "kanzlei", "kasse", "sachverstaendig", "pflegeeinrichtung", "arztpraxis"}:
        m = FIRMA_NAME.search(zeile) or ANWALT_SOLO.search(zeile)
        if m:
            return m.group(1).strip()
        if typ in {"kasse", "pflegeeinrichtung", "arztpraxis"} and teile:
            return re.sub(r"^#+\s*", "", teile[0]).strip()
        return ""
    kern = re.sub(r"^#+\s*", "", teile[0] if teile else zeile).strip()
    return re.split(r"\s+[—–-]\s+", kern)[0].strip()


def _rule(paragraph, hexcolor: str, *, top: bool = False, size: int = 8) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    for existing in pPr.findall(qn("w:pBdr")):
        pPr.remove(existing)
    borders = OxmlElement("w:pBdr")
    edge = OxmlElement("w:top" if top else "w:bottom")
    edge.set(qn("w:val"), "single")
    edge.set(qn("w:sz"), str(size))
    edge.set(qn("w:space"), "3")
    edge.set(qn("w:color"), hexcolor)
    borders.append(edge)
    pPr.append(borders)


def _page_field(paragraph) -> None:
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


def apply_briefkopf(doc, absender: Absender, aktenzeichen: str = "") -> None:
    """Setzt einen zweispaltigen DIN-5008-Briefkopf auf Seite 1, eine dezente
    Folgeseiten-Kopfzeile und eine linierte Fusszeile mit Seitenzahl."""
    farbe = RGBColor.from_string(absender.farbe)
    section = doc.sections[0]
    section.header_distance = Cm(1.15)
    section.footer_distance = Cm(1.0)
    section.different_first_page_header_footer = True

    # 1. Erste Seite: Zweispaltiger DIN-5008-Kopf
    first_h = section.first_page_header
    first_h.is_linked_to_previous = False
    for p in list(first_h.paragraphs)[1:]:
        p._element.getparent().remove(p._element)
    for t in list(first_h.tables):
        t._element.getparent().remove(t._element)
    first_h.paragraphs[0].text = ""
    first_h.paragraphs[0].paragraph_format.line_spacing = Pt(1)

    htab = first_h.add_table(rows=1, cols=2, width=Cm(16.0))
    htab.autofit = False
    htab.columns[0].width, htab.columns[1].width = Cm(10.2), Cm(5.8)
    htab.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_left, c_right = htab.rows[0].cells
    c_left.width = Cm(10.2)
    c_right.width = Cm(5.8)

    p_name = c_left.paragraphs[0]
    p_name.alignment = WD_ALIGN_PARAGRAPH.LEFT
    disp_name = absender.name.upper() if absender.kapitaelchen else absender.name
    r_name = p_name.add_run(disp_name)
    r_name.font.name = "Times New Roman"
    r_name.font.size = Pt(11.5 if absender.kapitaelchen else 12.5)
    r_name.font.bold = True
    r_name.font.color.rgb = farbe

    label = TYP_STIL[absender.typ][0]
    right_parts = [x for x in (absender.zusatz, aktenzeichen) if x]
    if right_parts and label not in right_parts:
        r_sub = c_left.add_paragraph().add_run(label)
        r_sub.font.name = "Times New Roman"
        r_sub.font.size = Pt(8.0)
        r_sub.font.color.rgb = GREY

    p_right = c_right.paragraphs[0]
    p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_right = p_right.add_run("\n".join(right_parts or [label]))
    r_right.font.name = "Times New Roman"
    r_right.font.size = Pt(8.0)
    r_right.font.color.rgb = GREY

    p_line = first_h.add_paragraph()
    _rule(p_line, absender.farbe, size=8 if absender.kapitaelchen else 6)

    # 2. Folgeseiten-Kopfzeile (auch in section.header fuer Kompatibilitaet mit docx_text)
    header = section.header
    header.is_linked_to_previous = False
    for old in list(header.paragraphs)[1:]:
        old._element.getparent().remove(old._element)
    kopf = header.paragraphs[0]
    kopf.text = ""
    kopf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    k_txt = f"{disp_name}   ·   {aktenzeichen}" if aktenzeichen else disp_name
    rk = kopf.add_run(k_txt)
    rk.font.name = "Times New Roman"
    rk.font.size = Pt(8.5)
    rk.font.bold = True
    rk.font.color.rgb = farbe
    _rule(kopf, absender.farbe, size=4)

    # 3. Fusszeilen (Seite 1 + Folgeseiten)
    footer_left = f"{absender.name} · {absender.zusatz}"[:88] if absender.zusatz else absender.name
    for ftr in (section.first_page_footer, section.footer):
        ftr.is_linked_to_previous = False
        fp = ftr.paragraphs[0]
        fp.text = ""
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp.paragraph_format.tab_stops.clear_all()
        fp.paragraph_format.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
        _rule(fp, absender.farbe, top=True, size=4)
        left = fp.add_run(footer_left)
        sep = fp.add_run("\tSeite ")
        _page_field(fp)
        for r in fp.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(8)
            r.font.color.rgb = GREY


AKTENZEICHEN = re.compile(
    r"(?:Aktenzeichen|Az\.|Geschäftszeichen|Urkundenrolle(?:\s+Nr\.?)?)[:\s]+"
    r"([A-Za-z0-9][^\n,;()]{2,32})",
    re.IGNORECASE,
)
GERICHTS_AZ = re.compile(r"\b((?:[IVX]+ )?\d{0,3}\s?[A-Za-z]{1,4}\s\d{1,5}/\d{2,4})\b")
MAX_KOPFZEILE = 120


def detect_aktenzeichen(paragraphs: list[str]) -> str:
    for p in paragraphs[:10]:
        zeile = p.strip()
        if not zeile or len(zeile) > MAX_KOPFZEILE:
            continue
        m = AKTENZEICHEN.search(zeile)
        if m:
            return re.sub(r"\s+", " ", m.group(0)).strip().rstrip(".")
        m = GERICHTS_AZ.search(zeile)
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
    return ""
