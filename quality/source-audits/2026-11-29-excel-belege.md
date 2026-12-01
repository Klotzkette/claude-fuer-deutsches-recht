# Excel-Belege in den Arbeitsvermerken

## 1. Gegenprobe in der Interstate-Akte 11

Der Arbeitsvermerk zu Prüfbuch West enthält zwei zusätzliche, bearbeitbare Tabellen. Die Preispositionen mit Mengen und Einheitspreisen stammen aus `05_eingereichte_preise.xlsx`, `Aufstellung!A8:E12`. Die dokumentierten Lospreise und Punkte für beide Anbieter stehen in `06_wertungsbogen.xlsx`, `Aufstellung!A8:F10`. Die Bieterantwort aus Textabsatz 3 und die Wertungsnotiz aus `Aufstellung!A6` sind weiterhin im Arbeitsvermerk enthalten.

Die vier Mengen mal Einheitspreis ergeben je Anbieter 380.000 beziehungsweise 400.000 Euro netto. Die Preiswertung ergibt 40 beziehungsweise 38 Punkte. Der Wertungsbogen weist 82 Punkte für Planquell und 89 für Pultfeld aus. Würde die Nachprüfung für Planquell 20 E3-Punkte ergeben und bliebe die übrige Wertung gleich, ergäben sich 92 zu 89 Punkte. Ob der Export zu Vorgang C die Korrektur rechtfertigt, bleibt Gegenstand der Fallbearbeitung.

## 2. Welche Arbeitsvermerke würden zusätzliche Tabellen zeigen?

Verglichen wurden die Arbeitsvermerk- und Korrespondenzmodelle aller 711 Fälle mit dem Ausgangscommit `3950cc90f`. In dessen Bestandsverzeichnis stehen 20 Excel-Referenzen in 19 Fällen. Mit dem neuen Extraktor erhalten zwölf Vermerke zusätzliche Tabellen. Die übrigen 699 Vermerkmodelle, alle Korrespondenzmodelle und sämtliche bisherigen Belege stimmen mit dem Ausgangsstand überein. Einzig bei Interstate 11 kommt im Quellenverzeichnis die Excel-Datei mit den eingereichten Preisen hinzu.

| Aktenkennung | Vorgesehene Zellbereiche |
| --- | --- |
| `forderung-lichtwerft` | `Aufstellung!A4:E7` |
| `haushaltsrecht-bho-szenario-buergergeld-verteidigung` | `Abrufe!A1:H4` |
| `informationsfreiheit-presseauskunft-klinikdaten-hafenstadt` | `Arbeitszeiten!A1:H4` |
| `insolvenz-asset-deal-chaincortex-ai-berlin` | `'Asset-Inventur'!A1:E4` |
| `kanzlei-management-falkenried-partnerkreis-q2-2026` | `'Executive Cockpit'!A1:G4` |
| `ki-meldung-mainbogen-notruf` | `Arbeitsstand!A5:D8` |
| `kommunalrecht-rathaus-morgenfurt-buergerentscheid-haushalt` | `Prüfung!A1:H4` |
| `luftrecht-airline-insolvenz-flugzeugpfand-flughafen` | `Flotte!A1:H4` |
| `markenrechte-sicherungsuebertragung-insolvenz-mannheim` | `Anlage_unterschrieben!A5:F8` |
| `notariat-berlin-vae-vertretungsnachweis` | `'Beteiligung und Vollzug'!A4:H7` |
| `oeffentliches-wirtschaftsrecht-oepp-schulcampus-havelstadt` | `Varianten!A1:G4` |
| `interstate-11-it-baupruefung` | `Aufstellung!A8:E12`, `Aufstellung!A8:F10` |

In der Arbeitskopie wurden ausschließlich die beiden Arbeitsvermerkdateien für Interstate 11 neu gesetzt. Die übrigen elf Kandidaten wurden technisch im Arbeitsspeicher als Word und PDF geprüft. Der Vergleich der Modelle erfasst Tabellen, die der Arbeitsvermerk tatsächlich heranzieht. Er bewertet den fachlichen Nutzen anderer Excel-Dateien in Grundakten, Nachlieferungen und Archiven nicht.

## 3. Prüfumfang

- Die Extraktion betrachtet bis zu vier Arbeitsblätter und je Blatt die ersten 45 Zeilen und zehn Spalten. Tabellenblöcke brauchen eine zusammenhängende Zeile mit mindestens zwei Textüberschriften, gefolgt von Datenzeilen mit einer Zahl, einem Datum oder einer Formel in einer beschrifteten Spalte. Eine Leer- oder Zwischenzeile beendet den Block. Unbeschriftete Spalten sowie rein textuell gespeicherte Zahlen ohne typisierte Tabellenwerte können dadurch fehlen.
- Währungszeichen, Prozentformate und Datumswerte werden für gängige Zellformate dargestellt. Bei Preisen in Standardzellen bleibt die Einheit aus dem Spaltenkopf sichtbar. Der Auszug bildet keine beliebigen Excel-Anzeigeformate pixelgetreu nach.
- Der Auszug nennt die Formel und, falls auslesbar, ihr gespeichertes Ergebnis. Das Ergebnis kann aus einem früheren Berechnungsstand stammen. Leere oder fehlende gespeicherte Ergebnisse werden als solche ausgewiesen. Die Extraktion führt weder Formeln noch externe Verknüpfungen aus.
- Die allgemeine Belegauswahl ergänzt je eingeblendeter Excel-Datei bis zu drei Datenzeilen ab Tabellenbeginn. Die fachlich bestimmten Bereiche in Interstate 11 umfassen alle vier Preiszeilen und beide Anbieterzeilen.

Die sieben Quellenregressionen, drei Satztests und neun Interstate-Tests bestanden. Ein erneuter gezielter Satzlauf reproduzierte die beiden Arbeitsvermerke bytegleich. Der Katalogcheck bestätigte die Quellenzuordnung und die Dateihashes im Gesamtbestand.

```sh
python scripts/test-aktenarbeit-quellen.py
python scripts/test-testakten-schriftstueck-satz.py
python scripts/test-interstate-testakten.py
python scripts/testakten_schriftstuecke.py --arbeitsvermerk interstate-11-it-baupruefung
python scripts/aktenarbeit_katalog.py --check
git diff --check
```
