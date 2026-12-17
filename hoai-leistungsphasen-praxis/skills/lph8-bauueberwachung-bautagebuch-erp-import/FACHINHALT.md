---
name: lph8-bauueberwachung-bautagebuch-erp-import
description: "Für Bautagebuch und ERP-Import in der Bauüberwachung LPH 8: ordnet Norm, Beweislast und Gegenargument; Ergebnis: Prüfprodukt mit Risiko und nächstem Schritt."
---

# Bautagebuch und ERP-Import in der Bauueberwachung LPH 8

## Arbeitsweg

- Rolle, Ziel und gewünschtes Arbeitsprodukt klären: Wer handelt, welche Entscheidung steht an, welche Frist läuft und welcher Output wird gebraucht?
- Fristen und Eilrisiken zuerst markieren: nur die Fristen des konkreten Rechtsgebiets und der Akte verwenden; Widerspruch, Klage, Einspruch, Rechtsmittel, Verjährung, Verwirkung, Rüge-, Anzeige-, Anmelde- und Ausschlussfristen strikt trennen und nie aus einem anderen Fachgebiet übernehmen.
- Tragende Normen verifizieren: HOAI Paragrafen 1 bis 13 sowie nur das einschlägige Leistungsbild für Gebäude und Innenräume nach Paragraf 34, Freianlagen nach Paragraf 39, Ingenieurbauwerke nach Paragraf 43, Verkehrsanlagen nach Paragraf 47, Tragwerksplanung nach Paragraf 51 oder Technische Ausrüstung nach Paragraf 55; Architekten- und Ingenieurvertrag nach BGB Paragrafen 650p bis 650t. VOB/B nur anwenden, wenn sie wirksam vereinbart und für die konkrete Bauleistung einschlägig ist.
- Zuständige Stelle bestimmen und Adressaten richtig wählen: Mandant, Gegner, zuständige Behörde oder Gericht, Sachverständige, ggf. EU-/internationale Stelle (siehe Skill-Detail).
- Dokumente und Beweismittel sammeln und auf Lücken prüfen: Verwaltungsakte, Vertragsurkunden, Schriftsätze, Bescheide, Protokolle, Sachverständigengutachten und externe Beweismittel des Fachgebiets — fehlende Belege durch Akteneinsicht oder Rückfrage beim Mandanten beschaffen, Live-Check für tagesaktuelle Normänderungen und Verwaltungspraxis.

## Spezialwissen

Das Bautagebuch hält Beobachtungen zu Witterung, Personal, Maschinen und Ausführung fest. Welche Schlüsse tragen die Einträge, wenn man sie mit Fotos, Liefernachweisen und dem Terminplan vergleicht? Für diesen Arbeitsablauf sind tägliche Einträge und ein Export ins ERP vorgesehen.

## Bauwerk und Auftrag

- Industrieanlage Leverkusen 36 Monate Bauzeit: 1.080 Tagesberichte digital in Nevaris, automatischer DWD-Import Wetterdaten, Bausumme 42 Mio. EUR, Auftraggeber Chemiekonzern
- Krankenhausneubau Stuttgart: Taeglich digitales Bautagebuch in PlanRadar, SAP PS Fortschrittsbuchung, 18 Monate, Bausumme 68 Mio. EUR
- Windpark Nordsee: RIB iTWO Bautagebuch-Modul, taeglich Fortschritt je WEA Fundament, automatischer SAP PS Export, 14 WEA 22 Monate

## Erste Schritte Bautagebuch digital

