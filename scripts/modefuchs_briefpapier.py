"""Vektor-Briefpapier der Absender in der ModeFuchs-Akte (Maße in PDF-Punkten)."""

from reportlab.lib import colors

BRANDS = {
    "modefuchs": ("ModeFuchs GmbH", "#352826", "#AB512F"),
    "inkasso": ("InkassoZentrale GmbH", "#17394D", "#287C80"),
    "kanzlei": ("Kanzlei Brezelmann & Collegen", "#302D32", "#854A49"),
    "bank": ("Musterbank Nürnberg", "#203E39", "#52766B"),
}
DARK = "#30373B"
GREY = "#586065"
PALE = "#C8CDCC"


def _ink(canvas, value):
    canvas.setFillColor(colors.HexColor(value))


def _rule(canvas, x1, x2, y, value, thickness=0.5):
    canvas.setStrokeColor(colors.HexColor(value))
    canvas.setLineWidth(thickness)
    canvas.line(x1, y, x2, y)


def _fox(canvas):
    # Sitzende Fähe im Profil, mit heller Schwanzspitze und abgesetzter Brust.
    _ink(canvas, "#AB512F")
    path = canvas.beginPath()
    path.moveTo(5.1, 27.8)
    path.curveTo(4.1, 19.7, 6.5, 14.0, 12.1, 11.5)
    path.curveTo(12.1, 18.6, 15.3, 23.1, 21.0, 26.4)
    path.lineTo(20.6, 37.3)
    path.lineTo(27.0, 33.4)
    path.lineTo(32.1, 39.2)
    path.lineTo(32.8, 32.0)
    path.curveTo(35.0, 30.2, 36.0, 28.0, 41.9, 26.5)
    path.curveTo(40.0, 23.7, 36.5, 22.8, 33.0, 22.9)
    path.curveTo(29.6, 18.7, 29.8, 12.0, 33.0, 6.6)
    path.curveTo(34.2, 5.2, 36.0, 5.7, 36.4, 3.7)
    path.lineTo(19.5, 3.7)
    path.curveTo(5.9, 3.8, 0.3, 13.9, 5.1, 27.8)
    path.close()
    canvas.drawPath(path, fill=1, stroke=0)

    _ink(canvas, "#F7E5CC")
    fur = canvas.beginPath()
    fur.moveTo(5.1, 27.8)
    fur.curveTo(3.5, 23.0, 2.9, 18.8, 3.4, 16.1)
    fur.lineTo(4.9, 17.8)
    fur.lineTo(5.1, 15.9)
    fur.lineTo(6.9, 17.1)
    fur.lineTo(7.2, 15.9)
    fur.lineTo(8.4, 16.6)
    fur.curveTo(6.4, 19.4, 5.0, 23.8, 5.1, 27.8)
    fur.close()
    canvas.drawPath(fur, fill=1, stroke=0)

    chest = canvas.beginPath()
    chest.moveTo(39.8, 25.3)
    chest.curveTo(36.6, 24.2, 33.1, 25.0, 29.2, 26.2)
    chest.curveTo(30.9, 24.9, 30.9, 24.0, 31.3, 23.2)
    chest.lineTo(28.7, 23.8)
    chest.curveTo(29.9, 21.6, 29.6, 18.5, 30.0, 16.4)
    chest.curveTo(30.5, 19.3, 31.4, 21.1, 33.0, 22.9)
    chest.curveTo(35.5, 22.6, 38.5, 23.6, 39.8, 25.3)
    chest.close()
    canvas.drawPath(chest, fill=1, stroke=0)

    _ink(canvas, "#422F2A")
    nose = canvas.beginPath()
    nose.moveTo(39.1, 27.3)
    nose.lineTo(42.2, 26.5)
    nose.lineTo(40.4, 24.9)
    nose.close()
    canvas.drawPath(nose, fill=1, stroke=0)
    canvas.circle(33.9, 28.7, 0.7, stroke=0, fill=1)
    # Ein gewebtes Halstuch betont die Schulterlinie und die aufrechte Silhouette.
    _ink(canvas, "#633829")
    scarf = canvas.beginPath()
    scarf.moveTo(18.6, 24.8)
    scarf.curveTo(23, 23.0, 27.2, 21.7, 30.7, 22.0)
    scarf.lineTo(30.0, 20.6)
    scarf.curveTo(26, 20.1, 22.3, 21.0, 18.9, 22.6)
    scarf.lineTo(14.1, 17.5)
    scarf.lineTo(15.0, 21.7)
    scarf.close()
    canvas.drawPath(scarf, fill=1, stroke=0)
    canvas.setStrokeColor(colors.HexColor("#C97449"))
    canvas.setLineWidth(0.8)
    tail = canvas.beginPath()
    tail.moveTo(7.0, 12.0)
    tail.curveTo(10.1, 8.2, 16.8, 7.1, 21.8, 9.0)
    canvas.drawPath(tail)


