"""Baut die gestuften Kursunterlagen der vier familienrechtlichen Unterhaltsakten."""

import re
import shutil
import subprocess
import sys
from email.message import EmailMessage
from email.policy import SMTP
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz
from kurseingabe import NOTICE_MARKDOWN, fallprompt

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from unterhalt_chat import build as chatbild
from unterhalt_rechenblatt import build as rechner

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from akteneingang.dokumente import office_bytes

AC = "elternunterhalt-pflegeheim-sozialamtsregress-aachen"
MS = "nachehelicher-unterhalt-befristung-1578b-muenster"
RO = "unterhalt-berechnungsakte-vollstaendig-rosenheim"
HH = "unterhalt-stufenklage-selbststaendiger-hamburg"


def ablage(slug):
    b = ROOT / "testakten" / slug
    g, n = b / "Grundakte", b / "Nachlieferung"
    g.mkdir(exist_ok=True)
    n.mkdir(exist_ok=True)
    return b, g, n


def mail(output, when, sender, addr, recipient, to, subject, body):
    m = EmailMessage(policy=SMTP)
    m["Date"] = when
    m["From"] = f"{sender} <{addr}>"
    m["To"] = f"{recipient} <{to}>"
    m["Subject"] = subject
    m["Message-ID"] = (
        f"<{output.stem.lower()}.{when[5:16].replace(' ', '-')}@{addr.split('@')[1]}>"
    )
    m.set_content(body.strip() + "\n", charset="utf-8")
    output.write_bytes(m.as_bytes())


def shade(cell, colour):
    fill = OxmlElement("w:shd")
    fill.set(qn("w:fill"), colour)
    cell._tc.get_or_add_tcPr().append(fill)


def doc(
    path,
    brand,
    unit,
    accent,
    ref,
    date,
    subject,
    addressee,
    paras,
    tbl=None,
    closing=None,
):
    d = Document()
    section = d.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    (
        section.left_margin,
        section.right_margin,
        section.top_margin,
        section.bottom_margin,
    ) = Cm(2.25), Cm(2.05), Cm(3.6), Cm(2.45)
    section.header_distance, section.footer_distance = Cm(1.15), Cm(1.25)
    standard = d.styles["Normal"]
    standard.font.name = "Times New Roman"
    standard.font.size = Pt(11)
    standard.font.color.rgb = RGBColor.from_string("233540")
    standard.paragraph_format.space_after = Pt(6)
    standard.paragraph_format.line_spacing = 1.12
    h = section.header.paragraphs[0]
    h.paragraph_format.space_after = Pt(2)
    r = h.add_run(brand)
    r.font.name = "Arial"
    r.font.size = Pt(20)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(accent)
    u = section.header.add_paragraph(unit)
    u.paragraph_format.space_after = Pt(4)
    u.runs[0].font.name = "Arial"
    u.runs[0].font.size = Pt(8.5)
    border = OxmlElement("w:pBdr")
    line = OxmlElement("w:bottom")
    for k, v in [("val", "single"), ("sz", "12"), ("space", "5"), ("color", accent)]:
        line.set(qn("w:" + k), v)
    border.append(line)
    u._p.get_or_add_pPr().append(border)
    p = d.add_paragraph()
    p.add_run(addressee).font.size = Pt(10)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(date + "   ·   " + ref)
    r.font.name = "Arial"
    r.font.color.rgb = RGBColor.from_string(accent)
    r.font.size = Pt(9)
    p = d.add_paragraph()
    r = p.add_run(subject)
    r.font.size = Pt(18)
    r.bold = True
    for txt in paras:
        d.add_paragraph(txt)
    if tbl:
        rows = d.add_table(rows=0, cols=len(tbl[0]))
        rows.autofit = False
        for number, row in enumerate(tbl):
            cells = rows.add_row().cells
            for idx, (c, value) in enumerate(zip(cells, row)):
                c.text = value
                shade(
                    c, accent if number == 0 else ("EEF3F1" if number % 2 else "FFFFFF")
                )
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.space_before = Pt(4)
                run = p.runs[0]
                run.font.name = "Arial"
                run.font.size = Pt(9)
                run.bold = not number
                if not number:
                    run.font.color.rgb = RGBColor.from_string("FFFFFF")
    for txt in closing or []:
        d.add_paragraph(txt)
    f = section.footer.paragraphs[0]
    r = f.add_run(brand + "   /   " + ref + "     ·     Blatt ")
    r.font.name = "Arial"
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor.from_string(accent)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    f._p.append(fld)
    d.core_properties.author = brand
    d.core_properties.title = subject
    d.core_properties.last_modified_by = brand
    path.write_bytes(office_bytes(d))


def start(folder, title, role, files, prompt, after, follow_up, check):
    listing = "\n".join(f"- [{label}]({name})" for name, label in files)
    (folder / "Kursstart.md").write_text(
        f"# {title}\n\n{role}\n\n{NOTICE_MARKDOWN}\n\n## 1 Erster Prompt zum Kopieren\n\n{prompt}\n\n"
        f"**Belege aus der Kursmappe**\n\n{listing}\n\n## 2 Nachlieferung\n\n{after}\n\n"
        f"{NOTICE_MARKDOWN}\n\n**Folgeprompt zum Kopieren**\n\n{follow_up}\n\n## 3 Gegenprobe im Plenum\n\n{check}\n",
        encoding="utf-8",
    )


