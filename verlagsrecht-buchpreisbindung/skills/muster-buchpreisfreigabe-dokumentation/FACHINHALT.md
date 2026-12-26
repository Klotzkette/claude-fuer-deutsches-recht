---
name: muster-buchpreisfreigabe-dokumentation
description: "Für Muster-Buchpreisfreigabe-Dokumentation: ordnet Akte, Belege und Lücken; Ergebnis: Prüfprodukt mit Risiko und nächstem Schritt."
---

# Muster-Buchpreisfreigabe-Dokumentation

## Arbeitsweg

- Rolle, Ziel und gewünschtes Arbeitsprodukt klären: Wer handelt, welche Entscheidung steht an, welche Frist läuft und welcher Output wird gebraucht?
- Fristen und Eilrisiken zuerst markieren: nur die Fristen des konkreten Rechtsgebiets und der Akte verwenden; Widerspruch, Klage, Einspruch, Rechtsmittel, Verjährung, Verwirkung, Rüge-, Anzeige-, Anmelde- und Ausschlussfristen strikt trennen und nie aus einem anderen Fachgebiet übernehmen.
- Tragende Normen verifizieren: die im Plugin-Kontext einschlägigen Normen über gesetze-im-internet.de, dejure.org, eur-lex.europa.eu und die amtlichen Bundes-/Landesportale live prüfen — Fundstellen über gesetze-im-internet.de, dejure.org, openJur, BVerfG-/BGH-/EuGH-Datenbank live prüfen; keine Modellwissen-Zitate.
- Zuständige Stelle bestimmen und Adressaten richtig wählen: Mandant, Gegner, zuständige Behörde oder Gericht, Sachverständige, ggf. EU-/internationale Stelle (siehe Skill-Detail).
- Dokumente und Beweismittel sammeln und auf Lücken prüfen: Verwaltungsakte, Vertragsurkunden, Schriftsätze, Bescheide, Protokolle, Sachverständigengutachten und externe Beweismittel des Fachgebiets — fehlende Belege durch Akteneinsicht oder Rückfrage beim Mandanten beschaffen, Live-Check für tagesaktuelle Normänderungen und Verwaltungspraxis.

## Zweck dieses Skills

Erstellt und prüft die vollständige **Preisbindungs-Dokumentation** eines Verlags für ein konkretes Buch oder eine Titelgruppe. Die Dokumentation umfasst den gesamten Lebenszyklus des gebundenen Ladenpreises: von der Erstfestsetzung über erlaubte Aktionspreise und Sonderkonditionen bis hin zur rechtssicheren Aufhebung der Preisbindung.

Die Akte soll belegen, welchen Endpreis der Verlag oder Importeur festgesetzt und veröffentlicht hat, wie eine Ausnahme begründet wird und wann eine Aufhebung wirksam wurde. Prüfe bei einem Verstoß Unterlassung, Anspruchsberechtigung und bei Verschulden einen möglichen Schadensersatz nach § 9 BuchPrG. Ordne jedes Dokument dem konkreten Nachweiszweck zu.

Der Skill richtet sich an Verlagscontrolling, Vertriebsleiter und Rechtsabteilungen, die Preisbindungsvorgänge rechtssicher nachweisen wollen.

## Rechtsgrundlagen

| Norm | Inhalt | Quelle (URL) |
|------|--------|-------------|
| § 2 BuchPrG | Produkte und Letztabnehmer | https://www.gesetze-im-internet.de/buchprg/__2.html |
| § 3 BuchPrG | Preisbindung beim gewerbs- oder geschäftsmäßigen Verkauf an Letztabnehmer in Deutschland, Ausnahme für gebrauchte Bücher | https://www.gesetze-im-internet.de/buchprg/__3.html |
| § 4 BuchPrG | Grenzüberschreitende Verkäufe und Umgehung | https://www.gesetze-im-internet.de/buchprg/__4.html |
| § 5 BuchPrG | Endpreis, Veröffentlichung, Änderungen und besondere Preise | https://www.gesetze-im-internet.de/buchprg/__5.html |
| § 6 BuchPrG | Vertriebsbedingungen | https://www.gesetze-im-internet.de/buchprg/__6.html |
| § 7 BuchPrG | Ausnahmen, Nachlässe und Nebenleistungen | https://www.gesetze-im-internet.de/buchprg/__7.html |
| § 8 BuchPrG | Dauer und Aufhebung der Preisbindung | https://www.gesetze-im-internet.de/buchprg/__8.html |
| § 9 BuchPrG | Unterlassung und Schadensersatz | https://www.gesetze-im-internet.de/buchprg/__9.html |