1. Software-Auswahl und Einrichtung: Nevaris Build, RIB iTWO oder PlanRadar je nach Projektanforderung und Auftraggeber-Vorgabe ERP-Schnittstelle einrichten
2. Grundstruktur Tagesbericht: Datum, Wetter automatisch DWD API, Temperatur, Niederschlag, Wind, Personalstärke AN je Gewerk, Maschinengeraet, Baufortschritt je Vorgaenge
3. Wetter-API DWD Integration: Kostenloser DWD Open Data API JSON-Format, Stationsauswahl naechste DWD-Station, Import automatisch 8 Uhr morgens
4. Vorgangs-Fortschritt SAP PS: Bautagebuch-Eintrag Vorgangsfortschritt 0-100 Prozent, automatischer Update SAP PS Netzplan-Vorgang, Meilenstein-Trigger
5. Behinderungen dokumentieren: Formular Behinderungsanzeige nach VOB/B § 6, Ursache, Dauer, betroffene Vorgaenge, Kostenscha­etzung Nachtrag, elektronische Signatur eIDAS
6. Tagesabschluss und Freigabe: Bauleiter Gegenpruefung Eintrag, elektronische Unterschrift qualifizierte Signatur, Unveraenderlichkeit nach eIDAS, Archivierung revisionssicher

## Normen und Rechtsrahmen

- §§ 650p, 650q BGB. Vereinbarte Überwachungsziele und konkrete Dokumentationsabreden aus dem Auftrag ermitteln.
- Anlage 10 Nr. 10.1 HOAI, LPH 8 Buchst. e nennt als Grundleistung die Dokumentation des Bauablaufs. Ein Bautagebuch ist ein Beispiel. Takt und Medium anhand der Vereinbarung und des Dokumentationsbedarfs prüfen.
- VOB/B § 6 Behinderungen und Unterbrechungen: Behinderungsanzeige Schriftform, Fristen, Kausalitaet
- Bei jedem Import Originaleintrag, nachträgliche Änderungen und Zuordnung zum Vertrag prüfen. Vergleiche den festgehaltenen Bauablauf mit dem vertraglichen Soll und markiere ungeklärte Abweichungen.
- Vor der Wahl einer elektronischen Signatur gesetzliche und vertragliche Formvorgaben prüfen. Original, Verfasser und spätere Änderungen nachvollziehbar sichern.
- AHO Heft 9 Leistungen Projektmanagement: Bautagebuch als Informations- und Dokumentationspflicht PM

## Prüferaster und Kontrollpunkte

1. Vollstaendigkeit Pflichtfelder: Datum, Wetter Temperatur Min/Max und Niederschlag, Personalstärke, Maschineneinsatz, Bautaetigkeit, Besonderheiten, Unterschrift
2. Wetter-Daten-Abgleich: DWD-API Import mit Bautagebuch-Eintrag verglichen, Abweichung groeßer 3 Grad Celsius oder 10 mm Regen begruendet
3. Behinderungsanzeige Vollstaendigkeit: VOB/B § 6 Angaben vollstaendig, Zeitpunkt Erkennbarkeit, Behinderungs-Ursache, Einfluss auf Bauzeit, Nachweis durch AN
4. SAP PS Import: Tagesbericht-Daten automatisch in SAP PS Fortschrittsbuchung, Mismatch-Alert bei Abweichung Soll-Ist groesser 10 Prozent
5. Archivierungs-Protokoll: Revisionssichere Ablage eIDAS, Manipulationsschutz Hash-Summe, Loeschsperre mindestens 10 Jahre
6. Lueckenlosigkeit: Kein Werktag ohne Bautagebuch-Eintrag, bei Stillstand-Tagen Eintrag Stillstand mit Ursache

## Foto-, Video- und Dokumentenanalyse

- Nevaris Build Bautagebuch: Modul Tagesberichte, DWD-API-Plugin, SAP-Schnittstelle, eIDAS-Signatur, PDF-Export, Archivierung intern oder Cloud
- RIB iTWO Bautagebuch-Modul: Integration Termin- und Kostencontrolling, Fortschrittsbuchung SAP PS, Behinderungsanzeige-Formular
- PlanRadar Tagesbericht: Mobil aus Baustelle, Foto-Upload, Gewerk-Filter, SAP-Export CSV, Wetter-Autoimport
- DWD Open Data API: Stundenwerte Temperatur, Niederschlag, Wind, Format JSON oder CSV, kostenlos für kommerzielle Nutzung laut DWD-Nutzungsbedingungen
- SAP S/4HANA EAM-Schnittstelle: BAPI Bautagebuch-Import, Vorgangsfortschritt aktualisiert, Meilenstein automatisch gesetzt, KPI-Dashboard Fortschritt

