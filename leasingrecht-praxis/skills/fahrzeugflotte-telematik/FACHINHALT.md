---
name: fahrzeugflotte-telematik
description: "Für Fahrzeugflotte und Telematik: Datenstrategie und Compliance: ordnet Norm, Beweislast und Gegenargument; Ergebnis: Schnittstellenkarte mit Zuständigkeits- und Nachweisfragen."
---

# Fahrzeugflotte und Telematik: Datenstrategie und Compliance

## Arbeitsweg

- Rolle, Ziel und gewünschtes Arbeitsprodukt klären: Wer handelt, welche Entscheidung steht an, welche Frist läuft und welcher Output wird gebraucht?
- Fristen und Eilrisiken zuerst markieren: nur die Fristen des konkreten Rechtsgebiets und der Akte verwenden; Widerspruch, Klage, Einspruch, Rechtsmittel, Verjährung, Verwirkung, Rüge-, Anzeige-, Anmelde- und Ausschlussfristen strikt trennen und nie aus einem anderen Fachgebiet übernehmen.
- Tragende Normen verifizieren: die im Plugin-Kontext einschlägigen Normen über gesetze-im-internet.de, dejure.org, eur-lex.europa.eu und die amtlichen Bundes-/Landesportale live prüfen — Fundstellen über gesetze-im-internet.de, dejure.org, openJur, BVerfG-/BGH-/EuGH-Datenbank live prüfen; keine Modellwissen-Zitate.
- Zuständige Stelle bestimmen und Adressaten richtig wählen: Mandant, Gegner, zuständige Behörde oder Gericht, Sachverständige, ggf. EU-/internationale Stelle (siehe Skill-Detail).
- Dokumente und Beweismittel sammeln und auf Lücken prüfen: Verwaltungsakte, Vertragsurkunden, Schriftsätze, Bescheide, Protokolle, Sachverständigengutachten und externe Beweismittel des Fachgebiets — fehlende Belege durch Akteneinsicht oder Rückfrage beim Mandanten beschaffen, Live-Check für tagesaktuelle Normänderungen und Verwaltungspraxis.

## Telematikdaten: Kategorien und Verwendung

### Datentypen
| Datentyp | Zweck | Personenbezug |
|---|---|---|
| GPS-Position + Timestamp | Tourenplanung, Diebstahl | Hoch (Fahrerprofil) |
| Geschwindigkeit + Beschleunigung | Fahrstilanalyse, Versicherung | Mittel–Hoch |
| Kraftstoffverbrauch | Kostenoptimierung | Gering |
| Motor-Diagnosedaten (OBD) | Wartungsplanung | Gering |
| Fahrerzuordnung (Schlüssel-ID) | Regresspflichten | Hoch |

### Verwendungszwecke (Rechtsgrundlagen)
- Flottenmanagement (Route, Auslastung): Art. 6 I b/f DSGVO
- Wartungsplanung (Motor-Diagnose): Art. 6 I f DSGVO
- Fahrtstilüberwachung einzelner Fahrer: § 26 BDSG + Betriebsvereinbarung
- Regresszwecke (wer hatte Fahrzeug bei Unfall): § 26 BDSG, Verhältnismäßigkeit

## Betriebsvereinbarung Telematik

### Notwendigkeit
- Wenn Telematik Arbeitnehmer überwacht: Betriebsrat mitbestimmungspflichtig (§ 87 I Nr. 6 BetrVG)
- Ohne Betriebsrat-Zustimmung: Daten nicht verwertbar
- Betriebsvereinbarung (BV) + Zustimmung Betriebsrat: Erlaubnis für Datenverarbeitung

### Inhalt der Betriebsvereinbarung
1. Zweck der Telematik (klar definiert: nur Flottenoptimierung, nicht Leistungsüberwachung)
2. Datenkategorien: GPS ja, Fahrstil nein / nur aggregiert
3. Aufbewahrungsfristen: GPS-Daten max. 30 Tage; Ausnahme bei Unfallbezug bis Abschluss
4. Zugriffsberechtigte: Flottenmanager, nicht Vorgesetzte
5. Rechte der Arbeitnehmer: Auskunft, Berichtigung, Widerspruch
6. Keine Verhaltenskontrolle: Daten nicht für Abmahnungen verwenden

## Telematik-Klauseln im Leasingvertrag

### Pflichten des LG
- Datenverarbeitung durch LG: Nur für vertragsgemäße Zwecke (Fahrzeugdiagnose, Standort bei Diebstahl)
- AVV (Art. 28 DSGVO): Wenn Telematik-Dienstleister im Auftrag des LN
- Weitergabe an Dritte: Nur mit Erlaubnis des LN