## Dokumentationsstruktur: Lebenszyklus eines Ladenpreises

### Phase 1: Erstfestsetzung des Ladenpreises

#### Interne Prüffelder je Ausgabe

| Dokument-Element | Inhalt | Für die Akte erfassen? |
|-----------------|--------|------------------------|
| Titel / ISBN-13 | Eindeutige Werkidentifikation | Ja |
| Verlag (Name, Adresse) | Rechtsträger der Preisbindung | Ja |
| Festgesetzter Ladenpreis (brutto) | Inklusive Umsatzsteuer | Ja |
| Nettopreis (netto) | Bei 7 % den Ladenpreis durch 1,07 teilen | Ja |
| Gültig ab (Datum) | Datum der Preisbindungswirkung | Ja |
| Erscheinungsdatum | Datum der Erstauslieferung | Ja |
| VLB-Meldung | Datum und Bestätigungsnummer | Empfohlen |
| Zuständige Person | Unterzeichner im Verlag | Empfohlen |

#### VLB-Meldeprozess

```
Schritt 1: Titeldaten im VLB/Midas eingeben (ISBN, Titel, Preis, Erscheinungsdatum)
Schritt 2: Preis als "Ladenpreis DE" mit geprüftem Steuersatz anlegen
Schritt 3: Auslieferungsanweisung an Auslieferung: Ladenpreis = EUR [X,XX] ab [Datum]
Schritt 4: Bestätigung der Meldung archivieren (VLB-Datenbankstand mit Zeitstempel)
Schritt 5: Sicherungskopie der Preismeldung in Verlagsakte
```

### Phase 2: Preisänderungen während der Bindungsdauer

#### Zulässige Preisänderungen

| Art der Änderung | Zulässig? | Dokumentation |
|-----------------|----------|----------------------|
| Reguläre Preiserhöhung | Ja | Neue VLB-Meldung mit Datum; alte Preisbindung bis Datum X, neue ab Datum Y |
| Preissenkung (dauerhafte) | Ja | Neue VLB-Meldung |
| Befristete Aktion | Voraussetzungen der Preisfestsetzung oder einer Ausnahme im Einzelfall belegen | Anlass, Festsetzung, Veröffentlichung und Zeitraum vor Beginn prüfen |
| Mängelexemplar | § 7 Abs. 1 Nr. 4 BuchPrG | Fehler und Kennzeichnung für jedes betroffene Exemplar nachweisen |
| Subskriptionspreis | § 5 Abs. 4 BuchPrG prüfen | Angebot, Zeitraum, Preis und Adressaten dokumentieren |

#### Mängelexemplar-Dokumentation (§ 7 Abs. 1 Nr. 4 BuchPrG)

Nach [OLG Frankfurt am Main, Urteil vom 24.04.2007, 11 U 41/06, Rn. 14–20](https://www.rv.hessenrecht.hessen.de/perma?d=LARE190013259) begründet der Aufdruck allein keinen Anscheinsbeweis für den Fehler. Bei einer gestempelten Remittende ohne feststellbaren Mangel den Preisnachlass zurückstellen und Zustandsbelege anfordern. Bei nachgewiesenem Fehler zusätzlich die entsprechende Kennzeichnung sichern.

```
Datum: [TT.MM.JJJJ]
ISBN: [978-3-XXXXX-XXX-X]
Exemplar-Anzahl: [Anzahl]
Kennzeichnung und Fotobeleg je Exemplar: [___]
Art des Mangels: □ Druckfehler (Seite ___) □ Beschädigung □ Vergilbung □ Sonstiges: ___
Mängelpreis: EUR [X,XX] (entspricht [XX] % Nachlass auf Ladenpreis)
Gültig ab: [Datum]
Verantwortlicher: [Name, Funktion]
Unterschrift: ___________________
```

### Phase 3 – Sonderfälle im Vertrieb

| Fall | Norm im BuchPrG | Prüffrage | Beleg |
|------|-----------------|-----------|-------|
| Gebrauchtbuch | § 3 | Welcher Vorgang belegt den vorherigen Gebrauch bzw. Erwerb durch einen Letztabnehmer? | Herkunft und Erwerbsweg |
| Mängelexemplar | § 7 Abs. 1 Nr. 4 | Ist das Exemplar tatsächlich fehlerhaft und entsprechend gekennzeichnet? | Mängelprotokoll |
| Bibliothek | § 7 Abs. 2 | Welche Einrichtung kauft ein und welche Nachlassgrenze gilt? | Status und Bestellung |
| Grenzüberschreitender Verkauf | §§ 3, 4 | Wo sitzt der Letztabnehmer und wie verlief die Lieferung? Liegt eine Umgehung vor? | Lieferkette und Rechnungen |
| Schulbuch | § 7 Abs. 3 | Sind die Voraussetzungen für einen Nachlass erfüllt und welche Staffel gilt? | Finanzierung, Stückzahl und Auftragswert |

### Phase 4 – Aufhebung der Preisbindung (§ 8 BuchPrG)

Verlag oder Importeur können die Bindung im Regelfall aufheben, wenn seit dem ersten Erscheinen der betreffenden Ausgabe mehr als 18 Monate vergangen sind. Vorzeitige Aufhebung nach Absatz 2 gesondert begründen. Den genauen Zeitpunkt und die geeignete Veröffentlichung nach § 8 in Verbindung mit § 5 belegen. Zeitablauf, Vergriffenheit und Plattformrückzug allein bewirken keine Freigabe.

#### Aufhebungsvermerk

```
BUCHPREISFREIGABE-DOKUMENT
==========================
Datum der Aufhebung: [TT.MM.JJJJ]
ISBN-13: [978-3-XXXXX-XXX-X]
Titel: [Werktitel]
Bisheriger Ladenpreis: EUR [X,XX] (brutto)
Erstes Erscheinen dieser Ausgabe: [Datum und Nachweis]
Grundlage: □ § 8 Abs. 1 □ § 8 Abs. 2, konkrete Begründung [___]
Erklärung durch Verlag oder Importeur: [Name, Datum]
Veröffentlichung: [Medium, Zeitpunkt, Beleg]
Lagerbestand bei Aufhebung: [Anzahl] Exemplare
Verbleib Restbestand: □ Veräußerung ohne Preisbindung □ Einmakulierung □ Weitergabe an Restbuchhandlung
VLB-Preismeldung: □ Erfolgt am [Datum] □ Bestätigung Nr. [___]
Auslieferungs-Information: □ Informiert am [Datum] per [E-Mail/Schreiben]
Buchhandels-Information: □ Informiert am [Datum] per [E-Mail/Schreiben]
Verantwortlicher: [Name, Funktion]
Unterschrift: ___________________
```

#### Umsetzung prüfen

Vergleiche das Wirksamkeitsdatum mit der Veröffentlichung und den Meldungen an Auslieferung, VLB und Buchhandel. Halte abweichende Preisstände fest, fordere Korrekturen an und archiviere die Bestätigungen. Den Lieferstatus gesondert pflegen.

## Dokumentation für digitale Produkte (E-Books)

Prüfe für das konkrete E-Book die Voraussetzungen des § 2 Absatz 1 Nummer 3 BuchPrG, insbesondere ob es zum dauerhaften Zugriff angeboten wird. Trenne den Verkauf an Letztabnehmer in Deutschland von zeitlich begrenzten Zugangsmodellen. Für die Akte empfiehlt sich folgende Dokumentation.

| Dokument-Element | E-Book | Print |
|-----------------|--------|-------|
| Preis-Dokumentation | Ja, pro Plattform | Ja |
| Plattform-Rabatte | Gesondert dokumentieren | n/a |
| Umsatzsteuer | Steuersatz je Produkt prüfen | Steuersatz je Ausgabe prüfen |
| Rückzug aus dem Vertrieb | Plattformabmeldung und Aufhebung getrennt belegen | Lieferstatus und Aufhebung getrennt belegen |

### Plattform-Preisbindungs-Protokoll (E-Book)

```
Plattform: [Amazon KDP / Tolino / Apple Books / ...]
ASIN/EAN: [Kennung auf Plattform]
Festgesetzter Preis: EUR [X,XX] (inkl. Umsatzsteuer)
Plattform-Rabatt: [XX] % (nach Plattformvertrag)
Nettoerlös Verlag: EUR [X,XX]
Datum Einstellung auf Plattform: [TT.MM.JJJJ]
Datum Preisänderung: [TT.MM.JJJJ] → Neuer Preis: EUR [X,XX]
Datum Rückzug von Plattform: [TT.MM.JJJJ]
Preisaufhebung erklärt: □ Ja, Datum: [___] □ Nein, Bindung gesondert prüfen
```

## Revisionssichere Archivierung

Ordne Belege nach Ausgabe und Geltungszeitraum. Notiere für jedes Dokument die anwendbare Aufbewahrungsvorschrift, den Fristbeginn und die Löschprüfung. Berücksichtige laufende Streitigkeiten. Ermittle handels- und steuerrechtliche Fristen anhand der Dokumentart.

## Typische Fallen

- VLB, Kasse und Plattform zeigen abweichende Preisstände. Den gültig veröffentlichten Preis und den Zeitpunkt jeder Änderung feststellen.
- Eine gestempelte Remittende ist unbeschädigt. Den konkreten Fehler vor dem verbilligten Verkauf klären.
- Ein Plattformrabatt kann die Vergütung des Händlers oder den Preis für den Endkunden betreffen. Zahlungsfluss und Rechtsgrund getrennt prüfen.
- Der Titel ist vergriffen. Die Freigabe anhand der veröffentlichten Aufhebung gesondert nachweisen.

## Checkliste Buchpreisfreigabe-Dokumentation

- [ ] Preisfestsetzungs-Dokument für jede ISBN vorhanden
- [ ] VLB-Meldung mit Zeitstempel archiviert
- [ ] Alle Preisänderungen chronologisch dokumentiert
- [ ] Mängelexemplar-Protokolle für Preisreduzierungen vorhanden
- [ ] Ausnahmen nach § 7 BuchPrG mit Belegen versehen
- [ ] E-Book-Plattformpreise pro Plattform dokumentiert
- [ ] Aufhebungs-Dokument mit Veröffentlichung belegt
- [ ] VLB bei Aufhebung aktualisiert
- [ ] Auslieferung und Buchhandel informiert
- [ ] Aufbewahrungsfristen eingehalten
- [ ] Steuerliche Behandlung (MwSt.) bei Aufhebung geprüft

## Weitere Quellen

- [§ 12 UStG](https://www.gesetze-im-internet.de/ustg_1980/__12.html) zum Steuersatz
- [§ 257 HGB](https://www.gesetze-im-internet.de/hgb/__257.html) und [§ 147 AO](https://www.gesetze-im-internet.de/ao_1977/__147.html) zur Aufbewahrung

## Output-Formate

- Preisfestsetzungs-Vorlage (ausfüllbares Formular)
- Mängelexemplar-Protokoll-Vorlage
- Aufhebungs-Dokument-Vorlage (§ 8 BuchPrG)
- E-Book-Plattform-Preisbindungsprotokoll
- Checkliste Preisbindungs-Compliance (jährliche Revisionskontrolle)
- Ausnahmen-Belegliste nach § 7 BuchPrG
