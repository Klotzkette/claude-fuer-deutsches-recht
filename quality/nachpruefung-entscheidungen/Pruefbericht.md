# Entscheidungstexte und Praxistest Neuralis

**Prüftag 17. Dezember 2026** · [Ausgangsbestand](https://github.com/Klotzkette/claude-fuer-deutsches-recht/commit/8320f4dd54d196bcc61478a5426ee1b57172090b) · [Hinweise von psysm in #770](https://github.com/Klotzkette/claude-fuer-deutsches-recht/issues/770) · [Abgrenzung der ersten Prüfung](../entscheidungsnachweise-2026-12-17/Pruefbericht.md)

## 1   Welche Quelle trägt welche Aussage?

Die [209 Nachprüfungen](linkziele.json) verbinden 361 gemeldete Fundorte mit 199 unterschiedlichen Ausgangsadressen. Das Feld `ausgang` bezeichnet den ursprünglichen Suchhinweis einschließlich der damaligen Zeilennummern. Die äußeren Felder nennen das tatsächliche Prüfobjekt. Eine Norm oder die Entscheidung in einer Nachbarzeile kann die Abweichung erklären. Beim Ausgangsziel lagen 112 Antworten mit HTTP 200, fünf mit 202, acht mit 403, 28 mit 429 und 46 mit 503 vor. Die gespeicherten Prüfsummen identifizieren die abgerufenen Antworten, auch bei Fehlerseiten. Ein Statuscode belegt keine Rechtsaussage.

| Gegenstand | Am Volltext geprüft | Teilweise | Offen |
| --- | ---: | ---: | ---: |
| [209 zusätzliche Fundstellen](linkziele.json) | 186 | 4 | 19 |
| [BGH, 106 Prüfpositionen zu 101 früheren PDF-Zielen](bgh.json) | 106 | 0 | 0 |
| [Dieselverfahren, 131 veröffentlichte Abschriften](diesel.json) | 124 | 7 | 0 |
| [Weitere Nachweise einschließlich VIII ZR 19/14](weitere.json) | 41 | 0 | 0 |
| **487 Prüfpositionen** | **457** | **11** | **19** |

Das sind 424 verschiedene Kombinationen aus Gericht, Entscheidungsdatum und Aktenzeichen unter den Volltextbefunden. Mehrere Rechtsfragen, Parallelverweise und verschiedene Quellen derselben Entscheidung bleiben im Register getrennt. Zur Prüfung gehörten Identität, relevante Passagen, Aussage und Anwendungsgrenzen. Die Auswertung durch KI ist auf den jeweiligen Belegzweck beschränkt. Keine anwaltliche Zweitbegutachtung, Feststellung der Rechtskraft oder Vollständigkeitszusage für jedes andere Zitat im gesamten Marketplace.

**Leseschlüssel.** `volltext` bedeutet, dass einschlägige Passagen am zugänglichen Entscheidungstext geprüft wurden. Darunter sind amtliche Veröffentlichungen, Zweitveröffentlichungen und anonymisierte Parteiabschriften. `teilweise` kennzeichnet einen konkret benannten Vorbehalt. `offen` lässt den Originalnachweis unbelegt. Datum, Aktenzeichen und Randnummern solcher Einträge sind Suchangaben. Diese Einträge bei der Fallbearbeitung bis zur Einsicht auslassen. Ersatzentscheidungen dürfen nur für ihre eigene Aussage zitiert werden.

- Nur teilweise geklärt sind Nr. 8 (Landesnorm statt Urteilslink), 159 (kurzer Zulassungsbeschluss), 165 und 188 (nur mittelbare oder frühere Nachweise). Beim Dieselkorpus bleiben sechs Entscheidungsdaten offen. Nr. 96 enthält eine Schwärzung. Sieben Dateien benötigten Texterkennung. Bei Nr. 20 bleibt eine Differenz zwischen Rechnung und Tenor sichtbar.
- Ohne ausreichenden Volltext blieben Nr. 12, 29, 49, 121–125, 139, 155, 160, 166, 170, 174, 184, 199 und 201–203. Teilweise lieferten die Landesportale nur die Benutzeroberfläche, andere Ziele eine Pressemitteilung oder eine Zugriffssperre. Die ergänzende Suche in Open Legal Data ergab bei sechs dieser Fundstellen unter 481 tagesgleichen Einträgen keinen Treffer. Das beweist nicht, dass die Entscheidungen fehlen.
- Bei fünf HOAI-Beispielen (121–125) fehlt bereits die belastbare Zuordnung des Aktenzeichens. Die Prüfungen der Bauüberwachung trennen deshalb den Maßstab aus VII ZR 362/99 von den vorgeschlagenen Kontrollen der einzelnen Baustelle. Bei der Brücke ist außerdem die Abgrenzung zwischen Bauoberleitung und örtlicher Bauüberwachung maßgeblich.
- Der [EuGH, Urteil vom 26.11.2026 – C-167/26 RX, Rn. 66 und Tenor 2–3](https://publications.europa.eu/resource/cellar/e7e0b886-e99c-11f1-b745-01aa75ed71a1.0004.04/DOC_1) hat T-689/24 aufgehoben. Die verspätete Erstrechnung und die Berichtigung sind getrennte Fälle. Der Beschluss V B 11/25 eröffnet die Revision und entscheidet sie nicht.
- Weitere Anwendungsgrenzen betreffen die Verantwortungsübernahme trotz fehlender einfacher Signatur (V ZR 261/23, Rn. 18), die Reichweite des Urteils TRIHOTEL, die Schonfrist im Wohnraummietrecht, die historische Fassung des § 2347 BGB und die Durchsetzung titulierter Forderungen. Bei der Verdachtskündigung zählen zumutbare Aufklärung und Gelegenheit zur Stellungnahme. Siehe [BAG, 21.11.2013 – 2 AZR 797/11](https://www.bundesarbeitsgericht.de/entscheidung/2-azr-797-11/) und [BAG, 25.10.2012 – 2 AZR 700/11](https://www.bundesarbeitsgericht.de/entscheidung/2-azr-700-11/).
- Historische Prüfprotokolle, Musterarchive und bereits ausgelieferte Dateien dokumentieren ihren damaligen Stand. Die Nachprüfung gilt für die hier einzeln erfassten Belegfragen. Das [Register der Vorfassungen](vorfassungen.json.gz) speichert die nötigen Rückänderungen mit SHA-256, damit sich die früheren Texte ohne Git-Historie bytegenau prüfen lassen.

## 2   Modelltests und Originalakte

[Aufträge, vorab festgelegtes Raster, Originalantworten und Beurteilung](modelltests.json) · [Einstieg in die fiktive Akte](../../docs/workshops/status-notariat/Grundakte-zum-Bescheid/README.md)

Zwei getrennte Codex-Kontexte mit demselben Modell erhielten je sieben Fälle ohne Lösung oder Gesprächsverlauf. A erhielt nur die Aufgaben, B zusätzlich vier Fachtexte des Ausgangsstands. Beide trafen die sieben abgefragten Kernaussagen. Bei der Frist ist die Einreichung bei der DRV der sichere Weg. Wer nur diese Stelle erwähnt, beschreibt die weiteren fristwahrenden Eingänge nach § 84 Abs. 2 SGG nicht vollständig. Die Rechenprobe zur Wohnungsrücklage liefert 75 Euro und eine Differenz von 20 Euro. Daraus allein folgt keine tatsächliche zusätzliche Belastung.

C bearbeitete den Auftrag aus der ersten Mail allein mit dem Text der 21-seitigen Grundakte. Der Lauf trennte die Mandate und den Statusbescheid von einer Beitragsforderung. Die Tage vor der Registereintragung blieben offen. Für die Frist und die aufschiebende Wirkung sind neben Zustellbeleg und Verfügungssatz auch die gesetzlichen Grundlagen zu ergänzen. Amtliche Abrufe waren teilweise gesperrt. Zum Abgleich dienten auch die konsolidierten Texte bei Buzer zu [§ 64 SGG](https://www.buzer.de/64_SGG.htm), [§ 84 SGG](https://www.buzer.de/84_SGG.htm), [§ 7a SGB IV](https://www.buzer.de/7a_SGB_IV.htm), [§ 47 GmbHG](https://www.buzer.de/47_GmbHG.htm) und [§ 54 GmbHG](https://www.buzer.de/54_GmbHG.htm).

Die getrennte Variante SV-2023-771402-VOGT ist kein Anschlussband. Insbesondere das Verhältnis der Daten im Februar und Mai 2026 und die Aussagen über die Beiratsbefugnisse sind anhand der Originale zu hinterfragen. Die Stücke blieben unverändert.

Die drei Durchläufe sind unabhängige Kontexte desselben Modells. Die Auswertung ist auf die gespeicherten Eingaben begrenzt. Sie belegt weder einen Vorteil der Fachtexte noch die Leistung anderer Anbieter oder aller Plugins. Die Auswertung der Volltexte und die Modellantworten sind getrennte Arbeitsschritte.

## 3   Tabellenprobe

LibreOfficeDev 26.8 hat eine temporäre Kopie des Prüfbogens neu berechnet. Bei 51 Ja, 32 Nein und 17 Enthaltungen ergeben sich 83 abgegebene Stimmen und rund 61,45 Prozent Zustimmung. Bei 68 Ja und 32 Nein sind es 68 Prozent. Die übrigen sieben Proben umfassten ein fehlendes Feld, eine leere Zeile, ausschließlich Enthaltungen, ausschließlich Nein, Gleichstand, eine negative Eingabe und 68 Ja bei 32 Enthaltungen. Alle neun Ergebnisse entsprachen dem jeweiligen Rechenansatz. In der leeren Vorlage blieben die Ergebnisfelder aller 18 Zeilen leer. Der SHA-256-Wert der Ausgangsdatei blieb gleich.

Eine Quote beantwortet noch nicht die Beschlussfrage. Stimmverbote, Bezugsgröße der Mehrheit, Satzungsfassung und etwaige Zustimmungsvorbehalte müssen separat geprüft werden.

## 4   Wie hängen die 322 früheren Hinweise und die 209 Nachprüfungen zusammen?

Der [Abgleich der 322 Ausgangspositionen](abgleich-322.json) übernimmt die Reihenfolge der [ersten Untersuchung](../entscheidungsnachweise-2026-12-17/Pruefbericht.md). Pfade und Zeilen beziehen sich auf den [damaligen Ausgangsstand](https://github.com/Klotzkette/claude-fuer-deutsches-recht/tree/e1c1027a21c9fc32c0d5b336b193d94e89667565). Für 272 Positionen bezeichnet das Paar aus Register und Nummer den oben dokumentierten Befund. Nr. 166 betrifft den Link zu V ZB 41/26 in derselben Zeile wie V ZB 37/24, das gesondert unter Nr. 167 geprüft ist. Bei den übrigen 50 stehen die Einzelprüfungen direkt unter `pruefung`. Das betrifft überwiegend verworfene Zuordnungen. Bei offenen Suchen führt die Adresse gegebenenfalls nur zur Suchanfrage.

Von den 322 Positionen ließen sich 283 am Volltext, 16 teilweise und 23 ohne ausreichenden Beleg einordnen. Zusammen mit den 209 Hinweisen ergibt das 531 **Meldungen** mit 469 Volltextprüfungen, 20 eingeschränkten und 42 offenen Zuordnungen. Diese Zählung überschneidet sich mit den Registern aus Abschnitt 1. Sie zählt wiederholte Verweise mit. Eine nachgewiesene Fehlzuordnung ist ebenfalls ein Volltextbefund. So betrifft VIII ZR 261/06 die Heizkostenabrechnung und trägt keine Aussage zur Schonfrist.

Für die Gesellschaftervereinbarung stammen zwei Direktlinks aus dem ersten Durchgang und drei aus der Nachprüfung. Der Regressionstest kontrolliert alle fünf Links gegen die Volltexteinträge und bildet nach Rücktausch ausschließlich dieser Adressen die ursprüngliche Prüfsumme über die gesamte Datei.

Bei Nr. 296, 308 und 310 wurden auch die anschließenden Arbeitsschritte geprüft. Die Tarifkalkulation nach [§ 53 Abs. 9 SGB V](https://www.buzer.de/53_SGB_V.htm) bietet keine eigenständige Anspruchsgrundlage für eine Prämienrückforderung. Für die Abgrenzung von Kranken- und Verletztengeld sind [§ 11 Abs. 5 SGB V](https://www.buzer.de/11_SGB_V.htm) und [§§ 45](https://www.buzer.de/45_SGB_VII.htm), [46](https://www.buzer.de/46_SGB_VII.htm) und [47 SGB VII](https://www.buzer.de/47_SGB_VII.htm) entscheidend. Vorläufige Leistung nach [§ 43 SGB I](https://www.buzer.de/43_SGB_I.htm), Erstattung nach [§ 102](https://www.buzer.de/102_SGB_X.htm) bis [§ 105 SGB X](https://www.buzer.de/105_SGB_X.htm), [Ausschlussfrist](https://www.buzer.de/111_SGB_X.htm) und [Verjährung](https://www.buzer.de/113_SGB_X.htm) sind getrennt zu prüfen. Für Teilhabeanträge gelten die Sonderregeln der [§§ 14](https://www.buzer.de/14_SGB_IX.htm) und [16 SGB IX](https://www.buzer.de/16_SGB_IX.htm). [§ 24 Satz 3 SGB IX](https://www.buzer.de/24_SGB_IX.htm) schließt hier die Anwendung von § 43 SGB I aus. Der Abruf der betreffenden Einzelvorschriften beim Gesetzesportal war eingeschränkt. Die Gegenprüfung erfolgte anhand konsolidierter Normtexte bei Buzer.
