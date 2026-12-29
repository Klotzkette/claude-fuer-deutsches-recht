# Registerdaten JSON-Mapping

## 1. Zweck

Diese Vorlage übersetzt interne Registerdaten in eine JSON-nahe Arbeitsstruktur. Sie dient der Qualitaetssicherung und dem späteren Abgleich mit der öffentlichen API-Antwort. Sie ist keine technische Einreichung an das Lobbyregister.

## 2. Quellen

- JSON-Schema Registereintrag: https://www.lobbyregister.bundestag.de/json-schemas/current/Lobbyregister-Registereintrag-schema.json
- API/Open-Data-Referenz: ../../references/open-data-api-v2.md

## 3. Mapping-Tabelle

| Öffentliches JSON-Feld | Interne Quelle | Portalabschnitt | Freigabestatus | Abgleich nach Veröffentlichung |
|---|---|---|---|---|
| `registerNumber` |  | automatisch nach Veröffentlichung |  |  |
| `accountDetails.activeLobbyist` | Compliance-Entscheidung | Kontostatus |  |  |
| `accountDetails.firstPublicationDate` | API/API-Export | Veröffentlichung |  |  |
| `accountDetails.lastUpdateDate` | Portalhistorie | Änderungen |  |  |
| `registerEntryDetails.version` | API/API-Export | Version |  |  |
| `registerEntryDetails.legislation` | API/API-Export | Gesetzeslage |  |  |
| `registerEntryDetails.detailsPageUrl` | API/API-Export | Öffentliche Seite |  |  |
| `registerEntryDetails.pdfUrl` | API/API-Export | PDF |  |  |
| `lobbyistIdentity.identity` | Rechtsträgerprüfung | Person/Organisation |  |  |
| `lobbyistIdentity.companyName` | Registerauszug/Satzung | Name |  |  |
| `activitiesAndInterests` | Tätigkeitsbeschreibung | Interessen und Tätigkeit |  |  |
| `employeesInvolvedInLobbying` | HR/Projektliste | Betraute Personen |  |  |
| `financialExpenses` | Finance/Controlling | Finanzaufwendungen |  |  |
| `mainFundingSources` | Finance | Hauptfinanzierung |  |  |
| `publicAllowances` | Zuwendungsbuchhaltung | Öffentliche Zuwendungen |  |  |
| `donators` | Spenden-/Schenkungsregister | Schenkungen |  |  |
| `membershipFees` | Mitgliederverwaltung | Mitgliedsbeiträge |  |  |
| `annualReports` | Jahresabschluss | Berichte |  |  |
| `regulatoryProjects` | Public-Affairs-Log | Regelungsvorhaben |  |  |
| `statements` | Dokumentenmanagement | Stellungnahmen/Gutachten |  |  |
| `contracts` | Vertragsregister | Auftrag/Auftraggeber |  |  |
| `codeOfConduct.ownCodeOfConduct` | Compliance | Verhaltenskodex |  |  |

## 4. Stop-Punkte

- Ein internes Feld hat keine belastbare Quelle.
- Portaltext und JSON-nahe Arbeitsstruktur weichen inhaltlich voneinander ab.
- Ein Zweigentwurf bildet dieselbe juristische Person ein zweites Mal ab.
- Finanzdaten werden doppelt gezählt oder auf nicht vergleichbare Geschäftsjahre verteilt.
- Das Plugin soll eine technische Einreichung behaupten, obwohl nur ein lesender API-Abruf belegt ist.

## 5. Ergebnis

- Freigabefähiges Portal-Mapping:
- Noch offene Felder:
- Nach Veröffentlichung per API zu prüfen:
- Nächste Portalaktion:
