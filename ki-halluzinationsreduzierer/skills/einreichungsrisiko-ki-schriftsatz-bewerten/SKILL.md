---
name: einreichungsrisiko-ki-schriftsatz-bewerten
description: "Schriftsatzentwurf oder Mandantenentwurf vor der Einreichung auf das prozessuale KI-Risiko prüfen. Verifiziert alle Fundstellen, ordnet Form, Fallbezug und Nachweise der Rechtsprechung von BAG, BGH, KG, OLG Zweibrücken, VGH Baden-Württemberg und EGMR zu und liefert eine Ampel mit konkreter Korrekturliste."
---

# Einreichungsrisiko eines KI-gestützten Schriftsatzes bewerten

Dieser Skill prüft einen zur Einreichung bestimmten Schriftsatz. Er beantwortet, ob das Gericht ihn als eigenverantwortlich geprüften anwaltlichen Schriftsatz behandeln wird. Die Bandbreite reicht vom bloßen Kontrollhinweis bis zur Unzulässigkeit mangels Begründung eines postulationsfähigen Bevollmächtigten.

Er verbindet die Fundstellenprüfung dieses Plugins mit einer gesonderten Einordnung von äußerer Gestaltung, Fallbezug und Fristlage. Das Ergebnis ist ein Kurzbefund mit Ampel, ein ausformulierter Verwendbarkeitsvermerk und eine abarbeitbare Korrekturliste.

## 1. Zweck und Anwendungsfall

Verwenden Sie den Skill, wenn ein Entwurf ganz oder teilweise mit KI erstellt wurde, von der Mandantschaft oder einem Dritten stammt oder auffällige Fundstellen enthält. Typische Fälle sind:

- eine Berufungs-, Revisions- oder Beschwerdebegründung;
- eine Nichtzulassungsbeschwerde;
- eine Verfassungsbeschwerde;
- eine Individualbeschwerde zum EGMR;
- fristgebundene Prozesshandlungen sowie Schriftsätze ohne eigene Einreichungsfrist, etwa eine ergänzende Stellungnahme.

Der Skill beantwortet drei Fragen:

1. Ob jede Fundstelle am Original trägt.
2. Welcher Stufe der [Stufenleiter](../../references/einreichungsrisiko-stufen.md) der Entwurf nach Form, Inhalt und Fallbezug am nächsten kommt.
3. Was vor der Einreichung zu ändern ist.

Die umgangssprachliche Sorge, ein Schriftsatz gelte als „nicht existent“, wird rechtlich präzisiert. Gemeint sein können die Unwirksamkeit der Prozesshandlung mangels Postulationsfähigkeit, die Unzulässigkeit wegen fehlender fallbezogener Darlegung, die Unbeachtlichkeit im Prozess oder im Verfahren ohne Vertretungszwang ein Substantiierungsmangel mit Missbrauchsgebühr.

Keine der ausgewerteten Entscheidungen verbietet den KI-Einsatz oder erklärt KI-Schriftsätze pauschal für unwirksam. Der Skill erteilt keine anwaltliche Freigabe und reicht nichts ein. Die eigene sachliche Prüfung und die Entscheidung über die Einreichung bleiben bei der verantwortlichen Rechtsanwältin oder dem verantwortlichen Rechtsanwalt.

## 2. Eingaben

Lesen Sie zuerst den Entwurf vollständig, einschließlich Fußnoten, Anlagenverzeichnis und Unterschriftsblock. Übernehmen Sie die folgenden Angaben aus den Unterlagen. Fragen Sie nur nach, wenn eine Angabe die Einordnung tatsächlich ändert:

- Gericht, Instanz und Verfahrensart;
- beabsichtigte Prozesshandlung und angegriffene Entscheidung;
- Vertretungszwang, zum Beispiel nach Paragraf 78 ZPO, Paragraf 114 FamFG, Paragraf 11 Absatz 4 ArbGG, Paragraf 67 Absatz 4 VwGO, Paragraf 73 Absatz 4 SGG, Paragraf 62 Absatz 4 FGO oder Paragraf 345 Absatz 2 StPO;
- Fristlage für diese Prozesshandlung mit Norm oder gerichtlicher Verfügung und Beleg für Beginn und Ende, wenn eine Frist gilt;
- Herkunft des Entwurfs: Kanzlei, KI-Werkzeug, Mandantschaft oder Dritte;
- die Frage, ob bereits eine Fassung eingereicht wurde.