def _iz(canvas):
    # Die Negativform des Z bleibt auch im Schwarzweiß-Ausdruck sichtbar.
    _ink(canvas, "#17394D")
    folder = canvas.beginPath()
    folder.moveTo(2, 4)
    folder.lineTo(2, 37.5)
    folder.lineTo(28, 37.5)
    folder.lineTo(37, 28.5)
    folder.lineTo(37, 4)
    folder.close()
    canvas.drawPath(folder, stroke=0, fill=1)
    _ink(canvas, "#72B6AE")
    fold = canvas.beginPath()
    fold.moveTo(28, 37.5)
    fold.lineTo(28, 29)
    fold.lineTo(36.5, 29)
    fold.close()
    canvas.drawPath(fold, stroke=0, fill=1)
    _ink(canvas, "#FFFFFF")
    canvas.rect(8, 11, 3.1, 19, stroke=0, fill=1)
    zed = canvas.beginPath()
    zed.moveTo(15, 30)
    zed.lineTo(31.4, 30)
    zed.lineTo(31.4, 27.3)
    zed.lineTo(19.8, 14)
    zed.lineTo(31.4, 14)
    zed.lineTo(31.4, 11)
    zed.lineTo(15, 11)
    zed.lineTo(15, 13.7)
    zed.lineTo(26.5, 27)
    zed.lineTo(15, 27)
    zed.close()
    canvas.drawPath(zed, fill=1, stroke=0)
    _ink(canvas, "#287C80")
    canvas.rect(2, 2, 35, 1.5, stroke=0, fill=1)


def _bc(canvas):
    _ink(canvas, "#F3EEEA")
    canvas.roundRect(0.7, 0.8, 41, 40, 2.0, fill=1, stroke=0)
    # Zwei gezeichnete Initialen: durchgehender Stamm des B, offener Bogen des C.
    canvas.setLineCap(1)
    canvas.setLineWidth(1.7)
    canvas.setStrokeColor(colors.HexColor("#302D32"))
    bee = canvas.beginPath()
    bee.moveTo(4, 7)
    bee.lineTo(12, 7)
    bee.curveTo(24.2, 7, 25.1, 20.2, 14, 21.6)
    bee.curveTo(23.4, 23.3, 22.9, 34, 12.8, 34)
    bee.lineTo(4, 34)
    bee.moveTo(8, 34)
    bee.lineTo(8, 7)
    bee.moveTo(8, 21.4)
    bee.lineTo(13.4, 21.4)
    canvas.drawPath(bee)
    canvas.setStrokeColor(colors.HexColor("#854A49"))
    cee = canvas.beginPath()
    cee.moveTo(37.8, 29.3)
    cee.curveTo(29, 33.7, 22.8, 26.2, 22.8, 17.6)
    cee.curveTo(22.8, 8.1, 30.5, 4.1, 38, 10.4)
    canvas.drawPath(cee)


def _bank(canvas):
    # Gefaltetes Kontoblatt mit zwei Falzen.
    for x, top, color in [(3, 26, "#52766B"), (13, 31, "#385D53"), (23, 36, "#203E39")]:
        _ink(canvas, color)
        flap = canvas.beginPath()
        flap.moveTo(x, 8)
        flap.lineTo(x, top)
        flap.lineTo(x + 9, top + 4.5)
        flap.lineTo(x + 9, 12.5)
        flap.close()
        canvas.drawPath(flap, stroke=0, fill=1)


def draw_signet(canvas, sender="modefuchs", x=0, y=0, scale=1.0):
    """Zeichnet nur das Zeichen in eine transparente Fläche von 44 × 42 pt."""
    canvas.saveState()
    canvas.translate(x, y)
    canvas.scale(scale, scale)
    {"modefuchs": _fox, "inkasso": _iz, "kanzlei": _bc, "bank": _bank}[sender](canvas)
    canvas.restoreState()


