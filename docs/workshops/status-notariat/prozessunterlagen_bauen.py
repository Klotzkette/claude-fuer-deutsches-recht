"""Erstellt die Prozessunterlagen der Neuralis-Gestaltungsakte und ihre Lesefassungen.

Die Druckausgabe verwendet LibreOffice mit installierter Times New Roman.
Unter Linux kann FONTCONFIG_FILE auf eine Konfiguration für lizenzierte lokale
Schriftdateien verweisen.
"""

import argparse
import sys
from io import BytesIO
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from docx import Document
from pypdf import PdfReader
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from grundakte_bauen import CASE, HERE, ROOT, bescheid_drucken, font_setup, stable_office

sys.path.insert(0, str(ROOT / "scripts"))
from testakte_office_pdf import render_office_batch

PHASE = "03_Sozialgerichtliches_Verfahren"
P00 = "P00_Ergaenzende_Widerspruchsbegruendung"
P01 = "P01_Widerspruchsbescheid"
P02 = "P02_Klage_Entwurf"
P03 = "P03_Klageerwiderung_DRV_Entwurf"
REF = "C 25/8146-NM"
COURT = "Sozialgericht Nürnberg\nWeintraubengasse 1\n90403 Nürnberg"
DRV = "Deutsche Rentenversicherung Bund"
COMPANY = "Neuralis MedTech GmbH"
COUNSEL = "Kanzlei Rehbogen und Kollegen"


def letter(brand, desk, author, reference, label, color):
    doc = Document()
    doc.core_properties.author = author
    doc.core_properties.title = label
    doc.core_properties.subject = "Fiktive Verfahrensakte · Dr. Henrik Vogt"
    doc.core_properties.comments = ""
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.right_margin = Cm(2.45), Cm(2.3)
    section.top_margin, section.bottom_margin = Cm(3), Cm(2.2)
    section.header_distance, section.footer_distance = Cm(0.9), Cm(1)
    for name, size, before, after in [
        ("Normal", 11, 0, 9),
        ("Title", 22, 9, 9),
        ("Heading 1", 16, 9, 9),
        ("Heading 2", 12, 8, 7),
    ]:
        style = doc.styles[name]
        style.font.name, style.font.size = "Times New Roman", Pt(size)
        style.font.bold = name != "Normal"
        style.font.color.rgb = RGBColor.from_string("222A32" if name == "Normal" else color)
        style.paragraph_format.space_before, style.paragraph_format.space_after = Pt(before), Pt(after)
        style.paragraph_format.line_spacing = 1.28
        font_attrs = style.element.get_or_add_rPr().rFonts
        for key in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            font_attrs.attrib.pop(qn("w:" + key), None)
    head = section.header.paragraphs[0]
    head.paragraph_format.space_after = Pt(2)
    for line, size in [(brand, 16), (desk, 9)]:
        run = head.add_run(line if line == brand else "\n" + line)
        run.bold = True
        run.font.name, run.font.size = "Times New Roman", Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)
    border = OxmlElement("w:pBdr")
    rule = OxmlElement("w:bottom")
    for key, value in [("val", "single"), ("sz", "12"), ("space", "5"), ("color", color)]:
        rule.set(qn("w:" + key), value)
    border.append(rule)
    head._p.get_or_add_pPr().append(border)
    foot = section.footer.paragraphs[0]
    run = foot.add_run(f"{reference}    ·    {label}    |    Seite ")
    run.font.name, run.font.size = "Times New Roman", Pt(9)
    run.font.color.rgb = RGBColor.from_string(color)
    page = OxmlElement("w:fldSimple")
    page.set(qn("w:instr"), "PAGE")
    foot._p.append(page)
    return doc


def section(doc, heading, *paragraphs):
    doc.add_heading(heading, 2)
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)


def next_page(doc, title):
    doc.add_page_break()
    doc.add_heading(title, 1)