## Meldungserstellung im ERP / SAP

- SAP PS Fortschritt: Transaktionscode CJ20N Projektstruktur, Vorgangs-Fortschritt je Bautagebuch-Import, automatische Terminkontrolle mit Soll-Termin
- SAP PM Meldung bei Behinderung: Equipment-Nr Bauabschnitt, Meldungsart M2 Behinderung, Text VOB/B § 6 Behinderungsanzeige, Fotos und DWD-Protokoll als Anhang
- SAP CO Projekt-Kostenauswertung: Tagesbericht-Stunden fliessen in CO-Kostentraeger, Soll-Ist Vergleich Personalkosten, Prognose Gesamtkosten
- SAP FI Zahlungsfreigabe: Abschlagsrechnung nach Bautagebuch-Fortschritt automatisch vorgeschlagen, Prüfung und Freigabe Projektleiter
- Workflow: Tagesbericht erstellt, Bauleiter Gegenpruefung und Signatur, Import SAP PS automatisch, Meilenstein aktiviert, SAP FI Zahlungsvorschlag generiert

## Typische Fallstricke

- Nachträge mit tatsächlichem Erstellungsdatum und zugrunde liegenden Belegen kenntlich machen. Rückdatierungen ausschließen.
- Wetterdaten nicht belegt: Nur subjektive Beschreibung, kein DWD-Beleg, Auftraggeber zweifelt Behinderungsanzeige an
- SAP PS Import-Fehler nicht bemerkt: Fortschritt falsch gebucht, Meilenstein fehlerhaft gesetzt, Zahlungsfreigabe blockiert
- Bei einem unsignierten Export die Herkunft am Originalsystem prüfen und mögliche Formmängel von der inhaltlichen Beweiskraft unterscheiden.

## Hinweise zur Qualitaetssicherung

- Erklärungen zur Abnahme von bloßen Ausführungsnachweisen trennen. Formabrede, Beteiligte und Vertretungsmacht prüfen.
- Verjährung für Bau- und Überwachungsleistungen getrennt ermitteln. Die jeweilige Abnahme und gegebenenfalls wirksam vereinbarte Fristen nach § 13 Abs. 4 VOB/B neben § 634a BGB prüfen.
- Für die Übergabe an die Objektbetreuung den Dokumentationsumfang, das Archivformat und zulässige Zugriffsrechte klären.

## Quellen

- [HOAI § 34 und Anlage 10, LPH 8](https://testphase.rechtsinformationen.bund.de/v1/legislation/eli/bund/bgbl-1/2013/s2276/2023-03-28/1/deu/2025-09-23/regelungstext-1.html#anlagen-n1_anlage-n10)
- [§ 650p BGB](https://www.gesetze-im-internet.de/bgb/__650p.html)
- [§ 650q BGB (anwendbare Vorschriften)](https://www.gesetze-im-internet.de/bgb/__650q.html)
- [eIDAS EU 910/2014](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX:32014R0910)
- [§ 634 BGB, Rechte bei Mängeln](https://www.gesetze-im-internet.de/bgb/__634.html)
- [BGH, Urteil vom 28.07.2011 – VII ZR 65/10, Rn. 13–18, 22](https://testphase.rechtsinformationen.bund.de/v1/rechtsprechung/KORE301372011/KORE301372011.html). Das vertraglich einbezogene damalige Leistungsbild verlangte ein Bautagebuch. Unterblieb das Führen, kam Minderung in Betracht. Die fehlende Aushändigung allein belegte den Mangel noch nicht. Den heutigen Auftrag gesondert auslegen.

Für VOB/B § 6 Behinderungen die einschlägige Fassung und Anwendbarkeit im Projekt prüfen.
