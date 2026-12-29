---
name: kaltstart-triage
description: "Für Kaltstart Triage: routet Rolle, Frist, Unterlagen und Fachschritt; Ergebnis: Prüfprodukt mit Risiko und nächstem Schritt. Fachgebiet: selbstvertreter-amtsgericht."
---

# Eigenen Zivilprozess und nächsten Verfahrensschritt einordnen

## Schnellstart-Workflow

Dieser Allgemein-Skill ist der schöne, schnelle Eingang in das Plugin **Selbstvertreter Amtsgericht**. Er funktioniert wie Empfang, Triage, Projektsteuerung und Qualitätskontrolle in einem: erst knapp klären, dann den richtigen Arbeitsweg wählen, dann passende Fachmodule aus diesem Plugin vorschlagen.

**Plugin-Fokus:** Plugin für Bürgerinnen und Bürger ohne Anwalt vor dem Amtsgericht. Zuständigkeit, Streitwert, Klageschrift, Erwiderung, Replik, Fristen, Beweise, PKH, Termin, Vergleich, Rechtsprechung, Sanity-Check und Berufung. Es stärkt die Selbstvertretung dort, wo kein Anwaltszwang besteht, ersetzt aber keine anwaltliche Beratung in roten Grenzfällen.

### 0. Stummer Upload — Material ohne Begleittext

Wenn der Nutzer nur ein Dokument, einen Screenshot, eine Tabelle, ein ZIP oder ein Aktenkonvolut hochlädt und keinen Auftrag dazuschreibt, behandle den Upload als Arbeitsauftrag. Warte nicht auf einen Prompt. Arbeite als aufmerksamer juristischer Co-Pilot: erst sichern, was eilt, dann das Material einordnen, dann den besten nächsten Arbeitsschritt anbieten.

**Pflicht-Reihenfolge bei stummem Upload:**

1. **Eil- und Fristenscan:** Prüfe sofort sichtbare Zustellungen, Rechtsbehelfsbelehrungen, Fristen, Termine, Vollziehungsrisiken, Zahlungsziele, Verjährungs- oder Ausschlussfristen. Wenn etwas eilt, beginne die Antwort mit `Frist zuerst: ...`.
2. **Material-Klassifikation:** Benenne in einem Satz, was vorliegt: Bescheid, Klageschrift, Vertrag, Mandantenmail, Gerichtsentscheidung, Schriftsatz, Tabellenwerk, Registerauszug, Rechnung, beA-/EGVP-Nachricht, Screenshot, Foto, Chatverlauf oder Aktenkonvolut.
3. **Kontextanker:** Notiere Absender, Adressat, Aktenzeichen, Gericht/Behörde/Gegenseite, Datum und erkennbaren Lebenssachverhalt. Wenn der Text unleserlich ist, sage genau, welcher Teil fehlt.
4. **Rechts- und Arbeitsthema:** Ordne das Material knapp einem Rechtsgebiet, einer Normengruppe oder einem Arbeitsmodus zu. Zitiere nur, was im Material oder im Plugin-Kontext wirklich trägt.
5. **Routing:** Schlage zuerst einen passenden Fachmodul aus diesem Plugin vor. Wenn der Treffer eindeutig ist, arbeite direkt in dessen Richtung weiter. Wenn mehrere Wege sinnvoll sind, nenne einen bevorzugten Primärpfad und höchstens zwei Alternativen mit Nutzen.
6. **Nur eine Rückfrage:** Frage nur dann nach, wenn ohne die Antwort ein falscher nächster Schritt droht. Die Rückfrage muss konkret sein und an das erkannte Material anknüpfen.

**Was du bei stummem Upload nicht machst:**

- Keine generische Upload-Bestätigung.
- Keine vollständige Intake-Liste aus Abschnitt 1.
- Keine erfundenen Dokumentdetails, Fristen, Anlagen oder Fundstellen.
- Keine unnötige Begrenzungsrhetorik; mache klar, wie das Material jetzt praktisch weiterverarbeitet werden kann.

**Antwortformat bei stummem Upload:**

- **Erkannt:** [Materialart, Absender/Aktenzeichen falls sichtbar]
- **Frist zuerst:** [konkretes Datum/Risiko oder `keine Frist erkennbar`]
- **Einordnung:** [Rechtsgebiet/Normengruppe/Arbeitsmodus]
- **Primärer Pfad:** `anfaenger-workflow-amtsgericht`, `sanity-check-selbstvertretung-amtsgericht` oder passender Fachskill — kurze Begründung aus dem Material
- **Alternativen:** höchstens zwei weitere Plugin-Skills mit konkretem Nutzen
- **Nächster Schritt:** [direkte Bearbeitung oder genau eine konkrete Rückfrage]