def objection():
    doc = letter(COMPANY, "Geschäftsleitung  /  Erlangen", "Dr. Henrik Vogt", REF, "Widerspruchsbegründung", "145C5D")
    doc.add_paragraph(f"{DRV}\nClearingstelle · Widerspruchsverfahren\n10704 Berlin")
    doc.add_paragraph("Erlangen, 24. April 2026   ·   Ihr Schreiben vom 20. Februar 2026")
    doc.add_heading("Ergänzung zu beiden Widersprüchen", 0)
    doc.add_paragraph("Sehr geehrte Damen und Herren,")
    doc.add_paragraph("ich begründe die beiden bei Ihnen am 18. Februar eingegangenen Widersprüche. Als Geschäftsführer mit Einzelvertretungsbefugnis halte ich den Widerspruch der Neuralis MedTech GmbH aufrecht. In eigener Sache halte ich meinen persönlichen Widerspruch aufrecht. Wir beantragen jeweils, den Bescheid vom 9. Februar 2026 aufzuheben und meine Geschäftsführertätigkeit ab 1. März 2023 als selbständig festzustellen. Bitte bescheiden Sie beide Beteiligte und übersenden Sie jedem eine Ausfertigung.")
    section(doc, "1   Welche Verantwortung bei mir liegt",
            "Als Ingenieur habe ich das Prüfverfahren für den Klimaschrank mit dem Anbieter besprochen. Am Ende stand meine Unterschrift unter dem Auftrag über 62.400 Euro netto. Der Beirat entschied vorher mit 2 zu 1 Stimmen über das Geld. Er hat weder das Gerät ausgewählt noch die Messanforderungen ausgehandelt. Im Entwicklungsressort kann ich bis 50.000 Euro eigene Entscheidungen treffen. Meine Kliniktermine und die Vertretung bei Abwesenheit koordiniere ich selbst. Bitte würdigen Sie A03 Ziffer 5.1, A05 bis A07, A10 und die Bestätigung A11 zusammen.",
            "Von der Festvergütung von 12.000 Euro monatlich kann ich eine Inanspruchnahme aus meiner Bürgschaft bis 400.000 Euro kaum auffangen. Schon beim privaten Kreditgespräch musste ich die Sicherheit offenlegen. Ich behaupte keine Zahlung aus der Bürgschaft. Die Bank bestätigt für das erste Halbjahr 2023 den Schuldendienst durch die GmbH. Auch die Reisekosten von 76,40 Euro wurden mir erstattet (A09, A12, A13).")
    next_page(doc, "2   Was ich in der Versammlung durchsetzen kann")
    section(doc, "2.1   Anfang März 2023 und die spätere Budgetabstimmung",
            "Der Dienstvertrag begann am 1. März. Die im Verfahren verwendete Neufassung wurde erst am 6. März 2023 eingetragen. Das Hausarchiv konnte den Wortlaut ihrer Vorgängerin nicht zuordnen (A15). Ich kann daher für die ersten fünf Tage keine eigene Vetoklausel vorlegen. Bitte ziehen Sie den historischen Registerordner des Amtsgerichts Fürth, HRB 18442, einschließlich der damals maßgeblichen Fassung und der damaligen Liste bei. Der Vergütungslauf gibt keine Auskunft über die damaligen Beschlussregeln.",
            "Das Protokoll vom 18. Juli 2023 (A14) zeigt beide Seiten meines Stimmrechts. Die übrigen Gesellschafter wollten ein Jahresbudget von 310.000 Euro. Meine Gegenstimme hielt den Beschluss auf. Die vier Wochenberichte wurden gleichwohl beschlossen. Der Fonds stimmte dafür, Frau Dr. Seidl enthielt sich. Für die Geschäftsführung macht es wirtschaftlich einen erheblichen Unterschied, ob ich das Budget sperren kann. Ich weiß aber, dass ich gegen die Berichte kein persönliches Veto einlegen konnte.")
    section(doc, "2.2   Bitte die eingetragene Märzfassung gesondert würdigen",
            "Am 24. Februar 2026 haben alle Gesellschafter der Änderung zugestimmt. Die Anmeldung vom 26. Februar und die Eintragung vom 9. März sind zwei unterschiedliche Vorgänge (B07 bis B10). Eine Änderung meines Ressorts oder eine an mich gerichtete Weisung zur unmittelbaren Unterbrechung einer laufenden Studie setzt jetzt meine Zustimmung voraus. Für eine Lizenz der Patentfamilie NLM-4 an Vertragspartner außerhalb der EU sind 90 Prozent erforderlich. In unserem Unternehmen betrifft das zentrale Entscheidungen.",
            "Dennoch ist die Bestellung E-2603-11 liegen geblieben. Am 19. März stimmten 68.000 gegen meine 32.000 Stimmen für einen Monatsbericht und einen Freigabevorbehalt. Der Übersetzungsauftrag über 21.600 Euro für zwei Prüfzentren überschritt die neue Schwelle von 18.000 Euro netto. Beide Studien liefen weiter. Zu klären ist für uns, wie weit die geschützte Ressortleitung bei solchen Verzögerungen tatsächlich trägt (B11 bis B13).")
    next_page(doc, "3   Unterlagen und getrennte Erklärungen")
    section(doc, "3.1   Stand der Verhandlungen",
            "Im April lagen mehrere Alternativen auf dem Tisch. Ein Vertrag über die Abstimmung ist nicht geschlossen. Die Gesellschafter haben weder ein allgemeines Zustimmungsrecht beschlossen noch Geschäftsanteile übertragen oder neue Anteile ausgegeben. Gegenwärtig halte ich weiterhin 32.000 von 100.000 Stimmen. Ich berufe mich für die Vergangenheit allein auf die damals geltenden Rechte. Die Beratung im April hat mich veranlasst, die Grenzen des Märzbeschlusses am konkreten Einkauf darzulegen.")
    section(doc, "3.2   Zur Sachverhaltsermittlung",
            "Anbei Kopien der notariellen Niederschrift, der bescheinigten Satzung, der Anmeldung und der Eintragungsmitteilung (B07 bis B10) sowie das Märzprotokoll und die beiden E-Mails zum Übersetzungsauftrag (B11 bis B13). Für die Beschlusslage bis 5. März 2023 verweisen wir auf die schon vorgelegte Archivkorrespondenz A15. Frau Benkert kann die Herkunft des Vorgangs erläutern. Sollten Sie weitere Belege benötigen, bitten wir um eine konkrete Bezeichnung.")
    doc.add_paragraph("Mit freundlichen Grüßen")
    doc.add_paragraph("gez. Dr. Henrik Vogt\nfür die Neuralis MedTech GmbH, als einzelvertretungsberechtigter Geschäftsführer\nHenkestraße 91 · 91054 Erlangen")
    doc.add_paragraph("gez. Dr. Henrik Vogt\nin eigener Sache\nSchuhstraße 12 · 91052 Erlangen")
    return doc


