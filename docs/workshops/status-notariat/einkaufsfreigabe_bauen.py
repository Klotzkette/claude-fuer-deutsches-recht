"""Rendert den fiktiven Neuralis-Einkaufsvorgang B14 in Chromium und als durchsuchbares A4-Faksimile."""

import argparse
from io import BytesIO
from pathlib import Path
from shutil import which

from PIL import Image
from playwright.sync_api import sync_playwright
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from grundakte_bauen import CASE, FIRST, HERE

STEM = "B14_Bildschirmfoto_Einkaufsfreigabe"
WIDTH = 1160
HTML = """<!doctype html><html lang="de"><meta charset="utf-8">
<title>Einkauf | E-2603-11</title>
<style>
* { box-sizing: border-box }
body { margin: 0; color: #243337; font: 15px "Liberation Sans", Arial, sans-serif; background: #eff4f3 }
#screen { width: 1160px; background: #f3f6f5 }
header { height: 66px; display: flex; align-items: center; gap: 26px; padding: 0 35px; color: white; background: #143b3a }
.brand { display: flex; gap: 12px; align-items: center; font-size: 23px; letter-spacing: -.7px; font-weight: 700 }
.mark { width: 32px; height: 32px; display: grid; place-content: center; border: 1px solid #9ab9ad;
        border-radius: 8px 1px 8px 1px; color: #d3efe1; font-size: 20px }
nav { display: flex; height: 100%; align-items: center; gap: 22px; margin-left: 7px; }
nav span { color: #cadaD7; display: grid; align-items: center; height: 100%; font-size: 14px }
nav span:first-child { color: white; border-bottom: 3px solid #8bc4ae; padding-top: 3px; font-weight: 700 }
.identity { margin-left: auto; display: flex; align-items: center; gap: 10px; font-size: 14px }
.avatar { background: #305752; border-radius: 50%; width: 31px; height: 31px; display: grid; place-items:center; font-size: 12px }
main { padding: 23px 35px 19px }
.crumb { font-size: 13px; color: #536967 }
.crumb i { color: #829794; font-style: normal; padding: 0 7px }
.titlebar { display: flex; align-items: center; justify-content: space-between; margin-top: 18px }
h1, h2, h3, p, dl, dd { margin: 0 }
h1 { font-size: 28px; letter-spacing: -.9px; line-height: 1.16; font-weight: 700 }
.ref { font-family: "Liberation Mono", monospace; font-size: 14px; letter-spacing: .3px; color: #556e6b; margin-top: 6px }
.tag { border: 1px solid #d9b971; color: #6d4b0b; background: #fff5dc; border-radius: 15px; padding: 6px 12px; font-weight: 700; font-size: 13px }
.tag::before { content: ''; display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: #a67520; margin-right: 7px }
.grid { display:grid; grid-template-columns: minmax(0,1.62fr) minmax(0,1fr); gap: 17px; margin-top: 19px; align-items: start }
.panel { background: white; border: 1px solid #cfdad6; border-radius: 7px; overflow: hidden }
.panel + .panel { margin-top: 13px }
h2 { border-bottom: 1px solid #e1e7e4; padding: 13px 17px; font-size: 17px; letter-spacing: -.25px }
.info { padding: 13px 17px 15px; display: grid; grid-template-columns: 1.1fr 1fr; gap: 13px 12px }
dt, .label { color: #536763; font-size: 12px; margin-bottom: 4px }
dd { font-size: 15px; font-weight: 600 }
.item { padding: 13px 17px; }
.item h3 { font-size: 15px; margin-bottom: 4px }
.detail { color: #516763; font-size: 14px; line-height: 1.36 }
.calculation { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; border-top: 1px solid #e1e7e4; padding-top: 10px; font-size: 14px }
.calculation strong { font-size: 21px; color: #214844; font-variant-numeric: tabular-nums }
.note { padding: 12px 17px 14px; font-size: 14px; line-height: 1.43 }
.note b { font-size: 15px }
.aside { padding: 15px 18px }
.step { display: flex; gap: 10px; position:relative }
.step + .step { margin-top: 17px }
.step:not(:last-child)::before { content: ''; position: absolute; left: 6px; top: 14px; bottom: -20px; width: 1px; background: #c6d5cf }
.dot { flex: 0 0 auto; margin-top: 3px; width: 13px; height: 13px; border-radius: 50%; background: #356d56; border: 3px solid #deece4; z-index:1 }
.open { border-color: #f6e8be; background: #af7925 } .off { border: 2px solid #a5b4b0; background: white }
.step h3 { font-size: 15px; margin-bottom: 4px }
.actions { border-top: 1px solid #e1e7e4; padding: 13px 17px; display: flex; align-items: center; justify-content: space-between }
.action { background: #eef1ef; color: #697872; border: 1px solid #d5dfdb; border-radius: 5px; font-size: 13px; padding: 7px 11px }
.bottom { display: flex; justify-content: space-between; align-items: baseline; color: #516561; padding-top: 14px; font-size: 12px }
</style>
<div id="screen">
<header><div class="brand"><span class="mark" aria-hidden="true">N</span>Neuralis MedTech</div>
<nav aria-label="Bereiche"><span>Einkauf</span><span>Lieferanten</span><span>Auswertungen</span></nav>
<div class="identity"><span class="avatar">ED</span>Eva Dorn · Einkauf</div></header>
<main>
<p class="crumb">Einkauf<i>›</i>Freigabefach<i>›</i>Anforderungsdetails</p>
<div class="titlebar"><div><h1>Fachübersetzung der Klinikverträge</h1><p class="ref">E-2603-11</p></div><span class="tag">wartet auf Beschluss</span></div>
<div class="grid"><div>
<section class="panel"><h2>Anforderung</h2><dl class="info">
<div><dt>Anfordernder</dt><dd>Dr. Henrik Vogt</dd></div><div><dt>Vorgangsverantwortliche</dt><dd>Eva Dorn · Einkauf</dd></div>
<div><dt>Lieferant</dt><dd>Riedel Fachübersetzungen</dd></div><div><dt>Bedarfsträger</dt><dd>Entwicklung / Klinikkooperationen</dd></div>
</dl></section>
<section class="panel"><h2>Leistung und Preis</h2><div class="item"><h3>1 Gesamtauftrag · 2 Prüfzentren</h3>
<p class="detail">Englische Fassung beider Klinikverträge einschließlich Vieraugenlektorat.</p>
<div class="calculation"><span>Auftragswert netto</span><strong>21.600,00 EUR</strong></div></div></section>
<section class="panel"><h2>Lieferantenrückmeldung</h2><p class="note"><b>Reserviert bis Freitag, 20.03.2026, 12:00 Uhr</b><br>
Zwei Bearbeitungsplätze freigehalten. Schriftliche Bestellung steht aus.<br>
E-Mail von Pauline Riedel an Dr. Vogt, Kopie an Einkauf · 19.03.2026, 16:18 Uhr.</p></section></div>
<div><section class="panel"><h2>Freigabeverlauf</h2><div class="aside">
<div class="step"><span class="dot"></span><div><h3>Fachlich geprüft</h3><p class="detail">Dr. Henrik Vogt · Leistungsumfang und Termin abgestimmt.</p></div></div>
<div class="step"><span class="dot open"></span><div><h3>Kaufmännische Freigabe offen</h3><p class="detail">Einzelfreigabe durch die Gesellschafterversammlung ab 18.000,00 EUR netto je Auftrag.</p></div></div>
<div class="step"><span class="dot off"></span><div><h3>Bestellung nicht versandt</h3><p class="detail">Die Freigabe der Gesellschafter liegt dem Einkauf noch nicht vor.</p></div></div>
</div><div class="actions"><span class="detail">Bestellversand gesperrt</span><span class="action">Bestellung versenden</span></div></section>
<section class="panel"><h2>Interner Vermerk</h2><p class="note">Caroline Benkert bereitet den Umlauf vor. Beide Studien laufen mit den bisherigen Unterlagen weiter. Der Einkauf hält die Bestellung zurück.</p></section>
</div></div>
<p class="bottom"><span>Datenstand 19.03.2026 · 16:27 Uhr MEZ</span><span>Neuralis MedTech GmbH · Erlangen</span></p>
</main></div></html>"""

# Die PDF-Textschicht verwendet die im Browser ermittelten Zeilen und Positionen.
TEXT_LINES = """element => {
 const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
 const rows = [];
 let node;
 while ((node=walker.nextNode())) {
   const style = getComputedStyle(node.parentElement);
   let line = null;
   for (const match of node.textContent.matchAll(/\\S+/gu)) {
     const range = document.createRange();
     range.setStart(node, match.index);
     range.setEnd(node, match.index + match[0].length);
     const r = range.getBoundingClientRect();
     if (!r.width || !r.height) continue;
     if (!line || Math.abs(line.y-r.y)>1) {
       line = {text: match[0], x:r.x, y:r.y, height:r.height, size:parseFloat(style.fontSize)};
       rows.push(line);
     } else { line.text += ' ' + match[0]; }
   }
 }
 return rows;
}"""


def build(output, readings):
    output.mkdir(exist_ok=True, parents=True)
    readings.mkdir(exist_ok=True, parents=True)
    png = output / (STEM + ".png")
    pdf = readings / (STEM + ".pdf")
    with sync_playwright() as browser_api:
        browser = browser_api.chromium.launch(executable_path=which("chromium"), headless=True)
        page = browser.new_page(viewport={"width": WIDTH, "height": 1000}, device_scale_factor=2,
                                locale="de-DE", timezone_id="Europe/Berlin")
        page.set_content(HTML)
        page.evaluate("document.fonts.ready")
        screen = page.locator("#screen")
        width, height = screen.evaluate("el => [el.offsetWidth, el.offsetHeight]")
        lines = screen.evaluate(TEXT_LINES)
        image = screen.screenshot(animations="disabled")
        browser.close()
    png.write_bytes(image)
    paper_w, paper_h = landscape(A4)
    c = Canvas(str(pdf), pagesize=(paper_w, paper_h), invariant=1)
    c.setTitle("Einkaufsfreigabe E-2603-11 · Bildschirmansicht 19. März 2026")
    c.setAuthor("Neuralis MedTech GmbH · fiktive Testakte")
    pad = 18
    scale = min((paper_w - 2*pad) / width, (paper_h - 46) / height)
    x = (paper_w - width*scale) / 2
    top = paper_h - pad
    c.drawImage(ImageReader(BytesIO(image)), x, top - height*scale, width*scale, height*scale)
    for line in lines:
        text = c.beginText()
        text.setTextOrigin(x+line["x"]*scale, top-(line["y"] + line["height"]*.81)*scale)
        text.setFont("Helvetica", line["size"]*scale)
        text.setTextRenderMode(3)
        text.textOut(line["text"])
        c.drawText(text)
    c.setFillColorRGB(.22,.30,.31)
    c.setFont("Helvetica", 8)
    c.drawString(pad, 13, "Neuralis MedTech GmbH  |  Einkauf  |  Bildschirmaufnahme B14  |  19.03.2026, 16:27 Uhr")
    c.drawRightString(paper_w - pad, 13, "Fiktive Testakte")
    c.showPage()
    c.save()
    with Image.open(png) as stored:
        if stored.size != (width*2, height*2):
            raise ValueError("Bildschirmaufnahme hat abweichende Pixelmaße.")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--out", type=Path, default=CASE/FIRST)
    args.add_argument("--lesefassungen", type=Path, default=HERE/"lesefassungen"/FIRST)
    parsed = args.parse_args()
    build(parsed.out, parsed.lesefassungen)