### Pflichten des LN
- Fahrer informieren (Art. 13 DSGVO)
- Betriebsvereinbarung umsetzen
- Keine unautorisierten Tracking-Modifikationen

## Datenstrategie und Flottenoptimierung

### Auswertungsszenarien
1. **Kraftstoffoptimierung**: Schlechte Fahrgewohnheiten identifizieren → Schulungspotenzial
2. **Geofencing**: Alarm wenn Fahrzeug außerhalb erlaubter Zone
3. **Predictive Maintenance**: OBD-Daten analysieren → Wartung vor Ausfall
4. **Diebstahlrückverfolgung**: GPS-Echtzeitposition für Polizei

### Kennzahlen (KPIs) für Flottenmanager
- Durchschnittlicher Kraftstoffverbrauch/100 km
- Anzahl Harsh Events (Vollbremsungen, Beschleunigung)
- Stillstandzeiten
- Gesamtkm vs. geplante km

## Prüfprogramm

1. Betriebsvereinbarung Telematik: Abgeschlossen und DSGVO-konform?
2. Art. 13 DSGVO: Fahrer über Telematik informiert?
3. AVV mit Telematik-Dienstleister vorhanden?
4. Daten-Löschkonzept: GPS max. 30 Tage?
5. LG-Telematik-Klausel: Nur vertragsgemäße Verwendung?
6. Regresszwecke: Fahrerzuordnung DSGVO-konform?

## Typische Fallen

- Keine Betriebsvereinbarung → Telematikdaten nicht verwertbar; Betriebsrat kann Unterlassung verlangen
- Fahrer nicht informiert (Art. 13 DSGVO) → Bußgeld bis 20 Mio. € oder 4 % Jahresumsatz
- Daten länger als nötig gespeichert → DSGVO-Verstoß
- Fahrtstil-Auswertung für Abmahnungen verwendet → § 87 I Nr. 6 BetrVG verletzt

## Normen und Quellen

- DSGVO Art. 6, 13, 28: https://eur-lex.europa.eu
- § 26 BDSG: https://www.gesetze-im-internet.de/bdsg_2018/__26.html
- § 87 I Nr. 6 BetrVG (Mitbestimmung Überwachung): https://www.gesetze-im-internet.de/betrvg/__87.html
- Art. 83 DSGVO (Bußgelder): https://eur-lex.europa.eu
- BAG, Beschluss vom 29.06.2004 – 1 ABR 21/03, Rn. 25 ff. ([Volltextkopie](https://www.anwalt24.de/urteile/bag/2004-06-29/1-abr-21_03)). Verhältnismäßigkeit einer betrieblichen Videoüberwachung prüfen. Für Fahrzeugtelematik Erfassungsumfang, Zweck und Zugriff gesondert bewerten.

## Output-Formate

- **Betriebsvereinbarung Telematik**: Mustertext mit DSGVO-Anforderungen
- **Datenschutzinformation Fahrer**: Art. 13 DSGVO für Flottenleasing
- **AVV-Telematik**: Muster für LN mit Telematik-Dienstleister
- **Telematik-KPI-Dashboard**: Excel-Vorlage mit Flottenauswertung

<!-- BEGIN ausformulierungspflicht (autogen) -->
> **Ausformulierungspflicht und Formatstandard.** Das Endprodukt wird in **vollständigen, ausformulierten Sätzen** geliefert — keine Stichwortskelette, keine leeren Klauselrümpfe, keine reinen Aufzählungen. Klauseln stehen als ausformulierte Rechtsfolgen-Sätze; Platzhalter wie `[Name der Mandantin]` werden klar markiert, der umgebende Text bleibt vollständig.
>
> **Schriftbild:** Wenn ein Schriftsatz, Vertrag, Memo, Beschluss, Vermerk oder sonstiges Enddokument als DOCX, PDF oder formatierter Text ausgegeben wird, ist **Times New Roman 11 pt** als Grundschrift zu verwenden. Überschriften bleiben in derselben Schrift und dürfen nur fett oder abgestuft sein. Bei reiner Markdown- oder Chat-Ausgabe wird dieser Formatwunsch als Exporthinweis aufgenommen.
>
> **Nummerierung:** Gliederung ausschließlich dezimal (`1`, `1.1`, `1.1.1` und so weiter). Keine römischen Ziffern, keine Buchstaben- oder Mischgliederung.
<!-- END ausformulierungspflicht (autogen) -->

