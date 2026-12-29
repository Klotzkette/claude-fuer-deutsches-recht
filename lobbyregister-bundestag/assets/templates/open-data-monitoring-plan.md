# Open-Data-Monitoring-Plan

## 1. Monitoring-Gegenstand

- Organisation oder Person:
- Registernummer:
- Beobachteter Themenbereich:
- Suchbegriffe und Schreibweisen:
- Zweck: Eigenkontrolle, Gegenparteiencheck, Marktmonitoring oder Verdachtsprüfung
- Startdatum:
- Frequenz:
- Verantwortliche Stelle:

## 2. Datenquellen

| Quelle | URL oder Endpunkt | Zweck | Frequenz | Ablage |
|---|---|---|---|---|
| Öffentliche Detailseite |  | Sichtprüfung |  |  |
| PDF des Eintrags |  | Aktenversion |  |  |
| API Einzelabruf | `/registerentries/{registerNumber}` | maschinenlesbarer Diff |  |  |
| API Version | `/registerentries/{registerNumber}/{version}` | Historie |  |  |
| API Suche | `/registerentries?q=...` | Dubletten und Markt |  |  |
| Statistik | `/statistics/registerentries` | Datenstand belegen |  |  |

## 3. Alarmregeln

| Ausloeser | Bewertung | Sofortaktion | Frist |
|---|---|---|---|
| eigener Eintrag inaktiv | Rot | Portalstatus prüfen | sofort |
| `updateMissing` wahr | Rot | Aktualisierungsakte öffnen | sofort |
| neue Version ohne interne Freigabeakte | Rot | Revisionsspur prüfen | sofort |
| neue Stellungnahme fehlt im Register | Orange | Quartalsupload prüfen | nächster Arbeitstag |
| Auftraggeber/Unterauftrag weicht ab | Orange | Vertragsregister abgleichen | nächster Arbeitstag |
| Zweigniederlassung als zweiter Treffer | Orange/Rot | Doppelregistrierungsvermerk | nächster Arbeitstag |
| Kodexverstoss markiert | Rot | Compliance und Geschäftsleitung informieren | sofort |
| Gegenpartei neu registriert | Grün/Orange | Due-Diligence-Akte aktualisieren | nächster Lauf |

## 4. Ergebnisformat

- letzte erfolgreiche Abfrage:
- letzte API-Version:
- letzter API-Cursor:
- Anzahl Treffer:
- gespeicherte Antwortdateien:
- offene Warnungen:
- Portalaktion:
- nächster Lauf:
