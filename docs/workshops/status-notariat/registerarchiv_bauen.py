"""Setzt die vier Aktenstücke der außergerichtlichen Register-Nachlieferung.

Erzeugung der Word-Lesefassungen mit LibreOffice und Times New Roman.
Für die E-Mail werden Nachrichteninhalt und beide wirklichen Anhänge gemeinsam erzeugt.
"""

import argparse
from datetime import datetime
from email import policy
from email.message import EmailMessage
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pypdf import PdfReader, PdfWriter

from grundakte_bauen import CASE, HERE, font_setup, render, stable_office
from prozessunterlagen_bauen import letter, next_page, render_office_batch, section

PHASE = "04_Registerarchiv_und_Nachreichung"
R01 = "R01_Archivnachricht_Registerordner"
R02 = "R02_Gesellschaftsvertrag_2021_Registerkopie"
R03 = "R03_Protokoll_Gesellschafterversammlung_2022"
R04 = "R04_Protokoll_Gestaltungsverhandlung_Juli_2026"
DOSSIER = "RB 18442/Altwortlaut"
COMPANY = "Neuralis MedTech GmbH"

# Absatznummern sind Bestandteile des historischen Wortlauts, damit die Zitate
# auch nach einer Bearbeitung in Word auffindbar bleiben.
def articles():
    doc = letter("Dr. Alfons Reinboth", "Notar in Erlangen  /  Urkundenarchiv",
                 "Notariatskanzlei Reinboth", "HRB 18442 · Wortlaut vom 22.05.2021",
                 "Unbeglaubigte Arbeitsabschrift", "59465C")
    doc.core_properties.subject = "Fiktive Akte · Registerordner HRB 18442 · Fassung der Finanzierungsrunde"
    doc.add_paragraph("Anlage zur notariellen Niederschrift vom 22. Mai 2021 · Finanzierungsrunde")
    doc.add_heading("Gesellschaftsvertrag der Neuralis MedTech GmbH", 0)
    doc.add_paragraph("Vollständiger Wortlaut in der Fassung nach der Kapitalerhöhung. Für die Gesellschaft am 6. Juli 2026 als editierbare Abschrift aus dem im Registerordner des Amtsgerichts Fürth aufgenommenen Dokument übertragen. Die Ziffern des hinterlegten Wortlauts sind beibehalten.")
    section(doc, "1   Firma, Sitz und Geschäftsjahr",
            "1.1   Die Gesellschaft führt die Firma Neuralis MedTech GmbH. Sie hat ihren Sitz in Erlangen. Das Geschäftsjahr ist das Kalenderjahr.",
            "1.2   Die Gesellschaft besteht auf unbestimmte Zeit. Die Geschäftsführung teilt dem Registergericht Änderungen der inländischen Geschäftsanschrift mit.")
    section(doc, "2   Gegenstand des Unternehmens",
            "2.1   Gegenstand ist die Entwicklung, klinische Erprobung, Zulassung und Vermarktung von Medizinprodukten für die Neurotechnologie einschließlich der produktbegleitenden Software. Die Gesellschaft kann hierfür Schutzrechte erwerben, halten, verwerten und Lizenzen erteilen.",
            "2.2   Sie darf Zweigniederlassungen errichten, Beteiligungen eingehen und Kooperationen mit Forschungseinrichtungen und klinischen Partnern vereinbaren. Gesetzlich erlaubnispflichtige Tätigkeiten setzen die jeweilige Erlaubnis voraus.")
    section(doc, "3   Stammkapital und Stimmgewicht",
            "3.1   Das Stammkapital beträgt 100.000 Euro. Es ist aufgeteilt auf Anteil Nr. 1 der FrankenHealth Ventures GmbH, München, zu 51.000 Euro, Anteil Nr. 2 des Herrn Dr. Henrik Vogt, Erlangen, zu 32.000 Euro und Anteil Nr. 3 der Frau Dr. Miriam Seidl, Nürnberg, zu 17.000 Euro. Die Einlagen sind in Geld zu leisten. Nachschüsse werden nicht geschuldet.",
            "3.2   Jeder Euro Nennbetrag eines Geschäftsanteils gewährt eine Stimme. Gegenüber der Gesellschaft bestimmt sich die Berechtigung nach der im Handelsregister aufgenommenen Gesellschafterliste und dem Gesetz. Die Geschäftsführung hält den Beteiligten die zuletzt aufgenommene Liste zur Einsicht verfügbar.")
    next_page(doc, "4   Geschäftsführung und Außenvertretung")
    section(doc, "4.1   Bestellung und vertretene Gesellschaft",
            "Die Gesellschafterversammlung bestellt einen oder mehrere Geschäftsführer. Ein alleiniger Geschäftsführer vertritt die Gesellschaft allein. Sind mehrere bestellt, vertreten zwei Geschäftsführer gemeinsam oder ein Geschäftsführer gemeinsam mit einem Prokuristen. Einzelvertretungsbefugnis sowie Befreiung von den Beschränkungen des § 181 BGB können durch Gesellschafterbeschluss erteilt oder widerrufen werden.",
            "Über Bestellung und Abberufung sowie Abschluss, Änderung und Beendigung des jeweiligen Anstellungsvertrags entscheiden die Gesellschafter. Sie bestimmen gesondert, wer den Vertrag für die Gesellschaft vollzieht. Der Widerruf der Bestellung berührt den Bestand des Anstellungsvertrags nach Maßgabe seines Inhalts.")
    section(doc, "4.2   Weisungen und Vorbehalte",
            "Die Geschäftsführung beachtet Gesetz, Gesellschaftsvertrag und die Beschlüsse der Gesellschafter. Die Gesellschafterversammlung kann der Geschäftsführung laufende oder einmalige Weisungen erteilen. Sie kann eine Ressortverteilung beschließen, ändern und aufheben. Für solche Beschlüsse gilt Ziffer 6.1. Jeder Geschäftsführer bleibt für seine gesetzlichen Pflichten persönlich verantwortlich.",
            "Vor einer verbindlichen Bestellung oder sonstigen Verpflichtung zu einem Investitionsvorhaben mit einem Netto-Gesamtwert über 60.000 Euro hat die Geschäftsführung die Zustimmung der Gesellschafter einzuholen. Zusammengehörige Teilleistungen werden zusammengerechnet. Darlehensaufnahmen, Sicherheiten für Dritte sowie die Veräußerung oder ausschließliche Lizenzierung eines wesentlichen Schutzrechts sind unabhängig vom Wert vorab vorzulegen. Die jeweils erforderliche Mehrheit ergibt sich aus Ziffer 6.",
            "Die Beschlussvorlage nennt Vertragspartner, wirtschaftliche Gesamtbelastung, Zahlungszeitpunkte und die Folgen einer Ablehnung. Unter Zeitdruck kann die Geschäftsführung eine außerordentliche Versammlung oder den Umlauf nach Ziffer 5.4 veranlassen. Zwingende gesetzliche Pflichten bleiben zu erfüllen. Interne Zustimmungsgrenzen regeln das Verhältnis zur Gesellschaft.")
    section(doc, "4.3   Beratung im Finanzierungskreis",
            "Zu Sitzungen können Sachverständige oder Vertreter des finanzierenden Kreditinstituts ohne Stimme hinzugezogen werden. Eine Empfehlung des Finanzierungskreises ist der Gesellschafterversammlung kenntlich zu machen. Die Zuständigkeit für Weisungen und die Erteilung einer Freigabe nach Ziffer 4.2 liegt bei den Gesellschaftern. Ein Beirat als Gesellschaftsorgan ist nicht eingerichtet.")
    next_page(doc, "5   Versammlung und Verfahren")
    section(doc, "5.1   Einberufung und Tagesordnung",
            "Die Geschäftsführung lädt die Gesellschafter in Textform mit einer Frist von zwei Wochen ein. Der Tag der Absendung und der Versammlung zählen nicht mit. Gegenstand und Ort sind anzugeben. Jeder Gesellschafter teilt der Geschäftsführung die für Einladungen zu nutzende Post- oder elektronische Anschrift mit. Die ordentliche Versammlung findet innerhalb der ersten acht Monate des Geschäftsjahrs statt.",
            "Gesellschafter, denen zusammen mindestens zehn Prozent des Stammkapitals gehören, können die Einberufung oder Ankündigung weiterer Gegenstände unter Angabe des Zwecks und der Gründe verlangen. Die gesetzlichen Rechte zur Selbsthilfe bleiben unberührt.")
    section(doc, "5.2   Präsenz und Wiederholung",
            "Die ordnungsgemäß einberufene Versammlung ist beschlussfähig, wenn mindestens zwei Drittel des Stammkapitals vertreten sind. Der Vorsitz hält die vertretenen Nennbeträge fest. Fehlt das Quorum, wird mit gleicher Tagesordnung und mindestens einer Woche Frist erneut eingeladen. Die zweite Versammlung ist ohne Rücksicht auf das vertretene Kapital beschlussfähig, wenn in der Einladung ausdrücklich darauf hingewiesen wurde.",
            "Eine Vollmacht zur Ausübung des Stimmrechts bedarf der Textform und wird bei Beginn der Versammlung vorgelegt. Sind sämtliche Gesellschafter anwesend oder wirksam vertreten, können sie einvernehmlich auf Form und Frist der Einladung verzichten.")
    section(doc, "5.3   Vorsitz und Niederschrift",
            "Die Versammlung wählt zu Beginn mit einfacher Mehrheit einen Vorsitzenden. Er lässt über die angekündigten Beschlussgegenstände einzeln abstimmen, nennt das Ergebnis und sorgt für die Niederschrift. Ihm steht bei Stimmengleichheit kein Stichentscheid zu. Einwendungen gegen die Zählung sind auf Verlangen in das Protokoll aufzunehmen.")
    section(doc, "5.4   Beschluss außerhalb einer Sitzung",
            "Stimmen sämtliche Gesellschafter der Entscheidung außerhalb einer Versammlung in Textform zu, kann die Geschäftsführung die einzelnen Stimmen in Textform einholen. Sie bestimmt für alle Beteiligten die gleiche Antwortfrist. Einverständnis mit dem Verfahren und Votum in der Sache werden getrennt erfasst. Der festgestellte Wortlaut und das Abstimmungsergebnis sind sämtlichen Gesellschaftern zu übersenden.")
    next_page(doc, "6   Beschlussmehrheiten und persönliche Beteiligung")
    section(doc, "6.1   Laufende Geschäfte",
            "Beschlüsse werden mit der einfachen Mehrheit der abgegebenen Stimmen gefasst, soweit dieser Vertrag oder zwingendes Gesetz eine größere Mehrheit verlangt. Enthaltungen zählen nicht zu den abgegebenen Stimmen. Bei Stimmengleichheit ist ein Antrag abgelehnt. Dies gilt auch für Einzelweisungen, die Ausgestaltung von Berichtswegen und Freigaben im gewöhnlichen Geschäftsbetrieb. Die Vorbereitung eines Beschlusses durch den Ressortverantwortlichen verleiht ihm kein zusätzliches Stimmrecht.")
    section(doc, "6.2   Grundlagengeschäfte",
            "Einer Mehrheit von mindestens 75 Prozent der abgegebenen Stimmen bedürfen Änderungen dieses Vertrags einschließlich Kapitalerhöhungen und Kapitalherabsetzungen, die Veräußerung des Unternehmens im Ganzen, die Übertragung oder ausschließliche Lizenzierung eines für das Hauptprodukt wesentlichen Patents, der Abschluss eines Unternehmensvertrags und die Auflösung der Gesellschaft. Etwaige weitergehende gesetzliche Mehrheitserfordernisse, Individualzustimmungen und Formvorschriften bleiben unberührt.",
            "Der Jahresplan, die Entscheidung über einen einzelnen Mittelabruf und gewöhnliche Weisungen zur Zusammenarbeit mit Lieferanten gehören nicht schon wegen ihres Einflusses auf die Finanzplanung zu diesen Grundlagengeschäften. Bei mehreren Beschlussgegenständen ist über jeden Teil unter dem für ihn maßgeblichen Erfordernis abzustimmen.")
    section(doc, "6.3   Stimmverbote und Interessenkonflikte",
            "Wer durch Beschluss entlastet oder von einer Verbindlichkeit befreit werden soll, hat insoweit kein Stimmrecht und kann ein solches auch nicht als Vertreter ausüben. Das gesetzliche Stimmverbot bei Rechtsgeschäften oder Rechtsstreitigkeiten gegenüber einem Gesellschafter ist zu beachten. Die Mitwirkung an der Beratung ist von der Stimmabgabe zu trennen. Gesetz und zwingende gesellschaftsrechtliche Grundsätze gehen vor.",
            "Der Vorsitz benennt den betroffenen Gegenstand und protokolliert die für diesen Beschluss stimmberechtigten und tatsächlich abgegebenen Stimmen. Die bloße Eigenschaft als zuständiger Geschäftsführer schließt den Gesellschafter von der Abstimmung über eine sachbezogene Weisung an die Geschäftsführung nicht ohne Weiteres aus.")
    next_page(doc, "7   Anteilstransaktionen und Ausscheiden")
    section(doc, "7.1   Teilung, Übertragung, Verpfändung",
            "Teilung und Zusammenlegung von Anteilen bedürfen eines Beschlusses der Gesellschafter. Jede Abtretung oder Verpfändung bedarf der vorherigen Zustimmung mit mindestens 75 Prozent der abgegebenen Stimmen. Der Veräußerer teilt den Mitgesellschaftern den vorgesehenen Erwerber, Gegenstand und die wesentlichen Bedingungen in Textform mit. Die gesetzliche notarielle Form eines Verpflichtungs- und Verfügungsgeschäfts sowie die Einreichung der Gesellschafterliste bleiben zu beachten.")
    section(doc, "7.2   Einziehung oder Übertragung",
            "Mit Zustimmung des betroffenen Gesellschafters ist die Einziehung seines voll eingezahlten Geschäftsanteils zulässig. Ohne dessen Zustimmung ist sie zulässig, wenn über sein Vermögen das Insolvenzverfahren eröffnet, die Eröffnung mangels Masse abgelehnt oder eine Pfändung des Geschäftsanteils nicht binnen zwei Monaten aufgehoben wird. Ein in seiner Person liegender wichtiger Grund kann die Einziehung ebenfalls tragen, wenn den Mitgesellschaftern die Fortsetzung unzumutbar ist.",
            "Dem Betroffenen ist vor der Entscheidung Gelegenheit zur Stellungnahme zu geben. Er ist bei der Beschlussfassung über die zwangsweise Einziehung seines Anteils vom Stimmrecht ausgeschlossen. Anstelle der Einziehung kann die Abtretung an einen benannten Erwerber gegen Übernahme der Abfindung beschlossen werden. Die gesetzlichen Kapitalerhaltungsregeln und das Verhältnis von Stammkapital und Nennbeträgen sind bei der Durchführung zu wahren.")
    section(doc, "7.3   Auseinandersetzung",
            "Für den ausscheidenden Gesellschafter ist der volle Verkehrswert des Anteils zum Ausscheidensstichtag maßgeblich. Einigen sich die Beteiligten binnen sechs Wochen nicht, beauftragen sie einen unabhängigen Wirtschaftsprüfer als Schiedsgutachter. Die Abfindung wird in drei gleichen Jahresraten gezahlt, die erste sechs Monate nach dem Ausscheiden. Der ausstehende Betrag wird ab dem Ausscheiden mit zwei Prozentpunkten über dem Basiszinssatz verzinst. Gesetzliche Auszahlungsbeschränkungen bleiben vorbehalten.")
    next_page(doc, "8   Rechnungslegung, Vertraulichkeit und Schlussbestimmungen")
    section(doc, "8.1   Jahresabschluss und Information",
            "Die Geschäftsführung stellt Jahresabschluss und gegebenenfalls Lagebericht innerhalb der gesetzlichen Fristen auf. Sie legt die Unterlagen den Gesellschaftern zusammen mit einem Vorschlag zur Ergebnisverwendung vor. Über Feststellung und Verwendung beschließen die Gesellschafter. Zur Ausschüttung bestimmte Beträge sind vorbehaltlich Kapitalerhaltung im Verhältnis der Geschäftsanteile zu verteilen.",
            "Das Auskunfts- und Einsichtsrecht des Gesellschafters nach §§ 51a, 51b GmbHG bleibt unberührt. Die Geschäftsführung macht Zusammenstellungen und Belege am Sitz der Gesellschaft oder über einen den berechtigten Personen zugänglichen Datenraum verfügbar. Über eine gesetzlich zulässige Verweigerung entscheiden die Gesellschafter.")
    section(doc, "8.2   Geheimhaltung und Wettbewerb",
            "Die Gesellschafter halten nicht öffentliche kaufmännische und technische Angelegenheiten der Gesellschaft vertraulich. Für die notwendige Beratung dürfen sie Unterlagen gegenüber beruflich zur Verschwiegenheit verpflichteten Beratern offenlegen. Gesetzliche Offenlegungspflichten bleiben unberührt. Die Verpflichtung zur Geheimhaltung besteht über das Ausscheiden hinaus, solange ein berechtigtes Geheimhaltungsinteresse fortbesteht.",
            "Eine operative Tätigkeit eines Gesellschafters für einen unmittelbaren Wettbewerber im Bereich neurotechnologischer Medizinprodukte bedarf der vorherigen Zustimmung der übrigen Gesellschafter. Bei der Zustimmung wirkt der betroffene Gesellschafter nicht mit. Reine Portfoliobeteiligungen von weniger als fünf Prozent an börsennotierten Unternehmen sind ausgenommen.")
    section(doc, "8.3   Auflösung, Bekanntmachungen und Form",
            "Bei Auflösung sind die Geschäftsführer Liquidatoren, soweit die Gesellschafter keine anderen Personen bestellen. Die Verteilung nach der Abwicklung erfolgt im Verhältnis der Nennbeträge. Die gesetzlichen Schutzfristen und die Sicherung der Gläubiger sind einzuhalten. Gesetzlich vorgeschriebene Bekanntmachungen erfolgen im Bundesanzeiger.",
            "Satzungsänderungen bedürfen der notariellen Beurkundung und werden mit der Eintragung in das Handelsregister wirksam. Die Unwirksamkeit einer einzelnen Bestimmung lässt die übrigen Regelungen unberührt, soweit die Gesellschaft mit diesen fortgeführt werden kann. Die Kosten ihrer Gründung trägt die Gesellschaft bis höchstens 2.500 Euro.")
    doc.add_paragraph("Ende des Satzungswortlauts · Anlage zur Fassung vom 22. Mai 2021.\nÜbertragung mit dem im Registerordner hinterlegten vollständigen Wortlaut abgeglichen am 6. Juli 2026. Nina Wüst, Notariatskanzlei Reinboth, Erlangen.")
    return doc


