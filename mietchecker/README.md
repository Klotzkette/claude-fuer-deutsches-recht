<!-- decimal-anchor --> <a id="mietchecker"></a>

# 1. Mietchecker

<!-- BEGIN skill-einstieg -->
**Hauptskill** · [Mietpreisfrage vom Vertrag zur nachvollziehbaren Berechnung und Erklärung führen (Markdown)](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-pruefen-und-klaeren/SKILL.md) · [Einzelaufgabe wählen](../skills-index/mietchecker.md#skills-in-diesem-plugin) · [Testakten](#zugeordnete-testakten)
<!-- END skill-einstieg -->

<!-- BEGIN direkt-loslegen (autogen) -->
<!-- decimal-anchor --> <a id="was-ist-das-hier"></a>

## 1.1. Was ist das hier?

Miethöhen für Mieter und Vermieter nachvollziehbar prüfen: örtlicher Mietspiegel, Landesverordnung, Neuvermietung und Mieterhöhung. Zehn Skills führen von Belegen zu Berechnung und sachlicher Klärung; mit Fällen aus Berlin und Regensburg.

Zur Installation laden Sie das Einzel-ZIP herunter. Ohne Installation genügt zum Einstieg einer der beiden eigenständigen Markdown-Prompts: Schnellstart für den Kernvorgang, Werkstatt für die ausführliche Bearbeitung. Die Prompts ersetzen nicht sämtliche Spezialskills und Hilfsdateien des Plugins.

<!-- decimal-anchor --> <a id="welche-datei-wofür--which-file-should-i-use"></a>

## 1.2. Welche Datei wofür? / Which file should I use?

| Bestandteil | Deutsch | English | Wo? / Where? |
| --- | --- | --- | --- |
| Plugin-ZIP | Installiert das vollständige Plugin mit Skills, Referenzen und Hilfsdateien. | Installs the complete plugin with its skills, references and supporting files. | [`mietchecker.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/mietchecker.zip) |
| Skills | Arbeitsabläufe für einzelne Aufgaben. Wähle bei einem klaren Auftrag den passenden Skill ausdrücklich; die automatische Auswahl ist nicht garantiert. Einzeldownloads enthalten nur die jeweilige Markdown-Datei. | Focused task workflows. Select a known skill explicitly; automatic selection is not guaranteed. An individual download contains only that Markdown file. | [Skill-Liste öffnen / Open skill list](../skills-index/mietchecker.md) |
| Werkstatt-Prompt | Ausführliche eigenständige Markdown-Datei für komplexe oder mehrstufige Vorgänge. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Detailed standalone Markdown file for complex or multi-step matters. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/mietchecker-werkstatt.md) |
| Schnellstart / Mini-Prompt | Kompakte eigenständige Markdown-Datei für einen schnellen ersten Arbeitsstand. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Compact standalone Markdown file for a fast first work product. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/mietchecker-schnellstart.md) |
| Testakten | Separate Übungsunterlagen in PDF- und Originalformaten; sie werden nicht mit dem Plugin installiert. | Separate practice files in PDF and original formats; they are not installed with the plugin. | [Testakten-Übersicht / Test-file index](../testakten/README.md) |

Links mit „MD herunterladen / Download MD“ starten einen Dateidownload. Navigationslinks zu README- und Übersichtsseiten bleiben dagegen als GitHub-Seiten geöffnet.

Links labelled “MD herunterladen / Download MD” start a file download. Navigation links to README and index pages remain normal GitHub pages.

Alle zehn Skills sind im Plugin unmittelbar enthalten. Der Hauptskill bearbeitet den Auftrag selbst; die übrigen Skills vertiefen konkrete Teilfragen. Bei einem einzelnen Skill-Download müssen seine verlinkten Referenzen zusätzlich verfügbar sein.

All ten skills are included directly in the plugin. The main skill carries out the assignment; the others address specific issues. A downloaded individual skill also needs its linked references.

Direktnavigation: [30-Sekunden-Start](#in-30-sekunden-starten) · [Startseite](../README.md) · [Plugin-Katalog](../README.md#was-ist-drin) · [Skill-Gesamtübersicht](../SKILLS.md) · [Skills dieses Plugins](../skills-index/mietchecker.md) · [Plugin-Dateien](.) · [Download-Index](../ASSET_INDEX.md) · [Installation](../INSTALLATION_EINFACH.md) · [Testakten](../testakten/README.md)

<!-- decimal-anchor --> <a id="in-30-sekunden-starten"></a>

## 1.3. In 30 Sekunden starten

Wählen Sie `miete-pruefen-und-klaeren`. Ohne Installation verwenden Sie den Mini-Prompt oder die ausführliche Werkstatt aus der Downloadtabelle.

> Vertrag, Mietkonto und Aufmaß liegen im Ordner. Prüfe die Miete nach dem örtlichen Mietspiegel und hilf uns mit einer sachlichen Klärung. Frage nur nach entscheidenden fehlenden Belegen.

Das Paket trennt Vergleichsmiete, zulässige Anfangsmiete und Erhöhung im Bestand. Berlin und Regensburg haben eigene Rechenwege. Eine günstige Miete muss nicht erhöht werden. Dies ist ein Experiment und keine Rechtsberatung.

<!-- decimal-anchor --> <a id="downloads"></a>

## 1.4. Downloads

| Was | Format | Direkt-Download |
| --- | --- | --- |
| Plugin als Komplett-ZIP (Hauptweg) | ZIP | [`mietchecker.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/mietchecker.zip) |
| Kompakter Prompt (Schnellstart) | Markdown | [`mietchecker-schnellstart.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/mietchecker-schnellstart.md) |
| Großer Prompt (Werkstatt) | Markdown | [`mietchecker-werkstatt.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/mietchecker-werkstatt.md) |
| Zugeordnete Testakten | PDF / ZIP | [2 zugeordnete Akten](#zugeordnete-testakten) mit Gesamt-PDF, Originaldateien und Einzel-PDFs |

> Das Sammelpaket [`alle-plugins-megazip.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/alle-plugins-megazip.zip) enthält die Plugins der ausgewiesenen Ausgabe. Die Einzelpakete finden Sie im [Download-Index](../ASSET_INDEX.md). Werkstatt und Schnellstart stehen als Markdown bereit.

<!-- decimal-anchor --> <a id="zugeordnete-testakten"></a>

## 1.5. Zugeordnete Testakten

Jede Akte ist getrennt als lesbares Gesamt-PDF, ZIP mit Originaldateien und ZIP mit einzelnen PDFs erreichbar.

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Akte | Gesamt-PDF | Originaldateien | Einzel-PDFs |
| --- | --- | --- | --- |
| [Wohnfläche und Ausstattung in Regensburg](../testakten/mietchecker-flaeche-kueche-regensburg/README.md) | [Gesamt-PDF](../testakten/mietchecker-flaeche-kueche-regensburg/gesamt-pdf/mietchecker-flaeche-kueche-regensburg_gesamt.pdf) | [`testakte-mietchecker-flaeche-kueche-regensburg.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-mietchecker-flaeche-kueche-regensburg.zip) | [`testakte-mietchecker-flaeche-kueche-regensburg-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/akten-v445.35.3/testakte-mietchecker-flaeche-kueche-regensburg-einzelpdfs.zip) |
| [Neuvermietung in Berlin](../testakten/mietchecker-neuvermietung-berlin/README.md) | [Gesamt-PDF](../testakten/mietchecker-neuvermietung-berlin/gesamt-pdf/mietchecker-neuvermietung-berlin_gesamt.pdf) | [`testakte-mietchecker-neuvermietung-berlin.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-mietchecker-neuvermietung-berlin.zip) | [`testakte-mietchecker-neuvermietung-berlin-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/akten-v445.35.3/testakte-mietchecker-neuvermietung-berlin-einzelpdfs.zip) |

[Alle Testakten und Fachzuordnungen](../testakten/README.md)
<!-- END direkt-loslegen (autogen) -->

<!-- decimal-headings -->

Die Miete gemeinsam richtig einordnen: für Mieter, Vermieter und Hausverwaltung. Zehn Skills führen vom Mietvertrag und Wohnungsbeleg zum nachvollziehbaren Mietvergleich und sachlichen Schreiben. Nicht jede günstige Miete muss erhöht werden; nicht jede Abweichung vom Mietspiegel ist rechtswidrig.

<!-- decimal-anchor --> <a id="einstieg"></a>

## 1.6. Einstieg

Beginnen Sie mit `miete-pruefen-und-klaeren`. Legen Sie Vertrag, letztes Mieterhöhungsschreiben und vorhandene Flächen- oder Ausstattungsbelege in den freigegebenen Ordner. Beispiel: „Prüfe unsere Wohnung in Regensburg nach dem örtlichen Mietspiegel. Wir möchten die richtige Miete klären, keinen Streit beginnen.“

Das Paket unterscheidet Neuvermietung, laufende Miete, Staffel, Index und Modernisierung. Bundesrecht, Landesverordnung und örtlicher Mietspiegel werden getrennt geprüft. Berlin und Regensburg sind mit Quellenstand Oktober 2026 vertieft; andere Gemeinden benötigen ihre eigenen amtlichen Quellen. Eine lokale Vergleichsmiete ist kein automatischer Mindestpreis.

<!-- decimal-anchor --> <a id="zehn-arbeitswege"></a>

## 1.7. Zehn Arbeitswege

| Skill | Ergebnis |
| --- | --- |
| `miete-pruefen-und-klaeren` | Fall einordnen und bis zum gewünschten Schreiben fortführen |
| `mietrecht-vor-ort-bestimmen` | Stichtag, Landesverordnung und gültigen Mietspiegel klären |
| `wohnflaeche-und-mietbestandteile-klaeren` | Tatsächliche Fläche, Kaltmiete und Zuschläge auseinanderhalten |
| `berliner-vergleichsmiete-berechnen` | Berliner Tabellenfeld und Spanneneinordnung nachvollziehen |
| `regensburger-vergleichsmiete-berechnen` | Basismiete und örtliche Zu- und Abschläge nachrechnen |
| `neuvereinbarte-miete-pruefen` | Anfangsmiete, Vormiete und Ausnahmen prüfen |
| `mieterhoehung-und-kappungsgrenze-pruefen` | Laufende Miete, Fristen und Erhöhungsspielraum prüfen |
| `staffel-index-und-sonderfaelle-trennen` | Falsche Rechenwege und unpassende Mietspiegelanwendungen vermeiden |
| `mietvergleich-mit-belegen-abgleichen` | Widersprüche, Nachweise und Rechenfehler sichtbar machen |
| `miete-einvernehmlich-richtigstellen` | Auskunft, Korrekturschreiben oder konkrete Vereinbarung formulieren |

<!-- decimal-anchor --> <a id="zwei-fallakten"></a>

## 1.8. Zwei Fallakten

Berlin: neuer Mietvertrag in der Aachener Straße mit Vormietauskunft, Übergabe und Renovierungsrechnung. Regensburg: bestehendes Mietverhältnis mit unterschiedlichen Flächenangaben, eigener Küche und gesondertem Stellplatz. Die Unterlagen zeigen Vorgänge und Parteiaussagen, keine Musterlösung.

[Berliner Akte](../testakten/mietchecker-neuvermietung-berlin/README.md) · [Regensburger Akte](../testakten/mietchecker-flaeche-kueche-regensburg/README.md)

<!-- decimal-anchor --> <a id="grenzen"></a>

## 1.9. Grenzen

Keine Rechtsberatung und keine Garantie für ein gerichtliches Ergebnis. Das Paket mindert keine Miete, versendet keine Erklärung und vereinbart keine Änderung selbstständig. Verjährung, Ausschlussfristen und Kündigungsrisiken verschwinden nicht durch freundliche Gespräche. Bei ungeklärten Zahlungsfolgen fachkundige Beratung hinzuziehen.

English: A ten-skill rent checker for tenants and landlords. It separates local comparable rent, initial-rent controls and increases during a tenancy. Berlin and Regensburg use their official 2026 rent indices. Each case is available as a combined PDF, separate-PDF ZIP and original-format ZIP. This experimental tool is not legal advice.


<!-- BEGIN SKILLS-LOGIC (auto-generated) -->

<!-- decimal-anchor --> <a id="orientierung-nach-arbeitslogik"></a>

## 1.10. Orientierung nach Arbeitslogik

Diese Navigation ordnet die Skills nach typischen Arbeitsschritten. Ein Klick auf einen Skill lädt seine Markdown-Datei; die alphabetische Komplettliste bleibt darunter erhalten.

English: Skills are grouped by typical work phase. Clicking a skill downloads its Markdown file; the complete alphabetical list remains below.

| Arbeitsphase | Typische Skills |
| --- | --- |
| 1. Wohnung und Prüfweg | [`miete-pruefen-und-klaeren`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-pruefen-und-klaeren/SKILL.md), [`mietrecht-vor-ort-bestimmen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mietrecht-vor-ort-bestimmen/SKILL.md), [`wohnflaeche-und-mietbestandteile-klaeren`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/wohnflaeche-und-mietbestandteile-klaeren/SKILL.md) |
| 2. Örtliche Vergleichsmiete | [`berliner-vergleichsmiete-berechnen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/berliner-vergleichsmiete-berechnen/SKILL.md), [`regensburger-vergleichsmiete-berechnen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/regensburger-vergleichsmiete-berechnen/SKILL.md) |
| 3. Zulässigkeit und Anpassung | [`neuvereinbarte-miete-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/neuvereinbarte-miete-pruefen/SKILL.md), [`mieterhoehung-und-kappungsgrenze-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mieterhoehung-und-kappungsgrenze-pruefen/SKILL.md), [`staffel-index-und-sonderfaelle-trennen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/staffel-index-und-sonderfaelle-trennen/SKILL.md) |
| 4. Abgleich und Verständigung | [`mietvergleich-mit-belegen-abgleichen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mietvergleich-mit-belegen-abgleichen/SKILL.md), [`miete-einvernehmlich-richtigstellen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-einvernehmlich-richtigstellen/SKILL.md) |

<!-- END SKILLS-LOGIC (auto-generated) -->

<!-- BEGIN SKILLS-OVERVIEW (auto-generated) -->

<!-- decimal-anchor --> <a id="alle-skills-im-überblick"></a>

## 1.11. Alle Skills im Überblick

Automatisch generierte Komplett-Liste aller 10 Skills in diesem Plugin. Jeder Skillname und der Downloadlink laden den unveränderten Inhalt der zugehörigen `SKILL.md` als Markdown-Datei. Der eindeutige Dateiname enthält Plugin und Skill; Beschreibungen stammen aus dem jeweiligen `description`-Feld.

English: Complete list of all 10 skills in this plugin. Both links in each row download the unchanged `SKILL.md` content as a Markdown file with a unique plugin-and-skill filename.

| Skill | Beschreibung | Markdown-Download |
| --- | --- | --- |
| [`berliner-vergleichsmiete-berechnen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/berliner-vergleichsmiete-berechnen/SKILL.md) | Berechnet eine Berliner Wohnraummiete anhand des passenden Mietspiegelfelds, des amtlichen Straßenverzeichnisses und der örtlichen Orientierungshilfe. Dokumentiert Ausstattung und Spanneneinordnung statt Stadtmittelwert oder pauschalem Höchstwert. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/berliner-vergleichsmiete-berechnen/SKILL.md) |
| [`miete-einvernehmlich-richtigstellen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-einvernehmlich-richtigstellen/SKILL.md) | Verwandelt eine geprüfte Mietberechnung in sachliche Auskunft, Korrekturschreiben oder Mietänderungsvereinbarung. Bewahrt Fristen und offene Ansprüche, ohne unnötige Drohung, pauschalen Verzicht oder eigenmächtige Zahlungsänderung. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-einvernehmlich-richtigstellen/SKILL.md) |
| [`miete-pruefen-und-klaeren`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-pruefen-und-klaeren/SKILL.md) | Mietpreisfrage vom Vertrag zur nachvollziehbaren Berechnung und Erklärung führen. Nutzt vorhandene Falldaten, entscheidet die maßgeblichen rechtlichen Abzweigungen und verbindet passende Fachprüfungen mit einem vollständig ausgearbeiteten Ergebnis einschließlich Belegen, Gegenposition und Fristen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/miete-pruefen-und-klaeren/SKILL.md) |
| [`mieterhoehung-und-kappungsgrenze-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mieterhoehung-und-kappungsgrenze-pruefen/SKILL.md) | Prüft ein Erhöhungsverlangen zur Vergleichsmiete einschließlich Wartezeit, Begründung, Zustimmung und landesrechtlich abgesenkter Kappungsgrenze. Berechnet auch bei bisher günstiger Miete nur den rechtlich möglichen Anpassungsweg. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mieterhoehung-und-kappungsgrenze-pruefen/SKILL.md) |
| [`mietrecht-vor-ort-bestimmen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mietrecht-vor-ort-bestimmen/SKILL.md) | Ermittelt für eine konkrete Wohnung und einen bestimmten Stichtag die zuständige Gemeinde, einschlägige Landesverordnungen und den passenden Mietspiegel. Trennt Landesrecht, Bundesrecht und lokale Berechnung statt pauschaler Städtewerte. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mietrecht-vor-ort-bestimmen/SKILL.md) |
| [`mietvergleich-mit-belegen-abgleichen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mietvergleich-mit-belegen-abgleichen/SKILL.md) | Kontrolliert eine bereits vorliegende Mietberechnung auf Rechenfehler, falsche Quellen, doppelte Zuschläge und widersprüchliche Wohnungsmerkmale. Zeigt nur entscheidende Abweichungen und führt zu einer gezielten Beleganfrage. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/mietvergleich-mit-belegen-abgleichen/SKILL.md) |
| [`neuvereinbarte-miete-pruefen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/neuvereinbarte-miete-pruefen/SKILL.md) | Prüft bei Wohnungsneuvermietung die Mietpreisbremse, rechtlich geschuldete Vormiete, Modernisierung und Neubauausnahmen. Führt Mieter und Vermieter zu belegter Anfangsmiete, erforderlicher Auskunft und sachlichem Korrekturschreiben. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/neuvereinbarte-miete-pruefen/SKILL.md) |
| [`regensburger-vergleichsmiete-berechnen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/regensburger-vergleichsmiete-berechnen/SKILL.md) | Berechnet die Vergleichsmiete im Stadtgebiet Regensburg nach Basismiete und belegten Zu- und Abschlägen. Prüft Tabellen, Adressverzeichnis, Mieterausstattung und die begründungsbedürftige Spanne, ohne Berliner Rechenregeln zu übertragen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/regensburger-vergleichsmiete-berechnen/SKILL.md) |
| [`staffel-index-und-sonderfaelle-trennen`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/staffel-index-und-sonderfaelle-trennen/SKILL.md) | Erkennt Vertragsmodelle, für die ein gewöhnlicher Mietspiegelvergleich allein nicht reicht. Prüft Staffel, Index, Modernisierung, Möblierung und Mietbindung mit dem jeweils passenden Rechtsweg statt beliebig kombinierter Zuschläge. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/staffel-index-und-sonderfaelle-trennen/SKILL.md) |
| [`wohnflaeche-und-mietbestandteile-klaeren`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/wohnflaeche-und-mietbestandteile-klaeren/SKILL.md) | Gleicht Vertragsfläche, Aufmaß und Mietkonto ab. Trennt Nettokaltmiete, Betriebskosten, Heizung, Stellplatz und Möblierung und verhindert, dass eine falsche Fläche oder doppelt berechnete Ausstattung den Mietvergleich verfälscht. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=mietchecker/skills/wohnflaeche-und-mietbestandteile-klaeren/SKILL.md) |

<!-- END SKILLS-OVERVIEW (auto-generated) -->