def original(base, folder, src, dst):
    shutil.copyfile(base / src, folder / dst)


def aachen():
    b, g, n = ablage(AC)
    mail(
        g / "01_Pruefauftrag.eml",
        "Thu, 26 Feb 2026 08:14:00 +0100",
        "Markus Reinhold",
        "m.reinhold@privat.example",
        "Unterhaltsdezernat",
        "familie@kanzlei.example",
        "Friedas Ausbildungskonto und mein Bonus – Frist 20. März",
        """
Guten Morgen,

das Amt hat am Dienstag noch einmal geschrieben. Auf dem Überweisungstext steht Friedas Name. Meine Mutter sagte damals immer, das sei für die Ausbildung. Ich muss erst mit Sabine nachsehen, wer in den Eröffnungsunterlagen steht. Bitte schreiben Sie noch nicht, ich hätte die 30.000 Euro geschenkt bekommen.

Eine zweite Sache fällt mir beim Lesen Ihrer Rechnung auf. In meiner Jahresaufstellung habe ich den Bonus zum Jahr 2025 geschrieben, weil wir für die 2025er Ziele bezahlt werden. Das Geld bekomme ich aber erst im März. Auf dem alten Steuerbescheid stehen meine Frau und ich nebeneinander. Ich möchte die Spalten vor dem nächsten Schreiben wirklich einmal richtig auseinanderhaben.

Können Sie mir sagen, was ich bis 20. März beibringen muss, was die Behörde selbst belegen soll und warum die Rechnung des Heims nicht einfach meine persönliche Schuld ist? Die alte Steuerfestsetzung und die Rückfrage des Amts lege ich bei. Sabine möchte nicht, dass wir die gesamte gemeinsame Steuerakte einfach weiterleiten.

Freundliche Grüße
Markus Reinhold""",
    )
    original(
        b, g, "01f_einkommensteuerbescheid_2024.docx", "02_Steuerbescheid_2024.docx"
    )
    original(
        b,
        g,
        "emails/2026-02-24_sozialamt_rueckfrage_schenkungen.eml",
        "03_Rueckfrage_Staedteregion.eml",
    )
    original(
        b,
        g,
        "01e_heimkosten_dezemberabrechnung_2025.docx",
        "04_Heimabrechnung_Dezember.docx",
    )
    doc(
        g / "05_Entgeltkontenabgleich.docx",
        "Carbontec Verfahrenstechnik",
        "PERSONALSERVICE  /  WÜRSELEN",
        "215968",
        "Lohnkonto MR-24",
        "27. Februar 2026",
        "Entgeltbestandteile für den Jahresabgleich",
        "Persönlich an Herrn Markus Reinhold\nVertriebsleitung",
        [
            "Sehr geehrter Herr Reinhold,",
            "Sie wünschen eine getrennte Darstellung der laufenden Bezüge und der Zielvergütung. Aus der betrieblichen Zielübersicht ergibt sich für Ihre Arbeit 2025 ein Betrag von 16.400,00 Euro. Der vorgesehene Abrechnungslauf ist März 2026. Eine Dezembergutschrift über diesen Betrag ist im Lohnkonto 2025 nicht enthalten.",
        ],
        [
            ("Merkmal", "Betrag brutto", "Zuordnung"),
            ("Grundentgelt", "7.650,00 € je Monat", "12 Monate 2025"),
            ("Dienstwagen", "340,00 € je Monat", "Sachbezug im Lohnkonto"),
            ("Zielvergütung 2025", "16.400,00 €", "Auszahlung März 2026 vorgesehen"),
        ],
        [
            "Diese Auskunft betrifft die drei bezeichneten Positionen. Ob im Jahr 2025 weitere Einmalbezüge, insbesondere eine Zahlung für das Vorjahr, zugeflossen sind, beantwortet die Jahreslohnsteuerbescheinigung. Einkünfte außerhalb des Arbeitsverhältnisses werden bei uns nicht geführt.",
            "Anja Weller · Personalabrechnung",
        ],
    )
    doc(
        n / "06_Auskunft_zur_Kontoinhaberschaft.docx",
        "Bankhaus Vennbogen",
        "KUNDENSERVICE  /  SPARKONTEN",
        "674554",
        "Archiv 21/0714",
        "10. März 2026",
        "Kontoinhaberschaft am Buchungstag",
        "Sabine und Markus Reinhold\nAls gesetzliche Vertreter von Frieda Reinhold",
        [
            "Sehr geehrte Frau Reinhold, sehr geehrter Herr Reinhold,",
            "auf Ihren gemeinsam unterzeichneten Auftrag haben wir den Zahlungseingang vom 14. Juli 2021 geprüft. Auf dem damals bereits bestehenden Ausbildungssparkonto gingen 30.000 Euro von Frau Hildegard Reinhold ein. Der gespeicherte Verwendungszweck lautet „für Frieda Ausbildung“.",
        ],
        [
            ("Abfrage", "Ergebnis im Kontostamm"),
            ("Kontoinhaberin am 14.07.2021", "Frieda Reinhold"),
            (
                "Markus und Sabine Reinhold",
                "Als gesetzliche Vertreter vermerkt; keine eigenen Kontoinhaber",
            ),
        ],
        [
            "Sie haben uns um eine Bestätigung der damaligen Zuordnung gebeten. Auskünfte über zwischenzeitliche Verfügungen oder den heutigen Kontostand waren nicht Bestandteil dieses Auftrags. Eine rechtliche Vereinbarung zwischen der Überweisenden und der Kontoinhaberin liegt unserem Archiv nicht bei.",
            "M. Albers · Kundenservice",
        ],
    )
    start(
        g,
        "Aachen · Wer muss für die Heimkosten einstehen?",
        "Sie vertreten Markus Reinhold. Die Sachbearbeiterin fragt nach einer Überweisung seiner Mutter und setzt eine Frist bis 20. März.",
        [
            ("01_Pruefauftrag.eml", "Auftrag des Sohnes"),
            ("02_Steuerbescheid_2024.docx", "Gemeinsamer Bescheid"),
            ("03_Rueckfrage_Staedteregion.eml", "Schreiben des Amts"),
            ("04_Heimabrechnung_Dezember.docx", "Abrechnung des Heims"),
            ("05_Entgeltkontenabgleich.docx", "Auskunft zum Bonus"),
        ],
        fallprompt(
            g,
            "Hildegard Reinhold lebt im Pflegeheim. Das Sozialamt verlangt von ihrem Sohn Markus bis 20. März Angaben zu seinem Einkommen und einer Überweisung seiner Mutter über 30.000 Euro. Im Steuerbescheid stehen Markus und seine Frau gemeinsam.",
            "Entwirf drei präzise Rückfragen an Markus. Skizziere, wessen Einkünfte in welchem Jahr für die 100.000-Euro-Grenze zu prüfen sind und wer ein Geschenk erhalten haben könnte.",
            "Erstelle aus diesen Belegen eine Tabelle nach Person, Kalenderjahr, Einkunftsart, Zufluss und Fundstelle. Prüfe die 100.000-Euro-Schwelle nach § 94 Abs. 1a SGB XII und § 16 SGB IV. Trenne Anspruchsübergang, zivilrechtliche Leistungsfähigkeit, Heimkosten und Schenkungsrückforderung. Formuliere für Markus vier präzise Belegfragen und einen kurzen Entwurf an die Behörde. Stelle ungeklärte Beträge offen.",
        ),
        "Öffnen Sie die [Bankauskunft](../Nachlieferung/06_Auskunft_zur_Kontoinhaberschaft.docx).",
        fallprompt(
            g,
            "Der Sozialhilfeträger fragt Markus Reinhold nach 30.000 Euro von seiner Mutter Hildegard. Die Bank meldet, das Ausbildungskonto gehörte am Tag der Überweisung 2021 seiner Tochter Frieda. Markus und seine Frau waren als gesetzliche Vertreter eingetragen.",
            "Erkläre den Unterschied zwischen Kontoinhaberschaft, Vertretung und Schenkungsabrede. Formuliere eine begrenzte Antwort an die Behörde und halte die Einkommensprüfung getrennt.",
            "Vergleiche den Kontostamm mit Empfängerangabe und Verwendungszweck. Ergänze die belegten Feststellungen und bezeichne, welche Tatsachen zu einer etwaigen Rückforderung noch aufzuklären sind.",
        ),
        "Welche Bedeutung haben 106.010 Euro individuelle Einkünfte 2024, 125.878 Euro in der gemeinsamen Spalte und ein im März 2026 gezahlter Bonus für drei unterschiedliche Prüfungen? Gleichen Sie den Betrag der Pflegekasse im Heimbeleg mit der gesetzlichen Leistung des Abrechnungsmonats ab, bevor Sie eine Forderung beziffern.",
    )