def draw_brand(canvas, sender, x, y, scale=1.0, label=None):
    """Zeichnet die Wortbildmarke (max. 235 × 42 pt) ab der linken unteren Ecke."""
    name, ink, _ = BRANDS[sender]
    canvas.saveState()
    canvas.translate(x, y)
    canvas.scale(scale, scale)
    draw_signet(canvas, sender)
    typeface, size = {
        "modefuchs": ("Times-Bold", 21),
        "inkasso": ("Helvetica-Bold", 16.2),
        "kanzlei": ("Times-Roman", 14.2),
        "bank": ("Helvetica", 17),
    }[sender]
    _ink(canvas, ink)
    canvas.setFont(typeface, size)
    canvas.drawString(48, 21 - size * 0.31, label or name)
    canvas.restoreState()


def brand_logo_png(sender):
    """Gibt die Wortbildmarke als zugeschnittene PNG für Office-Dokumente zurück."""
    from io import BytesIO

    import pypdfium2
    from PIL import ImageOps
    from reportlab.pdfgen.canvas import Canvas

    pdf = BytesIO()
    canvas = Canvas(pdf, pagesize=(248, 48), invariant=1)
    draw_brand(canvas, sender, 4, 3)
    canvas.save()
    with pypdfium2.PdfDocument(pdf.getvalue()) as source:
        image = source[0].render(scale=4).to_pil().convert("RGB")
    bounds = ImageOps.invert(image.convert("L")).getbbox()
    if not bounds:
        raise ValueError(f"Wortbildmarke fehlt: {sender}")
    output = BytesIO()
    image.crop(bounds).save(output, format="PNG")
    output.seek(0)
    return output


def _write(canvas, x, y, text, font, size, color):
    _ink(canvas, color)
    canvas.setFont(font, size)
    canvas.drawString(x, y, text)


def _block(canvas, x, y, width, height, color):
    _ink(canvas, color)
    canvas.rect(x, y, width, height, fill=1, stroke=0)


def _footer(canvas, lines, left, right, accent, tinted):
    if not lines:
        return
    _block(canvas, left - 8, 18, 2.2, 29, accent)
    _rule(canvas, left, right, 54, tinted)
    for index, line in enumerate(lines):
        _write(canvas, left, 42 - index * 10.3, line, "Helvetica", 7.7, GREY)


def _fold_marks(canvas, height):
    # Falt- und Lochmarke liegen außerhalb des Fenster- und Textbereichs.
    for from_top, length in ((297.6, 10), (height / 2, 14), (595.3, 10)):
        _rule(canvas, 16, 16 + length, height - from_top, "#A7AEAD", 0.5)


# Die Zuordnung folgt der Urheberschaft des einzelnen Aktenstücks. Der Aktenname
# und die im Rumpf zuerst genannte Partei sind keine Absenderangaben.
STATIONERY = {
    "01": ("modefuchs", "Kundenservice"), "02": ("modefuchs", "Versand"),
    "03": ("modefuchs", "Versand"), "04": ("modefuchs", "Rechnungswesen"),
    "05": ("modefuchs", "Rechnungswesen"), "06": ("modefuchs", "Forderungsmanagement"),
    "07": ("modefuchs", "Mahnwesen"), "08": ("modefuchs", "Forderungsmanagement"),
    "10": ("inkasso", "Forderungseinzug"), "11": ("inkasso", "Rechtsabteilung"),
    "12": ("inkasso", "Gebührenrechnung"), "13": ("inkasso", "Interne Aktenführung"),
    "14": ("inkasso", "Interne Aktenführung"), "15": ("inkasso", "Zahlungsverkehr"),
    "16": ("kanzlei", "Interner Vermerk"), "17": ("kanzlei", "Mandatsaufnahme"),
    "19": ("bank", "Kontoführung"), "20": ("kanzlei", "Vertretung von Herrn von Altenhausen"),
    "21": ("inkasso", "Antragstellerin"), "22": ("kanzlei", "Vertretung des Antragsgegners"),
    "23": ("inkasso", "Klägerin"), "24": ("kanzlei", "Vertretung des Beklagten"),
    "27": ("modefuchs", "Rechnungswesen"),
}
# Register, Urkunde und E-Mail-Ausdrucke haben kein Firmenbriefpapier.
SPECIAL = {
    "00": ("Aktenverzeichnis", "Inkasso- und Zahlungsklageakte"),
    "09": ("Abtretungserklärung", "Zedentin: ModeFuchs GmbH   ·   Zessionarin: InkassoZentrale GmbH"),
    "18": ("Gottlieb von Altenhausen", "E-Mail-Ausdruck"),
    "25": ("ModeFuchs GmbH · Rechnungswesen", "E-Mail-Ausdruck"),
    "26": ("ModeFuchs GmbH · Forderungsmanagement", "E-Mail-Ausdruck"),
}
CONTACTS = {
    "modefuchs": (
        "Kaiserplatz 12 · 10002 Musterstadt · HRB 012345 · AG Musterstadt",
        "Geschäftsführer: Friedrich-Heinrich von Streithofen",
        "Bank: Musterbank AG · IBAN: DE12 3456 7890 1234 5678 90 · BIC: MUSWDEFF",
        "Tel.: 030 1234567 · E-Mail: service@modefuchs.de · www.modefuchs.de",
    ),
    "inkasso": (
        "Friedrich-Krause-Ufer 42 · 13353 Berlin · HRB 227771 B · AG Charlottenburg",
        "Geschäftsführer: Dr. Marvin Rüter, Constanze Lehnhardt",
        "Bank: Musterbank Nord AG · IBAN: DE55 2222 5555 0000 9988 12 · BIC: MNORDEHH",
        "Tel.: 030 88 71 22 990 · Fax: 030 88 71 22 991 · kontakt@inkassozentrale-gmbh.de",
    ),
    "kanzlei": (
        "Maximilianstraße 28 · 90402 Nürnberg",
        "Rechtsanwälte · Zivilrecht",
        "Tel.: 0911 2244 680 · Fax: 0911 2244 681 · kanzlei@brezelmann-collegen.de",
        "Steuernr.: 241/127/55678 · USt-IdNr.: DE298877112",
    ),
    "bank": ("Filiale Nürnberg-Mitte · Hauptmarkt 15 · 90403 Nürnberg",),
}


def draw_letterhead(canvas, number, page_size):
    width, height = page_size
    left, right = 54, width - 54
    first = canvas.getPageNumber() == 1
    canvas.saveState()
    if number in SPECIAL:
        title, subtitle = SPECIAL[number]
        top = height - (50 if first else 36)
        if first:
            _block(canvas, left - 8, top - 28, right - left + 16, 55, "#F0F3F4")
            _block(canvas, left - 8, top - 28, 3, 55, "#456370")
        _write(canvas, left + 4, top + 3, title, "Times-Bold", 18 if first else 12, DARK)
        _write(canvas, left + 4, (height - 94) if number == "09" and first else top - 14, subtitle, "Helvetica", 9, GREY)
        if number == "09" and first:
            _footer(canvas, CONTACTS["modefuchs"][:2], left, right, "#456370", PALE)
    else:
        sender, role = STATIONERY[number]
        name, ink, accent = BRANDS[sender]
        contact = CONTACTS[sender]
        if first:
            if sender == "modefuchs":
                _block(canvas, 0, height - 85, width, 85, "#F8F2E9")
            elif sender == "bank":
                _block(canvas, left - 8, height - 85, right - left + 16, 56, "#EAF2ED")
            elif sender == "inkasso":
                _block(canvas, left - 9, height - 78, 3, 45, accent)
            draw_brand(canvas, sender, left, height - 78, 1.05)
            canvas.setFillColor(colors.HexColor(ink))
            canvas.setFont("Helvetica", 9)
            canvas.drawRightString(right, height - 61, role)
            _rule(canvas, left, right, height - 86, accent, 0.8)
            _write(canvas, left, height - 101, contact[0], "Helvetica", 8.5, ink)
            _footer(canvas, contact[1:], left, right, accent, PALE)
            if sender != "bank" and number not in {"12", "13", "14", "15", "16", "17"}:
                _fold_marks(canvas, height)
        else:
            draw_signet(canvas, sender, left, height - 50, 0.53)
            _write(canvas, left + 31, height - 39, name, "Helvetica-Bold", 11, ink)
            canvas.setFont("Helvetica", 9)
            canvas.drawRightString(right, height - 39, role)
            _rule(canvas, left, right, height - 60, accent)
    canvas.setFillColor(colors.HexColor(GREY))
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(right, 32, f"Seite {canvas.getPageNumber()}")
    canvas.restoreState()
