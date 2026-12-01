"""Baut die vier Word-Arbeitsunterlagen der Neuralis-Gestaltungsakte und ihre Druckfassungen.

A17 und A18 übernehmen den gesamten Text aus den unverändert abgelegten A03 und A02.
Für den PDF-Satz wird LibreOffice mit installierter Times New Roman benötigt.
"""

import argparse
import re
from datetime import datetime
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from pypdf import PdfReader

from grundakte_bauen import CASE, HERE, stable_office
from prozessunterlagen_bauen import letter, render_office_batch

BASIS = "Grundakte"
GESTALTUNG = "02_Gestaltungsvorschlaege"
GESELLSCHAFT = "Neuralis MedTech GmbH"
GRUEN = "155E5F"
BLAU = "234960"


def manuskript(abteilung, autor, referenz, bezeichnung, farbe):
    doc = letter(GESELLSCHAFT, abteilung, autor, referenz, bezeichnung, farbe)
    doc.core_properties.subject = "Erlangen · Gesellschaftsunterlagen"
    # Die juristischen Volltexte benötigen Raum für mehrstufige Klauseln.
    normal = doc.styles["Normal"].paragraph_format
    normal.line_spacing = 1.12
    normal.space_after = Pt(5)
    for name, size in (("Title", 21), ("Heading 1", 16), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.size = Pt(size)
        style.paragraph_format.space_before = Pt(7)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.05
    doc.styles["Normal"].element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
    return doc


def seite(doc, ueberschrift):
    p = doc.add_heading(ueberschrift, 1)
    p.paragraph_format.page_break_before = True


def abschnitt(doc, ueberschrift, *absatz):
    doc.add_heading(ueberschrift, 2)
    for text in absatz:
        doc.add_paragraph(text)


def original(doc, datei, neue_seiten):
    """Übernimmt auch Einführung, Ausfertigungs- und Unterschriftsvermerke wortgetreu."""
    quelle = Document(CASE / BASIS / datei)
    assert not quelle.tables
    erster = True
    for absatz in quelle.paragraphs:
        text = absatz.text
        if not text:
            continue
        if erster:
            p = doc.add_heading(text, 1)
            p.paragraph_format.page_break_before = True
            erster = False
        elif treffer := re.match(r"^(\d+)\s", text):
            p = doc.add_heading(text, 2)
            if int(treffer[1]) in neue_seiten:
                p.paragraph_format.page_break_before = True
        else:
            doc.add_paragraph(text)


def beiratsordnung():
    doc = manuskript("Beirat  /  Beschlussbuch · BR 01/23", "Prof. Dr. Cornelius Baumhauer",
                     "BR 01/23", "Geschäftsordnung · 6. März 2023", GRUEN)
    doc.styles["Normal"].paragraph_format.line_spacing = 1.27
    doc.styles["Normal"].paragraph_format.space_after = Pt(9)
    doc.add_heading("Geschäftsordnung des Beirats", 0)
    doc.add_paragraph("Beschlussfassung am 6. März 2023 in Erlangen. Der Vorsitzende hat die Eintragung der Satzungsneufassung vom 24. Februar 2023 vor Sitzungsbeginn im Register geprüft. Die drei anwesenden Mitglieder beschließen einstimmig nach Ziffer 7.4 der eingetragenen Satzung die folgende Ordnung. Sie gilt ab diesem Beschluss. Je eine Ausfertigung geht an die Mitglieder und die Geschäftsführung.")
    abschnitt(doc, "1   Mandat und Zuständigkeit",
        "1.1   Der Beirat berät und überwacht die Geschäftsführung. Maßgeblich sind Ziffern 4, 6 und 7 des Gesellschaftsvertrags. Das Gremium prüft die ihm zugewiesenen Geschäfte vor Eingehung einer Bindung der Gesellschaft. Sein Votum ist mit dem Datum, dem Geschäft und den tragenden Gründen im Beschlussbuch festzuhalten.",
        "1.2   Die FrankenHealth Ventures GmbH entsendet zwei Mitglieder. Die weiteren Gesellschafter benennen das dritte Mitglied gemeinsam. Die jeweilige Benennung, ihr Zugang und der Beginn oder das Ende des Mandats sind im Beschlussbuch zu verzeichnen. Jedes Mitglied hat eine Stimme. Ein Mitglied kann seine Stimme keinem anderen Mitglied oder Gast übertragen.",
        "1.3   Der Beirat wählt den Vorsitzenden aus seiner Mitte. Bei Verhinderung bestimmt das Gremium für die Sitzung eine Sitzungsleitung. Die Wahl vermittelt weder einen Stichentscheid noch eine allgemeine Einzelbefugnis. Der Vorsitzende übermittelt die Entscheidung des Gremiums in dessen Auftrag.")
    abschnitt(doc, "2   Rolle der Geschäftsführung",
        "2.1   Die Geschäftsführung legt das Geschäft vor, bezeichnet etwaige eigene Interessen und beantwortet Fragen. Der Beirat kann den zuständigen Geschäftsführer zur Beratung hinzuziehen. Wer als Geschäftsführer berichtet, nimmt dadurch kein Beiratsmandat wahr. Der Vorsitz vermerkt, für welche Beratungspunkte Gäste anwesend waren.",
        "2.2   Die Entscheidung über die Auswahl von Modellen, die fachliche Eignung und die sichere Ausführung verbleibt im jeweiligen Ressort. Nach der internen Freigabe unterzeichnet die vertretungsberechtigte Person. Ein Beschluss des Beirats begründet keine Vollmacht gegenüber einem Lieferanten.")
    seite(doc, "3   Sitzung, Beschluss und Interessenkonflikt")
    doc.add_paragraph("3.1   Der Beirat tagt mindestens einmal im Quartal. Jedes Mitglied kann einen Beratungspunkt anregen. Der Vorsitz benennt Geschäft, Unterlagen, Sitzungstermin und einen ausformulierten Antrag in einer Einladung an alle drei Mitglieder. Der Regelvorlauf beträgt fünf Arbeitstage. Bei einem nachgewiesenen Ablauf der Angebotsbindung kann er mit Zustimmung aller drei Mitglieder abgekürzt werden.")
    doc.add_paragraph("3.2   Sitzungen können bei gleichzeitiger Verständigung aller Teilnehmenden per Video oder Telefon stattfinden. Beschlussfähigkeit liegt vor, wenn alle Mitglieder ordnungsgemäß eingeladen sind und mindestens zwei für den betreffenden Punkt stimmberechtigte Mitglieder teilnehmen. Die einfache Mehrheit der abgegebenen Ja- und Nein-Stimmen entscheidet. Bei Gleichstand ist der Antrag abgelehnt. Enthaltungen, Ausschlüsse und Abwesenheiten erscheinen gesondert im Protokoll.")
    doc.add_paragraph("3.3   Ein Beschluss im Umlauf setzt das Einverständnis sämtlicher Mitglieder mit dieser Verfahrensart voraus. Der Antrag bezeichnet Version, Betrag, Entscheidungsfrist und Empfängerkreis. Stimmabgabe und Einverständnis werden in Textform zugeordnet. Schweigen begründet weder Zustimmung zum Verfahren noch Freigabe. Geht ein geänderter Antrag ein, erhalten alle Mitglieder den neuen Wortlaut.")
    doc.add_paragraph("3.4   Ein Mitglied legt eigene wirtschaftliche Interessen, persönliche Mandate oder ein Näheverhältnis zu einem vorgesehenen Vertragspartner vor der Beratung offen. Über die Mitwirkung entscheiden die unbefangenen Mitglieder unter Beachtung gesetzlicher Vorgaben. Erforderlichenfalls hört der Beirat das Mitglied allein zu Tatsachen an. Das Protokoll hält Offenlegung, Behandlung und ein etwaiges Verlassen der Sitzung fest. Bei fehlender Beschlussfähigkeit bleibt die Vorlage offen und der Vorsitz veranlasst die Wiederbefassung.")
    doc.add_paragraph("3.5   Eine Einzelentscheidung des Vorsitzenden wegen Eilbedürftigkeit ist nicht vorgesehen. Bei einer drohenden Gefahr für Personen oder beim Ablauf einer gesetzlichen Frist veranlasst die Geschäftsführung die ihr zwingend obliegenden Sicherungsmaßnahmen und unterrichtet die zuständigen Organe unverzüglich. Sie dokumentiert Zeitpunkt, Anlass, unmittelbare Maßnahme und verbleibende Handlungsoptionen.")
    seite(doc, "4   Freigabe im Einkauf, im Personalbereich und bei Studien")
    doc.add_paragraph("4.1   Für Investitionen und Anschaffungen über 50.000 Euro im Einzelfall verlangt Ziffer 7.3.1 die vorherige Zustimmung. Der Antrag weist Nettopreis und Steuer aus und erfasst zusammengehörige Lieferung, Einbau und Abnahme als einen Vorgang. Bei einer Grenzfrage sind Brutto- und Nettobetrachtung offenzulegen und die Zuständigkeit vor Bindung zu klären. Sachlich verbundene Bestellungen werden gemeinsam vorgelegt.")
    doc.add_paragraph("4.2   Dem Antrag sind Bedarf, Alternativen einschließlich Weiterbetrieb, Budgetstelle, verbindliche Preispositionen und Bindefrist beizufügen. Fehlende Preisangaben dürfen als Bedingungen des Beschlusses genau bezeichnet werden. Eine Freigabe unter einer betragsmäßig bestimmten Obergrenze wird erst ausgeführt, wenn die Geschäftsführung den Nachweis zu den Bedingungen in der Bestellakte abgelegt hat. Rechnerische Überschreitungen oder ein geänderter Leistungsumfang gehen zur erneuten Entscheidung zurück.")
    doc.add_paragraph("4.3   Bei Einstellung, Beförderung oder Kündigung ab der Vergütungsgruppe Leitung legt die Geschäftsführung die Zuordnung zur Gruppe, die organisatorische Begründung und den Entscheidungstermin dar. Personenbezogene Anlagen bleiben auf den jeweils erforderlichen Empfängerkreis beschränkt. Die arbeitsrechtliche Umsetzung und gesetzliche Beteiligungsverfahren führt die hierfür zuständige Stelle durch.")
    doc.add_paragraph("4.4   Vor Abschluss eines klinischen Studienvertrags mit einem Volumen über 100.000 Euro sind Gesamtverpflichtung, Zahlungsplan, Laufzeit und Nachträge sowie Haftungs- und Abbruchregelungen anzugeben. Der Beirat entscheidet über den vorgelegten Vertrag. Medizinische Sicherheitsentscheidungen und gesetzliche Meldepflichten verbleiben bei den verantwortlichen Personen.")
    doc.add_paragraph("4.5   Bei einem allgemeinen Vertragsgeschäft über 75.000 Euro ist Ziffer 4.5.1 der Satzung heranzuziehen. Soweit dasselbe Geschäft dem Beirat nach Ziffer 7 zugewiesen ist, gilt der dortige Vorbehalt. Ein zusätzlich verfolgter Gegenstand, etwa eine mit der Anschaffung verbundene Darlehensaufnahme, ist gesondert auf Zuständigkeit der Gesellschafterversammlung zu prüfen. Ein bereits genehmigtes Jahresbudget ersetzt die vorherige Einzelfreigabe nicht.")
    seite(doc, "5   Bericht, Niederschrift und geschützte Unterlagen")
    doc.add_paragraph("5.1   Die Geschäftsführung legt monatlich einen Bericht über Geschäftsverlauf, Entwicklungsstand und finanzielle Lage vor. Er enthält Liquiditätsreichweite, freie und gebundene Budgetmittel sowie Abweichungen bei klinischen, regulatorischen und finanziellen Meilensteinen. Schätzungen, verfügbare Mittel und bereits bestellte Leistungen sind getrennt anzugeben. Bei erkennbaren wesentlichen Risiken ist der Vorsitz vor dem nächsten Regeltermin zu unterrichten.")
    doc.add_paragraph("5.2   Für die variable Geschäftsführervergütung nach Ziffer 3.2 des Anstellungsvertrags hält der Beirat die für das jeweilige Jahr festgelegten Meilensteine, die erwarteten Nachweise und den jeweiligen Zeitraum in einem Zielblatt fest. Vogt kann zu Voraussetzungen der Zulassung, zu Pilotkunden und zur Finanzierung Stellung nehmen. Er wird dadurch nicht stimmberechtigt. Nach Ablauf des Zeitraums vergleicht der Beirat die Nachweise mit den vereinbarten Kriterien. Er hält offene Punkte, den Eintritt einzelner Ziele und die daraus folgende Berechnungsgrundlage getrennt fest. Der Beschluss geht der Gesellschaft zur Abrechnung und Vogt zur Kenntnis zu. Eine nachträgliche Garantie eines Bonus oder eine Änderung des Festgehalts bedürfte einer eigenständigen Grundlage.")
    doc.add_paragraph("5.3   Die Niederschrift enthält Ort, Zeit, Einladung, Teilnehmende und deren Rolle, Gegenstand, abgewogene Alternativen, den wörtlichen Beschluss mit Bedingungen, das Stimmenverhältnis und die für die Umsetzung verantwortliche Person. Abweichende Voten sind auf Verlangen aufzunehmen. Die protokollführende Person legt die Fassung dem Vorsitz vor. Korrekturen bleiben mit Datum und Urheber nachvollziehbar.")
    doc.add_paragraph("5.4   Der Vorsitz bestätigt die Niederschrift und veranlasst die Ablage. Einkauf und Geschäftsführung erhalten den für die Ausführung erforderlichen Beschlussauszug. Vertrauliche Studien-, Personal- und Finanzierungsunterlagen verbleiben in der geschützten Gesellschaftsablage. Private Nachrichten über eine Verfügbarkeit sind bei Bedarf zur Akte zu nehmen. Die ausführende Stelle benötigt den nach Ziffer 3 oder in Sitzung gefassten Beschluss.")
    doc.add_paragraph("5.5   Der Beirat kann diese Geschäftsordnung mit einfacher Mehrheit ändern. Weitergehende Zuständigkeiten bedürfen ihrer jeweils eigenen gesellschaftsrechtlichen Grundlage. Der Vorsitz zeichnet die beschlossene Fassung mit Sitzungsdatum und gibt sie der Geschäftsführung zur Ablage.")
    doc.add_paragraph("Erlangen, 6. März 2023\nFür die am selben Tag beschlossene Ausfertigung\ngez. Prof. Dr. Cornelius Baumhauer · Vorsitzender des Beirats")
    return doc


def altvertrag():
    doc = manuskript("Geschäftsleitung  /  Vertragsmappe · Personal", "Caroline Benkert",
                     "Personalakte Vogt", "Arbeitsvorlage Bestand · 21. Juli 2023", GRUEN)
    doc.add_heading("Geschäftsführerdienstvertrag", 0)
    doc.add_paragraph("Bearbeitbare Bestandsfassung · Arbeitsmappe vom 21. Juli 2023")
    doc.add_paragraph("Vertrag vom 27. Februar 2023 zwischen der Neuralis MedTech GmbH und Dr. Henrik Vogt. Dienstbeginn war der 1. März 2023. Die auf den folgenden Seiten wiedergegebenen Ziffern 1 bis 8 einschließlich der Abschlussangaben folgen der in der Personalakte abgelegten Vertragsfassung.")
    abschnitt(doc, "Arbeiten mit diesem Exemplar",
        "Für eine spätere Verhandlung eine neue Datei anlegen, den Vertragswortlaut im Änderungsmodus bearbeiten und die Abweichungen an ihrer bisherigen Ziffer kenntlich machen. Für einen Vergleich mit der unterschriebenen Fassung den Text ab der nächsten Seite verwenden. Dieses Deckblatt und das abschließende Arbeitsblatt stammen aus der Ablage für den Prüfungsrundgang.",
        "Prof. Dr. Cornelius Baumhauer hat für die Gesellschaft, Vogt für sich selbst gezeichnet. Die Abschlussvollmacht für Baumhauer ergibt sich aus dem Gesellschafterbeschluss vom 24. Februar 2023. Der bei der Unterzeichnung verwendete Titel bezeichnete damals den Vorsitz der Beraterrunde. Die förmliche Beiratsordnung beruht auf der später eingetragenen Satzung. Vor jeder neuen Vereinbarung ist ein dazu passender Gesellschafterbeschluss und die Bevollmächtigung der zeichnenden Person festzustellen. Die Einzelvertretung des Geschäftsführers im Einkauf beantwortet die Vertretungsfrage beim eigenen Vertrag nicht.")
    abschnitt(doc, "Unterlagen zu den Klauseln",
        "Bei Ziffern 1 und 5 den Gesellschaftsvertrag mit seinen Beschluss- und Beiratsregeln aufschlagen. Für Ziffer 3 das Lohnjournal und die Festlegung der Jahresmeilensteine bereithalten. Für Ziffer 4 stehen Abwesenheitskorrespondenz und Besetzungsplan zur Verfügung. Die private Bürgschaft wird in der Sicherheitenakte geführt.")
    original(doc, "A03_Anstellungsvertrag_Vogt.docx", {5})
    seite(doc, "Arbeitsblatt der Gesellschaft · außerhalb des Vertrags")
    abschnitt(doc, "Ziffern 1.2, 1.3 und 5.1 · Wer entscheidet?",
        "Einzelvertretung betrifft das Auftreten nach außen. Entwicklungsentscheidungen bis 50.000 Euro bleiben an speziellere Vorbehalte und wirksame Einzelweisungen gebunden. Das Lieferantengespräch, der Beiratsbeschluss und das Auslösen der Bestellung haben beim Vorgang E-2306-19 verschiedene Daten. Zu jeder vorgeschlagenen Änderung festhalten, welche Stelle intern bei einer Ablehnung das letzte Wort behielte.")
    abschnitt(doc, "Ziffern 3.1 bis 3.3 · Was trägt der Geschäftsführer?",
        "Der Festbezug beträgt 12.000 Euro brutto monatlich. Für die variable Vergütung gilt eine Jahresobergrenze von 40.000 Euro. Für die Berechnung den konkreten Meilensteinbeschluss und den Nachweis seines Eintritts beiziehen. Die private Bürgschaft gesondert nach Höchstbetrag, Laufzeit und Inanspruchnahme erfassen. Der D&O-Schutz betrifft Organhaftung und folgt einer eigenen Police.")
    abschnitt(doc, "Ziffern 2, 4 und 7 · Durchführung und Übergabe",
        "Bei einer Vertragsänderung den Kalender für Studienbesuche, die Abstimmung über 30 Urlaubstage und die Aufgaben der tatsächlichen Vertretung prüfen. Eine Änderung der Urlaubsvergütung berührt bereits entstandene Ansprüche und gegebenenfalls zwingendes Urlaubsrecht. Gesetzliche Mindestansprüche sind vor einer Verringerung eigenständig zu prüfen.",
        "Bei einem Ausscheiden Organbeschluss, Zugang einer Kündigungserklärung, Vertragsende und laufende Vergütungsansprüche getrennt festhalten. Für die interne Zeichnungsmappe gehören dazu Vertretungsnachweis und Zugangsnachweis.")
    return doc


def altsatzung():
    doc = manuskript("Corporate Office  /  Gesellschaftsunterlagen", "Caroline Benkert",
                     "HRB 18442 · Erlangen", "Satzung · Arbeitsabschrift vom 21. Juli 2023", BLAU)
    doc.add_heading("Gesellschaftsvertrag", 0)
    doc.add_paragraph("Arbeitsabschrift der Neufassung vom 24. Februar 2023\nIm Handelsregister eingetragen am 6. März 2023")
    doc.add_paragraph("Diese Kopie ist für die gemeinsame Bearbeitung im Datenraum bestimmt. Die folgenden Seiten übernehmen den vollständigen Wortlaut der abgelegten Fassung, einschließlich der in der Quelle enthaltenen Abschlussangabe des Notars. Für den Rechtsverkehr ist die beim Register eingereichte Fassung heranzuziehen. Änderungen in dieser Datei wirken sich ausschließlich auf den Entwurf aus.")
    abschnitt(doc, "Welche Fassung für welches Datum?",
        "Für Vorgänge ab der Eintragung vom 6. März wird die Fassung aus UR 214/2023 geführt. Für den 1. bis 5. März ist die zuvor wirksame Fassung mit dem zugehörigen Registerstand zu beschaffen. Die Bestandsliste vom März dokumentiert Nennbeträge. Ein Beleg für die frühere Weisungsregel lässt sich ihr allein nicht entnehmen.")
    abschnitt(doc, "Zum Bearbeiten",
        "Die numerischen Ziffern im Volltext entsprechen der Quelle und können für Entwurfsanmerkungen referenziert werden. Der Arbeitsvermerk im Anschluss benennt typische Konstellationen für die Abstimmung mit dem Dienstvertrag und der Beiratsordnung. Für einen eigenen Entwurf eine Kopie mit Verhandlungsdatum speichern.")
    original(doc, "A02_Gesellschaftsvertrag_2023.docx", {4, 6, 8, 12})
    seite(doc, "Arbeitsvermerk zum Satzungstext · außerhalb der Urkunde")
    abschnitt(doc, "Ziffern 3.4, 5.3 und 6.1 · Bezugsgröße zuerst",
        "Das vertretene Kapital bestimmt die Beschlussfähigkeit. Für den ersten Termin müssen mindestens 75.000 Euro Nennkapital vertreten sein. Die Mehrheit richtet sich grundsätzlich nach den abgegebenen Stimmen. Sind alle anwesend und stimmen 51.000 dafür, 32.000 dagegen und enthalten sich 17.000, werden 83.000 Stimmen gezählt. 51.000 genügen für eine einfache Mehrheit. Bei einem erfolglosen ersten Termin verlangt die zweite Einladung die unveränderte Tagesordnung, eine Woche Frist und den Hinweis auf die Beschlussfähigkeit.")
    abschnitt(doc, "Ziffern 4.3, 6.2.4 und 7.3 · Ein Etat und drei Entscheidungen",
        "Das Jahresbudget von 280.000 Euro überschreitet die Schwelle in Ziffer 6.2.4. Für die im Juli beantragte Erhöhung auf 310.000 Euro wären bei voller Stimmabgabe 75.000 Ja-Stimmen erforderlich. Fonds und Seidl kommen zusammen auf 68.000. Ein Mittelabrufbericht ist ein eigener Beschluss mit eigener Mehrheit. Für den Erwerb eines einzelnen Geräts über 50.000 Euro ist gesondert die vorherige Beiratsfreigabe einzuholen.")
    abschnitt(doc, "Ziffern 4.5 und 7.1 bis 7.4 · Die richtige Stelle",
        "Bei demselben Auftrag umfasst die Anschaffung auch zwingend zugehörigen Einbau und Abnahme. Die 75.000-Euro-Grenze für sonstige Vertragsgeschäfte verdrängt die niedrigere Investitionsschwelle des Beirats nicht. Im dreiköpfigen Beirat stellen die vom Fonds entsandten Mitglieder zwei Sitze. Vogts Anteil von 32 Prozent gibt ihm keine eigene Stimme in diesem Gremium. Wer im Verhältnis zur GmbH eine Zusage erteilen darf, ist getrennt von der Zeichnung nach außen zu klären.")
    abschnitt(doc, "Form und Nachweis",
        "Vor einem Änderungsbeschluss den betroffenen Wortlaut, die maßgebliche Mehrheit und ein etwaiges Stimmverbot prüfen. Die Gesellschaft hält Einladung, konkrete Abstimmung, notarielle Niederschrift und Registervollzug fest. Für die Satzungsänderung gilt § 54 Abs. 3 GmbHG. Für eine Änderung eines Dienstvertrags bedarf es einer gesonderten Willensbildung und Vertretung der Gesellschaft.")
    return doc


def neuentwurf():
    doc = manuskript("Corporate Office  /  Verhandlungsexemplar für Gesellschaft und Geschäftsführer",
                     "Neuralis MedTech GmbH · Gesellschaftsseite", "Personalakte Vogt",
                     "Neufassung · Verhandlungsentwurf", BLAU)
    doc.styles["Normal"].paragraph_format.line_spacing = 1.27
    doc.styles["Normal"].paragraph_format.space_after = Pt(9)
    doc.add_heading("Geschäftsführeranstellungsvertrag", 0)
    doc.add_paragraph("Vorschlag der Gesellschaft vom 17. April 2026 · ununterzeichnet")
    doc.add_paragraph("zwischen der Neuralis MedTech GmbH, Henkestraße 91, 91054 Erlangen, AG Fürth HRB 18442, und Dr. Henrik Vogt, Schuhstraße 12, 91052 Erlangen. Für die Gesellschaft zeichnet die durch Gesellschafterbeschluss gesondert ermächtigte Person. Die Zustimmung zum Vertrag und die Zeichnungsvollmacht stehen aus.")
    abschnitt(doc, "1   Fortführung der Geschäftsführung",
        "1.1   Dr. Henrik Vogt führt seine Aufgaben als Geschäftsführer der Gesellschaft für Entwicklung, regulatorische Zulassung und klinische Kooperationen fort. Seine Organbestellung und seine Befugnis zur Vertretung der GmbH richten sich nach den hierfür gefassten Beschlüssen, der wirksamen Satzung und den gesetzlichen Bestimmungen.",
        "1.2   Diese Neufassung gilt ab dem ersten Tag des auf die beiderseitige Unterzeichnung folgenden Kalendermonats. Voraussetzung sind der Beschluss der Gesellschafterversammlung über diese Fassung und der Nachweis der Vertretung auf Seiten der GmbH. Bis zum Wirksamwerden gilt der Dienstvertrag vom 27. Februar 2023 fort. Bereits entstandene Vergütungs-, Erstattungs- und Urlaubsansprüche bleiben erhalten. Über ihren Umfang wird mit der Unterzeichnung keine Abrechnung vereinbart.",
        "1.3   Bei der Beschlussfassung der Gesellschaft über den eigenen Vertrag hat Vogt das Stimmverbot nach § 47 Abs. 4 Satz 2 GmbHG zu beachten. Die Niederschrift erfasst den vom Beschluss gebilligten Text, die berücksichtigten Stimmen und die vertretende Person. Vogt unterzeichnet diesen Vertrag ausschließlich im eigenen Namen.")
    abschnitt(doc, "2   Verantwortung und Ressort",
        "2.1   Vogt erstellt die Entwicklungsplanung und verantwortet die Zusammenarbeit mit Prüfzentren, die Überwachung der Projektmittel sowie das regulatorische Berichtswesen in seinem Ressort. Er entscheidet über technische Ausführung, interne Aufgabenverteilung und Verhandlungsvorbereitung innerhalb der genehmigten Zuständigkeiten. Für die GmbH bindende Erklärungen darf er erst nach den im Einzelfall erforderlichen Freigaben abgeben.",
        "2.2   Sorgfaltsmaßstab ist § 43 GmbHG. Die Einrichtung eines Ressorts lässt die Gesamtverantwortung für die Organisation der GmbH, erforderliche Überwachung, Risikofrüherkennung und zwingende Organpflichten unberührt. Ein erkennbarer Konflikt mit gesetzlichen Pflichten ist unverzüglich unter Bezeichnung von Frist und Handlungsbedarf den übrigen zuständigen Organen anzuzeigen.")
    seite(doc, "3   Weisungen, Zustimmung und Dokumentation")
    doc.add_paragraph("3.1   Es gelten die wirksam erteilten Weisungen der Gesellschafterversammlung. Die Geschäftsführung dokumentiert ihren Gegenstand, den Beschlusstag, den Geltungsbeginn und eine etwaige Befristung. Bei Zweifeln an Rechtmäßigkeit oder Zuständigkeit legt Vogt diese mit seinem Handlungsvorschlag dem zuständigen Organ vor. Gesetzlich gebotene Maßnahmen bleiben fristgerecht auszuführen.")
    doc.add_paragraph("3.2   Die Satzung in der am 9. März 2026 eingetragenen Fassung bindet die Änderung von Vogts Ressort und eine an ihn gerichtete Weisung zur unmittelbaren Unterbrechung einer bereits laufenden klinischen Studie an seine Zustimmung, solange er Geschäftsführer ist und mindestens 25 Prozent des Stammkapitals hält. Bei einer Lizenz der Patentfamilie NLM-4 an einen Vertragspartner mit Sitz außerhalb der Europäischen Union bedarf es der in Ziffer 6.2.9 bestimmten Mehrheit. Eine Erweiterung der Stimm- oder Zustimmungsrechte wird mit diesem Dienstvertrag nicht vereinbart.")
    doc.add_paragraph("3.3   Im genehmigten Ressortbudget darf Vogt Entwicklungsentscheidungen bis einschließlich 50.000 Euro im Einzelfall treffen. Besondere Beirats- und Gesellschaftervorbehalte sowie wirksame Einzelweisungen gehen auch bei kleineren Beträgen vor. Die Bestellakte weist Angebot, Gesamtwert, zuständiges Organ, Freigabezeitpunkt und spätere Unterzeichnung aus. Zusammengehörige Leistungspositionen sind gemeinsam anzusetzen.")
    doc.add_paragraph("3.4   Bei Investitionen und Anschaffungen über 50.000 Euro, der Einstellung, Beförderung oder Kündigung ab der Vergütungsgruppe Leitung sowie klinischen Studienverträgen über 100.000 Euro gelten die Tatbestände in Ziffer 7.3 der Satzung. Bei allgemeinen Vertragsgeschäften über 75.000 Euro sowie Patentgeschäften und Finanzierungen ist zusätzlich die Zuordnung nach Ziffern 4.5 und 6 der Satzung zu prüfen. Der Beirat erteilt Freigaben im Rahmen seiner Zuständigkeit. Eine Empfehlung einzelner Mitglieder bindet die Geschäftsführung nicht.")
    doc.add_paragraph("3.5   Für externe Beratungsleistungen ab 18.000 Euro netto je Auftrag gilt der Beschluss vom 19. März 2026. Die zuständige Gesellschafterversammlung muss vor der Beauftragung zustimmen. Das gilt auch für die ausgehandelte Übersetzungsleistung über 21.600 Euro, solange für diesen Auftrag kein gesonderter Beschluss vorliegt. Die Pflicht zum monatlichen Einkaufsbericht bis zum dritten Werktag und weitergehende Beiratszuständigkeiten bleiben bestehen.")
    seite(doc, "4   Arbeitsorganisation und Berichtswesen")
    doc.add_paragraph("4.1   Vogt widmet der Gesellschaft seine volle berufliche Arbeitskraft. Sein regelmäßiger Dienstort ist Erlangen. Er plant Ort und Zeit von Laborarbeit, Besprechungen und Reisen nach betrieblichen und klinischen Erfordernissen. Termine der Prüfzentren sowie notwendige Vertretung und Erreichbarkeit stimmt er im Kalender des Ressorts ab.")
    doc.add_paragraph("4.2   Aufgaben dürfen fachlich geeigneten Beschäftigten übertragen werden. Vogt bestimmt Arbeitsziel, Befugnisse und Berichtsweg für das delegierte Geschäft. Organentscheidungen und die Überwachung delegierter Aufgaben verbleiben bei ihm. Die Vertretung im Labor bewirkt keine Außenvertretungsmacht. Eine Einzelvollmacht für ein genau bezeichnetes Geschäft wird gesondert erteilt und im Vollmachtsverzeichnis geführt.")
    doc.add_paragraph("4.3   Monatlich erhalten die drei Beiratsmitglieder den Bericht gemäß Ziffer 7.2 der Satzung über Geschäftsverlauf, Entwicklung und finanzielle Lage. Dafür werden im Ressort freie und gebundene Mittel, voraussichtliche Abflüsse sowie Terminrisiken der Prüfzentren ausgewiesen. Der Empfängerkreis eines durch die Gesellschafterversammlung ausdrücklich angeforderten Berichts folgt dem jeweiligen Beschluss.")
    doc.add_paragraph("4.4   Erhebliche Preissteigerungen, Verzögerungen bei der Zulassung sowie Risiken für Zahlungsfähigkeit oder Produktsicherheit meldet Vogt unverzüglich über den vorgesehenen internen Weg. Die erste Meldung darf vorläufige Zahlen enthalten. Sie bezeichnet deren Quelle, den noch ungeklärten Punkt, die nötige Entscheidung und die Person, die den Sachstand nachführt.")
    abschnitt(doc, "5   Festvergütung und Auslagen",
        "5.1   Vogt erhält monatlich 12.000 Euro brutto, fällig am letzten Werktag des Monats. Damit sind die Geschäftsführertätigkeit einschließlich Reisezeiten und einer erforderlichen Tätigkeit außerhalb der üblichen Geschäftszeiten abgegolten. Die GmbH nimmt die rechtlich gebotenen Abzüge und Meldungen vor.",
        "5.2   Die Gesellschaft erstattet notwendige, dienstlich veranlasste Auslagen gegen Beleg oder nach den durch die Gesellschaft zugelassenen Reisekostenpauschalen. Privatanteile sind auszusondern. Die Abrechnung nennt Anlass, Reiseweg und Kostenträger. Eine vom Geschäftsführer persönlich eingegangene Bürgschaft wird hierdurch weder übernommen noch abgelöst.")
    seite(doc, "6   Variable Vergütung und Zielnachweis")
    doc.add_paragraph("6.1   Die variable Jahresvergütung beträgt maximal 40.000 Euro brutto. Für ein volles Kalenderjahr entfallen bis zu 12.000 Euro auf regulatorische Zulassung, bis zu 16.000 Euro auf die Gewinnung von Pilotkunden und bis zu 12.000 Euro auf den Abschluss einer Finanzierungsrunde. Teilerfolge, Nachweisdokument und Messstichtag legt der Beirat nach Anhörung Vogts für jede Kategorie im Zielblatt fest. Er beachtet dabei billiges Ermessen (§ 315 BGB). Eine rückwirkende Verschärfung der Ziele findet nicht statt.")
    doc.add_paragraph("6.2   Das Zielblatt bezeichnet für die Zulassung den konkreten Verfahrensschritt samt Eingangs- oder Bestätigungsvermerk, für Pilotkunden Anzahl und Mindestinhalt der abgeschlossenen Verträge sowie für eine Finanzierungsrunde den erforderlichen tatsächlichen Mittelzufluss. Unverbindliche Interessenbekundungen sind gesondert auszuweisen. Das Blatt wird Vogt vor Beginn des Zieljahres in Textform übermittelt.")
    doc.add_paragraph("6.3   Die Gesellschaft legt Vogt bis zum 31. März des Folgejahres eine nach Teilzielen aufgeschlüsselte Abrechnung und den Feststellungsbeschluss des Beirats vor. Einwände können unter Beifügung vorhandener Nachweise dem Beirat vorgelegt werden. Ein unstreitiger Teil wird spätestens mit dem Aprilgehalt ausgezahlt. Das Recht auf gerichtliche Überprüfung bleibt gewahrt. Eine verspätete oder unterbliebene Zielvorgabe führt nicht automatisch zum Wegfall des Anspruchs.")
    doc.add_paragraph("6.4   Im Kalenderjahr, in dem diese Neufassung wirksam wird, erfolgt die Bemessung für das gesamte Zieljahr nach dem bisherigen Vertrag und der hierfür festgelegten Zielordnung. Die neue Aufteilung gilt erstmals für das folgende volle Kalenderjahr. Bei unterjährigem Ausscheiden sind die nach dem zutreffenden Zielblatt erreichten Ziele zu prüfen. Zeitanteilig zu bewertende Ziele werden nach ihrer vereinbarten Messgröße abgerechnet.")
    abschnitt(doc, "7   Urlaub und Verhinderung",
        "7.1   Vogt erhält 30 bezahlte Arbeitstage je Kalenderjahr auf der Grundlage einer Fünftagewoche. Er stimmt die zeitliche Lage mit dem Beiratsvorsitzenden ab und hinterlegt die Erreichbarkeit der für dringende Aufgaben benannten Vertretung. Vorjahres- und Resturlaub werden im Übergabeblatt nach Entstehungsjahr bezeichnet. Zwingende gesetzliche Bestimmungen über Entstehung, Übertragung und Abgeltung bleiben unberührt.",
        "7.2   Bei unverschuldeter Verhinderung wird die feste Vergütung sechs Wochen fortgezahlt. Vogt unterrichtet die Gesellschaft über die voraussichtliche Dauer und dringend fällige Entscheidungen. Leistungen Dritter, insbesondere Krankengeld, werden angerechnet, soweit sie auf Beiträgen der Gesellschaft beruhen und denselben Vergütungsausfall betreffen.")
    seite(doc, "8   Interessen, Arbeitsergebnisse und Haftung")
    doc.add_paragraph("8.1   Entgeltliche und unentgeltliche berufliche Nebentätigkeiten bedürfen vor Aufnahme der Zustimmung der Gesellschafterversammlung in Textform. Vogt beschreibt Zeitumfang, Auftraggeber und mögliche Überschneidungen. Die Zustimmung kann aus sachlichem Grund für die Zukunft widerrufen werden. Während dieses Vertrags darf Vogt keine Geschäfte für ein Wettbewerbsunternehmen betreiben oder vermitteln. Das gesellschaftsrechtliche Wettbewerbsverbot bleibt daneben bestehen.")
    doc.add_paragraph("8.2   Vogt behandelt vertrauliche Geschäfts-, Patent- und Studiendaten während und nach Ende des Vertrags vertraulich. Rechtmäßige Meldungen an zuständige Stellen und gesetzliche Offenlegungspflichten bleiben zulässig. Bei Beendigung gibt er Unterlagen, Schlüssel und dienstliche Datenträger zurück. Gesetzliche Aufbewahrungspflichten und die gesicherte Dokumentation für den Geschäftsbetrieb werden gewahrt.")
    doc.add_paragraph("8.3   Dienstergebnisse und Erfindungen sind der GmbH unverzüglich so mitzuteilen, dass Erfinderbeiträge, Datenstand und etwaige Rechte Dritter nachvollzogen werden können. Übertragbare vermögensrechtliche Befugnisse an im Dienst geschaffenen Erfindungen überträgt Vogt auf die GmbH. An urheberrechtlich geschützten Ergebnissen räumt er der Gesellschaft die für Entwicklung, Zulassung und Vertrieb erforderlichen ausschließlichen, räumlich und zeitlich unbeschränkten Nutzungsrechte ein. Persönlichkeitsrechte und zwingende gesetzliche Vergütungsansprüche bleiben gewahrt.")
    doc.add_paragraph("8.4   Vor Einbringung eigener oder bereits belasteter Rechte bezeichnet Vogt diese in einer gesonderten Liste. Er unterstützt die GmbH bei Anmeldung und Verteidigung von Schutzrechten. Die Kosten trägt die Gesellschaft. Lizenzierungen an Dritte unterliegen den jeweils zuständigen Organen und Freigaberegeln.")
    doc.add_paragraph("8.5   Die GmbH hält auf eigene Kosten eine marktübliche D&O-Versicherung vor und legt Vogt auf Verlangen Deckungsbestätigung, Ausschlüsse und vereinbarte Nachmeldefrist vor. Drohende oder geltend gemachte Ansprüche meldet Vogt unverzüglich der GmbH, damit Deckungsfristen gewahrt werden können. Verhandlungen mit dem Versicherer ersetzen keine fristgerechte Anspruchsabwehr. Die gesetzliche Organhaftung und die persönliche Verpflichtung gegenüber der kreditgebenden Bank richten sich nach ihrer jeweiligen Grundlage.")
    seite(doc, "9   Laufzeit, Beendigung und Übergabe")
    doc.add_paragraph("9.1   Die Dienstzeit seit dem 1. März 2023 wird fortgeführt. Der Vertrag läuft auf unbestimmte Zeit. Er kann mit einer Frist von sechs Monaten zum Ende eines Kalenderhalbjahres ordentlich gekündigt werden, soweit keine längere zwingende Frist gilt. Das Recht zur außerordentlichen Kündigung aus wichtigem Grund bleibt unberührt.")
    doc.add_paragraph("9.2   Eine Abberufung ist als Organentscheidung gesondert zu protokollieren. Die Vertragsparteien vereinbaren für die Zukunft, dass zur Beendigung des Dienstvertrags eine gesonderte Kündigungserklärung zugehen muss. Die Gesellschaft benennt die zeichnungsberechtigte Person und hält den Zugang fest. Vergütungs- und Auskunftsansprüche bis zum Vertragsende sind anhand des Dienstvertrags abzurechnen.")
    doc.add_paragraph("9.3   Nach Zugang der Kündigung oder Abberufung kann die Gesellschaft Vogt unter Fortzahlung der vertragsgemäßen Vergütung freistellen. Die Erklärung bezeichnet Umfang, Beginn und Widerruflichkeit. Eine Anrechnung von Urlaub setzt insbesondere eine klare unwiderrufliche Freistellung im dafür bezeichneten Zeitraum voraus. Offene Projektentscheidungen, Unterlagen und Zugriffsrechte werden an die benannte Person übergeben.")
    abschnitt(doc, "10   Vertragspflege und Unterzeichnung",
        "10.1   Ändern sich Ressort, Zeichnungsbefugnis oder Freigabewege durch einen wirksamen Organbeschluss, vermerkt die Gesellschaft im Vertragsordner Zeitpunkt, Wortlaut und etwaigen Registervollzug. Sie prüft mit Vogt, welche Dienstpflichten vertraglich anzupassen sind. Die Parteien unterrichten die zuständigen Stellen, soweit eine Mitteilung erforderlich ist. Sie treffen in diesem Vertrag keine Vereinbarung über die sozialversicherungsrechtliche Einordnung der Tätigkeit oder eine Erledigung des laufenden Verfahrens.",
        "10.2   Änderungen des Dienstvertrags bedürfen der Textform, soweit das Gesetz keine andere Form vorschreibt. Der Vorrang einer Individualabrede bleibt gewahrt. Sollte eine einzelne Bestimmung unwirksam sein, gilt das Gesetz. Die Parteien prüfen, ob für die entstandene Lücke eine wirksame Regelung benötigt wird.")
    doc.add_paragraph("Zur Unterzeichnung nach Beschlussfassung vorgesehen")
    unterschriften = doc.add_paragraph()
    unterschriften.paragraph_format.tab_stops.add_tab_stop(Cm(8.9))
    unterschriften.paragraph_format.space_before = Pt(14)
    unterschriften.add_run("___________________________\t___________________________\nFür die Neuralis MedTech GmbH\tDr. Henrik Vogt persönlich\nDatum und Unterschrift\tDatum und Unterschrift")
    seite(doc, "Verhandlungsblatt der Gesellschaft · außerhalb des Vertrags")
    abschnitt(doc, "Welches Organ soll über den nächsten Auftrag entscheiden?",
        "Die Vertragsfassung setzt die im März eingetragene Satzung und den anschließenden Einkaufsbeschluss voraus. In der notariellen Variante vom April soll die Gesellschafterversammlung über Weisungen und verbindliche Freigaben nur mit Vogts persönlicher Zustimmung entscheiden. Der Beirat soll insoweit eine beratende Rolle haben. Dazu wären die Satzung, der Zuständigkeitskatalog und der Umgang mit dem bestehenden Märzbeschluss gesondert zu regeln.")
    abschnitt(doc, "Ersatztext für Ziffer 3.4 bei einem späteren Vollzug",
        "Formulierung zur Entscheidung nach dokumentierter Eintragung einer entsprechenden Satzungsfassung: „Für Geschäfte, die nach der jeweils wirksamen Satzung einer Zustimmung bedürfen, holt der Geschäftsführer die vorherige Entscheidung der Gesellschafterversammlung ein. Soweit die Satzung darüber hinaus seine persönliche Zustimmung verlangt, wird sie mit dem Beschluss dokumentiert. Der Beirat kann zur Vorbereitung Stellung nehmen.“",
        "Anhand des tatsächlich eingetragenen Wortlauts prüfen, ob die Zuständigkeit für Investitionen, Leitungspersonal und Studienverträge vollständig gewechselt hat. Erst dann das passende Datum und den endgültigen Text für einen Vertragsnachtrag bestimmen. Eine erst für Anteilsverkäufe oder bestimmte Lizenzen vereinbarte Zustimmung trägt diesen Ersatztext nicht.")
    abschnitt(doc, "Welche wirtschaftlichen Punkte sind offen?",
        "Für die neue Bonusverteilung ist ein Beschluss über den Vertrag vorgesehen. Die Höhe der drei Teilbeträge ist Verhandlungsvorschlag. Der Beirat könnte für die Pilotkunden einen unterschriebenen Vertrag mit Mindestvolumen verlangen oder den ersten Zahlungseingang als Meilenstein vorsehen. Die Beteiligten müssen Kriterien, Verantwortlichkeit für externe Verzögerungen und jährlichen Nachweis miteinander festlegen.",
        "Bei den 30 Urlaubstagen verbleibt es im Vertragstext. Vor einer abweichenden Abrede sind anwendbares zwingendes Urlaubsrecht und bereits erworbene Ansprüche zu klären. Für das Ausscheiden ist zu entscheiden, ob der vorgeschlagene Zugang einer gesonderten Kündigung gewollt ist. Offene Abrechnungspunkte aus der Zeit seit März 2023 erhalten ein eigenes Übergabeblatt.")
    doc.add_paragraph("Bearbeitungsstand 17. April 2026 · Gesellschaftsseite · Gegenzeichnung, Vertragsbeschluss und etwaiger weiterer Satzungsvollzug offen.")
    return doc


def build(out, readings):
    dokumente = [
        (BASIS, "A16_Beiratsordnung_2023", beiratsordnung, datetime(2023, 3, 6)),
        (BASIS, "A17_Anstellungsvertrag_Arbeitsvorlage_Bestand", altvertrag, datetime(2023, 7, 21)),
        (BASIS, "A18_Satzung_Arbeitsvorlage_2023", altsatzung, datetime(2023, 7, 21)),
        (GESTALTUNG, "G11_Geschaeftsfuehreranstellungsvertrag_Neufassung_Entwurf", neuentwurf, datetime(2026, 4, 17)),
    ]
    with TemporaryDirectory(prefix="neuralis-vertragswerk-") as temporary:
        files = []
        for phase, name, machen, datum in dokumente:
            pfad = Path(temporary) / (name + ".docx")
            machen().save(pfad)
            stable_office(pfad, moment=datum)
            files.append(pfad)
        druck = render_office_batch(files)
        for (phase, _, _, _), pfad in zip(dokumente, files, strict=True):
            if pfad not in druck:
                raise RuntimeError("Für die Druckfassungen wird LibreOffice benötigt.")
            ziel = out / phase
            lesemappe = readings / ("gestaltung" if phase == GESTALTUNG else phase)
            pages = PdfReader(BytesIO(druck[pfad])).pages
            for page in pages:
                if not all("TimesNewRoman" in f.get_object()["/BaseFont"] for f in page["/Resources"]["/Font"].get_object().values()):
                    raise RuntimeError("Für den Drucksatz wird Times New Roman benötigt. FONTCONFIG_FILE prüfen.")
            ziel.mkdir(parents=True, exist_ok=True)
            lesemappe.mkdir(parents=True, exist_ok=True)
            (ziel / pfad.name).write_bytes(pfad.read_bytes())
            (lesemappe / pfad.with_suffix(".pdf").name).write_bytes(druck[pfad])
            print(f"{pfad.stem}: {len(pages)} Seiten")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=CASE)
    parser.add_argument("--lesefassungen", type=Path, default=HERE / "lesefassungen")
    args = parser.parse_args()
    build(args.out, args.lesefassungen)
