---
name: fristenbuch-fuehren
description: "Für Zentrales Fristenbuch der Kanzlei: prüft Frist, Form, Zuständigkeit und Eilbedarf; Ergebnis: Fristen- und Risikoampel."
---

# Zentrales Fristenbuch der Kanzlei

## Arbeitsweg

- Rolle, Ziel und gewünschtes Arbeitsprodukt klären: Wer handelt, welche Entscheidung steht an, welche Frist läuft und welcher Output wird gebraucht?
- Fristen und Eilrisiken zuerst markieren: nur die Fristen des konkreten Rechtsgebiets und der Akte verwenden; Widerspruch, Klage, Einspruch, Rechtsmittel, Verjährung, Verwirkung, Rüge-, Anzeige-, Anmelde- und Ausschlussfristen strikt trennen und nie aus einem anderen Fachgebiet übernehmen.
- Tragende Normen verifizieren: BRAO §§ 43, 43a, 43e, 45, 49b, 53, 59b, 73; BORA §§ 2, 3, 4, 5, 6, 10, 11, 12; RVG §§ 3a, 10; GwG §§ 2, 10, 11, 43; DSGVO Art. 5, 6, 9, 28, 32; BDSG § 26; ZPO § 130d; BRAO § 31a/beA und lokale Kammerhinweise live prüfen; keine BeckRS-/juris-Blindzitate.
- Zuständige Stelle bestimmen und Adressaten richtig wählen: Mandant, Gegner, zuständige Behörde oder Gericht, Sachverständige, ggf. EU-/internationale Stelle (siehe Skill-Detail).
- Dokumente und Beweismittel sammeln und auf Lücken prüfen: Verwaltungsakte, Vertragsurkunden, Schriftsätze, Bescheide, Protokolle, Sachverständigengutachten und externe Beweismittel des Fachgebiets — fehlende Belege durch Akteneinsicht oder Rückfrage beim Mandanten beschaffen, Live-Check für tagesaktuelle Normänderungen und Verwaltungspraxis.

## Triage zu Beginn
1. Handelt es sich um eine Notfrist (absolut haftungsrelevant: Rechtsmittelfristen) oder eine einfache gesetzliche Frist?
2. Nach welcher Verfahrensordnung laeuft die Frist (ZPO, StPO, VwGO, SGG, FGO, FamFG, AO)?
3. Gilt die neue Vier-Tages-Fiktion nach PostModG (ab 01.01.2025) oder noch die Drei-Tages-Fiktion?
4. Wer ist verantwortlicher Anwalt und wer ist Vertretung bei Abwesenheit?

## Zentrale Normen
- § 222 ZPO i.V.m. §§ 187-188 BGB — Fristberechnung nach dem Zivilprozessrecht
- § 517 ZPO — Berufungsfrist ein Monat ab Zustellung des Urteils (Notfrist)
- § 548 ZPO — Revisionsfrist ein Monat ab Zustellung (Notfrist)
 - PostModG, BGBl. 2024 I Nr. 236, insbesondere Art. 2, 3, 5, 6 und 20 für die seit dem 1. Januar 2025 geänderten Vorschriften.

## Pflicht

Jede Kanzlei muss ein Fristenbuch führen — die Versäumung einer Notfrist ist anwaltliche Pflichtverletzung mit Haftungsrisiko (§ 51 BRAO).

## Zentralablage

`~/.claude/plugins/config/claude-fuer-deutsches-recht/kanzlei-allgemein/fristenbuch.yaml`

```yaml
- mandat-az: 2026/0042
 mandant: Mueller GmbH
 vorgang: Kundenklage
 fristart: berufungsfrist
 rechtsgrundlage: "§ 517 ZPO"
 fristbeginn: 2026-03-15
 hauptfrist: 2026-04-15
 vorfrist-tage: 7
 vorfrist: 2026-04-06
 zuständig: RA Mueller
 status: offen
 bemerkung: Berufungsbegründung gemäß § 520 ZPO innerhalb von zwei Monaten
```

## Fristarten und Standardfristen

### Zivilprozess (ZPO)

| Frist | Norm | Dauer |
|---|---|---|
| Klageerwiderung | § 276 ZPO | nach gerichtlicher Setzung (regelmäßig zwei Wochen Notfrist plus zwei Wochen weitere Frist) |
| Berufung | § 517 ZPO | ein Monat ab Zustellung |
| Berufungsbegründung | § 520 ZPO | zwei Monate ab Zustellung |
| Revision | § 548 ZPO | ein Monat |
| Revisionsbegründung | § 551 ZPO | zwei Monate |
| Sofortige Beschwerde | § 569 ZPO | zwei Wochen Notfrist |
| Einspruch Versäumnisurteil | § 339 ZPO | zwei Wochen Notfrist |

