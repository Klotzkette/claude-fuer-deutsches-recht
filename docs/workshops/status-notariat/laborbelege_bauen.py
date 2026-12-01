"""Baut den Businessplan, das Budgetprotokoll und die Korrespondenz zum Prüfraum."""

import argparse
from datetime import datetime
from email import policy
from email.message import EmailMessage
from pathlib import Path
from tempfile import TemporaryDirectory

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from grundakte_bauen import BASE, CASE, HERE, font_setup, render, stable_office
from prozessunterlagen_bauen import letter, next_page, render_office_batch, section
from pruefraum_chat import write_chat

PLAN = "A19_Businessplan_2023"
MEETING = "A20_Gesellschafterprotokoll_Planfreigabe"
MAIL = "A21_Diskussion_Mittelabruf"


def table(doc, headers, rows, widths):
    """Word-Tabelle mit editierbaren Werten, festen Spalten und wiederholbarer Kopfzeile."""
    t = doc.add_table(rows=0, cols=len(headers))
    t.autofit = False
    for col, width in zip(t.columns, widths, strict=True):
        col.width = Cm(width)
    for i, values in enumerate([headers, *rows]):
        row = t.add_row()
        if i == 0:
            row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for j, (cell, value, width) in enumerate(zip(row.cells, values, widths, strict=True)):
            cell.width = Cm(width)
            fill = OxmlElement("w:shd")
            fill.set(qn("w:fill"), "175C5B" if not i else ("EAF2F0" if i % 2 else "F9FBFA"))
            cell._tc.get_or_add_tcPr().append(fill)
            paragraph = cell.paragraphs[0]
            if j:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.paragraph_format.line_spacing = 1.06
            r = paragraph.add_run(value)
            r.bold = not i or i == len(rows)
            r.font.name, r.font.size = "Times New Roman", Pt(10.5)
            r.font.color.rgb = RGBColor.from_string("FFFFFF" if not i else "243133")