Zum Vergleich der äußeren Gestaltung ist ein früherer Schriftsatz derselben Kanzlei im selben Mandat hilfreich. Fehlt er, wird der Formvergleich als offen gekennzeichnet. Fehlt die angegriffene Entscheidung, bleibt die Prüfung des Fallbezugs offen; die Fundstellenprüfung läuft trotzdem.

## 3. Ablauf und Checkliste

### 3.1 Fundstellen vollständig prüfen

Lassen Sie [Fundstellen inventarisieren](../fundstellen-inventarisieren/SKILL.md) jedes Vorkommen mit F-Kennung erfassen. Danach prüfen [Entscheidungsidentität abgleichen](../entscheidungsidentitaet-abgleichen/SKILL.md), [Zitate und Randnummern prüfen](../zitate-und-randnummern-pruefen/SKILL.md) und [Aussagen am Volltext prüfen](../aussagen-am-volltext-pruefen/SKILL.md) am Original nach dem [Prüfvertrag](../../references/pruefvertrag.md).

Vergeben Sie für jede Fundstelle genau einen Status:

| Symbol | Status | Bedeutung |
| --- | --- | --- |
| ✅ | bestätigt | Existenz, Daten, Aussage und gegebenenfalls Wortlaut am Original belegt |
| 🟨 | Datenfehler | Quelle existiert, Datum, Fundstelle oder Randnummer weichen ab |
| 🟧 | Inhaltsfehler | Quelle existiert, trägt die Aussage aber nicht oder der Wortlaut ist verfälscht |
| 🟥 | nicht auffindbar | in amtlichen und zugänglichen Quellen trotz dokumentierter Suche nicht nachweisbar |
| 🔒 | Login erforderlich | nur über lizenzierte Datenbank prüfbar; vom Bearbeiter selbst zu prüfen |
| ❓ | offen | kein Werkzeug oder keine Quelle verfügbar |

Eine erfolglose eigene Suche ist kein Beweis der Nichtexistenz. Der Status 🟥 bedeutet deshalb „nicht nachweisbar“ und wird mit den durchsuchten Quellen protokolliert.

Ohne Recherchewerkzeug wird jede Fundstelle als ❓ geführt. Der Kurzbefund vermerkt dann sichtbar, dass die Verifikation nicht durchgeführt wurde. Ersatzfundstellen werden nur vorgeschlagen, wenn sie selbst am Original geprüft sind. Andernfalls wird empfohlen, die Aussage ohne Beleg umzuformulieren oder zu streichen.

### 3.2 Äußere Gestaltung und Verantwortungsmerkmale erfassen

Erfassen Sie die folgenden Merkmale mit Textstelle. Sie entsprechen den äußeren Umständen, auf die das BAG im Hauptanker die Gesamtwürdigung stützt:

| Kennung | Merkmal | Hinweis |
| --- | --- | --- |
| FORM-1 | Kein Kanzleibriefkopf, obwohl die übrigen Schriftsätze im Mandat einen tragen | Vergleich mit früheren Schriftsätzen nötig |
| FORM-2 | Auffällige Formatierung | durchgehender Fettdruck oder Unterstreichung, Markdown-Zeichen wie Sternchen oder Rauten, Emojis |
| FORM-3 | Ungewöhnlicher Unterschriftszusatz oder Abweichung zwischen einfacher Signatur und einreichendem beA-Postfach | – |
| FORM-4 | Reste aus Prompt oder Chat | zum Beispiel „Hier ist ein Entwurf“, Anweisungen an den Verfasser, Platzhalter in eckigen Klammern, Arbeitstitel wie „Entwurf – sachlich-starke Version“ |
| FORM-5 | Deutlicher Bruch zu den übrigen Schriftsätzen | Stil, Länge, Zitierweise oder Fachsprache |

Die folgenden Merkmale betreffen Inhalt und Fallbezug:

| Kennung | Merkmal | Hinweis |
| --- | --- | --- |
| FALL-1 | Textbausteine ohne konkreten Bezug zur angegriffenen Entscheidung | – |
| FALL-2 | Keine Auseinandersetzung mit deren tragenden Gründen | Seiten- oder Randnummernbezug fehlt |
| FALL-3 | Abweichung von der Akte | verwechselte Parteien, falsche Daten, unwahre Verfahrensangaben |
| FALL-4 | Unklare Anträge oder nicht existierende Behörden und Normen | – |
| FALL-5 | Darlegungslücke beim gewählten Rechtsbehelf | zum Beispiel fehlender Zulassungsgrund oder Divergenz zu einem nicht divergenzfähigen Gericht |

Halten Sie ebenso ausdrücklich fest, was für eine eigene anwaltliche Gestaltung spricht. Dazu gehören konkrete Angriffe auf bezeichnete Stellen der angegriffenen Entscheidung, mandatsspezifische Tatsachen mit Anlagenbezug, bestimmte Anträge und ein einheitliches Kanzleiformat. Stilistische KI-Vermutungen allein sind keine Feststellung.

### 3.3 Stufe bestimmen

Ordnen Sie das Gesamtbild nach der [Stufenleiter](../../references/einreichungsrisiko-stufen.md) zu. Begründen Sie die Zuordnung mit dem nächstliegenden Anker und grenzen Sie sie ausdrücklich zur milderen und zur schwereren Stufe ab.

Verwenden Sie folgende Zuordnungsregeln:

- **Stufe 4 (BAG-Niveau):** mindestens zwei Formmerkmale zusammen mit mehreren 🟥- oder 🟧-Befunden; oder Prompt-Reste zusammen mit nicht auffindbaren Nachweisen und Textbausteinen ohne Fallbezug.
- **Stufe 3:** Textbausteine ohne Fallbezug und fehlende Auseinandersetzung mit den tragenden Gründen, auch ohne Fundstellenfehler.
- **Stufe 2:** mindestens drei 🟥-Befunde; oder ein einzelnes Formmerkmal zusammen mit einem 🟥-Befund.
- **Stufe 1:** vereinzelte Fundstellenfehler bei sonst klarer fallbezogener Begründung.
- **Stufe 0:** alle Fundstellen ✅, kein offenes Form- oder Fallmerkmal.

Diese Regeln sind eine Arbeitshilfe dieses Plugins und keine gerichtliche Skala. Weicht die Gesamtwürdigung im Einzelfall ab, begründen Sie die Abweichung.

Ohne Vertretungszwang führt dasselbe Befundbild nicht zur Postulationsfrage. Benennen Sie stattdessen das Risiko eines Substantiierungsmangels, der Unzulässigkeit und einer Missbrauchsgebühr. Bei Verfahren vor dem EGMR weisen Sie ab Stufe 2 auf das Risiko eines Vertretungsausschlusses nach Rule 44D hin.

Stützt sich die Einstufung allein auf Fundstellenfehler, nennen Sie die Gegenposition von Riehm. Danach belegen Halluzinationen fehlende Recherche, nicht aber fehlende Lektüre. Ebenso ist BGH V ZR 66/25 zu nennen. Die Pflicht zur Korrektur bleibt davon unberührt.

### 3.4 Ampel festlegen

Klären Sie die Fristlage für die konkrete Prozesshandlung. Prüfen Sie gesetzliche und gerichtliche Fristen sowie einschlägige Verfahrensgrenzen, etwa eine Präklusionsregel oder den Stand der mündlichen Verhandlung. Halten Sie Norm oder Verfügung und die maßgebliche Aktenstelle fest.

| Friststatus | Feststellung | Wirkung auf die Ampel |
| --- | --- | --- |
| Keine Einreichungsfrist | Für die konkrete Handlung gilt nach Prüfung des Verfahrensrechts und der gerichtlichen Verfügungen keine eigene Einreichungsfrist. Einschlägige Verfahrensgrenzen stehen der Einreichung aktuell nicht entgegen. | Grün möglich |
| Frist läuft | Fristbeginn und Ablauf sind belegt. | Grün möglich |
| Fristlage ungeklärt | Anwendbarkeit, Beginn, Ende oder eine mögliche gerichtliche Frist ist offen. Eine fehlende Datumsangabe genügt für diese Einordnung, solange sich die Fristlage aus der Akte nicht klären lässt. | Höchstens Gelb |
| Frist abgelaufen | Der Ablauf der maßgeblichen Frist ist belegt. | Rot |

Wenden Sie die Ampelregeln in dieser Reihenfolge an. Ein roter Befund hat Vorrang, auch bei einem Schriftsatz ohne Einreichungsfrist.

