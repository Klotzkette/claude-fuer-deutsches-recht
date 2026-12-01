"""Erstellt Text-Export und Bildschirmansicht aus demselben fiktiven Gruppenverlauf."""

from io import BytesIO
from math import ceil

import fitz
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from grundakte_bauen import render

EXPORT = "A22_WhatsApp_Export"
SCREEN = "A23_WhatsApp_Bildschirmfoto"
GROUP = "Prüfraum | Freitag"
EVA = "Eva Dorn"
HENRIK = "Dr. Henrik Vogt"
MIRIAM = "Dr. Miriam Seidl"
CAROLINE = "Caroline Benkert"
PREVIOUS = [
    ("17:06", MIRIAM, "Die Koordination ruft morgen früh wegen des 28. an. Wer hat den aktuellen Stand?"),
    ("17:09", EVA, "Bin ab neun im Einkauf. Ich schaue ins Journal, bevor hier jemand einen zweiten Auftrag anlegt."),
]
VISIBLE = [
    ("09:12", MIRIAM, "Das Zentrum hält uns den 28. Juli bis zwölf frei. Kann ich den Termin fest zusagen?"),
    ("09:14", HENRIK, "Bitte nur vormerken. Der Aufschlag für die Labortage ist am Dienstag nicht durchgegangen."),
    ("09:16", EVA, "Im Gerätefach stehen 64.000 Euro. Für Altmühl sind 62.400 gebunden."),
    ("09:18", CAROLINE, "Ein Auftrag, eine Zeile. Auch wenn Einbau und Abnahme erst später kommen."),
    ("09:20", MIRIAM, "Also keine Bestellung für den Labortag. Ich frage nach dem zweiten Angebot per Mail."),
    ("09:23", HENRIK, "Ja. Eva, bitte Bestellwert und offene Rechnung trennen. Ich brauche die Liste vor zwölf."),
]
NAMES = {MIRIAM: ("Miriam Seidl", "#9A4A32"), HENRIK: ("Henrik Vogt", "#216896"),
         CAROLINE: ("Caroline Benkert", "#795189"), EVA: ("Eva Dorn", "#207260")}


def wrap(text, face, size, width):
    lines, line = [], ""
    for word in text.split():
        addition = (line + " " + word).strip()
        if line and stringWidth(addition, face, size) > width:
            lines.append(line)
            line = word
        else:
            line = addition
    if line:
        lines.append(line)
    return lines


