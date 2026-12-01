"""Reproduziert den Bildausschnitt des in der Akte überlieferten April-Chats."""

import re
from pathlib import Path

from docx import Document
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin


def build(source: Path, output: Path):
    rows = []
    for p in Document(source).paragraphs:
        m = re.fullmatch(
            r"(Joris|Lene), (0[78]\.04\.2026), (\d\d:\d\d) Uhr: (.+)", p.text
        )
        if m:
            rows.append(m.groups())
    if len(rows) != 5:
        raise ValueError("Der Ausschnitt umfasst fünf wörtlich belegte Nachrichten.")
    fonts = Path("/usr/share/fonts/truetype/dejavu")
    font = lambda n, b=False: ImageFont.truetype(
        str(fonts / ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")), n
    )
    canvas = Image.new("RGB", (820, 1340), "#EDF0EA")
    d = ImageDraw.Draw(canvas)
    navy = "#143C38"
    d.rectangle((0, 0, 820, 175), fill=navy)
    d.text((38, 17), "07:23", font=font(28, True), fill="white")
    for x, y in [(700, 36), (710, 31), (720, 25), (730, 19)]:
        d.rounded_rectangle((x, y, x + 5, 42), radius=2, fill="white")
    d.rounded_rectangle((750, 23, 791, 41), radius=4, outline="white", width=2)
    d.rectangle((754, 27, 783, 37), fill="#C6E5CD")
    d.line([(37, 98), (21, 114), (37, 130)], fill="#E3F2E9", width=4)
    d.ellipse((62, 74, 134, 146), fill="#C8D9D3")
    d.text((79, 90), "JH", font=font(27, True), fill=navy)
    d.text((151, 77), "Joris", font=font(32, True), fill="white")
    d.text((153, 124), "Nachrichten", font=font(20), fill="#B8D1CB")
    ypos = 199
    theday = None
    for name, day, at, txt in rows:
        if day != theday:
            label = (
                "Dienstag, 7. April 2026"
                if day.startswith("07")
                else "Mittwoch, 8. April 2026"
            )
            f = font(20)
            wide = int(d.textlength(label, font=f)) + 36
            left = (820 - wide) // 2
            d.rounded_rectangle(
                (left, ypos, left + wide, ypos + 41), radius=18, fill="#DCE5DF"
            )
            d.text((left + 18, ypos + 6), label, font=f, fill="#3D5D55")
            ypos += 60
            theday = day
        f = font(29)
        wrap = []
        line = ""
        for word in txt.split():
            trial = (line + " " + word).strip()
            if line and d.textlength(trial, font=f) > 540:
                wrap.append(line)
                line = word
            else:
                line = trial
        wrap.append(line)
        wid = max(int(d.textlength(s, font=f)) for s in wrap) + 54
        height = len(wrap) * 40 + 53
        left = 820 - 28 - wid if name == "Lene" else 28
        d.rounded_rectangle(
            (left, ypos, left + wid, ypos + height),
            radius=17,
            fill="#CFE9C5" if name == "Lene" else "#FFFFFF",
            outline="#CAD3CB",
        )
        for idx, ln in enumerate(wrap):
            d.text((left + 23, ypos + 13 + idx * 40), ln, font=f, fill="#1B302D")
        ft = font(18)
        d.text((left + wid - 75, ypos + height - 26), at, font=ft, fill="#59716B")
        ypos += height + 14
    h = ypos + 102
    canvas = canvas.crop((0, 0, 820, h))
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, ypos + 10, 820, h), fill="#F7F9F5")
    d.rounded_rectangle(
        (25, ypos + 22, 710, ypos + 78), radius=27, fill="white", outline="#CBD4CD"
    )
    d.text((54, ypos + 32), "Nachricht", font=font(25), fill="#73857F")
    d.ellipse((725, ypos + 21, 784, ypos + 80), fill="#296E5B")
    d.rounded_rectangle(
        (748, ypos + 33, 760, ypos + 53), radius=6, outline="white", width=2
    )
    d.arc((742, ypos + 39, 766, ypos + 60), 0, 180, fill="white", width=2)
    d.line((754, ypos + 59, 754, ypos + 65), fill="white", width=2)
    meta = PngImagePlugin.PngInfo()
    meta.add_text(
        "Description",
        "Fiktive Bildschirmrekonstruktion nach dem Aktenauszug. Lene: rechte Sprechblasen. Zeitraum 7.–8. April 2026. Kein gesicherter Geräteexport.",
    )
    canvas.save(output, pnginfo=meta, optimize=True)