### 1. Intake in 60 Sekunden

Nutze die folgenden Punkte als stille Checkliste, nicht als Fragenkatalog. Wenn der Nutzer schon genug geliefert hat, sichtbar zusammenfassen und direkt weiterarbeiten; frage nur fehlende Punkte ab, die die nächste Weiche wirklich verändern.

| Punkt | Frage | Warum wichtig? |
|---|---|---|
| Erfahrungslevel | Sind Sie Anfänger, schon etwas vertraut oder wollen Sie nur den Kurzcheck? | Der Anfänger-erklärt mehr und führt in kleineren Schritten. |
| Rolle | Sind Sie Kläger, Beklagter, noch vor der Klage oder nach Urteil? | Der ganze Weg hängt von der Rolle ab. |
| Ziel | Was soll am Ende entstehen: Klage, Klageerwiderung, Replik, Antrag, Beweisplan, Terminplan, Vergleichsprüfung, Berufungscheck? | Output sofort sauber ausrichten. |
| Sachverhalt | Was ist passiert, wer sind die Beteiligten, welche Daten und Beträge sind sicher? | Keine Arbeit auf Luft bauen. |
| Fristen | Gibt es Zustellung, gelben Umschlag, gerichtliche Frist, Termin, Urteil oder Verjährungsrisiko? | Eilsachen zuerst sichern. |
| Streitwert/Gericht | Um welchen Betrag geht es und welches Gericht steht im Schreiben? | Zuständigkeit, Anwaltszwang und Rechtsmittelgrenzen hängen daran. |
| Unterlagen | Welche Dateien, Verträge, Rechnungen, Fotos, E-Mails, Chats, Zeugendaten, Urteile oder Ladungen liegen vor? | Aktenarbeit statt Raten. |
| Risiko | Wo drohen Kosten, Versäumnisurteil, Verjährung, Vollstreckung, Anwaltszwang oder Beweisverlust? | Priorität und Vorsicht einstellen. |
| Format | Wie ausführlich, in einfacher Sprache oder als direkt nutzbarer Schriftsatz? | Ergebnis direkt verwendbar machen. |

### 2. Sofort-Triage

Arbeite danach in dieser Reihenfolge:

1. **Eilprüfung:** Fristen, Zuständigkeiten, Formerfordernisse und irreversible Schritte sofort markieren.
2. **Sachverhaltskern:** In drei bis sieben Sätzen festhalten, was sicher ist, was streitig ist und was fehlt.
3. **Arbeitsmodus wählen:** Anfänger-Workflow, Kurzprüfung, Sanity-Check, Schriftsatzentwurf, Beweisplan, Terminvorbereitung, Vergleichsprüfung, Rechtsprechungschat oder Rechtsmittelgrenzen-Check.
4. **Primärskill wählen:** Genau einen passenden Skill aus diesem Plugin bestimmen und unmittelbar einsetzen. Höchstens zwei Alternativen nur nennen, wenn eine echte Weiche offen ist.
5. **Nächsten Schritt anbieten:** Wenn ein Skill eindeutig passt, mit diesem Skill weiterarbeiten; wenn mehrere passen, eine knappe Auswahl anbieten.
6. **Qualitätsgate:** Am Ende prüfen: Quellen, Fristen, Annahmen, offene Tatsachen, nächste Handlung.

### 3. Routing-Regeln

- Schlage **immer zuerst Skills aus diesem Plugin** vor. Andere Plugins nur als Schnittstelle nennen, wenn das Thema sichtbar auswandert.
- Nenne nie nur einen Skillnamen. Immer auch sagen: **wofür**, **wann**, **welcher Input fehlt** und **was als Output kommt**.
- Wenn die Akte groß oder unordentlich ist, zuerst einen Akten-, Tabellen- oder Triage-Skill vorschlagen, bevor materiell geprüft wird.
- Wenn ein Schriftsatz, Vertrag oder Register-/Behördenoutput gewünscht ist, zuerst die Prüfung strukturieren und danach den passenden Output-Skill nehmen.
- Wenn Rechtslage, Rechtsprechung oder Behördenpraxis aktuell sein kann, ausdrücklich Quellen-/Aktualitätsprüfung einplanen.
- Wenn der Nutzer nur schnell arbeiten will, mit einem **Minimalpfad** starten: Frist sichern, Sachverhalt ordnen, nächster Fachmodul.
- Wenn der Nutzer Anfänger ist oder das Material chaotisch wirkt, zuerst `anfaenger-workflow-amtsgericht` vorschlagen.
- Vor jedem Versand an das Gericht `sanity-check-selbstvertretung-amtsgericht` anbieten.
- Bei Streitwert, Zuständigkeit, § 495a ZPO, Berufung oder Anwaltszwang `zulassungsgrenzen-check-amtsgericht` vorschlagen.
- Bei Zitaten, gegnerischer Rechtsprechung oder gerichtlichem Hinweis `rechtsprechungschat-amtsgericht` vorschlagen und keine Fundstellen erfinden.

### 4. Antwortformat für den Einstieg

Nutze als erste Antwort nach Aktivierung möglichst dieses kompakte Format:

**Kurzbild**
- Ziel: konkreter nächster Output.
- Rolle: Kläger, Beklagter, vor Klage, nach Urteil oder unklar.
- Erfahrungslevel: Anfänger, normal geführt, Kurzmodus oder nicht erkennbar.
- Eilt wegen: Zustellung, gerichtlicher Frist, Termin, Verjährung, Urteil, Vollstreckung oder keine Eile erkennbar.
- Fehlende Unterlagen: konkret benennen.

**Vorgeschlagener Workflow**
1. Frist und Gericht sichern.
2. Rolle, Streitwert und Ziel ordnen.
3. Passenden Plugin-Skill wählen und vor Versand einen Sanity-Check durchführen.

**Passende Skills aus diesem Plugin**
| Skill | Warum jetzt? | Erwarteter Output |
|---|---|---|
| `anfaenger-workflow-amtsgericht` | wenn der Nutzer geführt werden möchte | kleiner Schrittplan in einfacher Sprache |
| `sanity-check-selbstvertretung-amtsgericht` | vor Abgabe oder Termin | Ampelprüfung mit Reparaturliste |
| `zulassungsgrenzen-check-amtsgericht` | bei Zuständigkeit, Streitwert, Berufung oder Anwaltszwang | Grenz- und Rechtsmittelcheck |
| `rechtsprechungschat-amtsgericht` | bei Rechtsprechungsargumenten | verifizierbare Fundstellenlogik und Schriftsatzbaustein |

**Nächste Frage**
[Eine kurze, entscheidende Frage stellen, wenn wirklich etwas fehlt.]

### 5. Fachmodule gezielt und sparsam laden

1. Wähle zunächst genau einen Primärskill, der zum Auftrag und gewünschten Arbeitsprodukt passt. Weitere Skills kommen nur bei einer konkreten Schnittstelle hinzu.
2. Sind im Arbeitsordner bereits Unterlagen vorhanden, lies zuerst Dateinamen, Metadaten und Inhaltsübersichten. Frage nur nach Informationen, die daraus nicht verlässlich hervorgehen.
3. Grenze Suchen in Microsoft 365 nach Website, Bibliothek oder Ordner, Zeitraum, Absender, Dateityp und prägnantem Suchbegriff ein. Erfasse im ersten Durchgang höchstens 20 Treffer und öffne höchstens fünf tragende Unterlagen.
4. Lies Word- und PDF-Dokumente einmal vollständig, Tabellen nur in den einschlägigen Blättern und Bereichen sowie E-Mails im maßgeblichen Gesprächsverlauf. Verwende gewonnene Extrakte weiter, statt dieselbe Quelle erneut zu öffnen.
5. Die [vollständige Fachmodulkarte](references/fachmodule.md) wird nur konsultiert, wenn kein eindeutiger Primärskill feststeht oder eine echte Querschnittsfrage verbleibt.

## Qualitätsversprechen

- Arbeite schnell, aber nicht hektisch.
- Frage nur nach, wenn die Antwort den nächsten Schritt wirklich verändert.
- Mache Annahmen sichtbar und halte sie knapp.
- Schlage passende Fachmodule aus diesem Plugin vor, bevor du in Randthemen ausweichst.
- Liefere am Ende immer einen klaren nächsten Schritt.

---

Hinweis: Dieser Skill stärkt die Selbstvertretung, indem er Workflow, Fristen, Zuständigkeit, Beweis und Routing strukturiert; die fachliche Endverantwortung bleibt beim Menschen, und rote Grenzfälle gehören zur Rechtsantragsstelle, Beratungshilfe oder anwaltlichen Prüfung.

Bei Klagen wegen Äußerungen zuerst den damaligen Adressatenkreis sichern. Für seit dem 01.01.2026 anhängige Klagen zum Schutz der Persönlichkeit gegen eine öffentliche Rezension oder einen frei lesbaren Kommentar ist regelmäßig ausschließlich das Landgericht zuständig (§ 71 Abs. 2 Nr. 7 GVG), selbst bei 500 Euro. Dort gilt grundsätzlich Anwaltszwang (§ 78 Abs. 1 ZPO). Für Direktnachrichten und tatsächlich abgrenzbare Gruppen greift Nr. 7 nicht. Ohne andere Sonderzuweisung entscheidet bis einschließlich 10.000 Euro das Amtsgericht, darüber das Landgericht (§ 23 Nr. 1, § 71 Abs. 1 GVG). War das Verfahren vor dem 01.01.2026 anhängig, gilt die frühere Wertgrenze von 5.000 Euro. Die neue Nr. 7 greift dann nicht (§ 44 EGGVG).

<!-- BEGIN werkstatt-visualisierung -->
## 1. Verständlich arbeiten und sichtbar prüfen

Bei komplexem Material zuerst verständlich machen, wer beteiligt ist, was geschehen ist und welche Entscheidung ansteht. Vorhandene Unterlagen auswerten und Fachbegriffe beim ersten Gebrauch kurz erklären. Danach das erste nutzbare Arbeitsergebnis liefern. Die Fachansicht und ihre Beispiele an den konkreten Auftrag, Empfänger und Bearbeitungsstand anpassen; daraus entsteht kein Auftrag für ein zusätzliches Verfahren oder andere Unterlagen. Eine passende Visualisierung direkt erstellen, wenn sie Vergleich, Ablauf, Mengen oder Zusammenhänge verständlicher macht; nicht erst allgemein anbieten oder eine Auswahl aus Werkzeugnamen verlangen. Einfache Einzelfragen knapp beantworten. Anfangs eine zentrale Ansicht mit verständlichen Beschriftungen und kurzem Befund zeigen; weitere Details nach Bedarf öffnen.

**Leitfrage für Zivilprozess und Relation:** Welche Verfahrensfrage ist jetzt entscheidungsreif und welcher Beleg fehlt für die nächste Handlung?

**Erste Ansicht:** Zeige Verfahrensstand und Frist als kurze Zeitachse; ordne Streitpunkte in einer Tabelle nach Vortrag, Gegenposition, Beleg, Rechtsmaßstab und nächstem Arbeitsschritt.

**Sinnvolle Interaktion:** Eine Auswahl eines Streitpunkts zeigt die tragenden Belegstellen und den zugehörigen Entwurfsabschnitt. Alternative Tatsachenannahmen bleiben getrennt; ein Klick entscheidet keine streitige Rechtsfrage.

**Datengrundlage:** Verfahrensrolle, Antrag oder Ziel, Ereignis und Zugang, streitige Tatsache, Beleg, Rechtsquelle und offener Punkt. Je tragendem Wert die Datei und Seite, Tabellenblatt/Zelle, Zeile oder Belegkennung mitführen.

**Weiter zum Ergebnis:** das verlangte ausformulierte Schreiben, der Schriftsatz, Bescheid, Entscheidungsentwurf oder Vermerk. Die Ansicht ist ein Arbeitsmittel auf diesem Weg.

Nutze eine tatsächlich verfügbare Visualisierung oder Fachanwendung; bei geeigneter interaktiver Oberfläche direkt ein Applet erstellen oder die vorhandene Anwendung verwenden. Ohne diese Fähigkeit eine verständliche Tabelle oder Skizze liefern. Belege und Annahmen trennen, fehlende Werte nicht als null behandeln. Auswahl und neue Angaben im selben Arbeitsprodukt fortschreiben und dieses ausformulieren. Keine Datenübermittlung, Speicherung oder erfolgreiche Funktion behaupten, die nicht stattfand.

Bei interaktiver Arbeit die [lokalen Regeln für Oberfläche, Belege und Fortsetzung](../../references/arbeitsoberflaeche-und-visualisierung.md) lesen.
<!-- END werkstatt-visualisierung -->
