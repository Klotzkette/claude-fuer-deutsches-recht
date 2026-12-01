"""Setzt die internen Übergabe- und Buchungsblätter der Grundakte als bearbeitbare DOCX."""

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from akteneingang.dokumente import office_bytes
from modefuchs_briefpapier import BRANDS, brand_logo_png


def paper(sender, unit, date, reference, title, author):
    doc = Document()
    name, ink, accent = BRANDS[sender]
    doc.core_properties.title = title
    doc.core_properties.author = author + " · " + name
    doc.core_properties.last_modified_by = author
    page = doc.sections[0]
    page.page_width, page.page_height = Mm(210), Mm(297)
    page.left_margin, page.right_margin = Mm(22), Mm(21)
    page.top_margin, page.bottom_margin = Mm(39), Mm(23)
    page.header_distance, page.footer_distance = Mm(14), Mm(12)

    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Times New Roman", Pt(11)
    normal.font.color.rgb = RGBColor.from_string("2C3033")
    normal.paragraph_format.line_spacing = 1.08
    normal.paragraph_format.space_after = Pt(5)
    for style, size in (("Title", 19), ("Heading 1", 13)):
        heading = doc.styles[style]
        heading.font.name, heading.font.size = "Times New Roman", Pt(size)
        heading.font.bold = True
        heading.font.color.rgb = RGBColor.from_string(ink[1:])
        heading.paragraph_format.keep_with_next = True
        heading.paragraph_format.space_before = Pt(7)
        heading.paragraph_format.space_after = Pt(4)
        fonts = heading.element.get_or_add_rPr().rFonts
        for attribute in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn("w:" + attribute), None)

    # Die Word-Standardvorlage zeichnet unter dem Titel eine blaue Themenlinie.
    for rule in doc.styles["Title"].element.xpath(".//w:pBdr/w:bottom"):
        for attribute in ("themeColor", "themeTint", "themeShade"):
            rule.attrib.pop(qn("w:" + attribute), None)
        rule.set(qn("w:color"), accent[1:])
        rule.set(qn("w:sz"), "6")

    header = page.header.paragraphs[0]
    header.paragraph_format.space_after = Pt(0)
    mark = header.add_run().add_picture(brand_logo_png(sender), height=Mm(10))
    mark._inline.docPr.set("descr", name)
    contact = page.header.add_paragraph()
    text = contact.add_run(name + "  ·  " + unit)
    text.font.name, text.font.size = "Arial", Pt(8)
    text.font.color.rgb = RGBColor.from_string(accent[1:])

    foot = page.footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    text = foot.add_run(f"{reference}   ·   {date}   ·   Interne Ablage")
    text.font.name, text.font.size = "Arial", Pt(8)
    text.font.color.rgb = RGBColor.from_string(ink[1:])
    meta = doc.add_paragraph()
    text = meta.add_run(f"{unit}   /   {date}   /   {reference}")
    text.font.name, text.font.size, text.bold = "Arial", Pt(9), True
    text.font.color.rgb = RGBColor.from_string(accent[1:])
    doc.add_paragraph(title, "Title")
    return doc


def ledger(doc, header, rows, widths, sender, *, amount_column=None):
    table = doc.add_table(rows=0, cols=len(widths))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for column, width in zip(table.columns, widths):
        column.width = Mm(width)
    for i, values in enumerate((header, *rows)):
        row = table.add_row()
        if i == 0:
            row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for j, (cell, width, value) in enumerate(zip(row.cells, widths, values)):
            cell.width = Mm(width)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1
            if j == amount_column:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            text = p.add_run(value)
            text.font.name, text.font.size = "Arial", Pt(9)
            if i == 0:
                text.bold = True
                text.font.color.rgb = RGBColor.from_string("FFFFFF")
            if i == 0 or i % 2:
                fill = OxmlElement("w:shd")
                fill.set(qn("w:fill"), BRANDS[sender][1][1:] if i == 0 else "F1F3F3")
                cell._tc.get_or_add_tcPr().append(fill)


def handover():
    doc = paper("modefuchs", "Debitorenbuchhaltung", "08.06.2025", "R-20250406-3098",
                "Übergabeblatt zur Forderungsabtretung", "Sabine Wienecke")
    doc.add_paragraph(
        "Interner Beleg zur Abgabe an die InkassoZentrale GmbH. Der Übergabe vom heutigen Tag "
        "liegt das Kundenkonto KD-0047-ALT für Gottlieb von Altenhausen zugrunde. Die Bestellung "
        "MF-20250403-1749 umfasst den Mantel Aurelia und die Tasche Noa. Bis zum Kontoabgleich "
        "am Abend des 7. Juni war der Rechnung kein Zahlungseingang zugeordnet.")
    doc.add_heading("1  Beträge am Übergabetag", 1)
    ledger(doc, ("Position", "Herkunft im Kundenkonto", "Betrag"),
           (("Kaufpreis", "Rechnung vom 06.04. über 499,00 EUR und 199,00 EUR", "698,00 EUR"),
            ("Mahngebühr", "Ansatz im Mahnlauf vom 04.05.", "5,50 EUR"),
            ("Zinsen", "Übernommener Zinsstand am 08.06.", "10,80 EUR"),
            ("Summe", "Betrag in der Abtretungserklärung vom 08.06.", "714,30 EUR")),
           (35, 97, 35), "modefuchs", amount_column=2)
    doc.add_paragraph(
        "Im Brief vom 22. Mai standen 710,30 EUR, darunter 6,80 EUR Zinsen. Für die Übergabe "
        "ist dieser frühere Zinsstand durch 10,80 EUR ersetzt. Die Übergabesumme enthält "
        "dieselbe Mahngebühr von 5,50 EUR wie der Brief. Eine tageweise Zinsaufstellung ist "
        "den beiden Anhängen der Übergabemail nicht beigefügt.")
    doc.add_heading("2  Versand und Ablage", 1)
    doc.add_paragraph(
        "An die Annahmestelle gingen um 12:08 Uhr die vom Geschäftsführer gezeichnete "
        "Abtretungserklärung und die Rechnung. In der Papiermappe liegen die Mahnungen vom "
        "5. und 22. Mai. Zum zweiten Brief ist das Foto der Einlieferung mit der Sendungsnummer "
        "RE 4471 2233 887 DE und dem Porto von 2,95 EUR vorhanden. Die am Schalter bezahlte "
        "Summe lässt sich allein diesem Brief zuordnen.")
    doc.add_paragraph(
        "Das Bearbeitungszeichen der InkassoZentrale habe ich mit der Übergabemail angefragt. "
        "Geht auf dem Shopkonto später eine Überweisung ein, gleiche ich Rechnungsnummer, "
        "Betrag und Auftraggeber ab und melde die Zuordnung an die dortige Sachbearbeitung.")
    doc.add_paragraph("Sabine Wienecke\nDebitorenbuchhaltung, ModeFuchs GmbH")
    return doc


def reconciliation():
    doc = paper("inkasso", "Zahlungsverkehr", "02.07.2025", "IZ-MF-2025-1749",
                "Buchungsabstimmung zur Direktzahlung", "Denise Radtke")
    doc.add_paragraph(
        "Frau Wienecke hat für ihren Monatsabgleich bei uns angefragt. Der Umsatz auf unserem "
        "Konto trägt den Namen der ModeFuchs GmbH. Er gehört zum Einkauf von Gottlieb von "
        "Altenhausen unter der Rechnung R-20250406-3098. Für die Ablage habe ich die "
        "Angaben des Shops mit unserem Zahlungseingang verglichen.")
    doc.add_heading("1  Weg des Kaufpreises", 1)
    ledger(doc, ("Datum", "Vorgang über jeweils 698,00 EUR", "Unterlage"),
           (("26.06.2025", "Kunde überweist an ModeFuchs", "Überweisungstag laut Nachricht des Shops vom 01.07."),
            ("28.06.2025", "Gutschrift auf dem Shopkonto", "Zahlungsbestätigung von ModeFuchs vom 30.06."),
            ("30.06.2025", "ModeFuchs leitet den Betrag an uns weiter", "Mitteilung von Frau Wienecke vom 01.07."),
            ("01.07.2025", "Gutschrift bei InkassoZentrale, Gegenkonto ModeFuchs", "Eigener Nachvermerk zum Zahlungseingang")),
           (27, 75, 65), "inkasso")
    doc.add_paragraph(
        "Als Verwendungszweck für die Weiterleitung nennt der Shop IZ-MF-2025-1749 / "
        "R-20250406-3098. Unter diesem Vorgang ist der Zahlungseingang einmal zu berücksichtigen. "
        "Die Gutschrift auf dem Shopkonto und die Weiterleitung bezeichnen denselben Kaufpreis.")
    doc.add_heading("2  Abgleich mit dem Forderungskonto", 1)
    doc.add_paragraph(
        "Die Zahlungsaufforderung vom 25. Juni wies 797,84 EUR aus. Nach Zuordnung der "
        "698,00 EUR verbleiben rechnerisch 99,84 EUR. Sie stehen für 5,50 EUR Mahngebühr, "
        "10,80 EUR bezifferte Zinsen und 83,54 EUR Inkassokosten. Auf diese Positionen ist "
        "nach dem Stand der Rückmeldung an den Shop keine gesonderte Zahlung eingegangen.")
    doc.add_paragraph(
        "Um 09:41 Uhr habe ich Frau Wienecke den Eingang bei uns und das Bearbeitungszeichen "
        "per E-Mail bestätigt. Die Einwendungen der Kanzlei vom 30. Juni liegen bei der "
        "Rechtsabteilung. Deren Antwort an den Bevollmächtigten ist noch offen.")
    doc.add_paragraph("Denise Radtke\nSachbearbeitung Forderungsmanagement, InkassoZentrale GmbH")
    return doc


def build_intake_documents(case):
    for filename, prepare in (
        ("28_Uebergabeblatt_Forderungsaufstellung_20250608.docx", handover),
        ("29_Buchungsabstimmung_Direktzahlung_20250702.docx", reconciliation),
    ):
        (case / filename).write_bytes(office_bytes(prepare()))
