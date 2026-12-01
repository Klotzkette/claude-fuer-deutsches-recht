# KI in der Insolvenzpraxis – Prüfung der Insolvenzreife

Die Geschäftsleitung braucht eine belastbare Antwort auf zwei Fragen. Kann sie die heute und in den nächsten drei Wochen fälligen Beträge zahlen? Wie lange ist die Finanzierung darüber hinaus tragfähig? Aus Kontoauszügen, OP-Listen, BWA und Finanzplanung entstehen eine belegte Rechnung und ein Vermerk für die Organentscheidung.

## 1. Mit einer Akte beginnen

- **Isarhafen Antriebstechnik.** Die BWA ist positiv. Vom Bankguthaben ist ein Teil verpfändet, und der Vertrieb erwartet einen Zahlungseingang. Erstellen Sie einen Status und rechnen Sie nach der Nachlieferung dieselben Positionen erneut. [Fallakte öffnen](Testakten/Isarhafen%20Antriebstechnik/README.md)
- **Möwenkai Kühllogistik.** Eine endfällige Finanzierung im 17. Monat kann die Liquidität kippen. Vergleichen Sie die Zwölf- und die Vierundzwanzigmonatsplanung und lesen Sie die Kreditbedingungen. [Fallakte öffnen](Testakten/Moewenkai-Kuehllogistik/README.md)
- **Keramikfabrik Cottbus.** Ist die Betriebsmittellinie am untersuchten Stichtag tatsächlich nutzbar? Rekonstruieren Sie den Status aus Bankkorrespondenz und Buchungen. [Fallakte öffnen](Testakten/Bestandsakte%20%E2%80%93%20Keramikfabrik%20Cottbus/README.md)

Die Grundakte enthält den ersten Auftrag. Fügen Sie im nächsten Arbeitsgang die Nachlieferung hinzu. Die Kontrollunterlagen der beiden gestuften Fälle sind für die gemeinsame Auswertung bestimmt. Beide Fälle stehen auch als Gesamt-PDF, Original-ZIP und Einzel-PDF-ZIP zur Verfügung.

## 2. Den Auftrag bearbeiten

1. Den Stichtag festhalten. Kontosaldo, frei verfügbare Mittel, offene Kreditlinie, Sicherheiten und Auszahlungsvoraussetzungen jeweils am Nachweis prüfen. Für jeden offenen Posten Rechtsgrund, Fälligkeit, Einwendung und eine belegte Stundung erfassen.
2. Eingänge und neu fällige Verpflichtungen in einer Dreiwochenrechnung fortschreiben. Stichtagslücke und verbleibende Lücke jeweils mit Nenner, Betrag, Quote und einem Gegenlauf ausweisen. Abschreibungen, Bestandsveränderungen und Umsatzerlöse aus der BWA mit den tatsächlichen Zahlungsterminen abstimmen.
3. Für § 18 InsO die Finanzierung im maßgeblichen, in aller Regel 24-monatigen Zeitraum untersuchen. Für § 19 InsO Fortführungswillen und überwiegende Wahrscheinlichkeit der Fortführung für zwölf Monate gesondert beurteilen und bei fehlender positiver Prognose den Überschuldungsstatus prüfen. Für § 15a InsO Eintrittszeitpunkt, Handlungspflicht und Verantwortliche festhalten.

## 3. Prompts und leere Arbeitsvorlagen

Die drei Prompts beginnen mit einem kurzen Sachverhalt aus der öffentlichen Bestandsakte. Jeder lässt sich in einen leeren Chat kopieren und nach dem Hochladen der Belege fortsetzen. Die Word-Datei enthält die vollständige Downloadadresse. Speichern Sie die Vorlagen vor dem Ausfüllen als Arbeitskopie. [Arbeitsaufträge als Word-Datei](Arbeitsauftraege.docx) · [Leere Vorlagen öffnen](Vorlagen/)

- [Status und Dreiwochenrechnung (XLSX)](Vorlagen/Liquiditaetsstatus-und-21-Tage.xlsx)
- [Finanzplan über 24 Monate (XLSX)](Vorlagen/Finanzplan-24-Monate.xlsx)
- [Prüfvermerk zur Insolvenzreife (DOCX)](Vorlagen/Pruefvermerk-Insolvenzreife.docx)
- [Fortführung und Finanzierungsnachweis (DOCX)](Vorlagen/Prognose-und-Finanzierungsnachweis.docx)