def businessplan():
    d = letter("Neuralis MedTech", "Unternehmensplanung   /   Erlangen", "Caroline Benkert · Finanzen",
               "BP-23/01  ·  13.03.2023", "Geschäftsplan 2023", "145C5D")
    d.add_paragraph("Erlangen, 13. März 2023  ·  Vorlage zur Gesellschafterversammlung am 29. März")
    d.add_heading("Geschäftsplan 2023", 0)
    d.add_paragraph("Entwicklung, Prüfzentren und Finanzierung   |   Planstand vor Beschlussfassung")
    section(d, "1   Womit wir 2023 Geld verdienen wollen",
            "Die Prüfzentren fragen zuerst nach einem verlässlichen Termin und einer nachvollziehbaren Geräteakte. Ein Angebot für die spätere Serienlieferung hilft uns wenig, solange die Räume bei unseren Partnern wochenweise neu belegt werden. Wir bieten den Zentren deshalb zunächst projektbezogene Entwicklungs- und Dokumentationsleistungen an. Für einen Umsatz aus der regulären Vermarktung eines zugelassenen Produkts setzt diese Planung 2023 keinen Euro an.",
            "Würzburg soll als erstes Zentrum einen benannten Ansprechpartner und zwei reservierbare Fenster für die Geräteübergabe stellen. Mit dem zweiten Zentrum ist erst die Abstimmung über Termine und Leistungen angelaufen. Miriam Seidl führt die Terminliste. Henrik Vogt verantwortet die Leistungsbeschreibung und den Abgleich mit dem verfügbaren Prüfplatz. Der Einkauf bindet Mittel erst mit Bestellung beziehungsweise Vertragsabschluss.")
    section(d, "1.1   Was die beiden Pilotgespräche wert sind",
            "Im Grundszenario rechnen wir für die beiden Projekte zusammen mit Zahlungseingängen von 390.000 Euro zwischen April und Dezember. Grundlage sind drei vorgesehene Leistungsabschnitte: Bereitstellung der Unterlagen, dokumentierte Übergabe und abschließende Auswertung für die jeweilige Projektpartnerin. Die Beträge sind Verhandlungsannahmen. Es fehlen bestätigte Zahlungspläne und die endgültigen Abnahmekriterien.",
            "Benkert führt unterschriebene Aufträge getrennt von der Vorschau. Für den nächsten Monatsbericht benötigt sie zu jedem vorgesehenen Zahlungseingang den Stand der Vertragsverhandlung, eine verantwortliche Person und den frühesten realistischen Zahlungstermin. Eine mündliche Terminreservierung zählt dabei weder als Auftrag noch als Zahlung.")
    next_page(d, "2   Jahresbudget und Einkaufsbefugnisse")
    d.add_paragraph("Zur Feststellung steht ein Jahresbudget von 280.000 Euro. Es begrenzt die 2023 für das Arbeitsprogramm einzugehenden Sach- und Projektverpflichtungen einschließlich Gerätekauf. Die bereits laufenden Personal-, Miet- und Kreditverträge werden im Zahlungsplan separat fortgeführt. Ihre erneute Genehmigung wird mit diesem Antrag nicht erbeten.")
    table(d, ("Ansatz / Planannahme", "Jahr 2023 · Euro"), [
        ("Geräte und betriebsfertiger Einbau am Messplatz", "64.000"),
        ("Externe Labortage · 40 Tage zu je 1.900 Euro", "76.000"),
        ("Klinische Dokumentation und Projektkoordination extern", "54.000"),
        ("Validierung, Softwarepflege und technische Dienste", "46.000"),
        ("Reserve für zusätzliche Arbeitspakete", "40.000"),
        ("Jahresbudget der Gesellschaft", "280.000"),
    ], [12.4, 3.8])
    section(d, "2.1   Was in einer Bestellung steckt",
            "Für den hauseigenen Messplatz schätzt Vogt den Klimaschrank einschließlich Anlieferung, Anschluss und Abnahme auf bis zu 64.000 Euro netto. Den Nutzen bemisst er an planbaren Freitagen im eigenen Labor. Die Schätzung wird erst mit aufgeschlüsseltem Lieferantenangebot belastbar. Als Alternative bleibt die Anmietung von Prüfzeit. Für den Vergleich legt Seidl Nutzungsdauer und Terminverfügbarkeit nebeneinander.",
            "Der Budgetansatz ist eine Obergrenze für die Planung. Für eine Anschaffung über 50.000 Euro ist vor der Bestellung die Zustimmung des Beirats einzuholen. Einkauf und Finanzen führen zusammengehörende Leistungen unter einer Bestellnummer. Getrennte Liefer- oder Abrechnungstermine ändern den Bestellwert nicht. Reserven werden bis zum ausdrücklich dokumentierten Mittelabruf als ungebunden geführt.")
    section(d, "2.2   Kaufen oder im Mietlabor bleiben?",
            "Bei 16 tatsächlich ersetzten Fremdlabortagen pro Jahr würden rechnerisch 30.400 Euro an Mietkosten entfallen. Nach zusätzlich geschätzten 7.000 Euro für Betrieb und Wartung verbleiben 23.400 Euro pro Jahr. Eine Investition von 64.000 Euro wäre damit nach rund 2,7 Jahren eingespielt. Bei nur acht ersetzten Tagen ergäben sich 8.200 Euro pro Jahr und rund 7,8 Jahre. Beide Rechnungen sind vor Finanzierung und ohne Restwert angelegt.",
            "Die 40 Miettage im Jahresansatz sind ein Planrahmen für beide Zentren. Eine Einsparung darf Finanzen erst ansetzen, wenn der eigene Platz ein vorgesehenes externes Fenster tatsächlich ersetzt und die Stornierung kostenfrei bleibt.")
    next_page(d, "3   Wann Geld auf dem Konto sein muss")
    d.add_paragraph("Planbrücke ab 1. April 2023 in Tausend Euro. Vorläufiger Anfangsbestand zum Quartalswechsel: 360. Der volle Jahresansatz von 280 verteilt sich auf 25 für das erste Quartal und 255 für April bis Dezember. Über die tatsächliche Bankvaluta und offene Rechnungen berichtet die Buchhaltung gesondert.")
    table(d, ("Zahlungsannahme · Tsd. Euro", "Q2", "Q3", "Q4"), [
        ("Anfangsbestand", "360", "315", "280"),
        ("Zufluss aus laufenden Serviceverträgen", "+60", "+60", "+60"),
        ("Zufluss aus zwei geplanten Pilotprojekten", "+90", "+120", "+180"),
        ("Zahlungen aus Jahresbudget", "−80", "−95", "−80"),
        ("Personal, Räume und laufender Betrieb", "−100", "−105", "−105"),
        ("Zins und Tilgung der Gesellschaft", "−15", "−15", "−15"),
        ("Planbestand zum Quartalsende", "315", "280", "320"),
    ], [8.7, 2.5, 2.5, 2.5])
    section(d, "3.1   Brücke zum Vertrag und zum Kredit",
            "Der Monatsfestbezug von Dr. Vogt ist seit März mit 12.000 Euro brutto vereinbart. Im Kostenblock Personal und Betrieb sind für April bis Dezember 108.000 Euro Festbezug enthalten. Der Märzbezug ist bereits in der Herleitung des Aprilanfangs berücksichtigt. Der mögliche Jahresbonus von bis zu 40.000 Euro ist mangels festgestellten Meilensteins im Grundszenario nicht als Auszahlung angesetzt.",
            "Beträge für Projekte werden ohne abziehbare Vorsteuer verglichen. Für diese quartalsweise Zahlungsbrücke wird angenommen, dass Vorsteuererstattungen und Umsatzsteuerzahlungen innerhalb des jeweiligen Quartals ausgeglichen sind. In der Wochenplanung verwendet Benkert die erwarteten Bruttozahlungen und die tatsächlichen Steuertermine.")
    next_page(d, "4   Wenn sich der Pilot verschiebt")
    section(d, "4.1   Empfindlichkeit und Gegenmaßnahmen",
            "Gehen die für das dritte Quartal angesetzten 120.000 Euro erst im vierten ein, fällt der Septemberbestand von 280.000 auf 160.000 Euro. Ende Dezember ergeben sich bei sonst gleichem Verlauf wieder 320.000 Euro. Bleibt die Zahlung ganz aus, endet das Jahr bei 200.000 Euro. Würde zusätzlich im Dezember der volle Bonus fällig, verblieben in diesem letzten Szenario 160.000 Euro.",
            "Unter einem prognostizierten Quartalsendbestand von 180.000 Euro legt Benkert dem Beirat eine Wochenübersicht vor. Seidl klärt, welche Laborfenster kostenlos gehalten werden können. Vogt priorisiert mit dem Einkauf offene Anforderungen nach Terminwirkung. Bereits vollständig gebundene Bestellungen dürfen in diesem Vergleich nicht noch einmal als Einsparung angesetzt werden.")
    section(d, "4.2   Kapital und persönliche Sicherheit",
            "Schuldnerin des Investitionskredits 771-4402 ist die GmbH. Für den vereinbarten Schuldendienst setzt der Plan 15.000 Euro je Quartal als gemeinsamen Zahlungsansatz an. Vogts Bürgschaft bis 400.000 Euro sichert die Bank. Sie fügt der Liquidität der Gesellschaft kein Geld hinzu. In der Grundrechnung sind weder ein Mittelabruf aus einer neuen Finanzierungsrunde noch eine private Einzahlung des Geschäftsführers enthalten.")
    section(d, "4.3   Wer bis zum nächsten Bericht was liefert",
            "Zum Monatsende legt Vogt den Vergleich Kauf gegen Miete vor, sobald Lieferfrist und Einbauangebot vorliegen. Seidl meldet schriftlich bestätigte Klinikfenster und nennt für lose Zusagen ein Ablaufdatum. Dorn dokumentiert Bestellung, Lieferstand und Rechnungseingang getrennt. Für Material aus dem Laborbericht zeichnet die Geschäftsführung, für Salden und Zahlungsannahmen Finanzen.",
            "Beschlussvorschlag für den 29. März: Die Gesellschafterversammlung stellt das Jahresbudget 2023 mit 280.000 Euro fest. Die Einzelentscheidungen über Anschaffungen und Studienverträge richten sich nach den bestehenden Zuständigkeiten.")
    d.add_paragraph("Caroline Benkert, Finanzen   ·   Dr. Henrik Vogt, Geschäftsführung")
    return d