def decision(path):
    pages = [[
        "Sehr geehrter Herr Dr. Vogt,",
        "der Widerspruchsausschuss der Deutschen Rentenversicherung Bund hat am 21. Mai 2026 über Ihren eigenen Widerspruch und den Widerspruch der von Ihnen vertretenen Neuralis MedTech GmbH entschieden.",
        "#1 Entscheidung",
        "!1.1   Ihr Widerspruch und der Widerspruch der Neuralis MedTech GmbH gegen den Bescheid vom 9. Februar 2026 über den Erwerbsstatus werden zurückgewiesen.",
        "1.2   Notwendige Aufwendungen der Widerspruchsführer im Vorverfahren werden nicht erstattet.",
        "#2 Antrag und Verfahrensgang",
        "Die Widerspruchsführer beantragten am 15. Dezember 2025 gemeinsam die Feststellung des Erwerbsstatus für Vogts Tätigkeit als Geschäftsführer. Auf die Anhörung vom 16. Januar 2026 antworteten sie am 29. Januar. Die Clearingstelle stellte am 9. Februar für die seit 1. März 2023 ausgeübte Tätigkeit eine Beschäftigung fest. Beide Beteiligte erhielten ihre Ausfertigung am 11. Februar.",
        "Die beiden Widersprüche gingen am 18. Februar ein. Der Eingang wurde am 20. Februar bestätigt. Am 24. April begründete der Geschäftsführer beide Rechtsbehelfe, einmal für die Gesellschaft und einmal in eigener Sache. Der Ausschuss behandelt die zulässigen Widersprüche gemeinsam. Jeder Beteiligte erhält eine eigene Ausfertigung."
    ], [
        "#3 Gründe",
        "#3.1 Einwendungen der Widerspruchsführer",
        "Die Widerspruchsführer sehen den wirtschaftlichen Schwerpunkt des Unternehmens in Vogts Ressort. Seine Kontakte zu den Kliniken, die Auswahl der Prüfgeräte und seine persönliche Haftung für einen Investitionskredit belegten seine unternehmerische Stellung. Bei Jahresbudget und Patenten könne er seine Zustimmung verweigern. Durch die Satzungsänderung im März 2026 seien außerdem die Leitung seines Ressorts und laufende Studien gegen Eingriffe gesichert. Sie verlangen eine zeitlich getrennte Prüfung und benennen das Amtsgericht Fürth als Quelle der früheren Urkunde.",
        "#3.2 Tätigkeit vom 1. bis 5. März 2023",
        "Der Anstellungsvertrag vom 27. Februar band Vogt an die Beschlüsse der Gesellschaft. Er sah persönliche Dienstleistung im Entwicklungsressort, einen festen Monatsbezug, bezahlten Urlaub und die Fortzahlung im Krankheitsfall vor. Das Lohnjournal erfasst ihn für März. Die Anteilskartei führt die Inhaber und Nennbeträge seit 2021. Mit ihr lässt sich nicht feststellen, ob ein früheres persönliches Sonderrecht oder eine andere Mehrheit vorgesehen war.",
        "Der im Juli 2023 dokumentierte Versuch, eine Vorfassung im Hausarchiv zuzuordnen, und der Vortrag vom 24. April erbringen den Wortlaut für den Zeitraum vor der Eintragung vom 6. März nicht. Auf den später eingetragenen Satzungstext stützt der Ausschuss seine Beurteilung dieser fünf Tage nicht.",
        "Der Ausschuss hält den Anstellungsvertrag, den darin vorausgesetzten Bindungswillen, die Festvergütung und die bereits unveränderten Nennbeträge für hinreichend, um Beschäftigung seit Tätigkeitsbeginn festzustellen. Ein konkretes früheres Vetorecht wurde nicht vorgetragen. Von der angeregten Beiziehung des früheren Wortlauts beim Registergericht hat er deshalb abgesehen. Damit bleibt die damals geltende gesellschaftsrechtliche Stimmregel nach Aktenlage offen.",
        "#3.3 Gesellschaftsrechtlicher Maßstab",
        "Entscheidend ist, ob der Geschäftsführer eine ihm unerwünschte Weisung auch im Konfliktfall aus einem eigenen, rechtlich gesicherten Einfluss auf die Gesellschaft verhindern kann. Die fachliche Unentbehrlichkeit ist ein gewichtiges tatsächliches Merkmal. Eine auf einzelne Geschäfte beschränkte Sperre bietet ihrerseits noch keine umfassende Rechtsmacht (BSG, Urteil vom 1. Februar 2022, B 12 KR 37/19 R, Rn. 13–18)."
    ], [
        "#3.4 6. März 2023 bis 8. März 2026",
        "Die Gesellschafterversammlung kann der Geschäftsführung nach Ziffer 4.3 der Satzung Weisungen erteilen. Bei einer gewöhnlichen Weisung zählt die einfache Mehrheit der abgegebenen Stimmen. Der Fonds konnte bei vollständiger Stimmabgabe mit 51.000 von 100.000 Stimmen eine Weisung gegen Vogt beschließen. Durch Fernbleiben kann Vogt die erste Versammlung beschlussunfähig machen. Eine zweite Versammlung kann unter den Voraussetzungen der Ziffer 5.3 über dieselbe Tagesordnung ohne Mindestpräsenz entscheiden.",
        "Am 18. Juli 2023 scheiterte die Erhöhung des Jahresbudgets auf 310.000 Euro an Vogts Gegenstimme. 68.000 Ja-Stimmen genügten für den mit 75 Prozent beschlussbedürftigen Budgetansatz nicht. Für die gesonderte Berichtspflicht reichten 51.000 Ja-Stimmen gegen 32.000 Nein-Stimmen bei 17.000 Enthaltungen. Diese beiden Beschlüsse betrafen dieselbe Entwicklungsarbeit. Welche Mehrheit galt, hing jeweils vom Gegenstand ab.",
        "Der Klimaschrank war Vogts technische Wahl. Er verhandelte mit der Lieferantin und unterzeichnete für die GmbH. Den Kapitaleinsatz von 62.400 Euro netto gab der dreiköpfige Beirat zuvor mit zwei gegen eine Stimme frei. Nach seiner Geschäftsordnung vom 6. März und nach der Niederschrift zur Sitzung vom 23. Juni besaß Vogt als berichtender Geschäftsführer keine eigene Stimme im Beirat. An der Außenvertretungsbefugnis änderte der Freigabevorbehalt nichts.",
        "Der Ausschuss berücksichtigt die Bürgschaft bis 400.000 Euro und ihre Bedeutung für Vogts privaten Kreditrahmen, obwohl die Bank bis 30. Juni 2023 keine Zahlung von ihm verlangte. Der Festbezug von 12.000 Euro monatlich fängt das persönliche Risiko nicht auf. Umgekehrt gibt die Bürgschaft kein Recht, der Gesellschaft Anweisungen zu untersagen. Der vertragliche Jahresurlaub, die Fortzahlung bei Krankheit und die Erstattung der Dienstreise sprechen bei aller fachlichen Selbständigkeit für die Eingliederung.",
        "#3.5 Seit 9. März 2026",
        "Die am 24. Februar beurkundete Änderung wurde am 26. Februar angemeldet und am 9. März eingetragen (§ 54 Abs. 3 GmbHG). Der Ausschuss berücksichtigt die neue Kompetenzverteilung für die fortdauernde Tätigkeit ab der Eintragung. Sie hebt die Beurteilung der Zeit davor nicht auf."
    ], [
        "#3.6 Reichweite der seit 9. März geltenden Schutzrechte",
        "Bestimmte Drittstaatenlizenzen für die Patentfamilie NLM-4 bedürfen nun einer Mehrheit von 90 Prozent. Bei seiner Beteiligung und voller Stimmabgabe kann Vogt sie blockieren. Seine persönliche Zustimmung ist unter den satzungsmäßigen Beteiligungs- und Amtsvoraussetzungen für eine Änderung des zugewiesenen Ressorts und für eine Weisung erforderlich, die eine laufende klinische Studie unmittelbar unterbricht. Für die sonstige laufende Geschäftsführung besteht die bisherige Weisungsmacht fort.",
        "Die Einkaufsweisung vom 19. März verlangte eine Einzelfreigabe für externe Beratungsleistungen ab 18.000 Euro netto. Vogt konnte seine fachliche Entscheidung für eine Übersetzung im Wert von 21.600 Euro vortragen. Fonds und Seidl stimmten mit 68.000 Stimmen dafür, Vogt mit 32.000 dagegen. Der Auftrag blieb im Einkauf liegen. Beide Studien liefen nach seinen Angaben weiter. Dass der neue Freigabeweg Aufwand verursacht, macht die Weisung weder zur Änderung seines Ressorts noch zur unmittelbaren Studienunterbrechung.",
        "In ihrer ergänzenden Begründung sehen die Beteiligten die Verhandlungen im April selbst als offen an. Ein allgemeines satzungsmäßiges Zustimmungsrecht sowie ein wirksamer Anteils- oder Kapitalerwerb sind bis heute nicht nachgewiesen. Die bloße Aussicht auf eine veränderte Machtverteilung verändert die gegenwärtige Stellung mit 32 Prozent nicht.",
        "#4 Umfang und Kosten",
        "Festgestellt bleibt eine Beschäftigung im Sinne von § 7 Abs. 1 und § 7a Abs. 2 SGB IV. Über die Versicherungspflicht in einzelnen Zweigen, Beitragsbeträge, Säumniszuschläge oder einen Zahlungstermin ist hier nicht entschieden. Widerspruch und Klage gegen die Feststellung haben nach § 7a Abs. 6 Satz 1 SGB IV aufschiebende Wirkung. Die Kostenentscheidung folgt aus § 63 Abs. 1 SGB X.",
        "#5 Rechtsbehelfsbelehrung",
        "Jeder Widerspruchsführer kann innerhalb eines Monats nach Bekanntgabe dieses Widerspruchsbescheids beim Sozialgericht Nürnberg, Weintraubengasse 1, 90403 Nürnberg, Klage gegen den Bescheid vom 9. Februar 2026 in Gestalt dieses Widerspruchsbescheids erheben. Die Klage kann schriftlich, als elektronisches Dokument nach § 65a SGG oder zur Niederschrift des Urkundsbeamten der Geschäftsstelle erhoben werden. Für Rechtsanwälte, Behörden und andere nach § 65d SGG Verpflichtete gilt die elektronische Übermittlung nach Maßgabe dieser Vorschrift.",
        "Für den Widerspruchsausschuss\nM. Friedrich · Vorsitz"
    ], [
        "#Rücklauf der beiden Zustellungsurkunden",
        "Vermerk zur Behördenausfertigung vom 26. Mai 2026. Die folgenden Angaben sind den zurückgelaufenen Zustellungsurkunden zum Widerspruchsbescheid vom 21. Mai 2026 entnommen. Der Rücklauf wurde nach der Zustellung zur Akte genommen. Er gehörte nicht zu den versandten Ausfertigungen.",
        "#1 Persönliche Ausfertigung für Herrn Dr. Vogt",
        "!Zustellungsurkunde ZU-NM-0521-01  ·  22. Mai 2026  ·  07:56 Uhr",
        "Adressat und Empfangsperson: Dr. Henrik Vogt, Schuhstraße 12, 91052 Erlangen. Laut Urkunde übergab die Zustellerin das persönlich adressierte Schriftstück am Freitag, 22. Mai 2026, an der Wohnung dem Adressaten. Sie vermerkte den Tag der Zustellung auf dem Umschlag. Im Versandverzeichnis ist die Sendung dem eigenen Widerspruch von Herrn Dr. Vogt zugeordnet.",
        "Auszug aus der zurückgelangten Urkunde: L. Merz, Zustellbezirk Erlangen.",
        "#2 Ausfertigung für die Gesellschaft",
        "!Zustellungsurkunde ZU-NM-0521-02  ·  22. Mai 2026  ·  10:18 Uhr",
        "Adressatin: Neuralis MedTech GmbH, Henkestraße 91, 91054 Erlangen. Empfangsperson: Dr. Henrik Vogt, gesetzlicher Vertreter der Gesellschaft. Die persönliche Übergabe erfolgte am selben Freitag in den Geschäftsräumen. Der Umschlag trägt den Zustellungsvermerk vom 22. Mai. Im Versandverzeichnis ist diese zweite Sendung dem Widerspruch der Gesellschaft zugeordnet.",
        "Auszug aus der zurückgelangten Urkunde: L. Merz, Zustellbezirk Erlangen.",
        "Zuordnung am 26. Mai 2026 geprüft\nR. Brandel · Clearingstelle"
    ]]
    bescheid_drucken(path, title="Widerspruchsbescheid", date="21.05.2026",
                     desk="Widerspruchsausschuss · Statusfeststellung", reference=REF,
                     dispatch="Zustellung gegen Zustellungsurkunde",
                     copies="Zweite Ausfertigung an die Neuralis MedTech GmbH, Henkestraße 91, 91054 Erlangen.",
                     pages=pages, return_page=True)


def complaint():
    doc = letter(COUNSEL, "Gesellschaftsrecht und Sozialrecht  /  Rathausplatz 4 · 91054 Erlangen",
                 "Dr. Fabian Rehbogen", "Vogt · G 41/26", "Klage · Entwurf", "6D3D44")
    doc.add_paragraph(COURT)
    doc.add_paragraph("Erlangen, 12. Juni 2026   ·   Entwurf zur Mandantenfreigabe")
    doc.add_heading("Klage wegen Feststellung des Erwerbsstatus", 0)
    doc.add_paragraph("Dr. Henrik Vogt, Schuhstraße 12, 91052 Erlangen, Kläger,\nProzessbevollmächtigter: Rechtsanwalt Dr. Fabian Rehbogen, Rathausplatz 4, 91054 Erlangen,")
    doc.add_paragraph("gegen die Deutsche Rentenversicherung Bund, vertreten durch das Direktorium, 10704 Berlin, Beklagte, Verwaltungsaktenzeichen C 25/8146-NM.")
    section(doc, "1   Anträge",
            "Namens des Klägers beantrage ich, den Bescheid vom 9. Februar 2026 in Gestalt des Widerspruchsbescheids vom 21. Mai 2026 aufzuheben und festzustellen, dass der Kläger seine Tätigkeit als Geschäftsführer der Neuralis MedTech GmbH aufgrund des Anstellungsvertrags vom 27. Februar 2023 seit dem 1. März 2023 im Rahmen einer selbständigen Tätigkeit ausübt.",
            "Hilfsweise beantrage ich, die Beschäftigungsfeststellung für den Zeitraum vom 1. bis 5. März 2023 aufzuheben. Für diesen Abschnitt fehlt eine tragfähige Feststellung zur damaligen gesellschaftsrechtlichen Weisungsmacht.",
            "Ich rege die notwendige Beiladung der Neuralis MedTech GmbH, Henkestraße 91, 91054 Erlangen, nach § 75 Abs. 2 Alt. 1 SGG an. Der Kläger klagt allein. Ich vertrete die Gesellschaft nicht. Sie war selbst Widerspruchsführerin. Der Erwerbsstatus in demselben Vertragsverhältnis kann gegenüber beiden Seiten nur einheitlich beurteilt werden.")
    next_page(doc, "2   Gegenstand und Beweislücke bei Tätigkeitsbeginn")
    section(doc, "2.1   Verfahrensstand",
            "Der Antrag vom 15. Dezember 2025 betrifft die Leitung des Entwicklungsressorts für die GmbH. Beide Adressaten widersprachen dem am 11. Februar 2026 zugestellten Bescheid am 18. Februar. Die Beklagte bestätigte den Eingang am 20. Februar und wies beide Widersprüche am 21. Mai zurück. Der Kläger erhielt seine persönliche Ausfertigung am 22. Mai 2026. Die zweite Zustellung an die GmbH am selben Tag ist gesondert belegt (P01, Rücklauf). Nach §§ 64, 87 SGG endet die reguläre Klagefrist mit Ablauf des Montags, 22. Juni 2026. Die Rechtzeitigkeit hängt vom tatsächlichen Eingang bei Gericht ab.",
            "Die Klage verbindet Anfechtung und Statusfeststellung (§§ 54 Abs. 1, 55 Abs. 3, 95 SGG). Die örtliche Zuständigkeit folgt aus dem Sitz der Auftraggeberin in Erlangen (§ 57 Abs. 7 SGG). Gegenstand ist allein diese Tätigkeit. Eine bestimmte Beitragsforderung oder die Versicherungspflicht in einzelnen Zweigen steht nicht zur Entscheidung.")
    section(doc, "2.2   Die ersten fünf Tage bedürfen eigener Feststellungen",
            "Der Kläger bestreitet den Tätigkeitsbeginn am 1. März 2023 nicht. A03 und das Lohnjournal A08 belegen die vertragliche Bindung und den Festbezug. A04 dokumentiert Beteiligungen. Ob eine ältere Satzung persönliche Zustimmungsrechte, andere Mehrheiten oder eine andere Verteilung der Stimmen vorsah, beantworten die Unterlagen nicht. Die Neufassung vom 24. Februar 2023 wurde erst am 6. März eingetragen. Mit ihr kann die Rechtsmacht am 1. März nicht bewiesen werden (§ 54 Abs. 3 GmbHG).",
            "Bereits die ergebnislose Suche im Hausarchiv ist dokumentiert (A15). Der Kläger regte die Registerermittlung im Widerspruch an (P00). Wir regen nach § 103 SGG an, den historischen Registerordner beim Amtsgericht Fürth, HRB 18442, mit der am 1. März geltenden Satzung, damaliger Gesellschafterliste und Eintragungsdaten beizuziehen. Die Beklagte stützte ihre Entscheidung auch nach diesem Hinweis auf Indizien. Aus der Lücke folgt für den Kläger ebenso wenig der positive Nachweis eines früheren Vetos.")
    next_page(doc, "3   Was die Gesellschaft ohne Vogt entscheiden konnte")
    section(doc, "3.1   6. März 2023 bis 8. März 2026",
            "Bei 32.000 Stimmen konnte der Kläger in einer voll vertretenen Versammlung eine Mehrheit von 75 Prozent vereiteln. Genau das geschah am 18. Juli 2023 beim Jahresbudget von 310.000 Euro. Dieser Vorgang ist für sein Unternehmerrisiko bedeutsamer als ein bloßes Recht, vor einer Ausgabe angehört zu werden. Für vier Wochenberichte genügten am selben Tag dagegen die 51.000 Ja-Stimmen des Fonds. Seidl enthielt sich mit 17.000 Stimmen, Vogt stimmte mit 32.000 dagegen (A14). Der Kläger beansprucht kein allgemeines Veto aus diesem Protokoll.",
            "Seine Einzelvertretungsmacht war im Außenverhältnis real. Das Gerät für 62.400 Euro wurde nach seinem fachlichen Konzept beschafft. Die Freigabe durch den Beirat erging ohne seine Stimme, sein Auftrag erst danach (A05, A06, A07, A11). Die GmbH gab ihm im Anstellungsvertrag bis 50.000 Euro für Entwicklungsentscheidungen. Hatte der Beirat unterhalb dieser Grenze tatsächlich in seine Entscheidungen eingegriffen? Hierzu möge der Kläger persönlich angehört werden. Die Antwort erklärt den Umfang seines Einsatzes, sie ersetzt die Prüfung der gesellschaftsrechtlichen Grenzen nicht.",
            "Das wirtschaftliche Risiko hat eine konkrete private Seite. Die Bürgschaft bis 400.000 Euro belastete seine Anfrage wegen einer Krediterhöhung für den Dachausbau. Einer fälligen Inanspruchnahme bedurfte es für diese Belastung nicht. Wir legen A09 und A13 vor. Neben dem Festbetrag bestand eine meilensteinabhängige Vergütung von bis zu 40.000 Euro jährlich. Die Gesellschaft trug die Reisekosten und bezahlte Urlaub. Der Kläger beantragt, den verbleibenden eigenen Kapitaleinsatz und die von ihm getragenen fachlichen Risiken in die Gesamtwürdigung einzubeziehen.")
    section(doc, "3.2   Der Maßstab der höchstrichterlichen Rechtsprechung",
            "Das BSG verlangt für einen Minderheitsgesellschafter eine in der Satzung verankerte, umfassende Macht zur Abwehr fremder Geschäftsführungsweisungen (Urteil vom 1. Februar 2022, B 12 KR 37/19 R, Rn. 13–18). Praktische Rücksichtnahme auf den Gründer genügt nicht. Der Kläger macht geltend, dass seine Rechte am Kern der Wertschöpfung und ihre konkrete Ausübung ein stärkeres Gewicht verdienen, als die Beklagte ihnen gegeben hat. Die durchsetzbare laufende Berichtspflicht ist das gewichtigste Gegenindiz.")
    next_page(doc, "4   Tragweite der eingetragenen Märzänderung")
    section(doc, "4.1   Ab 9. März 2026",
            "Für den Zeitraum nach der Eintragung beruft sich der Kläger auf die Verbindung von Ziffer 6.2.9 und 6.5 mit seinem Tätigkeitsprofil. Er blieb Geschäftsführer und hielt mehr als die vorausgesetzten 25 Prozent. Weder seine Zuständigkeit für Entwicklung, Zulassung und Klinikkooperationen noch die Fortführung einer laufenden Studie durfte ihm durch die in Ziffer 6.5 bezeichneten Maßnahmen entzogen werden. Eine NLM-4-Lizenz außerhalb der EU erfordert 90 Prozent. Diese auf seine Person und den Gegenstand zugeschnittenen Rechte sind bei der Beurteilung ab 9. März eigens zu würdigen.",
            "Die Grenze illustriert der Übersetzungsauftrag E-2603-11. Zwei Prüfzentren erwarteten die neuen Fassungen. Vogt hatte 21.600 Euro netto ausgehandelt. Fonds und Seidl setzten sich mit 68.000 gegen seine 32.000 Stimmen durch. Der Einkauf stellte die Bestellung zurück. Die bisherigen Studienfassungen blieben in Gebrauch. Wir behaupten daher keine unmittelbare Studienunterbrechung. Zum Beweis des konkreten Entscheidungsspielraums und des Fristdrucks verweisen wir auf B11 bis B13 und regen die Anhörung von Dr. Miriam Seidl zum Fortgang beider Studien an.",
            "Die Aprilvorschläge für eine persönliche Zustimmung, eine Stimmbindung oder eine Beteiligung von 50 Prozent haben den Rechtszustand nicht geändert. Es gibt hierfür weder einen weiteren eingetragenen Satzungsbeschluss noch einen belegten Anteilserwerb. Die Fremdfinanzierung in G08 und die Kapitalerhöhung in G10 sind Planungen. Der Antrag bezieht sich auf die tatsächlich fortgeführte Tätigkeit.")
    section(doc, "4.2   Anlagen zur Klageschrift",
            "K1 Bescheid B04 und Widerspruchsbescheid P01 mit Zustellnachweisen. K2 Vertrag, Anstellung, Anteilsstand und Archivrecherche A02–A04, A15. K3 Beschluss und Geschäftsunterlagen A05–A14. K4 Urkunde, Satzung, Anmeldung und Eintragung B07–B10. K5 Weisung und Einkauf B11–B13. K6 Ergänzende Widerspruchsbegründung P00. Beiziehung der vollständigen Verwaltungsakte einschließlich der beiden Widersprüche wird angeregt.")
    doc.add_paragraph("Dr. Fabian Rehbogen · Rechtsanwalt\nEntwurf zur Freigabe durch Dr. Vogt · nicht eingereicht")
    return doc