**Einstieg zum Kopieren**

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

> In Cottbus führt die Buchhaltung der Keramikfabrik eine Betriebsmittellinie über 90.000 Euro. Die Bank hat nur eine Zwischenlinie bis zum 30. April bestätigt. Erkläre mir anhand dieser Angaben, welche Zahl ich am Folgetag in den Liquiditätsstatus einsetzen darf und was dafür fehlt. Wenn ich die Bankpost und die OP-Liste hochlade, erstelle eine zeilenweise Überleitung. Nenne je Position den verfügbaren Betrag, die Fälligkeit, Datum und Fundstelle.
>
> Öffentliche Bestandsakte zum Herunterladen · <https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-fachakten-v1.1.0/lebensakte-insolvenzreife-keramikfabrik-cottbus.zip>

## 4. Werkzeugwahl und Mandatsgeheimnis

Für Bankexporte lässt sich der CSV-Import mit Power Query wiederholen. Prüfen Sie beim ersten Konto die Spalten für Valuta und Buchungstag, Dezimalkomma und negative Beträge. In Excel oder LibreOffice Calc eine strittige Zahlung verschieben und die Ergebniszelle von Hand gegenrechnen. Die KI kann anschließend den belegten Unterschied im Vermerk erklären.

Kontoauszüge enthalten neben Geschäftsdaten oft vertrauliche Verwendungszwecke und Kontonummern. Für eine erste Modellrechnung reichen belegte Beträge, Fälligkeiten und Fallkennungen. Halten Sie die Zuordnungsliste in der Handakte. Bei anwaltlichem Mandat Verschwiegenheit, die Einbindung externer Dienstleister und gegebenenfalls die erforderliche Einwilligung prüfen. Für jede eingesetzte Umgebung Vertrag, Zugriffsrechte, Speicherort, Löschung und Nutzung von Eingaben zum Training anhand der konkreten Einstellungen klären. Die Verfahrensrolle und datenschutzrechtliche Rechtsgrundlage sind gesondert zu prüfen. [§ 43a BRAO](https://www.gesetze-im-internet.de/brao/__43a.html) · [§ 43e BRAO](https://www.gesetze-im-internet.de/brao/__43e.html) · [§ 203 StGB](https://www.gesetze-im-internet.de/stgb/__203.html) · [BRAK, Hinweise zum KI-Einsatz, S. 4–6](https://www.brak.de/fileadmin/service/publikationen/Handlungshinweise/BRAK_Leitfaden_mit_Hinweisen_zum_KI-Einsatz_Stand_10_2026.pdf)

Für die Gegenprobe vor der Werkzeugwahl dieselbe fiktive Quelle in der vorgesehenen Umgebung auslesen, eine falsche Zahl berichtigen und die neue Fassung exportieren. Überprüfen Sie dabei, ob die Korrektur bis zum Ergebnis durchschlägt. [CSV-Import in Power Query](https://learn.microsoft.com/de-de/power-query/connectors/text-csv) · [LibreOffice Calc](https://help.libreoffice.org/latest/de/text/scalc/main0000.html) · [OCRmyPDF](https://ocrmypdf.readthedocs.io/en/latest/)

Für die Text- und Tabellenanalyse kommen beispielsweise ChatGPT mit Datenanalyse oder Claude mit Dateiupload in Betracht. Testen Sie an derselben fiktiven Akte, ob das gewählte System Bildseiten und Tabellenblätter erfasst, Quellenstellen ausgibt und eine bearbeitbare Datei exportiert. Version, Tarif und aktivierte Funktionen beeinflussen das Ergebnis. [Datenanalyse in ChatGPT](https://help.openai.com/en/articles/8437071-data-analysis-with-chatgpt) · [Dateiupload in Claude](https://support.claude.com/en/articles/8241126-upload-files-to-claude)

**Amtliche Rechtsgrundlagen**  
[§ 17 InsO](https://www.gesetze-im-internet.de/inso/__17.html) · [§ 18 InsO](https://www.gesetze-im-internet.de/inso/__18.html) · [§ 19 InsO](https://www.gesetze-im-internet.de/inso/__19.html) · [§ 15a InsO](https://www.gesetze-im-internet.de/inso/__15a.html)