| Ampel | Voraussetzung |
| --- | --- |
| 🔴 Nicht einreichen | Stufe 3 oder 4, ein frist- oder rechtsmittelbegründender Schriftsatz mit mindestens einem 🟥-Befund, ein Mandantenentwurf ohne erkennbare anwaltliche Überarbeitung, eine abgelaufene Frist oder ein belegtes anderweitiges prozessuales Hindernis. |
| 🟡 Prüfung oder Korrektur erforderlich | Stufe 1 oder 2, offene 🔒- oder ❓-Befunde, eine ungeklärte Fristlage oder ein sonstiger offener Freigabepunkt. Benennen Sie die konkrete Klärung und, falls eine Frist läuft, die verbleibende Zeit. |
| 🟢 Einreichbar | Stufe 0 mit vollständig geprüftem Quelleninventar und ohne offene Form- oder Fallmerkmale. Die Frist läuft noch oder es gilt nach dokumentierter Prüfung keine Einreichungsfrist. |

Bei belegtem Fristablauf legt der Kurzbefund die verfahrensrechtliche Entscheidung der verantwortlichen Person vor, gegebenenfalls einschließlich einer Prüfung der Wiedereinsetzung. Grün dokumentiert den Prüfstand der Fassung. Die eigenverantwortliche Entscheidung über den Versand verbleibt bei der verantwortlichen Person.

### 3.5 Bereits eingereichte Fassung

Wurde eine Fassung schon eingereicht, folgen Sie dem Abschnitt zur bereits eingereichten Fassung in der [Schriftsatzprüfung](../../references/schriftsatzpruefung.md). Läuft die Frist noch, ist eine vollständig selbst geprüfte Neufassung vorzubereiten, die die Begründungsanforderungen eigenständig erfüllt. Eine bloße Verantwortungserklärung genügt nicht.

Nach Fristablauf wird nicht behauptet, eine Korrektur heile rückwirkend. Der BAG-Hauptanker hat eine spätere Verantwortungsübernahme außerhalb der Begründungsfrist nicht berücksichtigt. Hinweise auf Haftpflichtversicherung und Mandantengespräch sind sachlich aufzunehmen. Die verfahrensrechtliche Reaktion entscheidet die verantwortliche Person.

## 4. Quellenpflicht

Es gelten die [Zitierweise](../../references/zitierweise.md) und das [Quellenprotokoll](../../references/quellenprotokoll.md) dieses Plugins. Rechtsprechungsanker werden mit dem in der [Stufenleiter](../../references/einreichungsrisiko-stufen.md) vermerkten Quellenstatus verwendet.

Eine nur durch Presse- oder Fachberichte belegte Entscheidung erscheint im Bericht ausdrücklich mit diesem Status. In einem gerichtlichen Schriftsatz darf sie erst nach eigener Originallektüre verwendet werden.

Keine Aktenzeichen, Randnummern, Fundstellen oder Ersatzquellen aus Modellwissen ergänzen. Neue Rechtsprechung seit dem Stand der Stufenleiter wird bei verfügbarem Recherchewerkzeug gezielt gesucht und mit Status gesondert ausgewiesen.

## 5. Ausgabeformat

Der Kurzbefund steht immer zuerst und passt auf einen Bildschirm. Er ist in Markdown gesetzt, damit er in Claude und in anderen Chatoberflächen gleich lesbar bleibt:

```markdown
# 🔎 KI-Schriftsatz-Check

> **Sache:** [Kurzrubrum] · **Schriftsatz:** [Art] · **Gericht:** [Gericht und Instanz]
> **Vertretungszwang:** [ja oder nein, Norm] · **Frist:** [Datum und Beleg · keine Einreichungsfrist mit Begründung · ungeklärt] · **Herkunft:** [Kanzlei, KI, Mandantschaft]

## 🔴 Nicht einreichen

| Risiko | Nächster Anker | Fundstellen |
| :-- | :-- | :-- |
| ▰▰▰▰▱ Stufe 4 – BAG-Niveau | BAG, Beschl. v. 30.09.2026 – 2 AZN 339/26, Rn. 4 und 8 | [Anzahl] geprüft · ✅ [n] · 🟨 [n] · 🟧 [n] · 🟥 [n] · 🔒 [n] · ❓ [n] |

**Woran es hakt:**

1. 🟥 F-004, F-007 und F-011 sind in amtlichen und zugänglichen Quellen nicht nachweisbar; streichen oder durch geprüfte Nachweise ersetzen.
2. 🧾 Der Entwurf hat keinen Kanzleibriefkopf und ist durchgehend fett gesetzt (FORM-1, FORM-2); auf Kanzleibogen übertragen.
3. 🎯 Abschnitt 2 greift die tragende Erwägung auf Seite 8 der angegriffenen Entscheidung nicht an (FALL-2); konkret ergänzen.

⏱ Die korrigierte Fassung muss vor Ablauf der Frist am [TT.MM.JJJJ] eingehen.
```