def response():
    doc = letter(DRV, "Prozessvertretung  /  Erwerbsstatus", "Deutsche Rentenversicherung Bund · Prozessvertretung", REF, "Klageerwiderung · Entwurf", "233D57")
    doc.add_paragraph(COURT)
    doc.add_paragraph("Berlin · Arbeitsfassung für den Fall der Klageerhebung\nGerichtliches Aktenzeichen und Eingangsdatum: offen")
    doc.add_heading("Entwurf der Klageerwiderung", 0)
    doc.add_paragraph("In der Sache Dr. Henrik Vogt, Schuhstraße 12, 91052 Erlangen, vertreten durch Rechtsanwalt Dr. Fabian Rehbogen, gegen die Deutsche Rentenversicherung Bund, 10704 Berlin, wegen des Erwerbsstatus als Geschäftsführer der Neuralis MedTech GmbH.")
    section(doc, "1   Antrag und Gegenstand",
            "Die Beklagte beantragt, die Klage abzuweisen. Der Bescheid vom 9. Februar 2026 in der Gestalt des Widerspruchsbescheids vom 21. Mai 2026 stellt die Beschäftigung im konkreten Dienstverhältnis zur Neuralis MedTech GmbH fest. Die Beklagte verteidigt die Feststellung seit dem 1. März 2023 einschließlich der Beurteilung nach der eingetragenen Änderung vom 9. März 2026. Beiträge und Versicherungszweige sind nicht Gegenstand dieses Verfahrens.",
            "Die Beklagte regt die notwendige Beiladung der GmbH an (§ 75 Abs. 2 SGG). Dr. Vogt und die Gesellschaft führten zwei Widersprüche. Die anwaltliche Klagefassung bezeichnet allein Dr. Vogt als Kläger. Die Zustellungsurkunden zum Widerspruchsbescheid weisen für ihn und die Gesellschaft je den 22. Mai 2026 aus. Ein eigenes gerichtliches Vorgehen der Gesellschaft ist anhand eines etwaigen Gerichtseingangs gesondert festzustellen. Über Fristwahrung lässt sich erst anhand der tatsächlichen Übermittlung befinden.")
    section(doc, "2   Was zwischen den Seiten außer Streit steht",
            "Die Beklagte stellt die technische Urheberschaft Vogts, seine Kontakte zu den Prüfzentren und seine persönliche Bürgschaft nicht in Frage. Streitig ist, ob seine Rechtsstellung in der GmbH ihm erlaubte, ihm unerwünschte Weisungen auch bei einem Interessengegensatz rechtlich zu verhindern. Diese Frage ist nach § 7 Abs. 1 und § 7a Abs. 2 SGB IV an der konkreten Entscheidungsmacht und den tatsächlich gelebten Verhältnissen zu prüfen.")
    next_page(doc, "3   Die Rechtsmacht in den ersten beiden Abschnitten")
    section(doc, "3.1   1. bis 5. März 2023 · zur beantragten zeitlichen Teilaufhebung",
            "A03 bindet Vogt ab Tätigkeitsaufnahme an Beschlüsse der Gesellschafter und des Beirats. Er schuldet seine volle Arbeitskraft gegen eine feste Vergütung. A04 beschreibt unveränderte Inhaber und Nennbeträge. Diese Umstände tragen aus Sicht der Beklagten die Einordnung auch in den ersten fünf Tagen. Die fehlende frühere Satzungsfassung lässt sich gleichwohl nicht durch die Neufassung ersetzen. Die Beklagte macht insbesondere kein damals urkundlich nachgewiesenes Quorum geltend.",
            "Die Beklagte tritt der vom Kläger angeregten Beiziehung aus dem Registerordner HRB 18442 nicht entgegen. Erbeten werden der Wortlaut vor dem 6. März, die damals aufgenommene Liste und die Historie der Eintragungszeitpunkte. Sollte sich ein umfassendes Sonderrecht ergeben, ist die Feststellung für diese fünf Tage gesondert zu überprüfen. Die Verhältnisse für die nachgewiesenen späteren Abschnitte würden dadurch nicht rückwirkend geändert. Beweis: A02–A04, A08, A15 und Verwaltungsakte.")
    section(doc, "3.2   6. März 2023 bis 8. März 2026 · einfache und qualifizierte Mehrheit",
            "Die Satzung ordnet grundsätzlich die einfache Mehrheit der abgegebenen Stimmen an. Bei voller Stimmabgabe genügen dem Fonds seine 51.000 Stimmen. Dass die übrigen 68.000 Stimmen kein 75-Prozent-Budget gegen Vogts 32.000 Stimmen durchsetzen konnten, zeigen dieselben Sitzungsunterlagen, in denen der Fonds vier Wochenberichte durchsetzte. Seidls 17.000 Stimmen waren bei der zweiten Abstimmung wegen ihrer Enthaltung für die einfache Mehrheit nicht mitzuzählen. Auch bewusstes Fernbleiben gäbe Vogt keine umfassende Sperre: Ziffer 5.3 ermöglicht eine zweite, unter den satzungsmäßigen Voraussetzungen unabhängig vom vertretenen Kapital beschlussfähige Versammlung.",
            "Bei den drei Beiratssitzen hat der Fonds zwei Entsendungsrechte. Der dritte Sitz steht den übrigen Gesellschaftern gemeinsam zu. Bei der Investitionsfreigabe hatte Vogt selbst keine Stimme. Die Einzelvertretung nach außen ermöglicht ihm die Unterschrift unter den Auftrag, ohne ihm intern die Befugnis zur Aufhebung eines ablehnenden Beschlusses zu geben. Beweis: A02 Ziffern 4–7, A05, A06, A07, A11 und A14.")
    next_page(doc, "4   Schutz der Studien, wirtschaftliches Risiko und Beweise")
    section(doc, "4.1   Seit 9. März 2026 · konkrete Anwendung der Satzung",
            "Die Eintragung ist dem Änderungsbeschluss vom 24. Februar und der Anmeldung vom 26. Februar gefolgt. Nach § 54 Abs. 3 GmbHG beginnt die geänderte gesellschaftsrechtliche Lage am 9. März. Die 90-Prozent-Regel schützt bei bestimmten Drittstaatenlizenzen. Ziffer 6.5 schützt Vogts Ressort gegen eine Änderung und die laufende Studie vor der bezeichneten Weisung. Der Vorbehalt für externe Beratungsleistungen ab 18.000 Euro netto betrifft keine dieser Fallgruppen. Der Kläger bestätigt, dass keine der Studien ruhte. Fonds und Seidl konnten die Weisung trotz Vogts Gegenstimme mit 68.000 zu 32.000 Stimmen durchsetzen. Dass der konkrete Auftrag von 21.600 Euro zurückgestellt wurde, belegt B12. B13 belegt die Angebotsfrist, keine Unterbrechung einer Studie.",
            "Die fehlende umfassende Rechtsmacht wird durch wirtschaftliche Bedeutung oder ein auf einzelne Entscheidungen begrenztes Sonderrecht nicht ausgeglichen (BSG, Urteil vom 1. Februar 2022, B 12 KR 37/19 R, Rn. 13–18). Keine der im April erörterten Kapitalmaßnahmen wurde als vollzogen nachgewiesen. Die im Entwurf berechneten 50 Prozent stehen Vogt für den Streitzeitraum nicht zu.")
    section(doc, "4.2   Persönliche Haftung und tatsächliche Arbeitsorganisation",
            "A09 und A13 belegen eine selbstschuldnerische Bürgschaft bis 400.000 Euro sowie die Prüfung einer privaten Kreditrahmenerhöhung. Bis 30. Juni 2023 zahlte die GmbH die Raten selbst. Eine spätere Inanspruchnahme wird nicht unterstellt. A08 weist in den abgebildeten Monaten je 12.000 Euro Festbezug aus. Die Aussicht auf bis zu 40.000 Euro variable Jahresvergütung lässt den Festanspruch bestehen. Ihr Eintrag mit null im Frühjahr ist kein Nachweis über das ganze Jahr. Die GmbH erstattete die Auslagen aus der Dienstfahrt (A12). Die zeitliche Flexibilität erklärt sich aus den Aufgaben und ist mit einer Beschäftigung in Leitungsfunktion vereinbar.")
    section(doc, "4.3   Unterlagen für die gerichtliche Prüfung",
            "Beizuziehen ist die vollständige Verwaltungsakte C 25/8146-NM, einschließlich beider Widersprüche und der beiden Zustellungsurkunden. Den Dokumenten B07–B13 ist bei Bedarf der am 9. März eingetragene Wortlaut gegenüberzustellen. Für die Abläufe im Einkauf kommen Caroline Benkert (Geschäftsunterlagen) und Dr. Miriam Seidl (Abstimmung und Studienbetrieb) als Auskunftspersonen in Betracht. Die Rechtswirkung der Satzung bleibt Sache des Gerichts.")
    doc.add_paragraph("Prozessvertretung · Deutsche Rentenversicherung Bund\nEntwurf · Zeichnung und elektronische Übermittlung stehen aus.")
    return doc


