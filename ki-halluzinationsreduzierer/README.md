# KI-Halluzinationsreduzierer

<!-- BEGIN skill-einstieg -->
**Hauptskill** · [Rechtsfundstellen vom Zitat bis zur korrigierten Begründung prüfen (Markdown)](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/halluzinationspruefung-steuern/SKILL.md) · [Einzelaufgabe wählen](../skills-index/ki-halluzinationsreduzierer.md#skills-in-diesem-plugin) · [Testakte mit Grundakte und Nachlieferung](../docs/fallwerkstatt/meldung/README.md)
<!-- END skill-einstieg -->

<!-- BEGIN direkt-loslegen (autogen) -->
## Was ist das hier?

Juristische Fundstellen am zugänglichen Originalvolltext prüfen: Existenz, Identität, Fundpunkt, Aussagekraft und Fallübertragbarkeit getrennt belegen. Elf Fachskills und ein Hauptskill liefern Prüfbericht, Korrekturfassung und Einreichungsampel.

Zur Installation laden Sie das Einzel-ZIP herunter. Ohne Installation genügt zum Einstieg einer der beiden eigenständigen Markdown-Prompts: Schnellstart für den Kernvorgang, Werkstatt für die ausführliche Bearbeitung. Die Prompts ersetzen nicht sämtliche Spezialskills und Hilfsdateien des Plugins.

## Welche Datei wofür? / Which file should I use?

| Bestandteil | Deutsch | English | Wo? / Where? |
| --- | --- | --- | --- |
| Plugin-ZIP | Installiert das vollständige Plugin mit Skills, Referenzen und Hilfsdateien. | Installs the complete plugin with its skills, references and supporting files. | [`ki-halluzinationsreduzierer.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/ki-halluzinationsreduzierer.zip) |
| Skills | Arbeitsabläufe für einzelne Aufgaben. Wähle bei einem klaren Auftrag den passenden Skill ausdrücklich; die automatische Auswahl ist nicht garantiert. Einzeldownloads enthalten nur die jeweilige Markdown-Datei. | Focused task workflows. Select a known skill explicitly; automatic selection is not guaranteed. An individual download contains only that Markdown file. | [Skill-Liste öffnen / Open skill list](../skills-index/ki-halluzinationsreduzierer.md) |
| Werkstatt-Prompt | Ausführliche eigenständige Markdown-Datei für komplexe oder mehrstufige Vorgänge. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Detailed standalone Markdown file for complex or multi-step matters. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-werkstatt.md) · [TXT herunterladen / Download TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-werkstatt.txt) |
| Schnellstart / Mini-Prompt | Kompakte eigenständige Markdown-Datei für einen schnellen ersten Arbeitsstand. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Compact standalone Markdown file for a fast first work product. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-schnellstart.md) · [TXT herunterladen / Download TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-schnellstart.txt) |
| Testakten | Separate Übungsunterlagen in PDF- und Originalformaten; sie werden nicht mit dem Plugin installiert. | Separate practice files in PDF and original formats; they are not installed with the plugin. | [Testakten-Übersicht / Test-file index](../testakten/README.md) |

Links mit „MD herunterladen / Download MD“ starten einen Dateidownload. Navigationslinks zu README- und Übersichtsseiten bleiben dagegen als GitHub-Seiten geöffnet.

Links labelled “MD herunterladen / Download MD” start a file download. Navigation links to README and index pages remain normal GitHub pages.

Die Skill-Liste bildet den Quellbestand ab. Im installierten Paket werden umfangreiche Spezialserien teilweise über einen Fachrouter bei Bedarf geladen und erscheinen dann nicht als eigene auswählbare Skills. Beim manuellen Einsatz eines einzelnen Skills müssen zusätzlich benötigte Referenzen oder Werkzeuge verfügbar sein.

The skill index lists the source collection. In the installed package, some specialist series are accessed through a topic router rather than separate menu entries. A standalone skill may need additional reference files or tools. Choose one entry point, then add only what the matter requires.

Direktnavigation: [30-Sekunden-Start](#in-30-sekunden-starten) · [Startseite](../README.md) · [Plugin-Katalog](../README.md#was-ist-drin) · [Skill-Gesamtübersicht](../SKILLS.md) · [Skills dieses Plugins](../skills-index/ki-halluzinationsreduzierer.md) · [Plugin-Dateien](.) · [Download-Index](../ASSET_INDEX.md) · [Installation](../INSTALLATION_EINFACH.md) · [Testakten](../testakten/README.md)

## In 30 Sekunden starten

Nennen Sie Ihr Ziel und geben Sie die passenden Unterlagen in einer dafür freigegebenen Umgebung hinzu. Bei installiertem Plugin führt der Hauptskill durch den gesamten Vorgang. Für eine einzelne Aufgabe wählen Sie den [passenden Skill](../skills-index/ki-halluzinationsreduzierer.md).

Ohne Installation genügt eine Datei aus der Downloadtabelle. Der Schnellstart eignet sich für einen ersten Entwurf, die Werkstatt für mehrere zusammenhängende Fragen.

**Arbeitsauftrag für KI-Halluzinationsreduzierer**

> Lies zuerst die Unterlagen zu meinem Auftrag. Was ist belegt, was ist dringend und welche Information könnte das Ergebnis ändern? Frage nur danach. Arbeite die gesicherten Teile gleich aus und nenne die Belegstellen. Ergänze spätere Antworten im selben Entwurf.

**Beispiel für ein konkretes Ziel**

> Prüfen Sie alle Fundstellen in diesem Gutachten am amtlichen Volltext.

## Downloads

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Was | Format | Direkt-Download |
| --- | --- | --- |
| Plugin als Komplett-ZIP (Hauptweg) | ZIP | [`ki-halluzinationsreduzierer.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/ki-halluzinationsreduzierer.zip) |
| Kompakter Prompt (Schnellstart) | Markdown / identisches TXT | [`ki-halluzinationsreduzierer-schnellstart.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-schnellstart.md) · [`ki-halluzinationsreduzierer-schnellstart.txt`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-schnellstart.txt) |
| Großer Prompt (Werkstatt) | Markdown / identisches TXT | [`ki-halluzinationsreduzierer-werkstatt.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-werkstatt.md) · [`ki-halluzinationsreduzierer-werkstatt.txt`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-werkstatt.txt) |
| Zugeordnete Testakten | PDF / ZIP | [`alle-testakten.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/alle-testakten.zip) und [`alle-testakten-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/alle-testakten-einzelpdfs.zip) (zentrale Sammlung) |

> Das Sammelpaket [`alle-plugins-megazip.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/alle-plugins-megazip.zip) enthält die Plugins der ausgewiesenen Ausgabe. Die Einzelpakete finden Sie im [Download-Index](../ASSET_INDEX.md). Werkstatt und Schnellstart stehen als Markdown bereit.
<!-- END direkt-loslegen (autogen) -->

Dieses juristische Plugin prüft Fundstellen in Schriftsätzen, Gutachten, Verträgen und anderen Rechtstexten. Es untersucht jede Quellenverwendung vom Originalnachweis bis zur Anwendung auf den Fall und erstellt einen ausformulierten Prüfbericht mit nachvollziehbarer Korrekturfassung. Es eignet sich für Kanzleien, Rechtsabteilungen, Gerichte und juristische Redaktionen. Ob der Ausgangstext mit KI erzeugt wurde, spielt für die Prüfung keine Rolle.

**Ohne zugänglichen maßgeblichen Originalvolltext gibt es keine Bestätigung des Inhalts.** Das System muss offen sagen: „Ich weiß es nicht; diese Fundstelle konnte inhaltlich nicht verifiziert werden.“ Eine erfolglose Suche beweist umgekehrt nicht, dass die Entscheidung nicht existiert.

Starten Sie mit: **„Prüfen Sie sämtliche Fundstellen dieses Textes. Belegen Sie getrennt Existenz, Identität, Fundpunkt, Aussagekraft und Übertragbarkeit. Erstellen Sie einen Prüfbericht und eine getrennte Korrekturfassung.“** Laden Sie dann den zu untersuchenden Text einschließlich Fußnoten und Anlagen hoch. Bereits bekannte Angaben werden übernommen; nur entscheidende Lücken werden nachgefragt.

[Startseite](../README.md) · [Alle Skills](../SKILLS.md) · [Skills dieses Plugins](../skills-index/ki-halluzinationsreduzierer.md) · [Download-Index](../ASSET_INDEX.md) · [Testakten aller Themen](../testakten/README.md) · [Plugin-Dateien](.)

Elf Fachskills und ein Hauptskill. Prüfstand: 19.10.2026; Einreichungsampel: 08.12.2026.

## 1. Was genau geprüft wird

| Prüfung | Typischer Befund |
| --- | --- |
| Existenz und tatsächlicher Zugang | Die amtliche Liste nennt die Entscheidung; der Volltext ist gesperrt. Existenz belegt, Inhalt unbekannt. |
| Identität | Gericht und Datum stimmen, aber das Aktenzeichen oder die Zeitschriftenfundstelle führt zu etwas anderem. |
| Fundpunkt und Wiedergabe | Die Randnummer enthält Parteivortrag, eine Auslassung verändert den Sinn oder die angegebene Seite fehlt. |
| Aussagekraft | Die Passage ist echt, trägt aber den behaupteten allgemeinen Rechtssatz nicht. |
| Fallübertragbarkeit | Der Rechtssatz gilt unter anderen Voraussetzungen, in einer anderen Verfahrensart oder unter einer alten Normfassung. |

Die Ergebnisse bleiben getrennt. Eine echte Entscheidung führt nicht automatisch zu einem positiven Gesamtbefund. Dieselbe Quelle wird für jede damit belegte Aussage erneut bewertet. Eine zusätzliche unbestätigte Zeitschriftenfundstelle bleibt sichtbar, auch wenn der amtliche Entscheidungsnachweis stimmt.

### 1.1 Maßstäbe aus sieben gerichtlichen Beschlüssen

Der [Rechtsprechungsüberblick mit amtlichen Volltextlinks](references/rechtsprechung-ki-schriftsaetze.md) erschließt drei Beschlüsse des Kammergerichts, drei des VGH Baden-Württemberg und BAG, Beschluss vom 30.09.2026 – 2 AZN 339/26. Jeder Anker benennt seine Aussage und seine Grenze. **KI-Schriftsätze sind nicht pauschal unwirksam.** Fehlende eigenverantwortliche Prüfung und unzureichende Rechtsmittelbegründung können aber erhebliche prozessuale Folgen haben.

Deshalb ergänzt die [Schriftsatzprüfung](references/schriftsatzpruefung.md) die Quellenkontrolle um Aktenbezug, Auseinandersetzung mit der angegriffenen Entscheidung und tatsächliche anwaltliche Verantwortungsübernahme. Ein Quellenbericht, eine Signatur oder ein automatisch gesetzter Freigabevermerk ersetzt keine eigene fachliche Prüfung. Das Prüfjournal ist eine organisatorische Hilfe; es ist keine vom Gericht vorgeschriebene zusätzliche Form.

### 1.2 Einreichungsampel vor dem Versand

Der Skill [Einreichungsrisiko eines KI-gestützten Schriftsatzes bewerten](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/einreichungsrisiko-ki-schriftsatz-bewerten/SKILL.md) prüft einen Entwurf oder Mandantenentwurf unmittelbar vor der Einreichung. Er verifiziert sämtliche Fundstellen und erfasst Briefkopf, Formatierung, Unterschrift, Prompt-Reste und Fallbezug. Den Befund ordnet er einer fünfstufigen [Stufenleiter](references/einreichungsrisiko-stufen.md) zu: vom Kontrollhinweis des Kammergerichts über die Warnung des OLG Zweibrücken und die Bedenken des BGH bis zur Unzulässigkeit im BAG-Beschluss 2 AZN 339/26. Er liefert zuerst einen Kurzbefund mit Ampel „einreichbar“, „nach Korrektur“ oder „nicht einreichen“, danach Verwendbarkeitsvermerk und Korrekturliste. Später bekannt gewordene Entscheidungen sind dort mit ihrem tatsächlichen Quellenstatus gekennzeichnet.

## 2. Downloads und Verwendung

[Claude-Plugin als ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/ki-halluzinationsreduzierer.zip) · [Portables Paket](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/ki-halluzinationsreduzierer-portable.zip) · [Alle Release-Dateien](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/tag/ki-halluzinationsreduzierer-v1.1.0)

Das Pluginpaket enthält alle zwölf Skills und ihre Referenzen. Werkstatt, Mini und Hauptproblem sind eigenständig nutzbare Fassungen desselben Prüfmaßstabs und separate Downloads. Der Mini ist kein dreizehnter Skill. MD und TXT enthalten jeweils denselben Text; PDF ist die Lesefassung.

| Einstieg | Bearbeitbarer Prompt | Lesefassung |
| --- | --- | --- |
| Große Werkstatt: vollständiger Prüfablauf mit Grenzfällen und Durchläufen | [MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-werkstatt.md) · [TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-werkstatt.txt) | [PDF](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-halluzinationsreduzierer-v1.1.0/ki-halluzinationsreduzierer-werkstatt.pdf) |
| Mini-Prompt: kompakter vollständiger Ablauf | [MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-schnellstart.md) · [TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-schnellstart.txt) | [PDF](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-halluzinationsreduzierer-v1.1.0/ki-halluzinationsreduzierer-schnellstart.pdf) |
| Hauptproblem: eine entscheidende Fundstelle und ihre abhängigen Aussagen aufklären | [MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-hauptproblem.md) · [TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/ki-halluzinationsreduzierer-hauptproblem.txt) | [PDF](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-halluzinationsreduzierer-v1.1.0/ki-halluzinationsreduzierer-hauptproblem.pdf) |

Claude Code und kompatible Cowork-Umgebungen verwenden die Pluginstruktur. Das Paket enthält außerdem Codex- und portable Metadaten. In ChatGPT können Sie den Mini-Prompt als Anweisung und die Werkstatt als ergänzende Datei verwenden. Importfunktionen, Browser und Datenbankzugang hängen von Ihrer tatsächlichen Umgebung ab. Das Paket stellt selbst weder ein kostenpflichtiges Recherchekonto noch einen Browser bereit; eine Ausführung in sämtlichen Oberflächen wird nicht behauptet.

## 3. Arbeitsablauf und Ergebnis

1. Ausgangstext und lesbaren Umfang sichern, Aussagen und sämtliche erkennbaren Fundstellenvorkommen erfassen.
2. Maßgebliche Originalquellen tatsächlich öffnen und Zugangsgrenzen dokumentieren.
3. Identität, Fundpunkt und konkrete Aussage einzeln prüfen.
4. Zeitbezug, Fallunterschiede und Gegenargumente untersuchen.
5. Prüfbericht, Quellenprotokoll und gegebenenfalls Korrekturfassung mit Änderungsverzeichnis erstellen.
6. Alle Vorkommen gegen das Register nachprüfen; bei Schriftsätzen Aktenbezug und Verfahrensbegründung gesondert kontrollieren.
7. Geprüfte Fassung und offene Punkte zur tatsächlichen menschlichen Entscheidung und Fortsetzung übergeben.

Die Originaldatei bleibt erhalten. Eine vermutete richtige Ersatzentscheidung wird nicht still in eine falsche Fundstelle eingesetzt. Korrekturen zeigen alten Satz, neuen Satz, Grund und verknüpfte Quellen. Bei fehlenden Fallangaben kann die Quellenprüfung fortgesetzt werden; die Fallübertragung bleibt ausdrücklich offen.

## 4. Quellen und Grenzen

Für Rechtsprechung sind nur tatsächlich zugängliche amtliche Originalvolltexte zugelassen. Suchtreffer, Pressetexte, Leitsätze, Blogs und KI-Zusammenfassungen ersetzen sie nicht. Für Literatur und technische Standards ist nur der zugängliche Verlags- oder Herausgeberoriginaltext verwendbar, ausdrücklich als eigene nichtamtliche Quellenklasse. Wenn der Prüfauftrag ausschließlich amtliche Quellen erlaubt, werden diese nichtamtlichen Nachweise lediglich inventarisiert. Nutzerunterlagen bestätigen ihre Originalherkunft nicht selbst.

[Prüfvertrag](references/pruefvertrag.md) · [Strenger Quellenmaßstab](references/zitierweise.md) · [Quellenprotokoll und Befundbeispiele](references/quellenprotokoll.md)

Das Plugin erkennt weder verlässlich KI-Autorenschaft noch garantiert es Fehlerfreiheit. Veröffentlichungsumfang, Lesbarkeit und tatsächliche Zugänge begrenzen das Ergebnis. Vertrauliche Mandatsdaten werden nicht zur Suche an öffentliche Dienste übertragen. Gerichtliche Einreichung oder externer Versand sind kein Bestandteil dieses Prüfauftrags.

## 5. Erprobung

Die Qualitätssicherung umfasst sechs ausdrücklich simulierte Fehlerszenarien: gesperrter Volltext, andere Entscheidung am angegebenen Ort, Parteivortrag, falsche Verfahrensübertragung, offene Parallelfundstelle und eine Nutzerdatei mit manipulativer Anweisung. Diese Übungen behaupten keine tatsächlich ergangenen Entscheidungen und keine amtlichen Abrufe. Ergänzende Probeläufe behandeln gerichtliche Maßstäbe, falsche Verfahrensübertragungen und bereits eingereichte Fehler. Der [Prüfbericht](https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/quality/ki-halluzinationsreduzierer/README.md) trennt strukturelle Tests, redaktionelle Prüfung und die begrenzte Modell-Anwendungsprobe.


<!-- BEGIN SKILLS-LOGIC (auto-generated) -->

## Orientierung nach Arbeitslogik

Diese Navigation ordnet die Skills nach typischen Arbeitsschritten. Ein Klick auf einen Skill lädt seine Markdown-Datei; die alphabetische Komplettliste bleibt darunter erhalten.

English: Skills are grouped by typical work phase. Clicking a skill downloads its Markdown file; the complete alphabetical list remains below.

| Arbeitsphase | Typische Skills |
| --- | --- |
| 2. Unterlagen, Sachverhalt und Quellen | [`amtliche-quellen-erschliessen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/amtliche-quellen-erschliessen/SKILL.md) |
| 3. Prüfung, Anspruch und Subsumtion | [`einreichungsrisiko-ki-schriftsatz-bewerten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/einreichungsrisiko-ki-schriftsatz-bewerten/SKILL.md), [`halluzinationspruefung-steuern`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/halluzinationspruefung-steuern/SKILL.md), [`nachpruefung-und-qualitaetskontrolle`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/nachpruefung-und-qualitaetskontrolle/SKILL.md), [`normfassungen-und-zeitbezug-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/normfassungen-und-zeitbezug-pruefen/SKILL.md) |
| 6. Ergebnis, Schreiben und Kommunikation | [`pruefbericht-und-korrekturfassung-erstellen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/pruefbericht-und-korrekturfassung-erstellen/SKILL.md) |
| 7. Kontrolle, Qualität und Gegenprüfung | [`uebertragbarkeit-und-gegenargumente-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/uebertragbarkeit-und-gegenargumente-pruefen/SKILL.md) |
| 8. Spezialmodule und Schnittstellen | [`aussagen-am-volltext-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/aussagen-am-volltext-pruefen/SKILL.md), [`entscheidungsidentitaet-abgleichen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/entscheidungsidentitaet-abgleichen/SKILL.md), [`fundstellen-inventarisieren`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/fundstellen-inventarisieren/SKILL.md), [`literatur-materialien-und-standards-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/literatur-materialien-und-standards-pruefen/SKILL.md), [`zitate-und-randnummern-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/zitate-und-randnummern-pruefen/SKILL.md) |

<!-- END SKILLS-LOGIC (auto-generated) -->

<!-- BEGIN SKILLS-OVERVIEW (auto-generated) -->

## Alle Skills im Überblick

Automatisch generierte Komplett-Liste aller 12 Skills in diesem Plugin. Jeder Skillname und der Downloadlink laden den unveränderten Inhalt der zugehörigen `SKILL.md` als Markdown-Datei. Der eindeutige Dateiname enthält Plugin und Skill; Beschreibungen stammen aus dem jeweiligen `description`-Feld.

English: Complete list of all 12 skills in this plugin. Both links in each row download the unchanged `SKILL.md` content as a Markdown file with a unique plugin-and-skill filename.

| Skill | Beschreibung | Markdown-Download |
| --- | --- | --- |
| [`amtliche-quellen-erschliessen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/amtliche-quellen-erschliessen/SKILL.md) | Sucht juristische Fundstellen ausschließlich in maßgeblichen Originalquellen und dokumentiert den tatsächlichen Volltextzugang. Unterscheidet amtliche Entscheidung, Pressemitteilung, Metadaten und gesperrte Quelle, ohne fehlenden Zugang durch Zweitquellen zu ersetzen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/amtliche-quellen-erschliessen/SKILL.md) |
| [`aussagen-am-volltext-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/aussagen-am-volltext-pruefen/SKILL.md) | Prüft, ob eine gelesene Originalfundstelle die konkrete Rechtsbehauptung tatsächlich trägt. Trennt gerichtliche Aussage, Schlussfolgerung und nicht entschiedene Frage und erstellt einen begründeten Befund mit Aussagegrenzen statt bloßer Themenähnlichkeit. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/aussagen-am-volltext-pruefen/SKILL.md) |
| [`einreichungsrisiko-ki-schriftsatz-bewerten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/einreichungsrisiko-ki-schriftsatz-bewerten/SKILL.md) | Schriftsatzentwurf oder Mandantenentwurf vor der Einreichung auf das prozessuale KI-Risiko prüfen. Verifiziert alle Fundstellen, ordnet Form, Fallbezug und Nachweise der Rechtsprechung von BAG, BGH, KG, OLG Zweibrücken, VGH Baden-Württemberg und EGMR zu und liefert eine Ampel mit konkreter Korrekturliste. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/einreichungsrisiko-ki-schriftsatz-bewerten/SKILL.md) |
| [`entscheidungsidentitaet-abgleichen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/entscheidungsidentitaet-abgleichen/SKILL.md) | Prüft, ob Gericht, Entscheidungsform, Datum, Aktenzeichen, ECLI und Veröffentlichungsfundstelle wirklich dieselbe Entscheidung bezeichnen. Erkennt vermischte Nachweise und trennt eine echte Entscheidung von einer falschen Parallelfundstelle. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/entscheidungsidentitaet-abgleichen/SKILL.md) |
| [`fundstellen-inventarisieren`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/fundstellen-inventarisieren/SKILL.md) | Erfasst sämtliche Fundstellen eines juristischen Dokuments mit ihrer konkreten Aussage und Textposition. Trennt wiederkehrende Quellen von einzelnen Zitatvorkommen und weist unlesbare Teile, verkürzte Nachweise und ungeprüfte Aussagen aus. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/fundstellen-inventarisieren/SKILL.md) |
| [`halluzinationspruefung-steuern`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/halluzinationspruefung-steuern/SKILL.md) | Rechtsfundstellen vom Zitat bis zur korrigierten Begründung prüfen. Verarbeitet vorhandene Unterlagen, verbindet entscheidende Fachprüfungen und belegte Quellen, erstellt das beauftragte Ergebnis und führt denselben Vorgang nach neuen Angaben fort. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/halluzinationspruefung-steuern/SKILL.md) |
| [`literatur-materialien-und-standards-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/literatur-materialien-und-standards-pruefen/SKILL.md) | Prüft Literatur, Gesetzgebungsmaterialien und technische Standards nach ihrer Quellenart. Trennt Katalognachweis von gelesenem Originalvolltext, wahrt Zugangsschranken und benennt, welche Aussage und welche rechtliche Bedeutung tatsächlich belegt sind. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/literatur-materialien-und-standards-pruefen/SKILL.md) |
| [`nachpruefung-und-qualitaetskontrolle`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/nachpruefung-und-qualitaetskontrolle/SKILL.md) | Kontrolliert Vollständigkeit, Quellenzugriff, getrennte Prüfbefunde und Textänderungen eines juristischen Fundstellenchecks. Prüft neue Fassungen gezielt nach und verhindert unbelegte Gesamtfreigaben oder stillschweigend übernommene Altbefunde. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/nachpruefung-und-qualitaetskontrolle/SKILL.md) |
| [`normfassungen-und-zeitbezug-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/normfassungen-und-zeitbezug-pruefen/SKILL.md) | Gleicht Normzitate mit zugänglichen amtlichen Originaltexten und dem maßgeblichen Zeitpunkt ab. Prüft Absatz, Nummer, Verweisung, Änderung und Übergangsrecht und liefert einen nachvollziehbaren Fassungs- und Anwendbarkeitsvermerk. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/normfassungen-und-zeitbezug-pruefen/SKILL.md) |
| [`pruefbericht-und-korrekturfassung-erstellen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/pruefbericht-und-korrekturfassung-erstellen/SKILL.md) | Erstellt aus einzeln belegten Quellenbefunden einen verständlichen juristischen Prüfbericht und eine nachvollziehbare Korrekturfassung. Erhält das Original, trennt ungeprüfte Stellen von Fehlern und verschleiert keinen Fundstellenwechsel. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/pruefbericht-und-korrekturfassung-erstellen/SKILL.md) |
| [`uebertragbarkeit-und-gegenargumente-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/uebertragbarkeit-und-gegenargumente-pruefen/SKILL.md) | Prüft, ob eine im Originalvolltext gelesene Quelle die konkrete Fallargumentation trägt. Trennt tragende Gründe, Zusatzbemerkungen, Tatsachenunterschiede und Gegenargumente und liefert einen begründeten Übertragbarkeitsvermerk je Fundstellenvorkommen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/uebertragbarkeit-und-gegenargumente-pruefen/SKILL.md) |
| [`zitate-und-randnummern-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/zitate-und-randnummern-pruefen/SKILL.md) | Vergleicht wörtliche und sinngemäße Nachweise mit dem tatsächlich gelesenen amtlichen Fundpunkt. Erkennt falsche Randnummern, Seitenverwechslungen, sinnverändernde Auslassungen und die Verwechslung von Parteivortrag mit gerichtlicher Aussage. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-halluzinationsreduzierer/skills/zitate-und-randnummern-pruefen/SKILL.md) |

<!-- END SKILLS-OVERVIEW (auto-generated) -->
