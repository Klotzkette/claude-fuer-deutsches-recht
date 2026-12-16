"""Länderhandbücher setzen. Verbindet SKILL.md und die lokale Verfassungslesefassung."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import json
import re
import unicodedata
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph

ROOT = Path(__file__).resolve().parents[1]
FACH = ROOT / "landesverfassungsrecht"
LAENDER = json.loads((ROOT / "scripts/data/landesverfassungsrecht/faelle.json").read_text())
NAVY, TEAL, MUTED = "#122C43", "#006D6A", "#405A71"
WIDTH, HEIGHT = A5
LEFT, FLOOR = 47, 45


def fonts():
    pdfmetrics.registerFont(TTFont("Ziffer", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
    for style, name in (("Serif", "LiberationSerif-Regular"), ("SerifBold", "LiberationSerif-Bold"),
                        ("Sans", "LiberationSans-Regular"), ("SansBold", "LiberationSans-Bold")):
        path = next(Path("/usr/share/fonts/truetype").glob(f"liberation*/{name}.ttf"))
        pdfmetrics.registerFont(TTFont(style, str(path)))


def style(font, size, leading, tint, before=0, after=6, **kwargs):
    return ParagraphStyle(font, fontName=font, fontSize=size, leading=leading, textColor=HexColor(tint),
                          spaceBefore=before, spaceAfter=after, allowWidows=0, allowOrphans=0, **kwargs)


def running(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(HexColor(TEAL))
    canvas.setLineWidth(1)
    canvas.line(LEFT, HEIGHT - 40, WIDTH - LEFT, HEIGHT - 40)
    canvas.setFillColor(HexColor(NAVY))
    canvas.setFont("SansBold", 8)
    canvas.drawString(LEFT, HEIGHT - 31, "LANDESVERFASSUNGSRECHT")
    canvas.drawRightString(WIDTH - LEFT, HEIGHT - 31, doc.land)
    canvas.setFillColor(HexColor(MUTED))
    canvas.setFont("Sans", 8)
    canvas.drawString(LEFT, 26, doc.section)
    canvas.setFont("SansBold", 9)
    canvas.drawRightString(WIDTH - LEFT, 26, str(doc.page))
    canvas.restoreState()


class Handbook(BaseDocTemplate):
    section = "Fallbearbeitung"
    serial = 0

    def afterFlowable(self, flowable):
        if not hasattr(flowable, "depth"):
            return
        level = flowable.depth
        title = flowable.getPlainText()
        if level == 0:
            self.section = title
        self.serial += 1
        ref = f"sec{self.serial}"
        self.canv.bookmarkPage(ref)
        self.canv.addOutlineEntry(title, ref, level, closed=True)


def inline(text):
    def link(m):
        label, url = m.groups()
        if not url.startswith(("https://", "http://")):
            return escape(label)
        return f'<link color="{TEAL}" href={quoteattr(url)}><u>{escape(label)}</u></link>'
    pattern = re.compile(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()]*\))+)\)")
    result, start = "", 0
    for m in pattern.finditer(text):
        result += escape(text[start:m.start()]) + link(m)
        start = m.end()
    # Die Liberation-Schrift enthält die hochgestellte Null der Hamburger Satznummern nicht.
    text_out = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", r'<font name="Ziffer">\1</font>', result + escape(text[start:]))
    return re.sub(r"\*\*([^*]+)\*\*", r'<font name="SerifBold">\1</font>', text_out)


def render(text, land):
    buf = BytesIO()
    doc = Handbook(buf, pagesize=A5, title=f"Landesverfassungsrecht · {land}", invariant=True,
                   author="Klotzkette", pageCompression=1)
    doc.land = land
    doc.addPageTemplates(PageTemplate(id="satz", frames=[
        Frame(LEFT, FLOOR, WIDTH-2*LEFT, HEIGHT-102, leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)], onPage=running))
    story = []
    body = text.split("---\n", 2)[2].strip()
    for block in re.split(r"\n\s*\n", re.sub(r"<!--.*?-->", "", body, flags=re.S)):
        block = block.strip()
        if not block:
            continue
        if block.startswith("# "):
            story.append(Paragraph(escape(land), style("SerifBold", 25, 28, NAVY, after=12)))
            story.append(Paragraph("PRAXISHANDBUCH   /   VERFASSUNG UND VERFAHREN",
                                   style("SansBold", 8.5, 12, TEAL, after=18)))
        elif block.startswith("##"):
            depth = len(block.split()[0]) - 2
            name = block.lstrip("# ")
            size = 16 if not depth else 12.5
            heading = Paragraph(inline(name), style("SerifBold", size, size+3, NAVY if not depth else TEAL,
                                                     before=11, after=5, keepWithNext=True))
            heading.depth = depth
            story.append(heading)
        elif block in ("**Präambel**", "**Vorspruch**"):
            story.append(Paragraph(block.strip("*"), style("SerifBold", 12.5, 15, TEAL, keepWithNext=True)))
        elif block.startswith("Im Landestext nachlesen"):
            story.append(Paragraph(inline(block), style("Sans", 9.5, 13, MUTED, after=8)))
        else:
            for p in re.split(r"\n(?=- )", block):
                story.append(Paragraph(inline(p), style("Serif", 11.5, 16, NAVY, after=6)))
    doc.build(story)
    return buf.getvalue()


def compact(text):
    # Umbrüche, normale und hochgestellte Ziffern unabhängig vom PDF-Extraktor vergleichen.
    return "".join(c for c in unicodedata.normalize("NFKC", text) if c.isalnum())


def main():
    from pypdf import PdfReader
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Prüft Lesefassungen ohne Neubau")
    opt = parser.parse_args()
    if not opt.check:
        fonts()
    lengths = []
    for row in LAENDER:
        code = row["id"]
        folder = FACH / "skills" / (code + "-verfassung-pruefen")
        skill = (folder / "SKILL.md").read_text()
        reference = folder / "references/verfassung.md"
        if "(references/verfassung.md)" not in skill or f"({code}.pdf)" not in skill:
            raise ValueError(f"{code}: Handbuch oder Referenz nicht verknüpft")
        start = skill.index("## 9. Verfassungstext und Handbuch")
        end = skill.index("<!-- BEGIN werkstatt-visualisierung", start)
        source = skill[:start] + reference.read_text().rstrip() + "\n\n" + skill[end:]
        path = folder / (code + ".pdf")
        if not opt.check:
            path.write_bytes(render(source, row["land"]))
        pdf = PdfReader(path)
        pages = [p.extract_text() for p in pdf.pages]
        if not all(row["land"] in page and len(page.strip()) > 85 for page in pages):
            raise ValueError(f"{code}: leere oder falsch bezeichnete Seite")
        combined = " ".join(" ".join(pages).split())
        if combined.count("Im Landestext nachlesen unter") != 14 or "**" in combined:
            raise ValueError(f"{code}: Sachregister oder Auszeichnung fehlerhaft")
        normtext = source.split("## 9. Verfassungstext", 1)[1].split("<!-- BEGIN werkstatt-visualisierung", 1)[0]
        articles = re.split(r"^### (?=Art\. )", normtext, flags=re.M)[1:]
        if not articles:
            raise ValueError(f"{code}: Artikelgliederung fehlt")
        body = compact(" ".join(" ".join(page.splitlines()[4:]) for page in pages))
        for article in articles:
            if compact(article) not in body:
                raise ValueError(f"{code}: Abweichung im Artikeltext bei {article.splitlines()[0]}")
        print(f"{code}: {len(pages)} Seiten, {len(combined)} Zeichen", flush=True)
        lengths.append(len(pages))
    if len(lengths) != 16 or min(lengths) < 50:
        raise ValueError(f"Seitenumfang prüfen: {lengths}")
    print(f"16 Handbücher, {sum(lengths)} Seiten")


if __name__ == "__main__":
    main()