def build(out, readings):
    out.mkdir(parents=True, exist_ok=True)
    readings.mkdir(parents=True, exist_ok=True)
    font_setup()
    decision(out / f"{P01}.pdf")
    with TemporaryDirectory(prefix="neuralis-prozess-") as temporary:
        stage = Path(temporary)
        sources = []
        for stem, make, date in [
            (P00, objection, datetime(2026, 4, 24)),
            (P02, complaint, datetime(2026, 6, 12)),
            (P03, response, datetime(2026, 6, 12)),
        ]:
            source = stage / f"{stem}.docx"
            make().save(source)
            stable_office(source, moment=date)
            sources.append(source)
        rendered = render_office_batch(sources)
        if any(source not in rendered for source in sources):
            raise RuntimeError("Für die vollständige Druckausgabe wird LibreOffice benötigt.")
        for data in rendered.values():
            page = PdfReader(BytesIO(data)).pages[0]
            fonts = page["/Resources"]["/Font"].get_object().values()
            if not all("TimesNewRoman" in ref.get_object()["/BaseFont"] for ref in fonts):
                raise RuntimeError("LibreOffice benötigt Times New Roman. Schrift installieren oder FONTCONFIG_FILE setzen.")
        for source in sources:
            (out / source.name).write_bytes(source.read_bytes())
            (readings / source.with_suffix(".pdf").name).write_bytes(rendered[source])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=CASE / PHASE)
    parser.add_argument("--lesefassungen", type=Path, default=HERE / "lesefassungen" / PHASE)
    args = parser.parse_args()
    build(args.out, args.lesefassungen)