def viewport():
    """Zeichnet eine Mobile-Ansicht als Zwischen-PDF und rastert exakt diese Ansicht."""
    w, h = 414, 758
    stream = BytesIO()
    c = Canvas(stream, pagesize=(w, h), invariant=1, pageCompression=1)
    def fill(color):
        c.setFillColor(colors.HexColor(color))

    def box(x, top, width, height, color, radius=0):
        fill(color)
        c.roundRect(x, h - top - height, width, height, radius, fill=1, stroke=0)

    def text(x, top, s, font, size, color):
        c.setFont(font, size)
        fill(color)
        c.drawString(x, h - top, s)

    def line(points, color, width=1.5):
        c.setStrokeColor(colors.HexColor(color))
        c.setLineWidth(width)
        c.setLineJoin(1)
        c.setLineCap(1)
        p = c.beginPath()
        p.moveTo(points[0][0], h - points[0][1])
        for x, y in points[1:]:
            p.lineTo(x, h - y)
        c.drawPath(p)

    def circle(x, y, r, color):
        fill(color)
        c.circle(x, h - y, r, fill=1, stroke=0)

    box(0, 0, w, h, "#EEE8E1")
    for iy in range(2, 22):
        for ix in range(8):
            x = 15 + ix * 58 + (17 if iy % 2 else 0)
            y = iy * 39
            kind = (iy + ix) % 3
            if kind == 0:
                line([(x, y), (x+8, y-3), (x+13, y), (x+8, y+3), (x, y), (x+5, y+7)], "#E5DED6", .6)
            elif kind == 1:
                line([(x, y+3), (x+4, y-3), (x+7, y+5), (x+10, y-2), (x+13, y)], "#E5DED6", .65)
            else:
                c.setStrokeColor(colors.HexColor("#E5DED6"))
                c.setLineWidth(.65)
                c.roundRect(x, h-y-4, 14, 8, 3, fill=0, stroke=1)
                line([(x+3,y+4),(x+2,y+7),(x+7,y+4)], "#E5DED6", .55)

    box(0, 0, w, 26, "#064C42")
    text(16, 18, "09:24", "Helvetica-Bold", 13, "#FFFFFF")
    for i, height in enumerate((3, 5, 8, 11)):
        box(331 + i*3.5, 18-height, 2.7, height, "#FFFFFF", .3)
    text(350, 17, "4G", "Helvetica-Bold", 8.5, "#FFFFFF")
    box(375, 8, 20, 9, "#F1FBF6", 1.8)
    box(377, 10, 15, 5, "#377E72")
    box(395, 10.5, 2, 4, "#F1FBF6", .7)
    box(0, 26, w, 59, "#075D51")
    line([(22,46),(14,54),(22,62)], "#FFFFFF", 2.1)
    line([(15,54),(28,54)], "#FFFFFF", 2)
    circle(54,55,19,"#C3E2D9")
    line([(42,56),(47,56),(50,50),(54,62),(58,46),(61,56),(67,56)], "#28675E", 1.8)
    text(83,51,GROUP,"Helvetica-Bold",17,"#FFFFFF")
    text(83,68,"Caroline, Henrik, Miriam, Du","Helvetica",11.0,"#D8EBE4")
    c.setStrokeColor(colors.white)
    c.setLineWidth(1.35)
    c.roundRect(329, h-59, 15, 11, 2, fill=0, stroke=1)
    line([(345,51),(350,48),(350,61),(345,57)], "#FFFFFF", 1.2)
    for y in (48,55,62):
        circle(389,y,1.6,"#FFFFFF")

    chats = []
    for clock, who, body in VISIBLE:
        body_lines = wrap(body, "Helvetica", 15.0, 286)
        longest = max(stringWidth(v, "Helvetica", 15) for v in body_lines)
        height = 12 + 18*len(body_lines) + (16 if who != EVA else 0) + 17
        chats.append((clock, who, body_lines, ceil(longest)+23, height))
    # Align with the message composer while keeping the first full message in the viewport.
    top = h - 82 - sum(item[-1]+7 for item in chats)
    if top < 127:
        raise ValueError("Chatverlauf ist länger als der sichtbare Bildschirm.")
    box((w-136)/2, top-31, 136, 22, "#D4EBEF", 6)
    text((w-stringWidth("21. Juli 2023", "Helvetica", 11))/2, top-16, "21. Juli 2023", "Helvetica", 11, "#38505C")
    for clock, who, body_lines, width, height in chats:
        outgoing = who == EVA
        x = w - width - 15 if outgoing else 17
        box(x+1, top+1.1, width, height, "#D5D1CA", 8)
        bg = "#D9F9C5" if outgoing else "#FFFFFF"
        box(x, top, width, height, bg, 8)
        side = x+width if outgoing else x
        p = c.beginPath()
        p.moveTo(side+(-6 if outgoing else 6),h-top)
        p.lineTo(side+(8 if outgoing else -8),h-top)
        p.lineTo(side+(-1 if outgoing else 1),h-top-12)
        p.close()
        fill(bg)
        c.drawPath(p,fill=1,stroke=0)
        body_top = top + 18
        if not outgoing:
            short_name, shade = NAMES[who]
            text(x+11, top+16, short_name, "Helvetica-Bold", 11.6, shade)
            body_top += 16
        for row in body_lines:
            text(x+11, body_top, row, "Helvetica", 15, "#152322")
            body_top += 18
        tx = x + width - (55 if outgoing else 37)
        text(tx, top+height-7, clock, "Helvetica", 9.8, "#657773")
        if outgoing:
            for offset in (1,5):
                line([(tx+29+offset,top+height-10),(tx+32+offset,top+height-7),(tx+39+offset,top+height-14)],"#318DAE",1.15)
        top += height+7
    bar = h-66
    box(6, bar, w-67, 45, "#FFFFFF", 22)
    c.setStrokeColor(colors.HexColor("#778582"))
    c.setLineWidth(1.3)
    c.circle(29,h-bar-22,8,stroke=1,fill=0)
    for x in (26,32):
        circle(x,bar+20,1,"#778582")
    line([(25,bar+25),(29,bar+27),(33,bar+25)],"#778582",1.1)
    text(48,bar+29,"Nachricht","Helvetica",16,"#73817D")
    line([(290,bar+27),(300,bar+16),(304,bar+17),(305,bar+20),(297,bar+29),(294,bar+27),(300,bar+20)],"#788581",1.5)
    c.setStrokeColor(colors.HexColor("#788581"))
    c.roundRect(320,h-bar-28,17,11,2,fill=0,stroke=1)
    c.circle(329,h-bar-22,3,fill=0,stroke=1)
    circle(w-29,bar+22,22,"#12836F")
    box(w-32,bar+13,6,12,"#FFFFFF",3)
    line([(w-35,bar+21),(w-34,bar+25),(w-31,bar+28),(w-27,bar+28),(w-24,bar+25),(w-23,bar+21)],"#FFFFFF",1.4)
    line([(w-29,bar+28),(w-29,bar+31)],"#FFFFFF",1.4)
    box(0,h-16,w,16,"#232A29")
    box(w/2-43,h-9,86,3,"#C3C9C7",1.5)
    c.showPage()
    c.save()
    with fitz.open(stream=stream.getvalue(), filetype="pdf") as d:
        return d[0].get_pixmap(matrix=fitz.Matrix(3,3), alpha=False).tobytes("png")


