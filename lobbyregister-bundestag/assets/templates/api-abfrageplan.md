# API-Abfrageplan Lobbyregister

## 1. Zweck

- Mandat oder Monitoring:
- Eigener Eintrag, Gegenpartei, Auftraggeber, Unterauftragnehmer oder Marktbeobachtung:
- Rechts-/Compliance-Frage:
- Verantwortliche Person:
- Wiedervorlage:

## 2. Offizielle Quelle

- Open Data/API: https://www.lobbyregister.bundestag.de/informationen-und-hilfe/open-data-1049716
- API V2 YAML: https://api.lobbyregister.bundestag.de/rest/v2/R2.21-de.yaml
- Referenz im Plugin: ../../references/open-data-api-v2.md

## 3. Suchprofil

| Suche | Begriff oder Registernummer | Ziel | Erwartetes Ergebnis | Risiko bei Abweichung |
|---|---|---|---|---|
| Freitext Organisation |  | eigener oder fremder Eintrag auffinden |  |  |
| Freitext Marke/Projekt |  | Varianten, Schreibweisen, Zweigniederlassungen finden |  |  |
| Registernummer |  | amtlichen Eintrag ziehen |  |  |
| Version |  | Änderungshistorie prüfen |  |  |
| Statistik | `statistics/registerentries` | Datenstand der Abfrage dokumentieren |  |  |

## 4. Abfragebefehle

```bash
test -n "${LOBBYREGISTER_API_KEY:?LOBBYREGISTER_API_KEY fehlt}"

curl -H "Authorization: ApiKey ${LOBBYREGISTER_API_KEY}" \
  "https://api.lobbyregister.bundestag.de/rest/v2/registerentries?q=Suchbegriff&format=json"

curl -H "Authorization: ApiKey ${LOBBYREGISTER_API_KEY}" \
  "https://api.lobbyregister.bundestag.de/rest/v2/registerentries/R001234?format=json"

curl -H "Authorization: ApiKey ${LOBBYREGISTER_API_KEY}" \
  "https://api.lobbyregister.bundestag.de/rest/v2/registerentries/R001234/1?format=json"
```

## 5. Cursor-Protokoll

| Lauf | Suchparameter | Eingesetzter Cursor | Antwort-Cursor | Trefferzahl | Hash der Antwort | Nächste Aktion |
|---|---|---|---|---|---|---|
| 1 |  | keiner |  |  |  |  |
| 2 |  |  |  |  |  |  |
| Abschluss |  | unverändert | unverändert |  |  | Akte schliessen |

## 6. Mindestprüfung

- `sourceDate` und Abrufzeitpunkt gesichert
- `registerNumber` und `version` gesichert
- `detailsPageUrl` und `pdfUrl` gesichert
- Status aktiv/inaktiv geprüft
- letzte Aktualisierung und fehlende Updates geprüft
- `refusedAnything` und Kodexverstöße geprüft
- Name, Rechtsform, Adresse und betraute Personen gegen interne Akte geprüft
- Regelungsvorhaben, Stellungnahmen und Auftraggeber gegen interne Akte geprüft
- Finanzaufwendungen, Zuwendungen, Schenkungen, Mitgliedsbeiträge und Berichte gegen Freigabe geprüft

## 7. Ergebnis

- Keine Treffer:
- Ein Treffer:
- Mehrere Treffer:
- Dublette oder Zweigniederlassungsrisiko:
- Änderungsbedarf im Portal:
- Monitoring wiederholen am:
