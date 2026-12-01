"""Arbeitsmappe Aiblinger mit belegten Tabellenwerten, Eingaben und Formelresultaten."""

from datetime import datetime
from pathlib import Path

import xlsxwriter

DT_URL = "https://www.olg-duesseldorf.nrw.de/infos/Duesseldorfer_Tabelle/Tabelle-2026/DT_2026.pdf"
# Stichtag 1. Januar 2026, Originaltabelle Seite 1, Minderjährige.
RATES = [
    (2100, 486, 558, 653),
    (2500, 511, 586, 686),
    (2900, 535, 614, 719),
    (3300, 559, 642, 751),
    (3700, 584, 670, 784),
    (4100, 623, 715, 836),
    (4500, 661, 759, 889),
    (4900, 700, 804, 941),
    (5300, 739, 849, 993),
    (5700, 778, 893, 1045),
    (6400, 817, 938, 1098),
    (7200, 856, 983, 1150),
    (8200, 895, 1027, 1202),
    (9700, 934, 1072, 1254),
    (11200, 972, 1116, 1306),
]
BIRTHS = [datetime(2011, 9, 17), datetime(2014, 2, 6), datetime(2020, 8, 28)]


def zahlbetrag_formel(alter_zelle, gruppe_zeile):
    return (
        f"INDEX('DT 2026'!$C$5:$E$19,Eingaben!$B${gruppe_zeile},"
        f"1+({alter_zelle}>=6)+({alter_zelle}>=12))-Eingaben!$B$12/2"
    )