def muenster():
    b, g, n = ablage(MS)
    mail(
        g / "01_Pruefauftrag.eml",
        "Fri, 10 Jul 2026 07:32:00 +0200",
        "Dr. Andreas Voßkamp",
        "a.vosskamp@privat.example",
        "Rehbock & Partner",
        "familie@rehbock.example",
        "Unser Termin am 6. August · bitte die Rechnung hinter dem Vergleich prüfen",
        """
Guten Morgen Frau Kollegin,

ich habe nach unserem Telefonat noch einmal das Protokoll herausgesucht. Da steht tatsächlich kein Enddatum. Muss ich also unbegrenzt 1.350 Euro zahlen, auch wenn Carola bald mehr arbeitet? Bis Sie mir sagen, wie wir vorgehen können, lasse ich den Dauerauftrag stehen.

Ich möchte nicht vor Gericht behaupten, dass sie mit Herrn Brinkschulte zusammengezogen ist, nur weil ich sein Auto häufiger vor dem Haus gesehen habe. Die Gegenseite schreibt von einer Wohnung in Greven. Was lässt sich stattdessen am Vergleich und an ihrer tatsächlichen Tätigkeit festmachen?

Bitte legen Sie für den Termin den Stand von 2021 neben das, was heute bewiesen ist. Ich will vorher wissen, welches Risiko ich mit einem Abänderungsantrag eingehe und was ein Vergleich an verbindlichen Nachweisen vorsehen müsste.

Andreas Voßkamp""",
    )
    original(
        b,
        g,
        "13_vergleichsprotokoll_2021_abschrift.docx",
        "02_Vergleich_2021_Abschrift.docx",
    )
    original(
        b,
        g,
        "emails/2026-07-06_ra_wittenbrink_antwort_auskunftsaufforderung.eml",
        "03_Schreiben_der_Gegenseite.eml",
    )
    doc(
        g / "04_Zahlungsvermerk_Dauerauftrag.docx",
        "Andreas Voßkamp",
        "PERSÖNLICHE UNTERLAGEN  /  UNTERHALT",
        "493F69",
        "Dauerauftrag Unterhalt",
        "10. Juli 2026",
        "Zahlungen vor dem Besprechungstermin",
        "An Rehbock & Partner, Familienrecht\nMünster",
        [
            "Im Onlinebanking habe ich für die letzten drei Anweisungen den Verwendungszweck und den Betrag verglichen. Der Auftrag an Carola lautet unverändert auf 1.350 Euro. Einen neuen Betrag habe ich nicht bei der Bank hinterlegt."
        ],
        [
            ("Monat", "Empfängerin", "Betrag laut Umsatzanzeige"),
            ("Mai 2026", "Carola Voßkamp", "1.350,00 €"),
            ("Juni 2026", "Carola Voßkamp", "1.350,00 €"),
            ("Juli 2026", "Carola Voßkamp", "1.350,00 €"),
        ],
        [
            "An der Eingabe zum Dauerauftrag sehe ich kein Enddatum. Ob die Bank bei der ersten Einrichtung 2021 noch weitere Unterlagen erhalten hat, weiß ich nicht. Zum Termin kann ich die Originalumsätze zeigen.",
            "Dr. Andreas Voßkamp",
        ],
    )
    doc(
        n / "05_Arbeitszeitbestaetigung_Volksbank.docx",
        "Westmünsterland Volksbank eG",
        "PERSONAL  /  KUNDENBERATUNG",
        "6A413B",
        "Personal 41-VC",
        "27. Juli 2026",
        "Vereinbarte Arbeitszeit ab Oktober",
        "Frau Carola Voßkamp\nPersönlich · zur Weitergabe an Ihre Bevollmächtigte",
        [
            "Sehr geehrte Frau Voßkamp,",
            "Sie haben uns gebeten, die Änderung Ihrer Arbeitszeit für die laufende Unterhaltssache zu bestätigen. Sie arbeiten seit Januar 2025 mit 30 Wochenstunden in der Kundenberatung. Die von beiden Seiten unterzeichnete Ergänzung zum Arbeitsvertrag gilt ab dem 1. Oktober 2026. Ab diesem Tag beträgt Ihre regelmäßige Wochenarbeitszeit 35 Stunden. Im August und September bleibt es bei 30 Stunden.",
            "Eine Vollzeitstelle in dieser Filiale ist gegenwärtig weder ausgeschrieben noch Ihnen zugesagt. Die Personalstelle kann keine Aussage über Stellen anderer Banken treffen. Die höhere Stundenzahl verändert die Arbeitsaufgabe in der Kundenberatung nicht. Eine Leitungsposition ist mit dem Nachtrag nicht verbunden.",
        ],
        None,
        [
            "Wir bestätigen keine zukünftige Nettovergütung. Diese ergibt sich aus der ersten Abrechnung unter den dann hinterlegten Steuermerkmalen. Zu konkreten Aufstiegsangeboten früherer Arbeitgeber haben wir keine Unterlagen.",
            "Jana Rensing · Personalbetreuung",
        ],
    )
    start(
        g,
        "Münster · Ein Vergleich ohne Enddatum",
        "Sie beraten den Unterhaltspflichtigen. Der Termin mit Dr. Voßkamp ist auf den 6. August 2026 vorgemerkt.",
        [
            ("01_Pruefauftrag.eml", "Mandatsauftrag"),
            ("02_Vergleich_2021_Abschrift.docx", "Wortlaut des Titels"),
            ("03_Schreiben_der_Gegenseite.eml", "Angaben der Gegenanwältin"),
            ("04_Zahlungsvermerk_Dauerauftrag.docx", "Zahlungsstand"),
        ],
        fallprompt(
            g,
            "Dr. Andreas Voßkamp zahlt Carola aus einem Vergleich vom 9. März 2021 monatlich 1.350 Euro. Er möchte den nachehelichen Unterhalt befristen. Carola arbeitet wieder mehr und beruft sich auf einen ehebedingten Karrierenachteil.",
            "Erstelle eine Gesprächsvorlage für Andreas. Stelle die Änderung seit dem Vergleich, den möglichen beruflichen Verlauf ohne Ehe und die jeweils nötigen Belege gegenüber. Nenne die stärkste Einwendung Carolas.",
            "Extrahiere die tragenden Vergleichsgrundlagen von 2021 wörtlich. Stelle ihnen den Vortrag 2026, einen konkreten Gegenbeleg und noch fehlende Beweismittel gegenüber. Prüfe § 239 FamFG, § 1578b BGB und den getrennten Einwand nach § 1579 Nr. 2 BGB. Wer trägt für welche Tatsache die Darlegungs- und Beweislast? Erstelle eine Gesprächsvorlage mit Antragsperspektive und Vergleichsoption. Keine Unterhaltskürzung aus bloßem Verdacht.",
        ),
        "Lesen Sie die [Arbeitszeitbestätigung](../Nachlieferung/05_Arbeitszeitbestaetigung_Volksbank.docx).",
        fallprompt(
            g,
            "Andreas Voßkamp zahlt Carola aus einem Vergleich 1.350 Euro nachehelichen Unterhalt. Ihr Arbeitgeber bestätigt die Aufstockung von 30 auf 35 Wochenstunden ab Oktober 2026. Eine Vollzeitstelle in dieser Filiale ist ihr weder angeboten noch zugesagt.",
            "Stelle Gegenwart, vereinbarte Änderung und hypothetischen Berufsverlauf gegenüber. Welche Folgerung zur Befristung lässt sich aus einer Stundenaufstockung allein ziehen?",
            "Prüfe Vergleichswortlaut und Arbeitgeberbestätigung. Entwirf eine Zeitleiste mit Belegen und den noch offenen Tatsachen zu Einkommen und ehebedingtem Nachteil.",
        ),
        "Schweigt der Titel zur Befristung, oder enthält er einen ausdrücklichen Verzicht? Welche Tatsachen waren 2021 bereits absehbar? Wer muss die Begrenzung begründen und wie muss die Berechtigte ihren konkreten beruflichen Verlauf darlegen?",
    )


def rosenheim():
    b, g, n = ablage(RO)
    mail(
        g / "01_Pruefauftrag.eml",
        "Wed, 10 Jun 2026 10:18:00 +0200",
        "Mira Aiblinger",
        "m.aiblinger@privat.example",
        "Dr. Eder",
        "kanzlei@eder-familie.example",
        "Drei Kinder, zwei Hausratenlisten und ein Geburtstag",
        """
Guten Morgen Frau Dr. Eder,

das Hauskonto und unsere laufenden Zahlungen gehen in den Entwürfen durcheinander. Tobias zahlt seit Mai nur noch 900 Euro auf das Hauskonto. Jetzt nennt sein Anwalt zusätzlich 1.650 Euro für die Kinder. Darf ich beides auf dieselbe Zahl anrechnen? Von meiner Seite wird der Kredit weiter vom gemeinsamen Konto abgebucht.

Nino wird am 28. August sechs. In meiner alten Liste steht als nächste Stufe September, weil dann die Schule anfängt. Bitte prüfen Sie den Monat. Bei Klara steht in den Notizen sogar „16“; die Daten aus den Urkunden sind 17.09.2011, 06.02.2014 und 28.08.2020.

Ich brauche für das Gespräch keine Zahl mit zwei Stellen hinter dem Komma, die keine von uns erklären kann. Bitte rechnen Sie je Kind, zeigen Sie eine abweichende Einkommensgruppe daneben und halten Sie den Betrag für die Klassenfahrt aus dem laufenden Tabellenunterhalt heraus. Die Schule habe ich nach dem noch offenen Betrag gefragt.

Viele Grüße
Mira Aiblinger""",
    )
    rechner(g / "02_Monatsrechnung_Aiblinger.xlsx")
    original(
        b,
        g,
        "emails/2026-06-09_ra_tobias_dienstwagen_hauskonto.eml",
        "03_Anwaltsmail_Dienstwagen_Hauskonto.eml",
    )
    original(
        b,
        g,
        "csv/hauskonto_umsaetze_februar_juni_2026.csv",
        "04_Hauskonto_Buchungen.csv",
    )
    doc(
        g / "05_Terminblatt_Kinder.docx",
        "Mira Aiblinger",
        "FAMILIENKALENDER  /  INNSTRASSE 44",
        "5F456D",
        "Unterlagen 10.06.",
        "10. Juni 2026",
        "Was in welchem Monat anfällt",
        "An Frau Dr. Eder\nZur Besprechung im Juni",
        [
            "Die Geburtsdaten habe ich heute noch einmal von unseren Urkunden abgeschrieben. Tobias holt die Kinder jedes zweite Wochenende. Wie oft er die zusätzlichen Mittwochnachmittage wirklich schafft, ist von seinen Projekten abhängig.",
            "Für Klara habe ich die 180 Euro an die Schule überwiesen. Im Elternbrief war von 390 Euro die Rede. Ob das der Preis für die ganze Fahrt ist oder noch ein weiterer Betrag kommt, möchte ich mir vom Sekretariat bestätigen lassen.",
        ],
        [
            ("Kind · geboren", "Laufender Aufwand", "Belegstand am 10. Juni"),
            (
                "Klara · 17.09.2011",
                "86,00 € Musikschule",
                "Einmalige Klassenfahrt gesondert",
            ),
            (
                "Emil · 06.02.2014",
                "210,00 € Lerntherapie",
                "Dienstags; Vertrag im Original angefragt",
            ),
            (
                "Nino · 28.08.2020",
                "145,00 € Hort erwartet",
                "Reservierung ab September; Beitrag noch offen",
            ),
        ],
        [
            "Die Praxis hat mir zusätzliche sechs Stunden ab September angeboten. Es gibt noch keinen unterschriebenen Nachtrag. Dass ich die Nachmittage organisieren kann, hängt vom Stundenplan ab.",
            "Mira Aiblinger",
        ],
    )
    doc(
        n / "06_Kostenmitteilung_Klassenfahrt.docx",
        "Ignaz-Günther-Gymnasium",
        "SCHÜLERFAHRTEN  /  ROSENHEIM",
        "165667",
        "Fahrtenkonto K9-26",
        "15. Juni 2026",
        "Kostenstand der geplanten Klassenfahrt",
        "Frau Mira Aiblinger\nInnstraße 44 · Rosenheim",
        [
            "Sehr geehrte Frau Aiblinger,",
            "Ihre Frage zum Elternbrief vom 17. April haben wir mit der Verwaltung abgeglichen. Der für Klara vorgesehene Teilnehmerbeitrag beträgt für die gesamte Fahrt 390,00 Euro. In dieser Summe ist die Anzahlung enthalten. Nach dem derzeitigen Stand sind folgende Beträge zugeordnet.",
        ],
        [
            ("Buchung im Fahrtenkonto", "Betrag", "Stand"),
            ("Teilnehmerbeitrag für die Fahrt", "390,00 €", "Gesamtpreis"),
            ("Zugeordnete Anzahlung", "180,00 €", "eingegangen"),
            ("Verbleibende zweite Rate", "210,00 €", "fällig am 15.09.2026"),
        ],
        [
            "Die Aufstellung enthält ausschließlich Zahlungen auf das Schulkonto. Private Auslagen, Ausstattung und mögliche Abreden zur Aufteilung unter den Eltern sind darin nicht erfasst.",
            "Eva Wallner · Schulverwaltung",
        ],
    )
    start(
        g,
        "Rosenheim · Drei Kinder und zwei Wohnwertansätze",
        "Sie beraten Mira Aiblinger im Juni 2026. Die Monatsrechnung soll den Geburtstag im August und die unterschiedlichen Einkommensannahmen sichtbar machen.",
        [
            ("01_Pruefauftrag.eml", "Miras Auftrag"),
            ("02_Monatsrechnung_Aiblinger.xlsx", "Bearbeitbare Rechenmappe"),
            (
                "03_Anwaltsmail_Dienstwagen_Hauskonto.eml",
                "Stellungnahme der Gegenseite",
            ),
            ("04_Hauskonto_Buchungen.csv", "Kontoumsätze"),
            ("05_Terminblatt_Kinder.docx", "Zeit- und Kostenzuordnung"),
        ],
        fallprompt(
            g,
            "Mira Aiblinger fragt nach dem Unterhalt für drei Kinder. Nino wird am 28. August 2026 sechs. Die monatliche Hausrate beträgt 1.480 Euro, Tobias überweist seit Mai 900 Euro auf das Hauskonto.",
            "Lege für Juli und August zwei Zeilen für Nino an. Bestimme den Monat der neuen Altersstufe und erläutere, welche Einkommensangaben du für einen Zahlbetrag brauchst. Ordne Hausrate und tatsächliche Zahlung getrennt zu.",
            "Prüfe zuerst die Eingaben der Monatsrechnung gegen Auftrag und Belege. Begründe den Geburtstagsmonat nach § 1612a Abs. 3 BGB. Rechne für Juli und August für jedes Kind Tabellenbedarf, Kindergeldanteil und Zahlbetrag in zwei Gruppen. Zitiere die Düsseldorfer Tabelle 2026 mit Seite. Welche Herabstufung, Bedarfskontrollbeträge und Rangfolge wären anwaltlich zu prüfen? Trenne hiervon die Hauskonto-Zahlungen, den Abschlag und die noch zu prüfenden Kinderkosten. Verfasse eine verständliche E-Mail an Mira.",
        ),
        "Öffnen Sie die [Schulbestätigung](../Nachlieferung/06_Kostenmitteilung_Klassenfahrt.docx).",
        fallprompt(
            g,
            "Mira Aiblinger möchte die Klassenfahrt ihrer Tochter Klara neben dem laufenden Unterhalt erfassen. Die Schule nennt 390 Euro Gesamtpreis und 180 Euro zugeordnete Anzahlung. Die zweite Rate ist am 15. September 2026 fällig.",
            "Berechne den Rest und zeige in einer Tabellenzeile, welche Zahlung schon feststeht und welche Elternquote offen ist. Welche Angaben braucht es zur Einordnung des Bedarfs?",
            "Gleiche Betrag, Fälligkeit und Zuordnung mit der Schulbestätigung ab. Ergänze die Monatsrechnung um eine gesonderte Position und erkläre Mira die Auswirkung auf den laufenden Zahlbetrag.",
        ),
        "Die zwei höchsten Kinder-Altersstufen in der alten Tabelle sind keine Geburtsurkunde. Prüfen Sie auf dem Blatt „Kindesunterhalt“ Ninos Juli-, August- und Septemberzeile und wechseln Sie die Gruppen auf dem Blatt „Eingaben“. Welchen Effekt haben 600 Euro Differenz beim Wohnwert gegenüber einer Änderung der Düsseldorfer Gruppe?",
    )


def hamburg():
    b, g, n = ablage(HH)
    mail(
        g / "01_Pruefauftrag.eml",
        "Mon, 22 Jun 2026 09:11:00 +0200",
        "Lene Harms",
        "lene.harms@privat.example",
        "Nela Voss",
        "dezernat@kanzlei-hamburg.example",
        "Meine Miete läuft weiter. Welche Firmenunterlagen brauchen wir wirklich?",
        """
Guten Morgen Frau Voss,

Herr Harms schreibt, sein Geschäft lasse kein Geld übrig. Ich sehe auf meinem Konto einmal 1.500 Euro im März und danach drei Überweisungen über jeweils 900 Euro. Für die Besprechung habe ich meine Umsätze und die April-Nachrichten herausgesucht. Bitte nennen Sie im Brief nicht März als ersten Monat mit 900 Euro.

Herr Harms verweist auf eine Quartals-BWA. In den Papieren gibt es aber auch die Auszahlung über 9.500 Euro. Ist das sein Gehalt, Geld aus dem Unternehmen oder die Rückzahlung von etwas? Ich habe keinen Darlehensvertrag. Über die Ferienwohnung weiß ich nur, was die Familie erzählt; ich kann nicht sagen, wer die Mieten am Ende behält.

Ich möchte eine konkrete Anforderung, mit der klar ist, was bis zum 28. Juni fehlt. Bitte erklären Sie mir auch, wie wir den laufenden Bedarf der Kinder bis zur Auskunft darstellen, ohne einen Jahresgewinn zu erfinden.

Beste Grüße
Lene Harms""",
    )
    original(
        b,
        g,
        "csv/kontoauszug_unterhalt_zahlungen.csv",
        "02_Kontoumsaetze_Unterhalt.csv",
    )
    original(
        b,
        g,
        "pdfs/bwa_auszug_harms_lichtbau_q1_2026.pdf",
        "03_Quartalsauswertung_GmbH.pdf",
    )
    doc(
        g / "04_Beleguebergabe_Harms.docx",
        "Lene Harms",
        "UNTERLAGEN FÜR DIE FAMILIENSACHE  /  HAMBURG",
        "34516E",
        "Mappe LH 22/06",
        "22. Juni 2026",
        "Welche Unterlagen ich selbst gesehen habe",
        "An das Unterhaltsdezernat\nHamburg",
        [
            "Die Kontoauszüge stammen aus meinem eigenen Konto. Ich habe die Überweisungen mit den Buchungstagen abgeschrieben. Ob Joris einzelne Beträge für mich oder für die Kinder bestimmt hat, ergibt sich aus den kurzen Texten nicht.",
            "Die BWA hat Joris mir geschickt. Ich habe keine Einzelkonten der Gesellschaft und keine für ihn erstellte private Steuererklärung. Auf den Baustellen fährt er mit dem Tesla. Ob Lohnabrechnung oder Fahrtenbuch eine Privatnutzung ausweisen, kann ich nicht beurteilen.",
        ],
        [
            ("Unterlage", "Herkunft und Reichweite"),
            (
                "Fünf Zahlungseingänge",
                "Mein Konto, Februar bis Juni. Keine Aufteilung je Person.",
            ),
            (
                "Quartalsauswertung",
                "Auszug Januar bis März 2026. Keine jährliche Gewinnfeststellung.",
            ),
            (
                "April-Chat",
                "Eigener Verlauf; ich habe nur die Unterhaltsnachrichten ausgewählt.",
            ),
        ],
        [
            "Ursula hat mit Ihnen über die Wohnung gesprochen. Bitte schreiben Sie nicht, das sei mein Wissen aus eigener Anschauung. Für eine Behauptung über Einnahmen habe ich weder Abrechnungen der Plattform noch Kontoauszüge.",
            "Lene Harms",
        ],
    )
    original(b, g, "12_whatsapp_elternchat_unterhalt.docx", "05_Chatverlauf_April.docx")
    chatbild(
        g / "05_Chatverlauf_April.docx", g / "05a_Chat_April_Bildrekonstruktion.png"
    )
    original(
        b,
        n,
        "emails/2026-06-25_steuerkanzlei_rehwoldt_an_kanzlei_unterlagen.eml",
        "06_Teilantwort_Steuerkanzlei.eml",
    )
    doc(
        n / "07_Buchungshinweis_Verrechnungskonto.docx",
        "Harms Lichtbau GmbH",
        "KAUFMÄNNISCHE VERWALTUNG  /  HAMBURG",
        "355555",
        "Buchungsanfrage Gesellschafterkonto",
        "29. Juni 2026",
        "Auskunft zu einer Buchungsposition",
        "Herrn Joris Harms\nGeschäftsführung · zur Weitergabe an seine anwaltliche Vertretung",
        [
            "Sie haben nach der im März geführten Auszahlung gefragt. Wir bestätigen aus dem Buchungsjournal die Zuordnung zum Gesellschafter-Verrechnungskonto. Der Betrag gehört nicht zum Nettolohn des betreffenden Monats. Personalkonto und Gesellschafterkonto werden getrennt geführt."
        ],
        [
            ("Bezugszeitraum", "Bezeichnung im Journal", "Abgang für die GmbH"),
            ("März 2026", "Verrechnung Gesellschafter", "9.500,00 €"),
        ],
        [
            "Der Buchungstext enthält weder einen Zinslauf noch eine Vertragsnummer. Aus dieser Einzelbuchung lassen sich Anfangssaldo, etwaige frühere Einlagen, Fälligkeit und Vertragsgrund nicht ablesen. Einen unterzeichneten Darlehensvertrag haben wir im Ordner zur Position nicht gefunden.",
            "Für einen Verlaufsauszug müssen Kontenblätter mit Gegenkonten und Belegen abgeglichen werden. Vertrauliche Geschäftsdaten anderer Kunden sind für diese erste Einzelbestätigung weggelassen.",
            "Maren Lüders · Kaufmännische Verwaltung",
        ],
    )
    start(
        g,
        "Hamburg · Eine Quartals-BWA und fünf Überweisungen",
        "Sie vertreten Lene Harms. Für ein verlässliches Jahresbild fehlen Unterlagen; laufende Zahlungen werden bereits gekürzt.",
        [
            ("01_Pruefauftrag.eml", "Mandatsauftrag"),
            ("02_Kontoumsaetze_Unterhalt.csv", "Zahlungseingänge"),
            ("03_Quartalsauswertung_GmbH.pdf", "BWA-Auszug"),
            ("04_Beleguebergabe_Harms.docx", "Belegherkunft"),
            ("05_Chatverlauf_April.docx", "Chat in seiner Aktenfassung"),
            (
                "05a_Chat_April_Bildrekonstruktion.png",
                "Bildrekonstruktion eines Ausschnitts aus dem Chat",
            ),
        ],
        fallprompt(
            g,
            "Lene Harms erhielt von Joris im März 1.500 Euro und im April 900 Euro für den Unterhalt. Joris beruft sich auf eine Quartalsauswertung seiner GmbH. Daneben steht eine Auszahlung über 9.500 Euro im Raum, deren Rechtsgrund ungeklärt ist.",
            "Formuliere drei konkrete Auskunftsfragen und entwirf eine erste Zahlungsübersicht. Unterscheide privates Einkommen, Gesellschaftsergebnis und ungeklärte Auszahlung.",
            "Stelle Buchungstag, Betrag, Zahler und mögliche Zuordnung für jeden Monat gegenüber. Erstelle je Einkunftsquelle eine Matrix mit vorhandener Angabe, Beweiswert, enger Beleganforderung, Zeitraum und Adressat. Trenne GmbH-Gewinn, Geschäftsführergehalt, Ausschüttung, Gesellschafterdarlehen, private Fahrzeugnutzung und behauptete Vermietung. Entwirf die erste Stufe eines familiengerichtlichen Antrags und begründe, welche Positionen für eine einstweilige Anordnung nach §§ 49 ff., 246 FamFG noch glaubhaft zu machen wären.",
        ),
        "Öffnen Sie die [Antwort des Steuerbüros](../Nachlieferung/06_Teilantwort_Steuerkanzlei.eml) und den [Auszug zur Buchung](../Nachlieferung/07_Buchungshinweis_Verrechnungskonto.docx).",
        fallprompt(
            g,
            "Lene Harms fragt nach einer Märzbuchung von 9.500 Euro. Laut GmbH handelt es sich um das Gesellschafter-Verrechnungskonto von Joris. Im Einzelbeleg fehlen Darlehensnummer und Anfangssaldo. Seine Gehaltsabrechnung wird getrennt geführt.",
            "Zeige zwei mögliche Erklärungen und fordere für jede den aussagekräftigsten Beleg an. Formuliere einen kurzen Absatz für die Auskunftsstufe.",
            "Lies Buchungshinweis und Teilantwort des Steuerbüros zusammen. Ergänze die Matrix um Zeitraum, Gegenkonto, Beleg und offene Einordnung. Prüfe, ob und in welcher Höhe schon eine Bezifferung tragfähig ist.",
        ),
        "Was würde passieren, wenn das System eine Quartals-BWA vervierfacht und zusätzlich dieselben Beträge als Entnahme ansetzt? Prüfen Sie Vertretung und Verfahrensstand für die Kinder (§ 1629 BGB), bevor Sie den Text des Rubrums übernehmen.",
    )


def druckfassung(source: Path, profile: Path):
    subprocess.run(
        [
            "soffice",
            "-env:UserInstallation=" + profile.as_uri(),
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(profile.parent),
            str(source),
        ],
        check=True,
        capture_output=True,
    )
    raw = profile.parent / source.with_suffix(".pdf").name
    with fitz.open(raw) as pdf:
        metadata = pdf.metadata
        metadata["creationDate"] = "D:20261130000000Z"
        metadata["modDate"] = "D:20261130000000Z"
        pdf.set_metadata(metadata)
        if pdf.get_xml_metadata():
            pdf.del_xml_metadata()
        if len(pdf) != 1:
            raise ValueError(
                f"{source.name}: unerwarteter Umbruch auf {len(pdf)} Seiten"
            )
        # Writer sometimes shifts the endpoints of the horizontal letterhead rule by
        # a hundredth of a point when creating a fresh profile. Snap this rule alone.
        for stream in pdf[0].get_contents():
            contents = pdf.xref_stream(stream)
            rule = rb"(?m)^(53[67]\.\d+) ([\d.]+) m\n(6[34]\.\d+) \2 l S$"
            canonical = re.sub(
                rule,
                lambda m: (
                    b"%d %s m\n%d %s l S"
                    % (round(float(m[1])), m[2], round(float(m[3])), m[2])
                ),
                contents,
            )
            if canonical != contents:
                pdf.update_stream(stream, canonical)
        # Reproducible file identifier instead of the conversion program’s timestamp-derived ID.
        pdf.xref_set_key(
            -1,
            "ID",
            "[<15285A3237DC443B9B89C229EEE940A1><15285A3237DC443B9B89C229EEE940A1>]",
        )
        source.with_suffix(".pdf").write_bytes(
            pdf.tobytes(garbage=4, deflate=True, no_new_id=True)
        )


if __name__ == "__main__":
    for builder in (aachen, muenster, rosenheim, hamburg):
        builder()
    with TemporaryDirectory() as tmp:
        profile = Path(tmp) / "lo-profile"
        for slug, name in [
            (AC, "06_Auskunft_zur_Kontoinhaberschaft"),
            (MS, "05_Arbeitszeitbestaetigung_Volksbank"),
            (RO, "06_Kostenmitteilung_Klassenfahrt"),
            (HH, "07_Buchungshinweis_Verrechnungskonto"),
        ]:
            druckfassung(
                ROOT / "testakten" / slug / "Nachlieferung" / (name + ".docx"), profile
            )