def write_screenshot_pdf(path, native):
    page = Canvas(str(path), pagesize=A4, invariant=1, pageCompression=1)
    page.setTitle("Bildablage Einkauf · Prüfraum | Freitag")
    page.setAuthor("Eva Dorn · Neuralis MedTech GmbH")
    w, h = A4
    def put(x, y, text, face="NeuralisSerif", size=11, color="#22312E"):
        page.setFillColor(colors.HexColor(color))
        page.setFont(face,size)
        page.drawString(x,y,text)
    page.setFillColor(colors.HexColor("#145C5D"))
    page.rect(0,h-9,w,9,fill=1,stroke=0)
    put(44,h-45,"Neuralis MedTech", "NeuralisBold", 19, "#145C5D")
    put(44,h-61,"EINKAUF  /  MOBILE ABLAGE", "Helvetica", 8, "#436763")
    put(44,h-108,"Prüfraum | Freitag", "NeuralisBold", 23)
    put(45,h-130,"Bildschirmfoto von Eva Dorn  ·  21. Juli 2023, 09:24 Uhr (MESZ)", size=11)
    # Das unveränderte PNG behält sein Seitenverhältnis auch in der Druckansicht.
    img = ImageReader(native)
    px, py = img.getSize()
    width = 254
    height = width * py / px
    y = h-159-height
    page.drawImage(img,44,y,width,height)
    x0 = 319
    yy = h-170
    put(x0,yy,"Gesprächsausschnitt", "NeuralisBold", 13, "#145C5D")
    yy -= 19
    for clock, who, body in VISIBLE:
        put(x0,yy,clock + "   " + who, "NeuralisBold", 10.2, "#235650")
        yy -= 15
        for row in wrap(body, "NeuralisSerif",10.5,w-x0-42):
            put(x0,yy,row,size=10.5)
            yy -= 13.5
        yy -= 11
    if yy < 75:
        raise ValueError("Bildtranskript ragt in den Fußbereich.")
    put(44,y-21,"Geräteansicht Einkauf · ausgehende Nachricht in Grün", "Helvetica", 8.4, "#4C6460")
    put(44,y-52,"Der Textexport enthält außerdem die beiden Beiträge vom Vorabend.",size=10)
    page.setStrokeColor(colors.HexColor("#ADBDBA"))
    page.line(44,48,w-44,48)
    put(44,34,"A23  /  Bildschirmansicht  ·  Quelle der Abschrift: Chat auf dem Einkaufshandy", "Helvetica", 8, "#526963")
    put(w-85,34,"1 / 1","Helvetica",8,"#526963")
    page.showPage()
    page.save()


def write_chat(out, readings):
    lines, blocks = [], []
    for day, messages in [("20.07.23", PREVIOUS), ("21.07.23", VISIBLE)]:
        blocks.append("#Donnerstag, 20. Juli" if day.startswith("20") else "#Freitag, 21. Juli")
        for clock, who, text in messages:
            line = f"{day}, {clock} - {who}: {text}"
            lines.append(line)
            blocks.append(line)
    (out / (EXPORT + ".txt")).write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    render(readings / (EXPORT + ".pdf"), brand="mail", heading=GROUP,
           reference="A22  /  WhatsApp-Textexport", date="21.07.2023", blocks=[
               "WhatsApp-Gruppenunterhaltung · Einkaufshandy von Eva Dorn. Gespräch vom 20. und 21. Juli 2023, Ortszeit Erlangen. Export ohne Medien. Die Bildschirmansicht aus demselben Verlauf zeigt die Nachrichten vom Freitagmorgen.",
               *blocks])
    picture = out / (SCREEN + ".png")
    picture.write_bytes(viewport())
    write_screenshot_pdf(readings / (SCREEN + ".pdf"), str(picture))