def build(path: Path):
    with xlsxwriter.Workbook(path) as book:
        book.set_properties(
            {
                "title": "Aiblinger · Zahlbeträge und Wohnwert",
                "author": "Eder & Kollegen",
                "created": datetime(2026, 6, 10),
            }
        )
        title = book.add_format(
            {
                "font_name": "Calibri",
                "bold": True,
                "font_size": 17,
                "font_color": "FFFFFF",
                "bg_color": "143D48",
                "valign": "vcenter",
            }
        )
        head = book.add_format(
            {
                "bold": True,
                "bg_color": "DCEAE7",
                "font_color": "153E3C",
                "text_wrap": True,
                "valign": "vcenter",
                "bottom": 1,
            }
        )
        money = '#,##0.00 "€";[Red]-#,##0.00 "€";0.00 "€"'
        euro = book.add_format({"num_format": money, "font_color": "173A3E"})
        field = book.add_format(
            {"num_format": money, "font_color": "145867", "bg_color": "FCEECF"}
        )
        select = book.add_format(
            {"bg_color": "FCEECF", "font_color": "194558", "num_format": "0"}
        )
        datefmt = book.add_format({"num_format": "mmm yyyy", "font_color": "315C66"})
        birthfmt = book.add_format(
            {"num_format": "dd.mm.yyyy", "font_color": "12576A", "bg_color": "FCEECF"}
        )
        note = book.add_format(
            {
                "text_wrap": True,
                "valign": "vcenter",
                "font_color": "3E4953",
                "font_size": 10,
            }
        )

        def sheet(name, widths, heading, legend, labels):
            s = book.add_worksheet(name)
            for col, width in enumerate(widths):
                s.set_column(col, col, width)
            s.merge_range(0, 0, 0, len(widths) - 1, heading, title)
            s.merge_range(1, 0, 1, len(widths) - 1, legend, note)
            s.set_row(0, 33)
            s.set_row(1, 44)
            s.set_row(3, 34)
            s.write_row(3, 0, labels, head)
            s.freeze_panes(4, 1)
            s.hide_gridlines(2)
            s.set_landscape()
            s.set_paper(9)
            s.fit_to_pages(1, 1)
            s.set_margins(0.32, 0.32, 0.45, 0.45)
            s.set_footer("&L EDER & KOLLEGEN • Aiblinger &R Blatt &P / &N")
            return s

        i = sheet(
            "Eingaben",
            [41, 19, 90],
            "Aiblinger  |  Rechenannahmen Juni 2026",
            "Sandfarbene Felder sind Eingaben. Monatsbeträge in Euro. Bitte jede übernommene Annahme im Mandat verifizieren. Die Gruppenwahl ist für drei Kinder und eine mögliche weitere Berechtigte ausdrücklich anwaltlich zu prüfen.",
            ["Merkmal", "Wert", "Quelle und Bedeutung"],
        )
        entries = [
            (
                "Tobias · laufendes Monatsnetto",
                6210,
                "03_einkommen_tobias.docx · Abs. 1. Bereits abgerechneten Dienstwagen nicht nochmals pauschal addieren.",
            ),
            (
                "Bonus für 2025, netto ausgezahlt April 2026",
                9600,
                "03_einkommen_tobias.docx · nur bei Ansatz des laufenden Nettos als gesonderter Jahresbetrag.",
            ),
            (
                "Zusatzvorsorge pro Monat",
                320,
                "03_einkommen_tobias.docx · Zahlung belegt, Angemessenheit prüfen.",
            ),
            (
                "Berufsunfähigkeitsversicherung pro Monat",
                72,
                "03_einkommen_tobias.docx · Zahlung belegt, Abzug als Rechenannahme.",
            ),
            (
                "Einkommen vor weiteren Korrekturen",
                "=B5+B6/12-B7-B8",
                "Für die Gruppenprüfung. Pendelkosten, Sachbezug und weitere Positionen prüfen.",
            ),
            (
                "Gruppe A · vorläufige Einordnung",
                12,
                "6.618 Euro liegen in Gruppe 12. Vier potenziell Berechtigte statt zweier Bezugsberechtigter: Korrektur begründen.",
            ),
            (
                "Gruppe B · Sensitivitätsrechnung",
                11,
                "Eine Gruppe niedriger als Arbeitsannahme; kein automatischer Rabatt.",
            ),
            (
                "Kindergeld je Kind 2026",
                259,
                "Düsseldorfer Tabelle 2026, Anhang Zahlbeträge, Seite 6; hälftige Anrechnung für minderjährige Kinder im Residenzmodell.",
            ),
            (
                "Klara · geboren",
                BIRTHS[0],
                "01_sachverhalt_und_trennung.docx · Urkundenstand im Erstgespräch.",
            ),
            (
                "Emil · geboren",
                BIRTHS[1],
                "01_sachverhalt_und_trennung.docx · Urkundenstand im Erstgespräch.",
            ),
            (
                "Nino · geboren",
                BIRTHS[2],
                "01_sachverhalt_und_trennung.docx · Urkundenstand im Erstgespräch.",
            ),
            (
                "Wohnwert · angemessen (Szenario)",
                1250,
                "08_trennungsunterhalt_rechenvarianten.docx · vorläufiger Ansatz.",
            ),
            (
                "Wohnwert · objektiv (Szenario)",
                1850,
                "06_wohnwert_und_hauslasten.docx · behaupteter Marktwert, kein Gutachten.",
            ),
            (
                "Zinsanteil der Rate",
                780,
                "06_wohnwert_und_hauslasten.docx · Gemeinschaftskonto; wirtschaftliche Tragung gesondert klären.",
            ),
            (
                "Tilgungsanteil der Rate",
                700,
                "06_wohnwert_und_hauslasten.docx · keine automatische Kürzung.",
            ),
            (
                "Seit Juni Kindesunterhaltsabschlag gesamt",
                1650,
                "E-Mail der Gegenseite vom 09.06.2026; Zahlungseingang und Zuordnung vor Verrechnung prüfen.",
            ),
        ]
        for row, (name, value, source) in enumerate(entries, 4):
            i.write(row, 0, name, note)
            i.write(row, 2, source, note)
            i.set_row(row, 31)
            if isinstance(value, datetime):
                i.write_datetime(row, 1, value, birthfmt)
            elif isinstance(value, str):
                i.write_formula(row, 1, value, euro, 6618)
            elif row in (9, 10):
                i.write(row, 1, value, select)
            else:
                i.write(row, 1, value, field)
        i.data_validation(
            "B10:B11",
            {
                "validate": "integer",
                "criteria": "between",
                "minimum": 1,
                "maximum": 15,
                "error_message": "Eine Gruppe von 1 bis 15 wählen.",
            },
        )
        i.print_area(0, 0, 19, 2)
        t = sheet(
            "DT 2026",
            [14, 26, 20, 20, 20],
            "OLG Düsseldorf  |  Bedarf im Kalenderjahr 2026",
            "Tabellenbedarf vor Kindergeld. Tabellenbasis sind zwei Unterhaltsberechtigte. Quelle: Originaltabelle, Stand 01.01.2026, S. 1 und Anhang S. 6. Der Bedarfskontrollbetrag und ein möglicher Mangelfall sind gesondert zu prüfen.",
            [
                "Gruppe",
                "Nettoeinkommen bis (€)",
                "0–5 Jahre",
                "6–11 Jahre",
                "12–17 Jahre",
            ],
        )
        for row, vals in enumerate(RATES, 4):
            t.write_row(row, 0, [row - 3, *vals])
        t.write_url("A21", DT_URL, string="Amtliches Original (PDF)")
        t.write_url(
            "A22",
            "https://www.gesetze-im-internet.de/bgb/__1612a.html",
            string="Paragraf 1612a Abs. 3 BGB",
        )
        t.write_url(
            "A23",
            "https://www.gesetze-im-internet.de/bgb/__1612b.html",
            string="Paragraf 1612b BGB",
        )
        m = sheet(
            "Kindesunterhalt",
            [17, 17, 17, 19, 18, 18, 18, 24, 24],
            "Kindesunterhalt  |  Aktenmonate Februar bis Dezember",
            "Arbeitsrechnung ab Trennung im Residenzmodell. Das Lebensjahr gilt ab Beginn des Geburtsmonats. Spalten B–D = vollendetes Alter im Monatsverlauf. Einzelzahlbeträge = Gruppe A. Gruppe B zeigt eine zweite begründungsbedürftige Einstufung.",
            [
                "Monat 2026",
                "Klara · Alter",
                "Emil · Alter",
                "Nino · Alter",
                "Klara A (€)",
                "Emil A (€)",
                "Nino A (€)",
                "Summe Gruppe A (€)",
                "Summe Gruppe B (€)",
            ],
        )
        for month in range(2, 13):
            row, n = month + 2, month + 3
            m.write_datetime(row, 0, datetime(2026, month, 1), datefmt)
            totals = [0.0, 0.0]
            for idx, b in enumerate(BIRTHS):
                age = 2026 - b.year - int(month < b.month)
                band = int(age >= 6) + int(age >= 12)
                acell = f"{'BCD'[idx]}{n}"
                m.write_formula(
                    row,
                    idx + 1,
                    f"=YEAR(A{n})-YEAR(Eingaben!B{13 + idx})-IF(MONTH(A{n})<MONTH(Eingaben!B{13 + idx}),1,0)",
                    None,
                    age,
                )

                for scenario, g in enumerate([12, 11]):
                    totals[scenario] += RATES[g - 1][band + 1] - 129.5
                m.write_formula(
                    row,
                    idx + 4,
                    "=" + zahlbetrag_formel(acell, 10),
                    euro,
                    RATES[11][band + 1] - 129.5,
                )
            m.write_formula(row, 7, f"=SUM(E{n}:G{n})", euro, totals[0])
            summanden = [
                f"({zahlbetrag_formel(f'{spalte}{n}', 11)})" for spalte in "BCD"
            ]
            m.write_formula(row, 8, "=" + "+".join(summanden), euro, totals[1])
        m.merge_range(
            "A17:I17",
            "Abschlag seit Juni laut Gegenseite. Kein Abzug, bis Eingang und Verwendungszweck feststehen. Hauskonto gesondert führen.",
            note,
        )
        h = sheet(
            "Wohnwert",
            [32, 20, 23, 23, 21, 55],
            "Haus Innstraße 44  |  Vier Rechenvarianten",
            "Reine Objektrechnung (monatlich), noch keine Zurechnung zu einem Ehegatten. Nur hier berücksichtigte Kreditanteile dürfen nicht nochmals vom Einkommen abgezogen werden. Verbrauchskosten, Beiträge zum Hauskonto und Kindesunterhalt gesondert prüfen.",
            [
                "Ansatz",
                "Wohnwert (€)",
                "Zinsen (€)",
                "Tilgung (€)",
                "Saldo (€)",
                "Rechenannahme",
            ],
        )
        for row, (label, vcell, grund, tilg) in enumerate(
            [
                ("angemessen · nur Zins", 16, 1250, False),
                ("angemessen · mit Tilgung", 16, 1250, True),
                ("objektiv · nur Zins", 17, 1850, False),
                ("objektiv · mit Tilgung", 17, 1850, True),
            ],
            4,
        ):
            n = row + 1
            h.write(row, 0, label)
            h.write_formula(row, 1, f"=Eingaben!B{vcell}", euro, grund)
            h.write_formula(row, 2, "=Eingaben!B18", euro, 780)
            if tilg:
                h.write_formula(row, 3, "=Eingaben!B19", euro, 700)
            else:
                h.write_number(row, 3, 0, euro)
            h.write_formula(row, 4, f"=B{n}-C{n}-D{n}", euro, grund - 780 - 700 * tilg)
            h.write(
                row,
                5,
                "Gesamte Tilgung als Rechenannahme."
                if tilg
                else "Kein Tilgungsabzug in dieser Variante.",
                note,
            )
        h.merge_range(
            "A10:F10",
            "Ein negativer Objektsaldo ist noch kein einkommensmindernder Überschussaufwand. Tilgungsbehandlung, Zeitpunkt und Herkunft der Mittel rechtlich prüfen.",
            note,
        )
        h.set_row(9, 36)