Die Risikoleiste lautet für Stufe 0 bis 4 `▱▱▱▱▱`, `▰▱▱▱▱`, `▰▰▱▱▱`, `▰▰▰▱▱` und `▰▰▰▰▱`. Fünf volle Felder bezeichnen eine bereits eingereichte Fassung nach Fristablauf. Bei grüner Ampel nennt der Kurzbefund das Ergebnis der Quellen-, Form- und Fallprüfung und begründet den Friststatus. Ein leerer Quellenbestand ist nach vollständiger Sichtung als solcher auszuweisen.

Nach dem Kurzbefund folgen vier Teile:

1. **Fundstellentabelle:** Kennung, Zitat im Entwurf, Fundort im Entwurf, Status, Befund mit Quelle und Korrektur.
2. **Merkmalstabelle:** Form- und Fallmerkmale mit Textstelle.
3. **Verwendbarkeitsvermerk:** ausformuliert in vollständigen Sätzen. Er nennt Stufe, nächsten Anker mit Quellenstatus, Abgrenzung nach oben und unten, Gegenposition und die konkrete prozessuale Folge im vorliegenden Verfahren.
4. **Korrekturliste:** zum Abhaken, je Punkt mit Kennung, Fundort und Maßnahme.

Der Verwendbarkeitsvermerk und jede Korrekturfassung werden vollständig ausformuliert. Stichworte, Halbsätze und reine Aufzählungen sind als Endprodukt nicht zulässig. Formatierte Dokumente verwenden, soweit technisch möglich, Times New Roman 11 pt und ausschließlich dezimale Gliederung. Gibt das System nur Markdown aus, nennt ein getrennter Exporthinweis diesen Formatwunsch.

Interne Prüfprotokolle gehören nicht in den für das Gericht bestimmten Text. Eine Freigabe durch die verantwortliche Person wird nie fingiert.

## 6. Beispiele

Eine Mandantin übersendet für eine Nichtzulassungsbeschwerde zum BAG eine selbst mit KI erstellte Begründung ohne Briefkopf, durchgehend fett gesetzt. Von neun zitierten Entscheidungen sind vier nicht nachweisbar und zwei falsch wiedergegeben; einen Zulassungsgrund legt der Text nicht dar.

Der Skill ordnet den Entwurf Stufe 4 zu und gibt die Ampel rot aus. Er stützt das auf die Gesamtwürdigung im BAG-Hauptanker sowie auf die eigenständige Darlegungslücke. Er empfiehlt eine vollständige anwaltliche Neufassung vor Fristablauf statt einer Überarbeitung einzelner Zitate.

Ein in der Kanzlei mit KI-Unterstützung erstellter Berufungsschriftsatz greift das Urteil des Landgerichts Seite für Seite an. Er enthält aber eine nicht nachweisbare BGH-Entscheidung und eine falsche Randnummer.

Der Skill ordnet ihn Stufe 1 zu. Nächster Anker ist der Kontrollhinweis des KG in 17 WF 144/25. Weil es sich um einen rechtsmittelbegründenden Schriftsatz mit einem 🟥-Befund handelt, lautet die Ampel für diese Fassung dennoch rot. Die Korrekturliste verlangt das Streichen der Entscheidung und das Berichtigen der Randnummer. Erst die korrigierte Fassung wird in einem neuen Prüfdurchlauf bewertet; sind dann alle Fundstellen bestätigt und ist die Frist belegt und offen, kann sie grün ausgegeben werden.


Eine ergänzende Stellungnahme in einer laufenden Sache ist formell und inhaltlich geprüft. Die einschlägigen Verfahrensregeln und die gerichtliche Akte ergeben keine Einreichungsfrist oder entgegenstehende Verfahrensgrenze. Bei Stufe 0 lautet der Friststatus „keine Einreichungsfrist“ und die Ampel Grün. Fehlt bei derselben Stellungnahme die gerichtliche Verfügung, auf die der Entwurf Bezug nimmt, bleibt die Fristlage ungeklärt und die Ampel höchstens Gelb. Belegt die Verfügung einen bereits verstrichenen maßgeblichen Fristablauf, lautet die Ampel Rot.