def minutes(path):
    render(path, brand="company", heading="Beschluss über das Jahresbudget 2023", date="29.03.2023",
           reference="Beschlussbuch 2023  ·  Anlage BP-23/01", blocks=[
        "Neuralis MedTech GmbH · Henkestraße 91, Erlangen. Mittwoch, 29. März 2023, Besprechungsraum 2. Beginn 09:00 Uhr, Schluss 10:05 Uhr. Die Geschäftsführung hat am 13. März in Textform zur Beratung und Beschlussfassung über den Geschäftsplan mit Jahresbudget eingeladen. Die Vorlage BP-23/01 lag der Einladung bei.",
        "#1   Teilnehmer und Beschlussfähigkeit",
        [["Gesellschafter", "Vertretung", "Stimmen"], ["FrankenHealth Ventures GmbH", "Torben Aldenhoven", "51.000"], ["Dr. Henrik Vogt", "persönlich", "32.000"], ["Dr. Miriam Seidl", "persönlich", "17.000"]],
        "Aldenhoven eröffnet die Sitzung als Vorsitzender. Das gesamte Stammkapital von 100.000 Euro ist vertreten. Niemand erhebt Einwendungen gegen Einladung oder Tagesordnung. Caroline Benkert führt das Protokoll und erläutert die Ansätze. Sie hat kein Stimmrecht.",
        "#2   Was der Plan für die Prüfzentren voraussetzt",
        "Seidl hält die eingeplanten 40 externen Labortage für vertretbar, möchte die Freitage aber erst gegenüber dem Zentrum bestätigen, wenn ein Angebot mit Preis und Verfallszeit vorliegt. Vogt will die Möglichkeit behalten, die Reihenfolge der Versuche zu ändern. Er braucht dafür einen verlässlichen eigenen Messplatz. Ein Vergleichsangebot für den betriebsfertigen Einbau hat der Einkauf noch nicht.",
        "Aldenhoven fragt nach den 120.000 Euro in der Liquiditätsbrücke für das dritte Quartal. Benkert stellt klar, dass der Betrag aus den Pilotgesprächen stammt und noch keine fällige Kundenforderung darstellt. Sie zeigt der Runde den Septemberwert von 160.000 Euro im Verschiebungsfall. Das Fondsmandat, heute das Budget festzustellen, enthält keine zusätzliche Finanzierungszusage.",
        "---", "#3   Beschlussantrag und Abstimmung",
        "Die Gesellschafterversammlung stellt das Jahresbudget 2023 gemäß Seite 2 der Vorlage BP-23/01 mit einem Gesamtvolumen von 280.000 Euro fest. Für Geräte einschließlich des betriebsfertigen Einbaus sind darin 64.000 Euro vorgesehen. Die Vorlage bleibt mit ihrem ausgewiesenen Planstand in der Beschlusssammlung.",
        "Abstimmung durch Handzeichen. Der Vorsitz ruft die Gesellschafter einzeln auf. FrankenHealth Ventures GmbH: 51.000 Ja. Dr. Henrik Vogt: 32.000 Ja. Dr. Miriam Seidl: 17.000 Ja. Damit entfallen bei 100.000 abgegebenen Stimmen 100.000 auf Ja, keine auf Nein oder Enthaltung. Nach Ziffer 6.2.4 sind mindestens 75.000 Ja-Stimmen erforderlich. Der Vorsitz verkündet die Annahme.",
        "#4   Einzelfreigabe und Ausführung",
        "Vogt fragt ausdrücklich, ob er nach Eingang des Einbauangebots selbst bestellen könne. Der Vorsitz verweist auf die Anschaffungsgrenze von 50.000 Euro nach Ziffer 7.3.1. Für den vollständigen Messplatz soll Vogt dem Beirat das Gesamtangebot, die Alternative im Mietlabor und die Auswirkung auf die reservierten Freitage vorlegen. Eine Bestellung steht heute nicht zur Abstimmung.",
        "Seidl nimmt die offenen Klinikfenster in ihre Terminliste. Benkert legt den Plan für die nächste Monatsmeldung ab. Der Eingang eines Angebots und jede daraus entstehende Verpflichtung werden im Einkaufsjournal getrennt erfasst. Das Protokoll ging am 30. März an alle drei Gesellschafter.",
        "Torben Aldenhoven · Vorsitz\nCaroline Benkert · Protokoll",
    ])


