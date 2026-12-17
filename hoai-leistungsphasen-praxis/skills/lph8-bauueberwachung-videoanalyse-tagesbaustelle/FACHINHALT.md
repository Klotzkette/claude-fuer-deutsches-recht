---
name: lph8-bauueberwachung-videoanalyse-tagesbaustelle
description: "Für Videoanalyse Tagesbaustelle in der Bauüberwachung LPH 8: ordnet Norm, Beweislast und Gegenargument; Ergebnis: Prüfprodukt mit Risiko und nächstem Schritt."
---

# Videoanalyse Tagesbaustelle in der Bauueberwachung LPH 8

## Arbeitsweg

- Rolle, Ziel und gewünschtes Arbeitsprodukt klären: Wer handelt, welche Entscheidung steht an, welche Frist läuft und welcher Output wird gebraucht?
- Fristen und Eilrisiken zuerst markieren: nur die Fristen des konkreten Rechtsgebiets und der Akte verwenden; Widerspruch, Klage, Einspruch, Rechtsmittel, Verjährung, Verwirkung, Rüge-, Anzeige-, Anmelde- und Ausschlussfristen strikt trennen und nie aus einem anderen Fachgebiet übernehmen.
- Tragende Normen verifizieren: HOAI Paragrafen 1 bis 13 sowie nur das einschlägige Leistungsbild für Gebäude und Innenräume nach Paragraf 34, Freianlagen nach Paragraf 39, Ingenieurbauwerke nach Paragraf 43, Verkehrsanlagen nach Paragraf 47, Tragwerksplanung nach Paragraf 51 oder Technische Ausrüstung nach Paragraf 55; Architekten- und Ingenieurvertrag nach BGB Paragrafen 650p bis 650t. VOB/B nur anwenden, wenn sie wirksam vereinbart und für die konkrete Bauleistung einschlägig ist.
- Zuständige Stelle bestimmen und Adressaten richtig wählen: Mandant, Gegner, zuständige Behörde oder Gericht, Sachverständige, ggf. EU-/internationale Stelle (siehe Skill-Detail).
- Dokumente und Beweismittel sammeln und auf Lücken prüfen: Verwaltungsakte, Vertragsurkunden, Schriftsätze, Bescheide, Protokolle, Sachverständigengutachten und externe Beweismittel des Fachgebiets — fehlende Belege durch Akteneinsicht oder Rückfrage beim Mandanten beschaffen, Live-Check für tagesaktuelle Normänderungen und Verwaltungspraxis.

## Spezialwissen

Was ist im Zeitraffer tatsächlich zu erkennen? Vergleiche für den streitigen Arbeitsschritt Bildausschnitt, Aufnahmeintervall und bekannte Ausfälle mit Bautagebuch, Lieferscheinen und Terminplan. Halte Lücken und abweichende Befunde separat fest.

## Bauwerk und Auftrag

- Grossbaustelle Rechenzentrum Muenchen 24 Monate Bauzeit: 4 Webcam-Standorte Mobotix M73, Zeitraffervideo taeglich automatisch generiert, Bausumme 80 Mio. EUR, Auftraggeber IT-Konzern
- Bruckenneubau Bundesstrasse B27: GoPro HERO11 an Schalwagen befestigt, Betonage-Zeitraffer je Segment, Konflikt-Dokumentation Behinderung
- Klaeranlage Erweiterung: Matterport Pro3 alle 4 Wochen 3D-Scan, Baufortschritt-Vergleich 3D Soll-Ist, 42 Scans gesamt

## Erste Schritte zur Videodokumentation

1. Kamera-Aufstellung Plan: Positionen Webcam für optimale Sichtabdeckung Baustellen-Schlüssel-Bereiche, Stromanschluss 230 V oder Akku-Pack, WLAN-Verbindung oder LTE-Router
2. Zeitraffer-Konfiguration GoPro: Intervall 2 Minuten für Gesamtbaustelle, 30 Sekunden für Betonage-Events, Speicherkapazitaet 256 GB SD-Karte pro Monat
3. Webcam-Installation Mobotix M73: Montagepunkt 5-8 m Höhe auf Geruest oder Turm, 180 Grad-Fisheye-Objektiv, Bildspeicherung NAS oder Cloud, DSGVO-Einwilligung Arbeitnehmer
4. 360-Grad-Scan Matterport: Scan alle 4-6 Wochen Innenraeume, 5 Minuten je Standpunkt, Exportformat OBJ und XYZ, BIM360-Integration
5. Tagesauswertung Video: Zusammenschnitt taeglich automatisch als MP4 5 Minuten, Zeitstempel eingeblendet, Wetterdaten DWD als Overlay
6. Konflikt-Dokumentation: Bei Behinderungsanzeige Videoschnitt 30 Minuten vor bis nach Ereignis, Export für Rechtsstreit, Sicherungskopie extern

## Normen und Rechtsrahmen

- §§ 650p, 650q BGB. Vereinbarte Überwachungsziele und konkrete Dokumentationsabreden aus dem Auftrag ermitteln.
- Anlage 10 Nr. 10.1 HOAI, LPH 8 Buchst. e nennt als Grundleistung die Dokumentation des Bauablaufs. Ein Bautagebuch ist ein Beispiel. Takt und Medium anhand der Vereinbarung und des Dokumentationsbedarfs prüfen.
- Vor der Aufnahme Zweck, Rechtsgrundlage nach Art. 6 DSGVO und bei Beschäftigten den Anwendungsbereich des § 26 BDSG prüfen. Personen möglichst ausblenden. Informationspflichten, Löschung und gegebenenfalls Datenschutz-Folgenabschätzung klären.
- Bei wirksamer Einbeziehung der VOB/B die Bedenkenanzeige nach § 4 Abs. 3 und Mängelansprüche nach § 13 vom Umfang des Überwachungsauftrags trennen.
- Bei Beschäftigtenaufnahmen Freiwilligkeit einer etwaigen Einwilligung, Verhältnismäßigkeit und Mitbestimmungsrechte prüfen. Keine beiläufige Verhaltenskontrolle.
- Für jede Aufnahme Zeitpunkt, Standort, Urheber und Originaldatei sichern. Sichtbaren Bauzustand von möglichen Mängelursachen trennen. Ein Bild allein belegt weder Kausalität noch Verantwortung.

## Prüferaster und Kontrollpunkte

1. Kameraabdeckung Vollstaendigkeit: Montagecranes, kritische Einbauzonen und Zugaenge vollstaendig sichtbar, Sichtfeld-Ueberlappung 20 Prozent
2. Bildqualitaet taeglich: Automatische Qualitaets-Check Helligkeit und Schaerfe, Alarm bei Kameraausfall, Backup-Kamera griffbereit
3. Zeitstempel-Genauigkeit: Kamerasynchronisation NTP-Server, Abweichung kleiner 30 Sekunden, für Rechtsstreit relevant
4. Datensicherung: Taeglich Backup auf NAS und Cloud-Storage AWS S3 oder Azure, 365 Tage Retention für Gewaehrleistungsphase
5. Matterport-Scan Vollstaendigkeit: Alle Raeume bis einschliesslich Keller und Technikzentrale gescannt, Lueckenfreiheit geprueft in Matterport-Dashboard
6. DSGVO-Konformitaet: Hinweisschilder auf Videoaufnahme nach Art. 13 DSGVO, Einwilligungen archiviert, Loeschkonzept dokumentiert

## Foto-, Video- und Dokumentenanalyse

- Mobotix M73 Panoramakamera: 12 MP, IP66 Wetterschutz, integrierte Bewegungserkennung, ONVIF-Standard für VMS-Integration
- GoPro HERO11 Zeitraffer: RAW-Bilder für Nachbearbeitung, GPS-Track, Gyro-Stabilisierung, wasserdicht bis 10 m
- Matterport Pro3: LiDAR und Kamerasensor, Innenraeume bis 300 m Reichweite, 3D-Modell OBJ-Export, BIM360-Plugin für Direktimport
- Vuze XR 360-Grad-Kamera: 5.7K Aufloesunng, VR-Viewer für Remote-Inspektion durch Bauherren, Export MP4 360
- BuiltSpace oder Procore Baufortschritts-Videoauswertung: KI-gestutzte Aktivitaetserkennung, automatische Baufortschrittserfassung aus Videostream

## Meldungserstellung im ERP / SAP

- SAP PM Meldungsart M2 Videonachweis Schaden: Equipment-Nr Bauabschnitt, Schadenscode aus Videobefund, Zeitstempel Video im Meldungstext als Beweis
- SAP PS Baufortschritt: Vorgangsfortschritt 0-100 Prozent automatisch aus Videoauswertung BuiltSpace, SAP PS Meilenstein aktualisiert
- PlanRadar Video-Anhang: Drohnenvideo oder GoPro-Clip max. 500 MB als Anhang an Meldung, Zeitstempel Verbindung
- BIM360 Document Management: Taeglich-Video-Zusammenschnitte archiviert nach Datum, Zugriff alle Projektbeteiligten
- Workflow: Behinderungsanzeige AN, Videoausschnitt exportiert und an Bauleiter, Begehung T+1, Protokoll Behinderung, SAP PS Mehrkosten-Nachtrag

## Typische Fallstricke

- Ein Hinweisschild ersetzt keine Rechtsgrundlage. Bei unklarer Zulässigkeit keine Kamera freigeben. Bußgeldrisiken nach konkretem Verstoß prüfen.
- Kameraausfall nicht bemerkt: Keine Aufnahmen waehrend kritischer Bauphase, Beweis für Behinderungsfall fehlt
- Zeitstempel-Asynchronie: Kamera um 30 Minuten falsch, Videobeweise im Streitfall angezweifelt
- Zu geringes Kamera-Aufloesungsquerschnitt: Wichtige Details wie Risse oder Bewehrungslage nicht erkennbar

## Hinweise zur Qualitaetssicherung

- Erklärungen zur Abnahme von bloßen Ausführungsnachweisen trennen. Formabrede, Beteiligte und Vertretungsmacht prüfen.
- Verjährung für Bau- und Überwachungsleistungen getrennt ermitteln. Die jeweilige Abnahme und gegebenenfalls wirksam vereinbarte Fristen nach § 13 Abs. 4 VOB/B neben § 634a BGB prüfen.
- Für die Übergabe an die Objektbetreuung den Dokumentationsumfang, das Archivformat und zulässige Zugriffsrechte klären.

## Quellen

- [HOAI § 34 und Anlage 10, LPH 8](https://testphase.rechtsinformationen.bund.de/v1/legislation/eli/bund/bgbl-1/2013/s2276/2023-03-28/1/deu/2025-09-23/regelungstext-1.html#anlagen-n1_anlage-n10)
- [§ 650p BGB](https://www.gesetze-im-internet.de/bgb/__650p.html)
- [DSGVO Art. 6 Rechtmaessigkeit Verarbeitung](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32016R0679)
- [§ 650q BGB (anwendbare Vorschriften)](https://www.gesetze-im-internet.de/bgb/__650q.html)
- [BGB § 634 Maengelansprueche](https://www.gesetze-im-internet.de/bgb/__634.html)

Für VOB/B § 4 Ausführung die einschlägige Fassung und Anwendbarkeit im Projekt prüfen.
