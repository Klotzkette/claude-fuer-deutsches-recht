# Nachrechnung und Berichtigung von Akten-Tabellen

Die Nachrechnung läuft auf Arbeitskopien. Von 899 nach Dateiinhalt unterscheidbaren XLSX-Dateien enthalten 426 Formeln. Im ersten Durchlauf hat `formulas` 1.3.4 für 419 Arbeitsmappen Ergebnisse ausgegeben, drei Zeitlimits gemeldet und vier Dateien wegen nicht verarbeitbarer Formeln abgewiesen. Der Durchlauf erfasste in den 419 Arbeitsmappen 12.124 Formeln. Für 12.108 lieferte er Werte, für elf einen Fehlerwert und für fünf kein auswertbares Einzelergebnis.

195 von 10.001 numerisch vergleichbaren Zellen wichen von ihren bereits in der Datei gespeicherten Werten ab. Alle Abweichungen liegen in zwei Arbeitsmappen mit `SUMIFS`-Prüfschritten. Die gespeicherten Beträge im Pfister-Bankexport stimmen bei Separierung nach Konto und Kalendermonat auf den Cent mit den 584 Buchungen überein. Im Fall Schnittflug ergibt die Nachrechnung aus den Kosten- und Zahlungspositionen einen Morgenstand von 714,00 Euro, eine Veränderung von −78,72 Euro und einen Gesamtstand von 635,28 Euro. Die Arbeitsmappen benötigten aufgrund dieses Befunds keine Berichtigung.

## Acht korrigierte Arbeitsmappen

| Akte | Korrektur und Gegenprobe |
| --- | --- |
| [Eppendorfer Versteigerung](../../../testakten/zwangsverwaltung-zvg-versteigerung-eppendorf-altbau/18_verkehrswert_ermittlung.xlsx) | Bereinigter Vergleichswert, Ertragswert und aus dem Zuschlagsbeschluss übernommener festgesetzter Wert sind getrennt. Der Barwertfaktor verwendet Zinssatz und Nutzungsdauer. Die gesetzlichen Wertgrenzen ergeben auf Basis von 685.000 Euro die Beträge 479.500 und 342.500 Euro. Für die Zuschlagsentscheidung ist das Meistgebot nach Maßgabe der gesetzlichen Vorschriften zu prüfen. |
| [Pellbacher Kaufpreisbrücke](../../../testakten/share-deal-familienunternehmen-pellbach-werkzeugbau-passau-nachfolge/xlsx/kaufpreis-bruecke-equity-bridge.xlsx) | Das Multiplikatorfeld trägt einen echten Zahlenwert. Der Unternehmenswert beträgt im Rechenschema 106,05 Mio. Euro. Die Kasse ist bereits in der Nettoverschuldung enthalten. Der rechnerische Eigenkapitalwert beträgt dann 90,85 Mio. Euro. Ob der Carve-out bereits im EBITDA steckt, bleibt als Prüfpunkt sichtbar. |
| [Rückkaufswert](../../../testakten/bu-deckungsklage-pflegekraft-vogelweide-aachen/xlsx/02-rueckkaufswert-vergleich-hdi.xlsx) | Die Zeilenüberschrift ist ein Textfeld. |
| [Markenlizenz](../../../testakten/markenstreit-3d-marke-rosenbluete-gartendeko-leichtenstein/xlsx/schadensberechnung_lizenzanalogie.xlsx) | Die Rechnung nimmt Umsatz und Lizenzsatz aus den Betragsspalten. 12 Prozent von 275.100 Euro ergeben 33.012 Euro. Die Sensitivitätsrechnung verwendet denselben Umsatz. Der beispielhafte Zinsbetrag von 2.971,08 Euro ist ausdrücklich von der rechtlichen Zinsprüfung abhängig. |
| [Annahmeverzug Techlogix](../../../testakten/kuendigungsschutzklage-weber-techlogix/annahmeverzug_berechnung.xlsx) | Monatsäquivalent und Abfindungsfaktor greifen auf die belegten Beträge und die im Blatt angesetzten Jahre zu. Der Vergleichsbetrag entspricht fünf Monatsgehältern. |
| [Ertragswert KüchenKönig](../../../testakten/gesellschafterstreit-squeeze-out-kuechenkoenig-paderborn/xlsx/ertragswert_bewertung_idw_s1.xlsx) | Zwei als Formeln interpretierte Erläuterungen sind als Text erfasst. |
| [CMR-Haftungsgrenze](../../../testakten/cmr-transportschaden-pharma-kuehlkette-spedition-schwarmstedt/xlsx/cmr_haftungsberechnung_szr.xlsx) | Eine Formelattrappe ist eine Erläuterung zur Rechnung. Der angesetzte Kurs führt mit den Belegwerten zu 3.602,39 Euro. Der rechtlich relevante Umrechnungstag bleibt ein Prüfpunkt. |
| [SAP-Statusauszug Meier](../../../projekte/rechtsabteilung-forderungsmanagement-immobilienunternehmen/downloads/testakte-mietrueckstand-meier-wilhelmstrasse.zip) | Vier als Formeln interpretierte Trennzeilen sind Text. Der Exportgenerator reproduziert die Berichtigung aus dem unveränderten Quellarchiv. |

Die Tabellen wurden nach der Reparatur erneut geöffnet. 112 Formeln wurden mit der zweiten Rechenengine neu ausgewertet und ihre Ergebnisse für lesende Werkzeuge in die Arbeitsmappen geschrieben. Der Versionsnachweis enthält die exakten Ausgangsbytes der acht geänderten Dateien einschließlich des ZIP-Pakets.

Für die Methodenabgrenzung im Eppendorfer Fall wurden die Normtexte zu Vergleichswert und Ertragswert gegengeprüft. [BR-Drs. 407/21, §§ 24 bis 29 und Begründung zu § 28](https://dserver.bundestag.de/brd/2021/0407-21.pdf) · [§ 28 ImmoWertV](https://www.gesetze-im-internet.de/immowertv_2022/__28.html)

Die Akten enthalten Modellrechnungen. Vergleichswerte, Kosten- und Zinsannahmen benötigen die jeweilige Akten- und Rechtsprüfung.
