# E-Rechnung, GoBD und Billing

## 1. Rechnungsstamm

| Feld | Inhalt | Status |
| --- | --- | --- |
| Rechnungsnummer |  | offen |
| Mandant |  | offen |
| Aktenzeichen |  | offen |
| Leistungszeitraum |  | offen |
| Umsatzsteuerlogik | Inland / EU / Drittland / Reverse Charge / befreit | offen |
| Format | PDF / XRechnung / ZUGFeRD | offen |
| Export | DATEV / CSV / manuell | offen |

## 2. Leistungspositionen

| Datum | Fee Earner | Workstream | Tätigkeit | Dauer | Satz | Betrag | Narrative | Beleg |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
|  |  |  |  |  |  |  |  |  |

## 3. XRechnung-Datenblock

| Pflichtfeld | Wert | Quelle |
| --- | --- | --- |
| Buyer reference |  |  |
| Seller VAT ID |  |  |
| Invoice issue date |  |  |
| Tax point date |  |  |
| Payment terms |  |  |
| Line item net amount |  |  |
| VAT category |  |  |

## 4. GoBD-Protokoll

- Rechnungsnummer fortlaufend und nicht doppelt vergeben.
- Jede Änderung protokolliert.
- Storno und Korrekturrechnung statt Überschreiben.
- Belege und Leistungsnachweise unveränderbar ablegen.
- XML/PDF/A-3 technisch separat validieren, bevor Versand als final gilt.