def tally(doc, rows):
    """Festgestellte Ergebnisse in einem Auszählungsblatt der Gesellschaft."""
    table = doc.add_table(rows=1 + len(rows), cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for column, width in zip(table.columns, (7.2, 3.0, 3.0, 2.6)):
        column.width = Cm(width)
        for cell in column.cells:
            cell.width = Cm(width)
    for index, row in enumerate([("Abstimmung", "Ja", "Nein", "Enthaltung"), *rows]):
        for col, value in enumerate(row):
            cell = table.cell(index, col)
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "165A59" if index == 0 else ("EEF4F2" if index % 2 else "F8FAF9"))
            cell._tc.get_or_add_tcPr().append(shade)
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(3)
            para.paragraph_format.space_before = Pt(3)
            if col:
                para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = para.add_run(value)
            run.font.name, run.font.size = "Times New Roman", Pt(10)
            run.font.bold = index == 0
            run.font.color.rgb = RGBColor.from_string("FFFFFF" if index == 0 else "202F31")
    return table


def old_minutes():
    doc = letter(COMPANY, "Gesellschafterkreis  /  Sitzungsbuch 2022",
                 "Caroline Benkert", "GV 05/22 · 15.11.2022", "Niederschrift", "165A59")
    doc.core_properties.subject = "Fiktive Gesellschaftsakte · interner Durchschlag"
    doc.add_paragraph("Durchschlag für den Gesellschaftsordner · Erlangen, Henkestraße 91\nDienstag, 15. November 2022, 08:30 bis 09:35 Uhr · Besprechungszimmer 2")
    doc.add_heading("Lieferantenbindung und monatlicher Mittelabfluss", 0)
    section(doc, "1   Eröffnung, Vorsitz und Stimmen",
            "Die Geschäftsführung hat am 24. Oktober alle drei Gesellschafter unter Angabe beider Beschlussgegenstände in Textform eingeladen. Torben Aldenhoven legt seine Vertretungsberechtigung für die FrankenHealth Ventures GmbH vor. Dr. Henrik Vogt und Dr. Miriam Seidl nehmen persönlich teil. Die Gesellschafter wählen Aldenhoven einstimmig zum Vorsitzenden. Caroline Benkert nimmt das Protokoll auf und stimmt nicht mit.",
            "Vertreten sind 51.000 Euro für den Fonds, 32.000 Euro für Vogt und 17.000 Euro für Seidl, zusammen das gesamte Stammkapital von 100.000 Euro. Der Vorsitz stellt die Beschlussfähigkeit nach Ziffer 5.2 fest. Die unter „Finanzierungskreis“ abgelegte Empfehlung der externen Berater vom 9. November ist beiden Beschlussvorlagen beigefügt.")
    section(doc, "2   Mietangebot für einen Messplatz",
            "Die Technik benötigt für eine Vergleichsreihe einen Messplatz, kann aber die Nutzungsdauer nur auf sechs bis neun Monate eingrenzen. Der Vertriebsleiter des Vermieters hat 7.400 Euro netto je Monat für neun fest gebuchte Monate angeboten. Wartung und Anlieferung sind eingeschlossen. Eine vorzeitige ordentliche Kündigung ist ausgeschlossen. Die Gesamtbelastung beträgt 66.600 Euro netto.",
            "Vogt befürwortet den sofortigen Abschluss. Seidl möchte den Messtermin für ihre Prüfgruppe halten. Aldenhoven fragt nach der Belastung für den Fall, dass das zweite Prüfzentrum erst im Frühjahr Kapazität hat. Der Anbieter hat Benkert hierfür am Vortag am Telefon keine Gutschrift zugesagt. Der Finanzierungskreis hatte sieben Monate für vertretbar gehalten. Ein Angebot mit sieben Monaten liegt nicht auf dem Tisch.",
            "Antrag: Freigabe des neunmonatigen Angebots zu 66.600 Euro. Für die volle Vertragsbindung ist gemäß Ziffer 4.2 vor Annahme die Zustimmung der Gesellschafter einzuholen. Vogt (32.000) und Seidl (17.000) stimmen dafür, der Fonds (51.000) dagegen. Keine Enthaltung. Der Vorsitz verkündet 49.000 Ja und 51.000 Nein. Die Freigabe ist versagt. Es ist keine Bestellung auszulösen.")
    next_page(doc, "3   Aufträge für die nächste Einkaufssitzung")
    section(doc, "3.1   Verhandlung mit dem Lieferanten",
            "Vogt bittet Benkert, noch am selben Tag anzufragen, ob eine kürzere Festlaufzeit mit betragsmäßig begrenzter Verlängerungsoption möglich ist. Seidl will bis Freitag mit beiden Prüfzentren die geplanten Nutzungswochen abgleichen. Mit der erneuten Anfrage darf keine mündliche Zusage für die neun Monate verbunden werden. Nach Vorliegen eines neuen schriftlichen Angebots soll die Geschäftsführung die veränderte Gesamtbelastung erneut vorlegen.")
    section(doc, "3.2   Weisung zum Zahlungskalender",
            "Aldenhoven beantragt, dass die Geschäftsführung für die Dauer von drei Monaten bis zum fünften Werktag die innerhalb der folgenden sechs Wochen aus bestehenden Verträgen fälligen Entwicklungszahlungen meldet. Die Liste soll zwischen bereits bestellten Leistungen und noch unbestätigtem Bedarf unterscheiden. Anlass ist die Differenz zwischen einer Lieferantenprognose und den vertraglich feststehenden Raten, die im Oktober beide in einer Summe in der Bankunterlage standen.",
            "Vogt hält eine monatliche Zusatzliste ohne Personal für schwer durchführbar und stimmt mit 32.000 Stimmen dagegen. Seidl enthält sich mit 17.000 Stimmen, weil sie die Datenlieferung der Kliniken vor der Zusage klären will. Der Fonds stimmt mit 51.000 Stimmen dafür. Von 83.000 abgegebenen Stimmen sind 51.000 Ja und 32.000 Nein. Der Vorsitz stellt die Weisung mit einfacher Mehrheit nach Ziffer 6.1 fest. Der erste Zahlungskalender ist im Dezember vorzulegen.",
            "Die Empfehlung der externen Berater ist in der Aktenanlage als solche zu belassen. Benkert vermerkt im System beim Mietangebot „nicht freigegeben“ und beim Zahlungskalender „Wiedervorlage“. Ein unterschriftsreifer Vertrag mit dem Vermieter liegt zum Sitzungsende nicht vor.")
    tally(doc, [("Freigabe des Mietangebots", "49.000", "51.000", "0"),
                ("Weisung zum Zahlungskalender", "51.000", "32.000", "17.000")])
    doc.add_paragraph("Erlangen, 16. November 2022 · Niederschrift in Textform an alle drei Gesellschafter.\ngez. Torben Aldenhoven, Vorsitz · gez. Caroline Benkert, Protokoll")
    doc.add_paragraph("Ablage Gesellschaftsordner 2022 / GV 05. Durchschlag am 7. Juli 2026 von C. Benkert für die Geschäftsleitung aus dem Papierband entnommen.")
    return doc


def new_minutes():
    doc = letter(COMPANY, "Corporate Office  /  Beschlussbuch 2026",
                 "Caroline Benkert", "GV 04/26 · 16.07.2026", "Beschlussniederschrift", "165A59")
    doc.core_properties.subject = "Fiktive Gesellschaftsakte · Verhandlungsmandat und befristete Einkaufsfreigabe"
    doc.add_paragraph("Erlangen, Besprechungsraum im 2. Obergeschoss, Donnerstag, 16. Juli 2026\nSitzung von 13:00 bis 14:38 Uhr · Verteiler: alle Gesellschafter und Einkauf")
    doc.add_heading("Sonderrecht, Finanzierung und Abrufe für die Prüfzentren", 0)
    section(doc, "1   Vertretenes Kapital und Beratungsunterlagen",
            "Die Einladung vom 26. Juni enthielt als Tagesordnung das Mandat an das Notariat zur Vorbereitung einer Satzungsänderung, den Entwurf für den Anstellungsvertrag und übergangsweise Einkaufsfreigaben. Torben Aldenhoven vertritt die FrankenHealth Ventures GmbH (51.000 Stimmen) und führt nach Ziffer 5.4 den Vorsitz. Dr. Henrik Vogt (32.000) und Dr. Miriam Seidl (17.000) sind persönlich anwesend. Damit sind 100.000 Euro Stammkapital vertreten. Caroline Benkert protokolliert ohne Stimmrecht.",
            "Es liegen die Entwürfe beider Beraterseiten vom 13. und 14. April, die Verkaufskonditionen vom 15. April, die Berechnung aus der Finanzierungsrunde und die Arbeitsfassung eines neuen Geschäftsführeranstellungsvertrags vor. Benkert hat am 7. Juli zusätzlich den aus dem Registerordner übermittelten Gesellschaftsvertrag von 2021 und das alte Protokoll aus dem Gesellschaftsordner zur Einsicht bereitgelegt. Die vorgelegten Vertragsentwürfe tragen keine Unterschriften.")
    section(doc, "2   Mandat für die Beurkundung der persönlichen Zustimmung",
            "Vogt beantragt, das Notariat mit der Vorbereitung eines Beurkundungstermins auf Grundlage seines Entwurfs vom 13. April zu beauftragen. Jede Weisung soll danach auch in der zweiten Versammlung seiner ausdrücklichen Zustimmung bedürfen, soweit er stimmberechtigt ist. Die Investitionsfreigaben des Beirats sollen an die Gesellschafter zurückgehen. Vogt möchte früh verhindern können, dass er zwischen einer klinischen Terminpflicht und einem ausstehenden Freigabebeschluss steht.",
            "Aldenhoven verlangt im Gegenzug eine ohne Vogts Mitwirkung mögliche Sachentscheidung nach einer erfolglosen Moderation. Das lehnt Vogt ab. Seidl hält das persönliche Zustimmungsrecht für tragbar, wenn ein festes Verfahren bei kurzfristigen klinischen Anfragen vereinbart wird. Sie spricht sich trotzdem dafür aus, den Vorschlag unverändert beim Notar vorzulegen und die Fristen dort zu beraten.")
    next_page(doc, "2.1   Festgestelltes Ergebnis")
    doc.add_paragraph("Gegenstand der Abstimmung ist ausschließlich der Auftrag zur Vorbereitung des Termins. Ein Notar ist nicht anwesend. Eine Satzungsänderung steht heute nicht zur Beschlussfassung. Vogt stimmt mit 32.000 und Seidl mit 17.000 für den Auftrag, Aldenhoven mit 51.000 dagegen. 49.000 Ja-Stimmen, 51.000 Nein-Stimmen, keine Enthaltung. Der Vorsitz stellt den Mandatsantrag als abgelehnt fest.")
    doc.add_paragraph("Die Aprilfassung geht nicht zur Beurkundung. Es wird keine Anmeldung zum Handelsregister beauftragt. Mit der vorgeschlagenen Änderung der Beiratskompetenz wird ebenso verfahren. Der Einkauf erhält hierzu keinen Auftrag. Die zuletzt eingetragene Fassung vom März liegt weiterhin im Beschlussbuch.")
    section(doc, "3   Stimmbindung, Beteiligung und Dienstvertrag",
            "Aldenhoven hält den Gegenentwurf über die Vorbereitung gemeinsamer Stimmen aufrecht. Seine Fassung erlaubt nach erfolglosem Einigungsversuch die freie Stimmabgabe. Seidl will für Klinikanfragen nicht die vorgesehene Beratungsfrist von fünf Arbeitstagen hinnehmen. Vogt will eine solche Vereinbarung ohne das beantragte satzungsmäßige Recht nicht unterzeichnen. Die Blätter bleiben ununterzeichnet.",
            "Für den Teilanteil von nominal 18.000 Euro liegt weder die Finanzierung des angenommenen Kaufpreises von 360.000 Euro noch die interne Verkaufsfreigabe des Fonds vor. Der Fonds erklärt keine Abtretung. Bei der alternativ gerechneten Erhöhung um 36.000 Euro fehlt eine Einigung über Bewertung und Mittelverwendung. Es wird weder ein Kapitalerhöhungsbeschluss gefasst noch eine Übernahme erklärt. Das nächste Bankgespräch führt Vogt auf eigene Rechnung.",
            "Die April-Arbeitsfassung für Vogts Geschäftsführeranstellungsvertrag wird punktweise beraten. Vogt will die Verantwortung für die Auswahl des Anbieters übernehmen, aber nicht persönlich für eine ausgebliebene Freigabe anderer Stellen einstehen. Aldenhoven wünscht, dass der Bericht an den Beirat auch bei flexibler Arbeitszeit fällig bleibt. Seidl bittet um Vertretung während der Kliniktermine.",
            "Der Vorsitz trennt die Beratung vom Abschluss eines Vertrags mit einem Gesellschafter. Für diesen Vertrag wäre das Stimmverbot des Betroffenen nach § 47 Abs. 4 GmbHG zu beachten und die Vertretung der GmbH eigens festzulegen. Es wird kein Antrag auf Vertragsabschluss zur Abstimmung gestellt. Keiner wird zur Zeichnung ermächtigt. Die Arbeitsfassung geht an die Beteiligten zur Wiedervorlage. Bis zu einer Vereinbarung wird der Vertrag vom 27. Februar 2023 weiter angewendet.")
    next_page(doc, "4   Befristete Vorabfreigabe für zwei Abrufe")
    doc.add_paragraph("Seidl meldet zwei voraussichtliche Übersetzungsabrufe mit kurzen Annahmefristen. Sie möchte, dass die Prüfzentren im August jeweils einen Ansprechpartner und eine belastbare Kostenobergrenze haben. Die Debatte über die Satzung darf aus Sicht aller drei Gesellschafter die Terminabstimmung dieser beiden Aufträge nicht erneut aufhalten. Aldenhoven schlägt für diese beiden Einzelaufträge folgenden Beschluss vor.")
    section(doc, "4.1   Beschlusswortlaut",
            "Die Geschäftsführung darf vom 17. Juli bis einschließlich 31. August 2026 zwei voneinander wirtschaftlich unabhängige Übersetzungsaufträge zu Unterlagen der beiden Prüfzentren auf Grundlage eigener fachlicher Auswahl vergeben. Die Vorabfreigabe ist auf 20.000 Euro netto je Auftrag und 37.500 Euro netto insgesamt begrenzt. Ein erster Abruf von 19.500 Euro ließe daher höchstens 18.000 Euro für den zweiten übrig. Zusammenhängende Leistungen dürfen zur Einhaltung einer Grenze nicht aufgeteilt werden.",
            "Bedingung ist die vorherige Ablage von Auftrag, Leistungsumfang, Vergleichspreis oder dokumentierter Angebotsfrist und Restbetrag im Einkaufsjournal. Die Geschäftsführung nennt im monatlichen Bericht den tatsächlich ausgelösten Betrag. Für jeden einzelnen Abruf entfällt die zusätzliche Befassung der Gesellschafter, soweit diese Vorabfreigabe reicht. Unberührt bleiben darüber hinausgehende Zuständigkeiten des Beirats, andere Geschäfte und die Einkaufsweisung vom 19. März. Nach Fristablauf werden nicht verbrauchte Beträge nicht übertragen.")
    section(doc, "4.2   Auszählung und Durchführung",
            "Fonds 51.000 Ja, Vogt 32.000 Ja, Seidl 17.000 Ja. Der Vorsitz stellt den Beschluss mit 100.000 Ja-Stimmen bei null Nein-Stimmen fest. Die Geschäftsführung darf die befristete Freigabe mit Wirkung vom Folgetag nutzen. Für Abrufe zwischen 18.000 und 20.000 Euro ersetzt die betragsmäßig begrenzte Freigabe den sonst für jeden Auftrag gesondert einzuholenden Beschluss. Die Gesellschafterversammlung kann sie durch weitere Weisung ändern oder aufheben. Eine Änderung der Satzung, des Anstellungsvertrags oder des Stimmgewichts wird mit diesem Beschluss nicht beschlossen.",
            "Das Angebot über 21.600 Euro vom März liegt oberhalb des Einzelhöchstbetrags und außerhalb des zeitlichen Fensters. Benkert vermerkt ausdrücklich, dass der Einkauf dafür keine nachträgliche Genehmigung aus dieser Sitzung buchen darf. Die heutige Niederschrift bestätigt weder einen neuen Lieferauftrag noch die Annahme eines Angebots.")
    tally(doc, [("Beurkundung vorbereiten", "49.000", "51.000", "0"),
                ("Vorabfreigabe für zwei Abrufe", "100.000", "0", "0")])
    doc.add_paragraph("Erlangen, 16. Juli 2026 · Abdruck an die drei Gesellschafter und Einkauf am 17. Juli.\ngez. Torben Aldenhoven, Versammlungsleiter · gez. Caroline Benkert, Protokoll")
    return doc