def email_thread(out, reading):
    subject = "AW: Freitag / was gehört in die erste Mittelmeldung?"
    body = """Henrik, Miriam,

wenn wir die 30.000 für zusätzliche Labortage trotzdem als verfügbar melden, kann ich gleich das alte Budget aus dem Ordner nehmen. Der Beschluss vom Dienstag steht aber im Buch. Bitte meldet Freitag bis zwölf für den Geräteansatz Bestellwert und noch freie Mittel. Offene Rechnungen gehören in eine eigene Spalte. Eine Bestellung bleibt gebunden, auch wenn für den Einbau noch gar keine Rechnung da ist.

Henrik, den Liefertermin hast du verhandelt. Die Runde braucht jetzt die Zahl, die der Einkauf wirklich ausgelöst hat. Miriam, sag dem Zentrum bitte nur zu, was du tatsächlich halten kannst. Mir reicht morgen eine knappe Zeile mit Nummer und Betrag. Den nächsten regulären Monatsbericht bekommt der Beirat wie gewohnt.

Torben Aldenhoven
für FrankenHealth Ventures GmbH

Von: Dr. Henrik Vogt <h.vogt@neuralis.example>
Gesendet: Donnerstag, 20. Juli 2023, 15:58 Uhr
An: Torben Aldenhoven, Caroline Benkert
Kopie: Dr. Miriam Seidl
Betreff: AW: Freitag / was gehört in die erste Mittelmeldung?

Torben, ich muss morgen früh noch an die Bankunterlagen und bin ab Mittag weg. Für die Klinikpartner brauche ich das zweite Angebot, nicht eine fünfte Excelspalte. Die 30.000 habe ich abgelehnt, weil mir genau dieses Angebot fehlt. Bitte lass uns das nicht als fachliche Absage an die externen Tage weitergeben. Den beschlossenen Wochenstand liefere ich.

Henrik

Von: Caroline Benkert <c.benkert@neuralis.example>
Gesendet: Donnerstag, 20. Juli 2023, 15:09 Uhr
An: Dr. Henrik Vogt, Torben Aldenhoven
Kopie: Dr. Miriam Seidl, Eva Dorn
Betreff: Freitag / was gehört in die erste Mittelmeldung?

Im Gerätefach stehen 64.000 Euro aus der Märzvorlage. Im Journal sehe ich denselben Betrag zum Klimaschrank in mehreren Bearbeitungsschritten. Bevor ich die Zahlen in den Bericht übernehme: Eva, kannst du morgen den Vorgang und die Bestellbestätigung zusammen heraussuchen? Miriam hat für den 28. Juli ein loses Zeitfenster in Aussicht. Mir fehlt dazu eine Preisbestätigung.

Caroline
Finanzen · Neuralis MedTech GmbH"""
    m = EmailMessage(policy=policy.SMTP)
    m["From"] = "Torben Aldenhoven <t.aldenhoven@frankenhealth.example>"
    m["To"] = "Dr. Henrik Vogt <h.vogt@neuralis.example>, Dr. Miriam Seidl <m.seidl@neuralis.example>"
    m["Cc"] = "Caroline Benkert <c.benkert@neuralis.example>"
    m["Date"] = datetime.fromisoformat("2023-07-20T16:44:00+02:00")
    m["Subject"] = subject
    m["Message-ID"] = "<bp230720-1644@frankenhealth.example>"
    m["In-Reply-To"] = "<bp230720-1558@neuralis.example>"
    m["References"] = "<bp230720-1509@neuralis.example> <bp230720-1558@neuralis.example>"
    m.set_content(body)
    out.write_bytes(m.as_bytes())
    first, second, third = body.split("\n\nVon: ")
    render(reading, brand="mail", heading=subject, date="20.07.2023", reference="A21  /  Nachricht mit Vorlauf", blocks=[
        f"Von: {m['From']}\nAn: {m['To']}\nKopie: {m['Cc']}\nGesendet: 20. Juli 2023, 16:44 Uhr",
        *first.split("\n\n"), "---", "#Vorangegangene Nachrichten", *("Von: " + second).split("\n\n"),
        *("Von: " + third).split("\n\n"),
    ])


def build(out, readings):
    out.mkdir(parents=True, exist_ok=True)
    readings.mkdir(parents=True, exist_ok=True)
    font_setup()
    with TemporaryDirectory(prefix="neuralis-wirtschaft-") as directory:
        temp = Path(directory) / (PLAN + ".docx")
        businessplan().save(temp)
        stable_office(temp, moment=datetime(2023, 3, 13, 15))
        rendered = render_office_batch([temp])
        if temp not in rendered:
            raise RuntimeError("Der Businessplan benötigt LibreOffice für die Druckausgabe.")
        (out / temp.name).write_bytes(temp.read_bytes())
        (readings / (PLAN + ".pdf")).write_bytes(rendered[temp])
    minutes(out / (MEETING + ".pdf"))
    email_thread(out / (MAIL + ".eml"), readings / (MAIL + ".pdf"))
    write_chat(out, readings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=CASE / BASE)
    parser.add_argument("--lesefassungen", type=Path, default=HERE / "lesefassungen" / BASE)
    args = parser.parse_args()
    build(args.out, args.lesefassungen)
