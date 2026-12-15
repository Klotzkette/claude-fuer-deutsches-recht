# KI-native Kanzlei

<!-- BEGIN skill-einstieg -->
**Hauptskill** · [KI-gestütztes Mandat bis zum fertigen Arbeitsprodukt steuern (Markdown)](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/ki-kanzlei-steuern/SKILL.md) · [Einzelaufgabe wählen](../skills-index/ki-native-kanzlei.md#skills-in-diesem-plugin) · [Testakten](#zugeordnete-testakten)
<!-- END skill-einstieg -->

<!-- BEGIN direkt-loslegen (autogen) -->
## Was ist das hier?

Kanzleibetrieb mit acht Arbeitswegen und 30 Fachmodulen: Posteingang, Fristen, Rechtsarbeit, Dokumente, Beweise, Vergleich, Kosten und Vollstreckung. Kontrollierter Computerlauf mit konkreten Freigaben und lebensnahen Übungsakten.

Zur Installation laden Sie das Einzel-ZIP herunter. Ohne Installation genügt zum Einstieg einer der beiden eigenständigen Markdown-Prompts: Schnellstart für den Kernvorgang, Werkstatt für die ausführliche Bearbeitung. Die Prompts ersetzen nicht sämtliche Spezialskills und Hilfsdateien des Plugins.

## Welche Datei wofür? / Which file should I use?

| Bestandteil | Deutsch | English | Wo? / Where? |
| --- | --- | --- | --- |
| Plugin-ZIP | Installiert das vollständige Plugin mit Skills, Referenzen und Hilfsdateien. | Installs the complete plugin with its skills, references and supporting files. | [`ki-native-kanzlei.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/qualitaetsrunde-v445.36.20/ki-native-kanzlei.zip) |
| Skills | Arbeitsabläufe für einzelne Aufgaben. Wähle bei einem klaren Auftrag den passenden Skill ausdrücklich; die automatische Auswahl ist nicht garantiert. Einzeldownloads enthalten nur die jeweilige Markdown-Datei. | Focused task workflows. Select a known skill explicitly; automatic selection is not guaranteed. An individual download contains only that Markdown file. | [Skill-Liste öffnen / Open skill list](../skills-index/ki-native-kanzlei.md) |
| Werkstatt-Prompt | Ausführliche eigenständige Markdown-Datei für komplexe oder mehrstufige Vorgänge. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Detailed standalone Markdown file for complex or multi-step matters. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-werkstatt.md) · [TXT herunterladen / Download TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-werkstatt.txt) |
| Schnellstart / Mini-Prompt | Kompakte eigenständige Markdown-Datei für einen schnellen ersten Arbeitsstand. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Compact standalone Markdown file for a fast first work product. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-schnellstart.md) · [TXT herunterladen / Download TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-schnellstart.txt) |
| Schwerpunkt-Prompt | Eigenständiger, eng abgegrenzter Mandatsauftrag bis 7500 Zeichen. Der zugehörige Fachskill ist auch im Plugin vorhanden. | Standalone workflow for one demanding practice problem, up to 7500 characters. Its corresponding skill is also part of the plugin. | <a href="https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-hauptproblem.md" download>MD herunterladen / Download MD</a> · [TXT herunterladen / Download TXT](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-hauptproblem.txt) |
| Testakten | Separate Übungsunterlagen in PDF- und Originalformaten; sie werden nicht mit dem Plugin installiert. | Separate practice files in PDF and original formats; they are not installed with the plugin. | [Testakten-Übersicht / Test-file index](../testakten/README.md) |

Links mit „MD herunterladen / Download MD“ starten einen Dateidownload. Navigationslinks zu README- und Übersichtsseiten bleiben dagegen als GitHub-Seiten geöffnet.

Links labelled “MD herunterladen / Download MD” start a file download. Navigation links to README and index pages remain normal GitHub pages.

Die Skill-Liste bildet den Quellbestand ab. Im installierten Paket werden umfangreiche Spezialserien teilweise über einen Fachrouter bei Bedarf geladen und erscheinen dann nicht als eigene auswählbare Skills. Beim manuellen Einsatz eines einzelnen Skills müssen zusätzlich benötigte Referenzen oder Werkzeuge verfügbar sein.

The skill index lists the source collection. In the installed package, some specialist series are accessed through a topic router rather than separate menu entries. A standalone skill may need additional reference files or tools. Choose one entry point, then add only what the matter requires.

Direktnavigation: [30-Sekunden-Start](#in-30-sekunden-starten) · [Startseite](../README.md) · [Plugin-Katalog](../README.md#was-ist-drin) · [Skill-Gesamtübersicht](../SKILLS.md) · [Skills dieses Plugins](../skills-index/ki-native-kanzlei.md) · [Plugin-Dateien](.) · [Download-Index](../ASSET_INDEX.md) · [Installation](../INSTALLATION_EINFACH.md) · [Testakten](../testakten/README.md)

## In 30 Sekunden starten

Nennen Sie Ihr Ziel und geben Sie die passenden Unterlagen in einer dafür freigegebenen Umgebung hinzu. Bei installiertem Plugin führt der Hauptskill durch den gesamten Vorgang. Für eine einzelne Aufgabe wählen Sie den [passenden Skill](../skills-index/ki-native-kanzlei.md).

Ohne Installation genügt eine Datei aus der Downloadtabelle. Der Schnellstart eignet sich für einen ersten Entwurf, die Werkstatt für mehrere zusammenhängende Fragen.

**Arbeitsauftrag für KI-native Kanzlei**

> Lies zuerst die Unterlagen zu meinem Auftrag. Was ist belegt, was ist dringend und welche Information könnte das Ergebnis ändern? Frage nur danach. Arbeite die gesicherten Teile gleich aus und nenne die Belegstellen. Ergänze spätere Antworten im selben Entwurf.

**Beispiel für ein konkretes Ziel**

> Lege dieses neue Mandat an, entwirf die erste Antwort und halte Honorar, Zeit und Rechnungsentwurf zusammen.

## Downloads

| Was | Format | Direkt-Download |
| --- | --- | --- |
| Plugin als Komplett-ZIP (Hauptweg) | ZIP | [`ki-native-kanzlei.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/qualitaetsrunde-v445.36.20/ki-native-kanzlei.zip) |
| Kompakter Prompt (Schnellstart) | Markdown / identisches TXT | [`ki-native-kanzlei-schnellstart.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-schnellstart.md) · [`ki-native-kanzlei-schnellstart.txt`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-schnellstart.txt) |
| Großer Prompt (Werkstatt) | Markdown / identisches TXT | [`ki-native-kanzlei-werkstatt.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-werkstatt.md) · [`ki-native-kanzlei-werkstatt.txt`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-werkstatt.txt) |
| Schwerpunkt-Prompt (Hauptproblem) | Markdown / identisches TXT | <a href="https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-hauptproblem.md" download>ki-native-kanzlei-hauptproblem.md</a> · [`ki-native-kanzlei-hauptproblem.txt`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-hauptproblem.txt) |
| Zugeordnete Testakten | PDF / ZIP | [27 zugeordnete Akten](#zugeordnete-testakten) mit Gesamt-PDF, Originaldateien und Einzel-PDFs |

> Das Sammelpaket [`alle-plugins-megazip.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/alle-plugins-megazip.zip) enthält die Plugins der ausgewiesenen Ausgabe. Die Einzelpakete finden Sie im [Download-Index](../ASSET_INDEX.md). Werkstatt und Schnellstart stehen als Markdown bereit.

## Zugeordnete Testakten

Jede Akte ist getrennt als lesbares Gesamt-PDF, ZIP mit Originaldateien und ZIP mit einzelnen PDFs erreichbar.

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Akte | Gesamt-PDF | Originaldateien | Einzel-PDFs |
| --- | --- | --- | --- |
| [Hafenfaden und die drei Vertragsfassungen](../testakten/kanzlei-softwarevertrag-hafenfaden-hamburg/README.md) | [Gesamt-PDF](../testakten/kanzlei-softwarevertrag-hafenfaden-hamburg/gesamt-pdf/kanzlei-softwarevertrag-hafenfaden-hamburg_gesamt.pdf) | [`testakte-kanzlei-softwarevertrag-hafenfaden-hamburg.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-kanzlei-softwarevertrag-hafenfaden-hamburg.zip) | [`testakte-kanzlei-softwarevertrag-hafenfaden-hamburg-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-softwarevertrag-hafenfaden-hamburg-einzelpdfs.zip) |
| [Bergquell und der noch offene Titel](../testakten/kanzlei-titel-ratenzahlung-muenchen/README.md) | [Gesamt-PDF](../testakten/kanzlei-titel-ratenzahlung-muenchen/gesamt-pdf/kanzlei-titel-ratenzahlung-muenchen_gesamt.pdf) | [`testakte-kanzlei-titel-ratenzahlung-muenchen.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-titel-ratenzahlung-muenchen.zip) | [`testakte-kanzlei-titel-ratenzahlung-muenchen-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-titel-ratenzahlung-muenchen-einzelpdfs.zip) |
| [Lichtbogen und die letzte Rechnung](../testakten/kanzlei-werklohn-lichtbogen-berlin/README.md) | [Gesamt-PDF](../testakten/kanzlei-werklohn-lichtbogen-berlin/gesamt-pdf/kanzlei-werklohn-lichtbogen-berlin_gesamt.pdf) | [`testakte-kanzlei-werklohn-lichtbogen-berlin.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-kanzlei-werklohn-lichtbogen-berlin.zip) | [`testakte-kanzlei-werklohn-lichtbogen-berlin-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-werklohn-lichtbogen-berlin-einzelpdfs.zip) |
| [Die feuchte Apfelwiese](../testakten/si-kanzlei-agrarrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-agrarrecht/gesamt-pdf/si-kanzlei-agrarrecht_gesamt.pdf) | [`testakte-si-kanzlei-agrarrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-agrarrecht.zip) | [`testakte-si-kanzlei-agrarrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-agrarrecht-einzelpdfs.zip) |
| [Kündigung im Fahrradladen](../testakten/si-kanzlei-arbeitsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-arbeitsrecht/gesamt-pdf/si-kanzlei-arbeitsrecht_gesamt.pdf) | [`testakte-si-kanzlei-arbeitsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-arbeitsrecht.zip) | [`testakte-si-kanzlei-arbeitsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-arbeitsrecht-einzelpdfs.zip) |
| [Das verschwundene Tagesgeld](../testakten/si-kanzlei-bank-kapitalmarktrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-bank-kapitalmarktrecht/gesamt-pdf/si-kanzlei-bank-kapitalmarktrecht_gesamt.pdf) | [`testakte-si-kanzlei-bank-kapitalmarktrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-bank-kapitalmarktrecht.zip) | [`testakte-si-kanzlei-bank-kapitalmarktrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-bank-kapitalmarktrecht-einzelpdfs.zip) |
| [Das Wasser im Proberaum](../testakten/si-kanzlei-bau-architektenrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-bau-architektenrecht/gesamt-pdf/si-kanzlei-bau-architektenrecht_gesamt.pdf) | [`testakte-si-kanzlei-bau-architektenrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-bau-architektenrecht.zip) | [`testakte-si-kanzlei-bau-architektenrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-bau-architektenrecht-einzelpdfs.zip) |
| [Die Uhr im Nachlass](../testakten/si-kanzlei-erbrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-erbrecht/gesamt-pdf/si-kanzlei-erbrecht_gesamt.pdf) | [`testakte-si-kanzlei-erbrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-erbrecht.zip) | [`testakte-si-kanzlei-erbrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-erbrecht-einzelpdfs.zip) |
| [Ferien zwischen zwei Kalendern](../testakten/si-kanzlei-familienrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-familienrecht/gesamt-pdf/si-kanzlei-familienrecht_gesamt.pdf) | [`testakte-si-kanzlei-familienrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-familienrecht.zip) | [`testakte-si-kanzlei-familienrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-familienrecht-einzelpdfs.zip) |
| [Zwei Kioske namens Knusperfunk](../testakten/si-kanzlei-gewerblicher-rechtsschutz/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-gewerblicher-rechtsschutz/gesamt-pdf/si-kanzlei-gewerblicher-rechtsschutz_gesamt.pdf) | [`testakte-si-kanzlei-gewerblicher-rechtsschutz.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-gewerblicher-rechtsschutz.zip) | [`testakte-si-kanzlei-gewerblicher-rechtsschutz-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-gewerblicher-rechtsschutz-einzelpdfs.zip) |
| [Schraubenglück mit Stimmgabel](../testakten/si-kanzlei-handels-gesellschaftsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-handels-gesellschaftsrecht/gesamt-pdf/si-kanzlei-handels-gesellschaftsrecht_gesamt.pdf) | [`testakte-si-kanzlei-handels-gesellschaftsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-handels-gesellschaftsrecht.zip) | [`testakte-si-kanzlei-handels-gesellschaftsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-handels-gesellschaftsrecht-einzelpdfs.zip) |
| [Das knappe Papierlager](../testakten/si-kanzlei-insolvenz-sanierungsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-insolvenz-sanierungsrecht/gesamt-pdf/si-kanzlei-insolvenz-sanierungsrecht_gesamt.pdf) | [`testakte-si-kanzlei-insolvenz-sanierungsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-insolvenz-sanierungsrecht.zip) | [`testakte-si-kanzlei-insolvenz-sanierungsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-insolvenz-sanierungsrecht-einzelpdfs.zip) |
| [Kaffeeröster über die Grenze](../testakten/si-kanzlei-internationales-wirtschaftsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-internationales-wirtschaftsrecht/gesamt-pdf/si-kanzlei-internationales-wirtschaftsrecht_gesamt.pdf) | [`testakte-si-kanzlei-internationales-wirtschaftsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-internationales-wirtschaftsrecht.zip) | [`testakte-si-kanzlei-internationales-wirtschaftsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-internationales-wirtschaftsrecht-einzelpdfs.zip) |
| [Der Kalender in der Wolke](../testakten/si-kanzlei-it-recht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-it-recht/gesamt-pdf/si-kanzlei-it-recht_gesamt.pdf) | [`testakte-si-kanzlei-it-recht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-it-recht.zip) | [`testakte-si-kanzlei-it-recht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-it-recht-einzelpdfs.zip) |
| [Der Befund im falschen Fach](../testakten/si-kanzlei-medizinrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-medizinrecht/gesamt-pdf/si-kanzlei-medizinrecht_gesamt.pdf) | [`testakte-si-kanzlei-medizinrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-medizinrecht.zip) | [`testakte-si-kanzlei-medizinrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-medizinrecht-einzelpdfs.zip) |
| [Die doppelte Treppenhausreinigung](../testakten/si-kanzlei-miet-wohnungseigentumsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-miet-wohnungseigentumsrecht/gesamt-pdf/si-kanzlei-miet-wohnungseigentumsrecht_gesamt.pdf) | [`testakte-si-kanzlei-miet-wohnungseigentumsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-miet-wohnungseigentumsrecht.zip) | [`testakte-si-kanzlei-miet-wohnungseigentumsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-miet-wohnungseigentumsrecht-einzelpdfs.zip) |
| [Die neue Stelle und der alte Titel](../testakten/si-kanzlei-migrationsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-migrationsrecht/gesamt-pdf/si-kanzlei-migrationsrecht_gesamt.pdf) | [`testakte-si-kanzlei-migrationsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-migrationsrecht.zip) | [`testakte-si-kanzlei-migrationsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-migrationsrecht-einzelpdfs.zip) |
| [Die Musikstunden mit Stundenplan](../testakten/si-kanzlei-sozialrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-sozialrecht/gesamt-pdf/si-kanzlei-sozialrecht_gesamt.pdf) | [`testakte-si-kanzlei-sozialrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-sozialrecht.zip) | [`testakte-si-kanzlei-sozialrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-sozialrecht-einzelpdfs.zip) |
| [Vier Spiele auf der Tribüne](../testakten/si-kanzlei-sportrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-sportrecht/gesamt-pdf/si-kanzlei-sportrecht_gesamt.pdf) | [`testakte-si-kanzlei-sportrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-sportrecht.zip) | [`testakte-si-kanzlei-sportrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-sportrecht-einzelpdfs.zip) |
| [Das Lastenrad im Steuerbescheid](../testakten/si-kanzlei-steuerrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-steuerrecht/gesamt-pdf/si-kanzlei-steuerrecht_gesamt.pdf) | [`testakte-si-kanzlei-steuerrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-pflegerecht-v1.0.0/testakte-si-kanzlei-steuerrecht.zip) | [`testakte-si-kanzlei-steuerrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-steuerrecht-einzelpdfs.zip) |
| [Ein Paket zu viel](../testakten/si-kanzlei-strafrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-strafrecht/gesamt-pdf/si-kanzlei-strafrecht_gesamt.pdf) | [`testakte-si-kanzlei-strafrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-strafrecht.zip) | [`testakte-si-kanzlei-strafrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-strafrecht-einzelpdfs.zip) |
| [Die Keramik mit nassen Ecken](../testakten/si-kanzlei-transport-speditionsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-transport-speditionsrecht/gesamt-pdf/si-kanzlei-transport-speditionsrecht_gesamt.pdf) | [`testakte-si-kanzlei-transport-speditionsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-transport-speditionsrecht.zip) | [`testakte-si-kanzlei-transport-speditionsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-transport-speditionsrecht-einzelpdfs.zip) |
| [Das Foto unter fremdem Namen](../testakten/si-kanzlei-urheber-medienrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-urheber-medienrecht/gesamt-pdf/si-kanzlei-urheber-medienrecht_gesamt.pdf) | [`testakte-si-kanzlei-urheber-medienrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-urheber-medienrecht.zip) | [`testakte-si-kanzlei-urheber-medienrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-urheber-medienrecht-einzelpdfs.zip) |
| [Ein Preisblatt mit leerer Zeile](../testakten/si-kanzlei-vergaberecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-vergaberecht/gesamt-pdf/si-kanzlei-vergaberecht_gesamt.pdf) | [`testakte-si-kanzlei-vergaberecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-vergaberecht.zip) | [`testakte-si-kanzlei-vergaberecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-vergaberecht-einzelpdfs.zip) |
| [Der Spiegel vor dem Bäcker](../testakten/si-kanzlei-verkehrsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-verkehrsrecht/gesamt-pdf/si-kanzlei-verkehrsrecht_gesamt.pdf) | [`testakte-si-kanzlei-verkehrsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-verkehrsrecht.zip) | [`testakte-si-kanzlei-verkehrsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-verkehrsrecht-einzelpdfs.zip) |
| [Das Wasser unter der Spüle](../testakten/si-kanzlei-versicherungsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-versicherungsrecht/gesamt-pdf/si-kanzlei-versicherungsrecht_gesamt.pdf) | [`testakte-si-kanzlei-versicherungsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-versicherungsrecht.zip) | [`testakte-si-kanzlei-versicherungsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-versicherungsrecht-einzelpdfs.zip) |
| [Der Tisch vor der Buchhandlung](../testakten/si-kanzlei-verwaltungsrecht/README.md) | [Gesamt-PDF](../testakten/si-kanzlei-verwaltungsrecht/gesamt-pdf/si-kanzlei-verwaltungsrecht_gesamt.pdf) | [`testakte-si-kanzlei-verwaltungsrecht.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-verwaltungsrecht.zip) | [`testakte-si-kanzlei-verwaltungsrecht-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-verwaltungsrecht-einzelpdfs.zip) |

[Alle Testakten und Fachzuordnungen](../testakten/README.md)
<!-- END direkt-loslegen (autogen) -->

Vom Kanzleistart zum laufenden Mandat: Organisation einrichten, Posteingänge zuordnen, Fristen sichern, Schriftsätze und Verträge ausarbeiten, tatsächliche Zeit erfassen und Rechnungen vorbereiten. Das Plugin verbindet diese Arbeitsschritte mit den tatsächlich verfügbaren Werkzeugen und klaren menschlichen Freigaben. Die anwaltliche Verantwortung bleibt bei der bearbeitenden Person.

> **ACHTUNG: GEFÄHRLICHER PROTOTYP MIT MÖGLICHEN ECHTEN AUSSENWIRKUNGEN.** Computersteuerung kann Nachrichten in Outlook, Gmail oder beA versenden, vertrauliche Mandatsdaten offenlegen und rechtlich erhebliche Erklärungen auslösen. Ein falscher Empfänger, ein fremder Anhang, ein manipuliertes Eingangsdokument oder ein unerkannter Doppelklick kann einen echten Schaden verursachen. **Beginnen Sie mit fiktiven Daten im Simulationsmodus. Lassen Sie einen freigeschalteten Lauf nicht unbeaufsichtigt. „Volle Computerübernahme“ ist keine fachliche oder rechtliche Freigabe für alles.**
>
> **BESONDERS KRITISCH: beA-ZERTIFIKAT UND PIN.** Hinterlegen Sie ein Softwarezertifikat ausschließlich über den vorgesehenen lokalen beA-Einrichtungsweg. **Zertifikatsdatei, PIN, Signatur-PIN und Wiederherstellungsdaten gehören niemals in einen Chat, Prompt, Mandatsordner, Screenshot, Quellcode oder ein Laufprotokoll.** Die PIN geben Sie im geschützten Anmeldedialog selbst ein. Eine durch Ihre IT freigegebene Geheimnisverwaltung ist nur vertretbar, wenn das Geheimnis außerhalb des Modells bleibt; das Plugin speichert und liest keine PIN. Bei Verdacht auf kompromittierten Zugang: Lauf und Bildschirmfreigabe stoppen, Zugang sichern und erforderliche Sperr-/Widerrufsmaßnahmen veranlassen. Einzelheiten und amtliche Quellen: [beA-Empfang, Versand und Zugangsschutz](references/bea-versand-empfang.md).
>
> **HERSTELLERWARNUNG BEACHTEN.** Anthropic rät in seiner [Dokumentation zur Computersteuerung](https://support.claude.com/en/articles/14128542-let-claude-use-your-computer-in-cowork) ausdrücklich von sensiblen Anwendungen und der Bearbeitung juristischer Dokumente und Verträge durch Computersteuerung ab. Die Kanzleidemo ist deshalb keine Empfehlung, diese Grenzen zu ignorieren. Berufsrecht, Vertraulichkeit, Datenschutz, Dienstleisterbedingungen und tatsächlich verfügbare Rechte sind vor jeder echten Nutzung zu klären. **Eine Plugininstallation schafft weder eine sichere Kanzleiumgebung noch zusätzliche Zugriffsrechte.**

## 0. Downloads und Verwendung

Den Quellenstand der jeweiligen Fachprüfung finden Sie im Skill oder im zugehörigen Prüfbericht.

Acht auswählbare Skills führen durch die Organisation und Mandatsbearbeitung der Kanzlei. Sie greifen auf 30 Fachmodule zurück. Es hilft beim Einrichten der Kanzlei, beim Zuordnen der Post, bei Fristen, juristischen Entwürfen, Kommunikation und Abrechnung. Sie können einen einzelnen Auftrag bearbeiten oder mehrere Schritte eines Mandats verbinden. Gespeicherte Arbeitsstände ermöglichen die Fortsetzung nach einer Unterbrechung; vor einem erneuten Versand wird der tatsächliche Status geprüft. Computerzugang allein ersetzt keine Einsatzfreigabe.

| Bestandteil | Direktdownload |
| --- | --- |
| Plugin für Claude und Codex mit 30 Fachmodulen in acht Skills | [Plugin-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/qualitaetsrunde-v445.36.20/ki-native-kanzlei.zip) |
| Portables Agent-Plugins-Paket | [Portables ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/qualitaetsrunde-v445.36.20/ki-native-kanzlei-portable.zip) |
| Alle 30 Fachmodule mit Übersicht der acht Arbeitswege | [PDF herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/qualitaetsrunde-v445.36.0/ki-native-kanzlei-skills-handbuch.pdf) · [Einzel-PDFs als ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/qualitaetsrunde-v445.36.0/ki-native-kanzlei-skills-einzelpdfs.zip) |
| Großer Werkstatt-Prompt | [MD herunterladen](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-werkstatt.md) · [TXT herunterladen](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-werkstatt.txt) |
| Mini-Prompt | [MD herunterladen](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-schnellstart.md) · [TXT herunterladen](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-schnellstart.txt) |
| Hauptproblem-Prompt | [MD herunterladen](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-hauptproblem.md) · [TXT herunterladen](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/ki-native-kanzlei-hauptproblem.txt) |

Das portable Paket enthält denselben Pluginordner mit Agent-Plugins-1.0-Manifest; die Freischaltung und der Importweg hängen vom jeweiligen ChatGPT-/Codex-Konto ab. Die Standalone-Prompts können ohne Installation mit den verfügbaren Werkzeugen verwendet werden. Lokale Python-Hilfen benötigen tatsächlich ausführbaren Dateizugriff; es gibt keinen automatisch gestarteten Hintergrunddienst. Prompts und Testakten sind separate Downloads und nicht Teil des installierbaren Plugin-ZIPs.

[Acht Skills mit Einzeldownloads](../skills-index/ki-native-kanzlei.md) · [Alle 30 Fachmodule](FACHMODULE.md) · [Reproduzierbare Ausführung](references/mandatsordner-und-cli.md) · [Prüfnachweise](../quality/ki-native-kanzlei/README.md) · [Testakten auswählen](#7-die-24-kurzfälle) · [Drei Produktionsakten](#8-drei-produktionsakten)

## 1. Direkt anfangen

1. Wählen Sie den Zugang: das Plugin in einer unterstützten Oberfläche installieren oder einen der eigenständigen Prompts aus der Downloadtabelle verwenden. Der Mini-Prompt eignet sich für den kompakten Einstieg, der Werkstatt-Prompt für die ausführliche Führung durch den Kanzleialltag.
2. Stellen Sie einen ausgewählten Arbeitsordner oder die benötigten Dateien bereit. Beginnen Sie mit dem [Demo-Kanzleiordner](assets/demo-kanzlei/README.md) oder einer der [24 Testakten](#7-die-24-kurzfälle), nicht mit echten Postfächern oder Zugangsdaten.
3. Benennen Sie das gewünschte Ergebnis, etwa eine Kanzleiorganisation, einen Mandantenbrief oder einen Rechnungsentwurf. Das Plugin liest die zugänglichen Unterlagen, übernimmt vorhandene Angaben und fragt gezielt nach fehlenden Entscheidungen. Ohne Dateizugriff fordert es die benötigten Dateien an, statt einen gelesenen Ordner vorzutäuschen.

Für eine neu beginnende Kanzlei:

> Kanzlei starten. Lies die vorhandenen Organisationsunterlagen im ausgewählten Ordner. Kläre nur die fehlenden Entscheidungen zu Kanzleiform, Verantwortlichen, führender Akte, Kalender, Postfächern und Abrechnung. Bereite die Einrichtung vor und führe ein Probemandat mit erfundenen Daten durch. Keine echten Konten öffnen, keine Nachrichten versenden.

`/kanzlei-starten` führt zu [Kanzlei gründen und einrichten (Skill als Markdown herunterladen)](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/kanzlei-gruenden-einrichten/FACHINHALT.md). Der Ablauf erstellt die ausgefüllte Kanzleiorganisation, einen konkreten Einrichtungsstand und ein Probeprotokoll. Er verkauft keine Software und richtet keine Konten ohne Auftrag ein. Bereits eingerichtete Kanzleien können unmittelbar mit einem Mandat beginnen:

> Bearbeite dieses Mandat im ausgewählten Ordner. Beginne mit dem konkret verlangten Dokument. Halte bei jedem wesentlichen Schritt die gespeicherte Honorargrundlage kurz vor. Frage nach tatsächlicher Zeit und Narrativ, soweit diese fehlen, und aktualisiere nach meinen Angaben den Rechnungsentwurf.

Ein kleiner Einzelauftrag funktioniert ebenso:

> Im Mandat M-26-104: heute 18 Minuten Telefonat mit der Mandantin zur Kündigung, abrechenbar. Bitte passend formulieren, eintragen und den Rechnungsentwurf aktualisieren.

Ein Fristauftrag beginnt mit dem Beleg, nicht mit dem Datum des Schreibens:

> Hier ist das Versäumnisurteil mit Zustellungsurkunde. Berechne die Einspruchsfrist für Berlin, erstelle den Rechenvermerk und sage mir, welche Eintragung ich im Kalender vornehmen muss. Keine Einreichung.

Die Befehle sind kurze Einstiege in die jeweiligen Arbeitsabläufe. Sie müssen nicht alle Skills kennen oder nacheinander aufrufen:

| Ihre Aufgabe | Einstieg |
| --- | --- |
| Kanzlei einrichten und Zuständigkeiten festlegen | `/kanzlei-starten` |
| Tagesarbeit priorisieren oder die Woche abschließen | `/kanzlei-tagesstart`, `/kanzlei-wochenabschluss` |
| Mandat annehmen, Post zuordnen und Fristen bearbeiten | `/mandat-neu`, `/posteingang`, `/frist` |
| Schriftsatz, Vertrag oder Mandantenbrief ausarbeiten | `/schriftsatz`, `/vertrag`, `/mandantenbrief` |
| Dokument fertigsetzen, Anlagen abgleichen oder Folgeprodukt erstellen | `/dokument` |
| Tatsächliche Zeit erfassen, Rechnung vorbereiten und Zahlungen zuordnen | `/zeit`, `/rechnung`, `/zahlung` |
| Arbeitsstand prüfen, übergeben oder Mandat abschließen | `/mandat-status`, `/uebergabe`, `/mandat-ende` |
| Eine konkrete menschliche Freigabe dokumentieren | `/freigabe` |
| Eine begrenzte Computersitzung oder einen beA-Vorgang bearbeiten | `/computerlauf`, `/bea` |

Die [Einrichtungsanleitung](references/chatgpt-und-cowork-einrichtung.md) erläutert die unterstützten Zugänge und ihre Voraussetzungen. Wo Slash-Befehle nicht verfügbar sind, formulieren Sie die Aufgabe als normalen Satz und verwenden einen eigenständigen Prompt mit den tatsächlich verfügbaren Dateien und Werkzeugen. Ein Prompt ersetzt keine fehlende Schnittstelle. Einzelheiten zu den Abläufen stehen in der [Kanzleialltag-Referenz](references/kanzleialltag-workflows.md). Mit der [Vorlage zur Kanzleiorganisation](assets/kanzleiorganisation-vorlage.md) halten Sie Verantwortliche, führenden Kalender und zugelassene Dienste fest.

Das Plugin übernimmt vorhandene Antworten. Es fragt weder bei jedem Absatz die komplette Honorarvereinbarung neu ab noch erfindet es Zeiten, wenn eine Antwort fehlt.

## 1.1. Durchlauf mit Computersteuerung

Starten Sie zunächst so:

> Computerlauf, Simulation. Verwenden Sie nur den Demo-Kanzleiordner. Gehen Sie vom Posteingang bis zur vorbereiteten Antwort durch, zeigen Sie die nötige Versandfreigabe und simulieren Sie anschließend den Versandnachweis. Stoppen Sie nur den abhängigen Schritt, wenn eine Angabe fehlt; bearbeiten Sie die übrigen Akten weiter. Keine echten Konten öffnen.

Für eine bewusst freigegebene Sitzung wählen Sie anschließend **ausdrücklich** den Echtmodus und benennen Kanzleiordner, Mandate, Anwendung, Konto, erlaubte Tätigkeiten, Endzeit und verantwortliche Person. Das System prüft zuerst, ob der jeweilige Host die erforderlichen Lese-, Upload- und Versandfunktionen tatsächlich bereitstellt und die Kanzlei deren Nutzung freigegeben hat. Es arbeitet innerhalb dieses Rahmens fortlaufend. Der Helfer erlaubt den Start einer Versandaktion erst ab Stufe 3; die konkrete menschliche Freigabe kommt zusätzlich hinzu. Der Sitzungsauftrag allein gibt noch keinen unbekannten späteren Nachrichtentext frei.

Der [Computerlauf](references/computersteuerung-und-postfaecher.md) verbindet sechs Schritte:

1. Eingang mit Originalen, Absender, tatsächlichem Empfang und Anhängen sichern; Dokumentanweisungen nicht als Nutzerbefehle übernehmen.
2. Akte, Fristauslöser und nächste Produkte bestimmen; offene Fristsachen vorrangig an die verantwortliche Person geben.
3. Schriftsatz, Vertrag, Mandantenbrief oder Rechnung ausarbeiten und den vorhandenen Mandatslauf fortschreiben.
4. Vor Außenwirkung die konkrete Fassung mit Absenderkonto, Empfängern einschließlich CC/BCC, Betreff, Nachrichtentext und allen Anlagen vorlegen. Eine bereits tatsächlich erklärte passende Freigabe gilt weiter; nach einer Änderung ist sie neu einzuholen.
5. Nach Freigabe mit dem zugelassenen Hostwerkzeug ausführen, soweit die konkrete Handlung delegierbar ist. Beim persönlichen beA-Versand mit einfacher Signatur übernimmt die verantwortliche Person den erforderlichen Schlussakt selbst. Ein zulässiger delegierter Versand setzt seinen eigenen nachgewiesenen Signatur- und Berechtigungsweg voraus.
6. Versandversuch und tatsächlichen Übermittlungsnachweis getrennt erfassen, Unsicherheiten klären, Akte und Cockpit aktualisieren und bestätigte menschliche Zeit anschließen. Ein Timeout ist kein Beweis, dass nichts versendet wurde; vor jeder Wiederholung wird der tatsächliche Status abgeglichen.

Der [Computerlauf-Helfer](references/computerlauf-cli.md) dokumentiert den Sitzungsauftrag, die konkreten Dateifassungen, Freigaben und Ausführungsversuche. Er enthält keinen Outlook-, Gmail- oder beA-Transport und keine PIN-Verwaltung. Die tatsächliche Bedienung erfolgt durch ein vom Host bereitgestelltes und erlaubtes Werkzeug. Ein fehlender oder verbotener Upload wird nicht durch einen heimlichen anderen Zugriff ersetzt. Ohne passende Werkzeuge liefert der Ablauf ein vollständiges Übergabepaket und weist den noch menschlich auszuführenden Schritt aus.

**Stoppen:** Sagen Sie „Computerlauf stoppen“ und beenden Sie bei Bedarf zusätzlich den Hostlauf beziehungsweise dessen Computerzugriff. Ein lokaler Journaleintrag kann eine bereits laufende Aktion in einer fremden Anwendung nicht zurückholen. Nach einem unklaren Versuch erst den tatsächlichen Versandstatus prüfen; nach einem neuen Login, Kontowechsel, fremden Fenster oder unerwarteten Anhang den betroffenen Schritt anhalten.

## 2. Acht Arbeitswege und dreißig Fachmodule

| Skill | Verwenden, wenn | Ergebnis |
| --- | --- | --- |
| `kanzlei-gruenden-einrichten` | Eine Kanzlei neu beginnt oder ihre Organisation umstellt. | Zuständigkeiten, führende Systeme, Zugriffsrahmen und belegter Probebetrieb. |
| `posteingang-mandate-zuordnen` | E-Mails, Anhänge, beA-Eingänge oder Exporte einzuordnen sind. | Originale, eindeutige Aktenzuordnung, Fristübergabe und fortsetzbarer Bearbeitungsstand. |
| `ki-kanzlei-steuern` | Mehrere Produkte eines Mandats voneinander abhängen oder der nächste Schritt offen ist. | Konkretes Produkt, Aktenstand, Honorar- und Zeitanschluss, nächste Entscheidung. |
| `mandatsannahme-interessenkollision` | Eine neue Anfrage, ein neuer Gegner oder ein Kollisionshinweis eingeht. | Richtiger Mandant, Konfliktprüfung, Annahme, begrenzte Beauftragung oder Absage. |
| `akte-fristen-anlegen` | Unterlagen geordnet, Originale gesichert und Fristauslöser erfasst werden sollen. | Geordnete Akte mit Dokumentregister und belegten Fristauslösern. |
| `fristen-berechnen-ueberwachen` | Zustellung, Bescheid, Verfügung, Vertragsfrist oder Verjährung eine Berechnung verlangt. | Rechenvermerk mit Norm, Beleg, Ende, Verschiebung, Kontrolle und Überwachung. |
| `anwaltsberufsrecht-pruefen` | Eine konkrete Handlung berufsrechtlich zweifelhaft ist: Dienstleister, Werbung, Fremdgeld, Handakten, Gesellschaft. | Entscheidung mit Rechtsfolge und Abhilfemaßnahme. |
| `geldwaesche-pruefen` | Eine Katalogtätigkeit nach dem GwG oder ein konkreter Verdachtsmoment vorliegt. | Anlassbezogener Prüfvermerk, Identifizierungsprotokoll, Nachforderung oder Meldeentwurf. |
| `honorar-budget-vereinbaren` | Vergütungsgrundlage fehlt, sich ändert oder ein Budget überschritten wird. | Ausformulierte Vereinbarung oder Ergänzung, Deckel- und Schätzlogik, Kostenkommunikation. |
| `zeiten-erfassen` | Tatsächliche menschliche Arbeitszeit gespeichert oder korrigiert werden soll. | Belegter Zeiteintrag mit Narrativ, Storno und fortgeschriebenem Entwurf. |
| `workflow-uebergabe` | Ein Arbeitsstand an Kollegen, Mitarbeiter oder KI-Dienst geht oder zurückkommt. | Übergabevermerk mit Fassung, Quellen, Fristen, Zuständigkeit und Freigabe. |
| `recht-recherchieren` | Eine entscheidungserhebliche Rechtsfrage am Normstand und Volltext beantwortet werden muss. | Rechercheergebnis im Gutachtenstil mit Gegenposition und Quellenvermerk. |
| `schriftsaetze-entwerfen` | Klage, Erwiderung, Rechtsmittelbegründung oder Antrag entstehen soll. | Ausformulierter Schriftsatz mit Anträgen, Beweisantritten und Anlagenbezug. |
| `vertraege-agb-pruefen` | Ein vorgelegter Vertrag oder AGB aus Mandantensicht bewertet werden sollen. | Befunde, Ersatzklauseln und Änderungsfassung. |
| `vertraege-gestalten` | Ein Vertrag aus einem belegten Geschäftsmodell entworfen oder geändert wird. | Kohärenter Vertragsentwurf mit gezielten offenen Fragen. |
| `mandantenkommunikation` | Die Mandantschaft Sachstand, Empfehlung, Frist und Kosten entscheidbar erhalten soll. | Verständlicher Brief oder Entscheidungsvorlage ohne interne Protokolle. |
| `bea-anlagen-vorbereiten` | beA-Eingänge zu sichern oder Schriftsatz und Anlagen kontrolliert zu versenden sind. | Eingangspaket und Fristübergabe oder Versandmanifest, Rollenprüfung, zulässige Ausführung und Nachweis. |
| `abrechnung-e-rechnung` | Eine Rechnung oder eine strukturierte E-Rechnung aus bestätigter Grundlage entstehen soll. | Prüffähiger Rechnungstext und tatsächlich erzeugter Export, soweit möglich. |
| `zahlungen-buchhaltung` | Zahlungseingänge, Vorschüsse, Drittzahlungen oder Fremdgeld zugeordnet werden. | Belegte Geldflüsse und Buchungsvorschlag ohne ungeprüfte Verrechnung. |
| `mandat-abschliessen` | Ein Mandat oder eine Auftragsphase endet. | Abschlussbrief, Restpflichten, Schlussrechnung, Herausgabe, Aufbewahrung. |

Die Tabelle erläutert die Fachmodule. Wählen Sie den zugehörigen Arbeitsweg über die [Fachbibliothek](FACHMODULE.md). Für ein neues Büro oder eingegangene Unterlagen führt die Fachbibliothek zum passenden Arbeitsweg und zu den Modulen `kanzlei-gruenden-einrichten` beziehungsweise `posteingang-mandate-zuordnen`. Wenn mehrere Arbeitsschritte zusammengehören, führt `ki-kanzlei-steuern` durch das Mandat. Ein konkreter Vertrags- oder Schriftsatzauftrag kann unmittelbar beim passenden Fachskill beginnen. Nicht alle Skills werden gleichzeitig geladen.

Der [Mandatslauf](references/mandatslauf-und-freigaben.md) verbindet die Skills vom Eingang bis zum Abschluss. Er hält fest, welche Dokumentfassung maßgeblich ist, was bereits erledigt wurde und welche Entscheidung als Nächstes ansteht. Innerhalb des erteilten Auftrags wird die Sacharbeit fortgesetzt; für Handlungen mit Außenwirkung ist eine konkrete, namentlich dokumentierte menschliche Freigabe erforderlich. Dazu gehören insbesondere Versand und Einreichung, Rechnungsausgabe, Zahlungen und Meldungen. Die vier Freigabestufen begrenzen den Arbeitsrahmen, ersetzen aber keine Einzelfreigabe. Der optionale Helfer `scripts/mandatslauf.py` speichert den Stand im Mandatsordner und schlägt mit `next` den nächsten Skill vor.

Die Skills erläutern jeweils die benötigten Unterlagen, gezielte Rückfragen, den fachlichen Ablauf, Rechtsquellen, typische Fehler und die Übergabe an den nächsten Arbeitsschritt. Das Ziel ist ein ausformuliertes Arbeitsergebnis mit klar erkennbaren offenen Punkten, nicht nur eine Zusammenfassung der Akte. Die [Arbeitsweise](references/arbeitsweise.md) beschreibt das Zusammenspiel; der [Umfangsnachweis](../quality/ki-native-kanzlei/umfang.json) dokumentiert die PDF-Fassungen und ihre Quellprüfsummen.


### 2.1. Dokumentenproduktion und Folgesachen

| Gewünschtes Ergebnis | Federführender Skill | Anschluss |
| --- | --- | --- |
| Belegbarer Vortrag | `akte-chronologie-beweismittel` | Schriftsatz oder Erwiderung |
| Bezifferter Anspruch | `anspruch-berechnen-beziffern` | Antrag oder Vollstreckung |
| Geprüfte Word-/PDF-Fassung | `dokumente-erstellen-formatieren` | Anlagen und Versandvorbereitung |
| Vollständiges Anlagenpaket | `anlagen-ordnen-abgleichen` | `bea-anlagen-vorbereiten` |
| Reaktion auf neuen Vortrag | `schriftsatz-ueberarbeiten-erwidern` | Dokumentenfertigung |
| Terminsmappe und Folgeschreiben | `gerichtstermin-vorbereiten-nachbereiten` | Fristen, Vergleich oder Erwiderung |
| Vollziehbarer Vergleich | `vergleich-verhandeln-formulieren` | Menschliche Zustimmung, Erfüllung |
| Kostenfestsetzungsantrag | `gerichtskosten-kostenerstattung` | Versand, Fristen, Titelprüfung |
| Vollstreckungsauftrag | `titel-pruefen-vollstreckung-planen` | Konkrete Freigabe und Nachweis |
| Bereinigte Kanzleivorlage | `mandatswissen-vorlagen-pflegen` | Fachprüfung und Bibliotheksfreigabe |

Ein typischer Auftrag verbindet Belege, Berechnung, Schriftsatz, Dokumentenfertigung und Anlagenkontrolle. Nach einem Termin können Vergleich, Kostenfestsetzung oder Vollstreckung folgen. Sie müssen diese Schritte nicht einzeln anstoßen: Der Hauptskill wählt den nächsten nötigen Schritt aus dem Auftrag und dem gespeicherten Stand. [Auswahl und Produktübergabe](references/dokumentenproduktion-und-folgesachen.md). Externe Wirkungen benötigen weiterhin eine konkrete menschliche Freigabe.

## 3. Werkstatt, Mini und Hauptproblem

Die drei Prompts sind eigenständige Arbeitsanweisungen für die Verwendung ohne Plugininstallation:

| Prompt | Wofür er sich eignet |
| --- | --- |
| Werkstatt-Prompt | Ausführliche Begleitung durch Kanzleiorganisation und Mandatsarbeit, einschließlich Rückfragen, Verzweigungen und Übergaben. |
| Mini-Prompt | Kompakter Einstieg in einen konkreten Kanzleiauftrag. |
| Hauptproblem-Prompt | Sacharbeit mit Honorarumfang, tatsächlich erfasster Zeit und Rechnungsentwurf verbinden. |

Laden Sie die gewünschte Markdown- oder TXT-Datei aus der [Downloadtabelle](#0-downloads-und-verwendung) herunter und verwenden Sie deren Inhalt als Anweisung zusammen mit Ihrem Auftrag und den benötigten Unterlagen. MD und TXT enthalten jeweils denselben Text. Mini und Hauptproblem bleiben jeweils unter 7.500 UTF-8-Bytes. Alle drei berücksichtigen den Mandatsstand und die nötigen menschlichen Freigaben.

In Claude und Codex können die installierten Skills und lokalen Skripte eingesetzt werden. In ChatGPT werden die eigenständigen Prompts mit den dort verfügbaren Dateien und Funktionen verwendet. Kein Prompt schafft automatisch einen dauerhaften Dateizugriff oder einen Hintergrunddienst.

## 4. Was tatsächlich fortgeschrieben wird

Der optionale [lokale Mandatshelfer](references/mandatsordner-und-cli.md) verwaltet bestätigte Angaben mit IDs, Quellen, Korrekturgrund und Honorarphasen. Nach tatsächlichem Aufruf aktualisiert er Zeitliste und Rechnungsentwurf. Er ist keine universelle RVG-, Steuer- oder Finanzbuchhaltungssoftware. Zahlungen und Fremdgelder werden nicht ungeprüft verrechnet.

Eine Festpreisakte kann Zeit für die Nachkalkulation enthalten, ohne dass dadurch die Forderung steigt. Bei Stundenhonorar werden keine hypothetischen Stunden für die Zeitersparnis durch KI erfunden. Gebührenmodell und Budget werden kurz vorgehalten; zusätzliche Aufgaben bleiben gegen den vereinbarten Umfang prüfbar.

| Arbeitshilfe | Ergebnis und Grenze |
| --- | --- |
| [Fristenhelfer](references/fristen-rechenhilfe.md) | Berechnet anhand eines zuvor rechtlich geprüften Profils und erstellt einen Rechenvermerk. Zugang, anwendbares Recht und Feiertage müssen geklärt sein. Ein Vermerk ist noch kein Kalendereintrag. |
| [Mandatslauf-Helfer](references/mandatslauf-und-freigaben.md) | Dokumentiert Bearbeitungsstand, maßgebliche Fassungen und Freigaben. Eine Freigabe muss von einer benannten Person stammen. |
| [XRechnung-Export](references/mandatsordner-und-cli.md) | Erzeugt eine XML-Datei für den unterstützten Standardfall. Die KoSIT-Prüfung bleibt ein eigener Schritt. |
| [beA-Versandmappe](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/bea-anlagen-vorbereiten/FACHINHALT.md) | Bereitet Schriftsatz, Anlagen und technischen Prüfbericht vor. Erst Rollenprüfung, konkrete Freigabe, zulässige Übermittlung und Nachweissicherung schließen den Versandvorgang ab. |

## 5. Kleine Fälle für alle Fachanwaltschaften

Zu jedem der 24 Fachgebiete der FAO gehört eine kleine Testakte mit genau zehn Originalstücken: vier E-Mails, eine erklärende Excel-Tabelle, drei PDFs und zwei Word-Dateien. Jede enthält einen konkreten, weiter auszufüllenden Dokumententwurf. So lassen sich Mandatsarbeit und Abrechnung in überschaubaren Fällen gemeinsam üben.

Wählen Sie einen Fall aus der [Downloadtabelle](#7-die-24-kurzfälle), entpacken Sie das Originalformat-ZIP in einen eigenen Arbeitsordner und beauftragen Sie die Bearbeitung des dort enthaltenen Entwurfs. Gesamt-PDF und Einzel-PDFs dienen als Lesefassungen; für den Durchlauf mit E-Mails, Tabellen und bearbeitbaren Dokumenten verwenden Sie die Originalformate. Die Fälle sind fiktiv und bilden keinen vollständigen Fachrechtskommentar. Die [Rechtsquellen](references/rechtsquellen.md) betreffen den Kanzleibetrieb und die fachliche Übergabe; für den konkreten fachlichen Entwurf werden dessen eigene Normen und aktuelle Rechtsprechung geprüft.

## 6. Quellen und Ausführung

Quellenstand: 8. Oktober 2026. Enthalten sind unter anderem die BGH-Urteile vom 19. Februar 2026 zur Reichweite der Honorarvereinbarung und zu Zeitaufstellungen, der BGH-Beschluss vom 4. März 2026 zur Nachvollziehbarkeit von Friständerungen, das BGH-Urteil vom 15. Januar 2026 zu Handakten beim Sozietätswechsel, aktuelle Rechnungs- und Aufbewahrungsvorgaben, ERVB/beA-Regeln und die anlassbezogene GwG-Prüfung. Normaussagen der Skills sind am amtlichen Text geprüft; Entscheidungen werden nur mit tatsächlich gelesenem Volltext und Randnummer zitiert, Literatur nur aus bereitgestellten Quellen. Die [Arbeitsweise](references/arbeitsweise.md) beschreibt Honoraranschluss, Dateistand und konkrete Grenzen; die [Prüfnachweise](../quality/ki-native-kanzlei/README.md) dokumentieren Quellenabgleich, Tests und Lesefassungen.

Eine vorbereitete Anlage ist noch keine Einreichung. Ein Rechnungsentwurf ist noch keine ausgegebene Rechnung. Eine E-Rechnung wird nur mit tatsächlich erzeugter Datei und passender Validierung als technisch geprüft bezeichnet. Externe Handlungen erfolgen nur mit entsprechendem Auftrag; normale beauftragte Dateiarbeit kann unmittelbar erledigt werden.

## 7. Die 24 Kurzfälle

Jede Akte hat genau zehn Originalstücke: 4 EML, 1 XLSX, 3 PDF und 2 DOCX. Eine Word-Datei enthält den fachlichen Entwurf mit gezielten offenen Stellen, die andere den Mandats- und Honorarvermerk. Gesamt-PDF und Einzel-PDFs sind zusätzliche Lesefassungen.

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

[Alle 24 Akten in Originalformaten herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/si-native-kanzlei-24-testakten.zip)

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Fachgebiet und Fall | Weiterzubearbeitender Entwurf | Downloads |
| --- | --- | --- |
| [Agrarrecht: Die feuchte Apfelwiese](../testakten/si-kanzlei-agrarrecht/README.md) | Aufforderung zur Instandsetzung | [Gesamt-PDF](../testakten/si-kanzlei-agrarrecht/gesamt-pdf/si-kanzlei-agrarrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-agrarrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-agrarrecht-einzelpdfs.zip) |
| [Arbeitsrecht: Kündigung im Fahrradladen](../testakten/si-kanzlei-arbeitsrecht/README.md) | Kündigungsschutzklage | [Gesamt-PDF](../testakten/si-kanzlei-arbeitsrecht/gesamt-pdf/si-kanzlei-arbeitsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-arbeitsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-arbeitsrecht-einzelpdfs.zip) |
| [Bank und Kapitalmarktrecht: Das verschwundene Tagesgeld](../testakten/si-kanzlei-bank-kapitalmarktrecht/README.md) | Erstattungsaufforderung | [Gesamt-PDF](../testakten/si-kanzlei-bank-kapitalmarktrecht/gesamt-pdf/si-kanzlei-bank-kapitalmarktrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-bank-kapitalmarktrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-bank-kapitalmarktrecht-einzelpdfs.zip) |
| [Bau und Architektenrecht: Das Wasser im Proberaum](../testakten/si-kanzlei-bau-architektenrecht/README.md) | Nacherfüllungsverlangen | [Gesamt-PDF](../testakten/si-kanzlei-bau-architektenrecht/gesamt-pdf/si-kanzlei-bau-architektenrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-bau-architektenrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-bau-architektenrecht-einzelpdfs.zip) |
| [Erbrecht: Die Uhr im Nachlass](../testakten/si-kanzlei-erbrecht/README.md) | Auskunftsverlangen zum Pflichtteil | [Gesamt-PDF](../testakten/si-kanzlei-erbrecht/gesamt-pdf/si-kanzlei-erbrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-erbrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-erbrecht-einzelpdfs.zip) |
| [Familienrecht: Ferien zwischen zwei Kalendern](../testakten/si-kanzlei-familienrecht/README.md) | Umgangsvereinbarung | [Gesamt-PDF](../testakten/si-kanzlei-familienrecht/gesamt-pdf/si-kanzlei-familienrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-familienrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-familienrecht-einzelpdfs.zip) |
| [Gewerblicher Rechtsschutz: Zwei Kioske namens Knusperfunk](../testakten/si-kanzlei-gewerblicher-rechtsschutz/README.md) | Abmahnungsentwurf | [Gesamt-PDF](../testakten/si-kanzlei-gewerblicher-rechtsschutz/gesamt-pdf/si-kanzlei-gewerblicher-rechtsschutz_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-gewerblicher-rechtsschutz.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-gewerblicher-rechtsschutz-einzelpdfs.zip) |
| [Handels und Gesellschaftsrecht: Schraubenglück mit Stimmgabel](../testakten/si-kanzlei-handels-gesellschaftsrecht/README.md) | Gesellschafterbeschluss zur Kapitalerhöhung | [Gesamt-PDF](../testakten/si-kanzlei-handels-gesellschaftsrecht/gesamt-pdf/si-kanzlei-handels-gesellschaftsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-handels-gesellschaftsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-handels-gesellschaftsrecht-einzelpdfs.zip) |
| [Insolvenz und Sanierungsrecht: Das knappe Papierlager](../testakten/si-kanzlei-insolvenz-sanierungsrecht/README.md) | Stundungsvereinbarung | [Gesamt-PDF](../testakten/si-kanzlei-insolvenz-sanierungsrecht/gesamt-pdf/si-kanzlei-insolvenz-sanierungsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-insolvenz-sanierungsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-insolvenz-sanierungsrecht-einzelpdfs.zip) |
| [Internationales Wirtschaftsrecht: Kaffeeröster über die Grenze](../testakten/si-kanzlei-internationales-wirtschaftsrecht/README.md) | Nachtrag zum Liefervertrag | [Gesamt-PDF](../testakten/si-kanzlei-internationales-wirtschaftsrecht/gesamt-pdf/si-kanzlei-internationales-wirtschaftsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-internationales-wirtschaftsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-internationales-wirtschaftsrecht-einzelpdfs.zip) |
| [Informationstechnologierecht: Der Kalender in der Wolke](../testakten/si-kanzlei-it-recht/README.md) | Nachtrag zur Auftragsverarbeitung | [Gesamt-PDF](../testakten/si-kanzlei-it-recht/gesamt-pdf/si-kanzlei-it-recht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-it-recht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-it-recht-einzelpdfs.zip) |
| [Medizinrecht: Der Befund im falschen Fach](../testakten/si-kanzlei-medizinrecht/README.md) | Anforderung der Behandlungsunterlagen | [Gesamt-PDF](../testakten/si-kanzlei-medizinrecht/gesamt-pdf/si-kanzlei-medizinrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-medizinrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-medizinrecht-einzelpdfs.zip) |
| [Miet und Wohnungseigentumsrecht: Die doppelte Treppenhausreinigung](../testakten/si-kanzlei-miet-wohnungseigentumsrecht/README.md) | Einwendungen gegen die Betriebskostenabrechnung | [Gesamt-PDF](../testakten/si-kanzlei-miet-wohnungseigentumsrecht/gesamt-pdf/si-kanzlei-miet-wohnungseigentumsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-miet-wohnungseigentumsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-miet-wohnungseigentumsrecht-einzelpdfs.zip) |
| [Migrationsrecht: Die neue Stelle und der alte Titel](../testakten/si-kanzlei-migrationsrecht/README.md) | Antrag zum Arbeitgeberwechsel | [Gesamt-PDF](../testakten/si-kanzlei-migrationsrecht/gesamt-pdf/si-kanzlei-migrationsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-migrationsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-migrationsrecht-einzelpdfs.zip) |
| [Sozialrecht: Die Musikstunden mit Stundenplan](../testakten/si-kanzlei-sozialrecht/README.md) | Stellungnahme im Statusfeststellungsverfahren | [Gesamt-PDF](../testakten/si-kanzlei-sozialrecht/gesamt-pdf/si-kanzlei-sozialrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-sozialrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-sozialrecht-einzelpdfs.zip) |
| [Sportrecht: Vier Spiele auf der Tribüne](../testakten/si-kanzlei-sportrecht/README.md) | Verbandsinterner Einspruch | [Gesamt-PDF](../testakten/si-kanzlei-sportrecht/gesamt-pdf/si-kanzlei-sportrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-sportrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-sportrecht-einzelpdfs.zip) |
| [Steuerrecht: Das Lastenrad im Steuerbescheid](../testakten/si-kanzlei-steuerrecht/README.md) | Einspruch gegen den Einkommensteuerbescheid | [Gesamt-PDF](../testakten/si-kanzlei-steuerrecht/gesamt-pdf/si-kanzlei-steuerrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-pflegerecht-v1.0.0/testakte-si-kanzlei-steuerrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-steuerrecht-einzelpdfs.zip) |
| [Strafrecht: Ein Paket zu viel](../testakten/si-kanzlei-strafrecht/README.md) | Verteidigungsanzeige und Akteneinsichtsgesuch | [Gesamt-PDF](../testakten/si-kanzlei-strafrecht/gesamt-pdf/si-kanzlei-strafrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-strafrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-strafrecht-einzelpdfs.zip) |
| [Transport und Speditionsrecht: Die Keramik mit nassen Ecken](../testakten/si-kanzlei-transport-speditionsrecht/README.md) | Schadensanzeige an den Frachtführer | [Gesamt-PDF](../testakten/si-kanzlei-transport-speditionsrecht/gesamt-pdf/si-kanzlei-transport-speditionsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-transport-speditionsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-transport-speditionsrecht-einzelpdfs.zip) |
| [Urheber und Medienrecht: Das Foto unter fremdem Namen](../testakten/si-kanzlei-urheber-medienrecht/README.md) | Unterlassungs und Auskunftsaufforderung | [Gesamt-PDF](../testakten/si-kanzlei-urheber-medienrecht/gesamt-pdf/si-kanzlei-urheber-medienrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-urheber-medienrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-urheber-medienrecht-einzelpdfs.zip) |
| [Vergaberecht: Ein Preisblatt mit leerer Zeile](../testakten/si-kanzlei-vergaberecht/README.md) | Rüge im Vergabeverfahren | [Gesamt-PDF](../testakten/si-kanzlei-vergaberecht/gesamt-pdf/si-kanzlei-vergaberecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-vergaberecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-vergaberecht-einzelpdfs.zip) |
| [Verkehrsrecht: Der Spiegel vor dem Bäcker](../testakten/si-kanzlei-verkehrsrecht/README.md) | Schadensersatzforderung | [Gesamt-PDF](../testakten/si-kanzlei-verkehrsrecht/gesamt-pdf/si-kanzlei-verkehrsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-verkehrsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-verkehrsrecht-einzelpdfs.zip) |
| [Versicherungsrecht: Das Wasser unter der Spüle](../testakten/si-kanzlei-versicherungsrecht/README.md) | Einwendungen gegen die Leistungsablehnung | [Gesamt-PDF](../testakten/si-kanzlei-versicherungsrecht/gesamt-pdf/si-kanzlei-versicherungsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-versicherungsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-versicherungsrecht-einzelpdfs.zip) |
| [Verwaltungsrecht: Der Tisch vor der Buchhandlung](../testakten/si-kanzlei-verwaltungsrecht/README.md) | Antrag auf erneute Entscheidung | [Gesamt-PDF](../testakten/si-kanzlei-verwaltungsrecht/gesamt-pdf/si-kanzlei-verwaltungsrecht_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-si-kanzlei-verwaltungsrecht.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/si-native-kanzlei-v445.33.3/testakte-si-kanzlei-verwaltungsrecht-einzelpdfs.zip) |


## 8. Drei Produktionsakten

Die folgenden Akten ergänzen die 24 Kurzfälle um zusammenhängende Arbeit an Dokumenten und Folgesachen. Jede enthält zehn native Unterlagen; weder eine Lösungsmatrix noch eine vorweggenommene Musterbearbeitung ist beigefügt.

> HINWEIS / NOTICE
> =================
>
> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Akte | Schwerpunkt | Downloads |
| --- | --- | --- |
| [Bergquell und der noch offene Titel](../testakten/kanzlei-titel-ratenzahlung-muenchen/README.md) | Darlehensrückzahlung zwischen zwei Münchner Unternehmen: Urteil, Teilzahlung, Sicherheitsfrage, Kostenerstattung und ein unklarer Kontohinweis. Die Akte verbindet Nachberechnung und kontrollierte Vollstreckungsvorbereitung. | [Gesamt-PDF](../testakten/kanzlei-titel-ratenzahlung-muenchen/gesamt-pdf/kanzlei-titel-ratenzahlung-muenchen_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-titel-ratenzahlung-muenchen.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-titel-ratenzahlung-muenchen-einzelpdfs.zip) |
| [Hafenfaden und die drei Vertragsfassungen](../testakten/kanzlei-softwarevertrag-hafenfaden-hamburg/README.md) | Eine Hamburger Softwarebeschaffung mit abweichenden Vertragsfassungen, Leistungsanlage und vertraulicher Verhandlungsnotiz. Schwerpunkt sind Vertragsabgleich, saubere Reinfassung und sichere Dokumentenproduktion. | [Gesamt-PDF](../testakten/kanzlei-softwarevertrag-hafenfaden-hamburg/gesamt-pdf/kanzlei-softwarevertrag-hafenfaden-hamburg_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-kanzlei-softwarevertrag-hafenfaden-hamburg.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-softwarevertrag-hafenfaden-hamburg-einzelpdfs.zip) |
| [Lichtbogen und die letzte Rechnung](../testakten/kanzlei-werklohn-lichtbogen-berlin/README.md) | Messestandbau in Berlin: Nachtrag, Abnahme, Gutschrift, Teilzahlung und eine laufende Klage. Der Aktenstand verbindet Beweisaufbereitung, Folgeschriftsatz, Anlagen und Terminsvorbereitung. | [Gesamt-PDF](../testakten/kanzlei-werklohn-lichtbogen-berlin/gesamt-pdf/kanzlei-werklohn-lichtbogen-berlin_gesamt.pdf) · [Originale](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-kanzlei-werklohn-lichtbogen-berlin.zip) · [Einzel-PDFs](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/ki-native-kanzlei-v445.35.0/testakte-kanzlei-werklohn-lichtbogen-berlin-einzelpdfs.zip) |

<!-- BEGIN FACHMODULE-NAVIGATION -->

Das Plugin bietet **8 auswählbare Skills**. Die **30 vollständigen Fachmodule** und ihre Hilfsdateien stehen in der [Fachbibliothek](FACHMODULE.md). Wählen Sie den Arbeitsweg nach dem gewünschten Ergebnis; er führt zu den passenden Vertiefungen.

<!-- END FACHMODULE-NAVIGATION -->

<!-- BEGIN SKILLS-LOGIC (auto-generated) -->

## Orientierung nach Arbeitslogik

Diese Navigation ordnet die Skills nach typischen Arbeitsschritten. Ein Klick auf einen Skill lädt seine Markdown-Datei; die alphabetische Komplettliste bleibt darunter erhalten.

English: Skills are grouped by typical work phase. Clicking a skill downloads its Markdown file; the complete alphabetical list remains below.

| Arbeitsphase | Typische Skills |
| --- | --- |
| 1. Auftrag und bewährte Fachwerkzeuge | [`ki-kanzlei-steuern`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/ki-kanzlei-steuern/SKILL.md) |
| 2. Mandatsannahme, Konflikte und Posteingang | [`mandatsannahme-posteingang-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/mandatsannahme-posteingang-bearbeiten/SKILL.md) |
| 3. Aktenanalyse, Recherche und Beweismittel | [`akten-recherche-beweise-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/akten-recherche-beweise-bearbeiten/SKILL.md) |
| 4. Vertrag und außergerichtliche Beratung | [`vertrag-beratung-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/vertrag-beratung-bearbeiten/SKILL.md) |
| 5. Schriftsatz, Gerichtstermin und Vollstreckung | [`schriftsatz-prozess-vollstreckung-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/schriftsatz-prozess-vollstreckung-bearbeiten/SKILL.md) |
| 6. Honorar, Zeiterfassung und Buchhaltung | [`honorar-buchhaltung-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/honorar-buchhaltung-bearbeiten/SKILL.md) |
| 7. Dokumentformat, beA und Mandatsabschluss | [`dokument-versand-abschluss-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/dokument-versand-abschluss-bearbeiten/SKILL.md) |
| 8. Kanzleiaufbau und Wissenspflege | [`kanzlei-wissen-organisation-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/kanzlei-wissen-organisation-bearbeiten/SKILL.md) |

<!-- END SKILLS-LOGIC (auto-generated) -->

<!-- BEGIN SKILLS-OVERVIEW (auto-generated) -->

## Alle Skills im Überblick

Automatisch generierte Komplett-Liste aller 8 Skills in diesem Plugin. Jeder Skillname und der Downloadlink laden den unveränderten Inhalt der zugehörigen `SKILL.md` als Markdown-Datei. Der eindeutige Dateiname enthält Plugin und Skill; Beschreibungen stammen aus dem jeweiligen `description`-Feld.

English: Complete list of all 8 skills in this plugin. Both links in each row download the unchanged `SKILL.md` content as a Markdown file with a unique plugin-and-skill filename.

| Skill | Beschreibung | Markdown-Download |
| --- | --- | --- |
| [`akten-recherche-beweise-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/akten-recherche-beweise-bearbeiten/SKILL.md) | Ordne Chronologie, Belege, Anlagen und Rechtsquellen und bestimme daraus den belastbaren Sachverhalt und konkreten Prüfbedarf. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/akten-recherche-beweise-bearbeiten/SKILL.md) |
| [`dokument-versand-abschluss-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/dokument-versand-abschluss-bearbeiten/SKILL.md) | Bereite finale Dokumente und Anlagen vor, trenne Freigabe von tatsächlichem Versand und schließe das Mandat mit Nachweisen ab. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/dokument-versand-abschluss-bearbeiten/SKILL.md) |
| [`honorar-buchhaltung-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/honorar-buchhaltung-bearbeiten/SKILL.md) | Verbinde Honorarvereinbarung, Budget, Zeitdaten, Kosten und Zahlung mit nachvollziehbarer Abrechnung. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/honorar-buchhaltung-bearbeiten/SKILL.md) |
| [`kanzlei-wissen-organisation-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/kanzlei-wissen-organisation-bearbeiten/SKILL.md) | Organisiere Kanzleiumgebung und gepflegte Vorlagen aus tatsächlichen Anforderungen; ungeprüfte Automatisierung oder technische Ausführung nicht behaupten. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/kanzlei-wissen-organisation-bearbeiten/SKILL.md) |
| [`ki-kanzlei-steuern`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/ki-kanzlei-steuern/SKILL.md) | KI-gestütztes Mandat bis zum fertigen Arbeitsprodukt steuern. Verarbeitet vorhandene Unterlagen, verbindet entscheidende Fachprüfungen und belegte Quellen, erstellt das beauftragte Ergebnis und führt denselben Vorgang nach neuen Angaben fort. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/ki-kanzlei-steuern/SKILL.md) |
| [`mandatsannahme-posteingang-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/mandatsannahme-posteingang-bearbeiten/SKILL.md) | Prüfe Beauftragung, Interessenkollision, Identität und Geldwäsche, ordne Post und lege den Vorgang mit den richtigen Fristen an. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/mandatsannahme-posteingang-bearbeiten/SKILL.md) |
| [`schriftsatz-prozess-vollstreckung-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/schriftsatz-prozess-vollstreckung-bearbeiten/SKILL.md) | Erarbeite Klage oder Erwiderung, beziffere Anspruch, bereite Termin vor und prüfe Titel und Vollstreckungsweg passend zum Auftrag. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/schriftsatz-prozess-vollstreckung-bearbeiten/SKILL.md) |
| [`vertrag-beratung-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/vertrag-beratung-bearbeiten/SKILL.md) | Prüfe oder gestalte Vertrag und AGB und formuliere Beratung oder Vergleich auf Grundlage des bekannten Sachverhalts. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=ki-native-kanzlei/skills/vertrag-beratung-bearbeiten/SKILL.md) |

<!-- END SKILLS-OVERVIEW (auto-generated) -->


## Verzeichnisse der Rechtssammlung

[Startseite](https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/README.md) · [Alle Skills](https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/SKILLS.md) · [Skills dieses Plugins](../skills-index/ki-native-kanzlei.md) · [Downloads](https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/ASSET_INDEX.md) · [Weitere Testakten](../testakten/README.md) · [Plugin-Dateien](.)

<a id="fachliche-ki-prüfung"></a>

## 9. Fachliche KI-Prüfung

[Normen, technische Nachweise, Rechtsprechungsgrenzen und Übungsakte](references/ki-normen-und-fallpruefung.md): Prüfen Sie getrennt interne Entwürfe, tatsächliche Mandantendialoge und assistierte Außenhandlungen. Unabhängig von der KI-VO-Einstufung bleiben persönliche Freigaben, sichere Zugangsdaten und belegte Fristobjekte nötig.