SENDER = "Nina Wüst <vollzug@notariat-reinboth.example>"
RECIPIENT = "Caroline Benkert <c.benkert@neuralis.example>"
SUBJECT = "Für Ihre Geschäftsleitung: HRB 18442, die Fassung vor dem 6. März"
BODY = """Guten Morgen Frau Benkert,

unter dem Schlagwort „Beirat“ findet man die Fassung tatsächlich nicht. Im Dokumentenordner zur Kapitalrunde steht sie bei der zweiten Eintragung. Herr Dr. Reinboth hat mir Ihren Rückruf vom Donnerstag zugeordnet. Die Auswertung aus dem Registerordner und den abgeglichenen vollständigen Wortlaut gebe ich Ihnen an die im Auftrag benannte Geschäftsadresse. Den Übertrag in Word können Sie für Ihre Gegenüberstellung verwenden.

Der Vertrag vom 22. Mai 2021 gehört zur eingetragenen Kapitalrunde. Der nächste Eintrag zum Satzungswortlaut ist die Neufassung aus UR 214/2023, eingetragen am 6. März 2023. In der dazwischenliegenden Registerstrecke findet sich keine weitere Änderung des Gesellschaftsvertrags. Für die Liste habe ich die zum Stichtag aufgenommene Fassung geöffnet und nicht nur den heutigen Registerkopf. Sie sehen die drei Nennbeträge im beigefügten Abrufvermerk.

Die lose, undatierte Seite können wir auch jetzt keiner Urkunde zuordnen. Bitte lassen Sie sie in der Ablage als ungeklärt. Die Word-Datei ist eine einfache Abschrift. Wenn Ihr Verfahrensbevollmächtigter eine amtlich beglaubigte Abschrift oder das elektronisch beglaubigte Registerdokument benötigt, kann er die konkrete Unterlage jetzt bei Gericht bezeichnen. Eine Einreichung im Statusverfahren haben Sie nicht beauftragt.

Freundliche Grüße
Nina Wüst
Notariatskanzlei Dr. Alfons Reinboth · Vollzug
Erlangen"""