### Arbeitsgericht (ArbGG)

| Frist | Norm | Dauer |
|---|---|---|
| Kündigungsschutzklage | § 4 KSchG | drei Wochen Notfrist |
| Berufung | § 66 ArbGG | ein Monat |

### Strafprozess (StPO)

| Frist | Norm | Dauer |
|---|---|---|
| Berufung | § 314 StPO | eine Woche Notfrist |
| Revision | § 341 StPO | eine Woche Notfrist |
| Revisionsbegründung | § 345 StPO | ein Monat |
| Beschwerde | § 311 StPO | eine Woche |

### Verwaltungsgericht (VwGO)

| Frist | Norm | Dauer |
|---|---|---|
| Widerspruchsfrist | § 70 VwGO | ein Monat |
| Klagefrist | § 74 VwGO | ein Monat |
| Berufungsantrag | § 124a VwGO | ein Monat (Zulassungsbeschwerde) |
| Eilrechtsschutz | § 80 Abs. 5 VwGO | keine eigene Antragsfrist |

### Sozialgericht (SGG) — siehe Plugin `fachanwalt-sozialrecht`

### Finanzgericht (FGO) — siehe Plugin `steuerrecht-anwalt-und-berater`

### Familiengericht (FamFG)

| Frist | Norm | Dauer |
|---|---|---|
| Beschwerde | § 63 FamFG | ein Monat |
| Sofortige Beschwerde | § 64 FamFG | zwei Wochen |

## Notfrist vs Beobachtungsfrist

- **Notfristen** (Versäumnis = Verlust): Berufung Revision Kündigungsschutzklage. Vorfrist sieben Werktage.
- **Beobachtungsfristen** (z. B. Vorlauf zur Stellungnahme): Vorfrist drei bis fünf Werktage.

## Vier-Tages-Fiktionen (PostModG, seit 1.1.2025)

Prüfen Sie die auf den Eingangsweg bezogene Norm. Für einfache finanzbehördliche, allgemeine verwaltungsrechtliche und sozialrechtliche Inlandsbriefpost gelten seit dem 1. Januar 2025 unter den jeweiligen Voraussetzungen § 122 Abs. 2 Nr. 1 AO, § 41 Abs. 2 Satz 1 VwVfG beziehungsweise § 37 Abs. 2 Satz 1 SGB X. Bei Nichtzugang oder späterem Zugang greift die jeweilige Fiktion nicht. Ein früherer Zugang verdrängt diese Fiktionen grundsätzlich nicht. Für die postalische Mitteilung nach § 270 Satz 2 ZPO und für Zustellungen nach dem VwZG gelten eigenständige Voraussetzungen. Prüfen Sie insbesondere die Abgrenzung zwischen § 4 VwZG (Post durch Einschreiben) und § 5 VwZG (Zustellung gegen Empfangsbekenntnis beziehungsweise durch die Behörde). Sichern Sie Aufgabe- und Zugangsdaten gesondert und führen Sie eine frühere interne Vorfrist bei Unsicherheit. [PostModG, BGBl. 2024 I Nr. 236](https://www.recht.bund.de/bgbl/1/2024/236/VO.html)

## Vorfristen

- **Standard** fünf Werktage vor Hauptfrist.
- **Notfristen** sieben Werktage.
- **Berufungs-/Revisionsbegründung** zehn Werktage (zwei-Monats-Fristen).

## Workflow

1. **Eintragen** sofort bei Posteingang Bescheid Urteil Zustellung.
2. **Kontrolle** durch Sekretariat **und** zuständigen Anwalt (Vier-Augen-Prinzip).
3. **Vorfrist** loest Eintrag im Tagesbrief aus (Skill `sekretariats-tagesbrief`).
4. **Erledigung** mit Datum und Unterschrift / Initial.
5. **Audit** bei jeder Änderung Eintrag in Audit-Trail.

## Ausgabe

- `fristenbuch.yaml` aktualisiert
- `fristen-uebersicht.md` Tagesbericht nächste sieben und nächste vierzehn Tage
- Vorfristen-Erinnerung in `sekretariats-tagesbrief`
- Audit-Eintrag bei Änderungen

## Haftungshinweis

Das Fristenbuch ist nur so gut wie seine Pflege. Die Letztverantwortung liegt beim Anwalt. Bei Versäumnis Wiedereinsetzung prüfen (jeweilige Verfahrensordnung).

> Quellenregel: Entscheidungen nur nach Prüfung einer amtlichen oder frei zugänglichen Quelle mit Gericht, Entscheidungsform, Datum, Aktenzeichen und tragender Aussage ausgeben.