def register_record():
    doc = letter("Dr. Alfons Reinboth", "Notariatskanzlei  /  Registervollzug",
                 "Nina Wüst", DOSSIER, "Interner Abrufvermerk", "59465C")
    doc.core_properties.subject = "Fiktive Akte · Dokumentenordner und historischer Registerverlauf"
    doc.add_paragraph("Registerabruf am 3. Juli 2026, 10:14 Uhr · Vermerk für die Gesellschaft")
    doc.add_heading("Wortlaut und Liste für den 1. bis 5. März 2023", 0)
    section(doc, "1   Abrufgegenstand",
            "Amtsgericht Fürth, Handelsregister B, HRB 18442, Neuralis MedTech GmbH. Aus dem gemeinsamen Registerportal wurden der chronologische Abdruck, die dem Eintrag der Finanzierungsrunde zugeordneten Unterlagen und die im März 2023 maßgebliche Gesellschafterliste abgeglichen. Auftrag der Geschäftsleitung vom 2. Juli, frühere Fassung für die Gesellschaft bereitstellen.")
    section(doc, "2   Chronologischer Abdruck und Dokumentenansicht",
            "Lfd. Nr. 2 · Stand 22.05.2021. Kapitalrunde, Stammkapital 100.000 Euro. Hinterlegt ist der vollständige Wortlaut zur Kapitalrunde vom 22.05.2021. Der Ausdruck der zugehörigen Liste weist Nr. 1 FrankenHealth Ventures GmbH, München, 51.000 Euro, Nr. 2 Dr. Henrik Vogt, Erlangen, 32.000 Euro, und Nr. 3 Dr. Miriam Seidl, Nürnberg, 17.000 Euro aus.",
            "Lfd. Nr. 3 · 06.03.2023. Neufassung nach Beschluss vom 24.02.2023, UR 214/2023. Änderungen der §§ 4, 6 und Einführung des Beirats gemäß § 7 im vollständigen neuen Wortlaut. Für den 1. bis einschließlich 5. März ist im chronologischen Abdruck noch die 2021er Fassung ausgewiesen. Weder ein weiterer Satzungseintrag noch eine zwischenzeitlich aufgenommene andere Gesellschafterliste liegt in diesem Intervall.",
            "Lfd. Nr. 4 · 09.03.2026. Spätere partielle Änderung der Ziffern 6.2 und 6.5. Diese Fundstelle ist nur zur Vermeidung der Verwechslung mit der davorliegenden Änderung aus 2023 vermerkt.")
    section(doc, "3   Abgleich der Arbeitsabschrift",
            "Den übermittelten Word-Wortlaut habe ich am 6. Juli gegen das Dokument zu lfd. Nr. 2 abgeglichen. Die Kopfzeile sowie der Schlussvermerk stammen vom Übertrag. Für ein förmliches Nachweisverlangen sind das Registerdokument und die zugehörige Liste gesondert beim Amtsgericht Fürth abrufbar. Dieser Kanzleivermerk ist eine einfache Auswertung.")
    doc.add_paragraph("gez. Nina Wüst · Registervollzug · Erlangen, 6. Juli 2026")
    return doc


def mail(out, attachments):
    message = EmailMessage(policy=policy.SMTP)
    message["From"], message["To"], message["Subject"] = SENDER, RECIPIENT, SUBJECT
    message["Date"] = datetime.fromisoformat("2026-07-06T09:18:00+02:00")
    message["Message-ID"] = "<rb-18442-alt-20260706.0918@notariat-reinboth.example>"
    message.set_content(BODY)
    for name, data, subtype in attachments:
        message.add_attachment(data, maintype="application", subtype=subtype, filename=name)
    message.set_boundary("RB-18442-Altwortlaut-20260706")
    (out / f"{R01}.eml").write_bytes(message.as_bytes())
    return [
        f"Von: {SENDER}\nAn: {RECIPIENT}\nGesendet: Montag, 6. Juli 2026, 09:18 Uhr",
        *BODY.split("\n\n"),
        "#Anlagen zur Nachricht",
        "Registerabruf_HRB18442.pdf (Abrufvermerk auf dem folgenden Blatt)\n"
        + R02 + ".docx (vollständiger Wortlaut, separat in diesem Aktenstand abgelegt)",
    ]


def build(out, readings):
    out.mkdir(parents=True, exist_ok=True)
    readings.mkdir(parents=True, exist_ok=True)
    font_setup()
    with TemporaryDirectory(prefix="neuralis-register-") as tmp:
        scratch = Path(tmp)
        documents = [
            (R02, articles(), datetime(2026, 7, 6)),
            (R03, old_minutes(), datetime(2022, 11, 16)),
            (R04, new_minutes(), datetime(2026, 7, 16)),
            ("Registerabruf_HRB18442", register_record(), datetime(2026, 7, 6)),
        ]
        sources = []
        for stem, document, moment in documents:
            source = scratch / (stem + ".docx")
            document.save(source)
            stable_office(source, moment=moment)
            sources.append(source)
        printed = render_office_batch(sources)
        if set(printed) != set(sources):
            raise RuntimeError("Für den vollen Register-Nachtrag und die Anhänge wird LibreOffice benötigt.")
        for source, data in printed.items():
            for page in PdfReader(BytesIO(data)).pages:
                fonts = page["/Resources"]["/Font"].get_object().values()
                if not all("TimesNewRoman" in ref.get_object()["/BaseFont"] for ref in fonts):
                    raise RuntimeError(f"Times New Roman fehlt in der Druckausgabe {source.name}.")
        original = sources[0].read_bytes()
        (out / sources[0].name).write_bytes(original)
        (readings / f"{R02}.pdf").write_bytes(printed[sources[0]])
        for source in sources[1:3]:
            (out / source.with_suffix(".pdf").name).write_bytes(printed[source])
        attachments = [
            ("Registerabruf_HRB18442.pdf", printed[sources[3]], "pdf"),
            (sources[0].name, original, "vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ]
        blocks = mail(out, attachments)
        body_print = scratch / "E-Mail.pdf"
        render(body_print, brand="mail", heading=SUBJECT, date="06.07.2026", reference="E-Mail · RB 18442/Altwortlaut", blocks=blocks)
        writer = PdfWriter()
        writer.append(body_print, import_outline=False)
        writer.append(BytesIO(attachments[0][1]), import_outline=False)
        writer.add_metadata({"/Title": SUBJECT, "/Author": "Notariatskanzlei Reinboth · Registervollzug"})
        writer.write(readings / (R01 + ".pdf"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=CASE / PHASE)
    parser.add_argument("--lesefassungen", type=Path, default=HERE / "lesefassungen" / PHASE)
    args = parser.parse_args()
    build(args.out, args.lesefassungen)
