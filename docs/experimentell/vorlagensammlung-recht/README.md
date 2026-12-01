# Vorlagensammlung Recht

Diese experimentelle Sammlung bietet Vertrags-, Formular- und Schreibvorlagen zum deutschen Recht. Jede Hauptvorlage steht als bearbeitbare OpenDocument-Datei (`.odt`) und als Markdown-Quelle (`.md`) zur Verfügung. Laden Sie die gewünschte Datei direkt herunter. Für die Bearbeitung ist keine Marketplace-Installation erforderlich.

Der [Prüfbericht mit Quellen und Umfang](references/rechtsstandsabgleich-2026-10-09.md) unterscheidet die technischen Prüfungen aller 1094 Vorlagen von den juristischen Einzelprüfungen insbesondere im Arbeits-, Bank-, Miet-, Insolvenz- und IT-Vertragsrecht. Für die Verwendung im Mandat ist eine eigene Rechtsprüfung erforderlich. [Herkunft und Importstand](IMPORT.json)

## Vorlage finden und herunterladen

| Gesucht | Direkteinstieg | Ergebnis |
|---|---|---|
| Eine konkrete Vorlage mit direktem ODT- oder Markdown-Download | [Gesamtindex und Direktdownloads](DOWNLOADS.md#schnellzugriff) | Durchsuchbare Liste aller Hauptvorlagen mit Menüseite, Dokumenttyp und beiden Downloadfassungen; gerichtsleitende Dateien sind ebenfalls einzeln erfasst. |
| Vorlage zu einem bestimmten Rechtsgebiet | [Rechtsgebiete und Dokumenttypen](#rechtsgebiete-und-dokumenttypen) | Einstieg über Arbeitsrecht, Erbrecht, Sozialrecht und 38 weitere Praxisfelder. |
| Vertrag, Klage, Antrag, Formular oder Arbeitshilfe | [Drei-Ordner-Sicht](kategorien/) | Vollständiger Index aller 981 Hauptvorlagen, zuerst nach Dokumenttyp und danach nach Rechtsgebiet geordnet. |
| Klage, Erwiderung, Replik oder Eilrechtsschutz als zusammenhängender Verfahrensgang | [Prozesspakete](prozessvorlagen/) | Grundarchitekturen für Zivil-, Arbeits-, Verwaltungs-, Finanz-, Sozial- und Familienverfahren. |
| Notarielle Anteilsgeschäfte anhand einer vollständigen Akte bearbeiten | [Testakten für notarielle Anteilsgeschäfte](handels-und-gesellschaftsrecht/README.md#testakten-für-notarielle-anteilsgeschäfte) | Berliner GmbH-Anteilskauf mit Investoren aus Mumbai oder Dubai, Gesellschaftsunterlagen, Vertretungsnachweisen und offenem Registerstreit. |
| Gerichtliche, staatsanwaltschaftliche oder amtsanwaltschaftliche Schrift | [Gerichtsleitender Gesamtindex](vorlagen-gerichtsleitend/INDEX.md) | 113 Markdown-Vorlagen für Verfügungen, Beschlüsse, Tenorentwürfe und staatsanwaltschaftliche Arbeit; [Einzeldownloads stehen im Gesamtindex](DOWNLOADS.md#gerichtsleitender-sonderbereich). |
| Bestimmte Datei oder bestimmter Begriff | [Dateisuche auf `main`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/tree/main/docs/experimentell/vorlagensammlung-recht) | Dateinamen durchsuchen; für Volltextsuche das Repository klonen und `rg` verwenden. |
| Pflege-, Prüf- oder Releaseablauf | [WORKFLOWS.md](WORKFLOWS.md) | Kurzer Arbeitszettel für Nutzung, Änderung, Qualitätsgate und Veröffentlichung. |

Jeder Rechtsgebietsordner führt zu einer Tabelle seiner Vorlagen. Der Link einer Vorlage öffnet deren eigene `README.md`; dort stehen Anwendungsbereich, Einsatzgrenzen, Normenanker und die beiden Direktdownloads. Wer den Namen bereits kennt, springt stattdessen unmittelbar in den [Schnellzugriff des Gesamtindex](DOWNLOADS.md#schnellzugriff). Dadurch bleibt der Weg stets gleich: **Rechtsgebiet, Dokumenttyp oder Gesamtindex wählen → Vorlage öffnen → README prüfen → ODT oder Markdown-ZIP herunterladen.** Der Gesamtindex enthält Rücksprünge nach jedem Rechtsgebiet; `Strg+F` oder `Cmd+F` findet Vorlagennamen und Stichwörter ohne Scrollen.

### Downloads

**Einzelne Datei online:** Im [Gesamtindex](DOWNLOADS.md#schnellzugriff) das Rechtsgebiet wählen. Bei Hauptvorlagen führt der Titel zuerst zur fachlichen README; daneben stehen ODT und Markdown-ZIP als unmittelbare Downloads. Im [Sonderbereich](DOWNLOADS.md#gerichtsleitender-sonderbereich) stehen Vorschau und unveränderter Markdown-Download nebeneinander.

**Gesamten Bestand offline:** Eines der folgenden Komplettpakete herunterladen und entpacken. Jedes Paket enthält im Wurzelverzeichnis eine `index.html`. Sie arbeitet ohne Installation und ohne Netzwerkzugriff, verknüpft mehrere Suchwörter unabhängig von ihrer Reihenfolge und filtert zusätzlich nach Rechtsgebiet und Dokumenttyp. Die Suche erfasst neben Titel und Dateipfad auch verdichtete Fachbegriffe aus Anwendungsbereich, Normen, Risiken und taktischen Hinweisen. Umlaute und ASCII-Umschriften führen zum selben Treffer; `/` setzt den Fokus in die Suche und `Escape` leert aktive Filter. Versionsstand und Dateizahl stehen sichtbar im Kopf. Der Vorlagentitel öffnet die fachlichen Hinweise, „Datei öffnen“ unmittelbar die Arbeitsdatei. Arbeitsabläufe, Beitragsregeln, Rechtsstandsprüfpfad und weitere Referenzdokumente liegen ebenfalls im Paket. Für Kanzleisoftware und eigene Auswertungen enthält jedes Paket außerdem ein UTF-8-kodiertes `manifest.json` mit Version, Titel, Rechtsgebiet, Dokumenttyp, Dateipfad, README-Pfad, Dateigröße und SHA-256-Prüfsumme jeder Arbeitsdatei. Den Paketstand nennt die Datei `manifest.json`. Die Prüfsummen für die ZIP-Archive stehen in `SHA256SUMS.txt`.

- **Alle ODT-Arbeitsfassungen:** [ODT-Komplettpaket herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagensammlung-recht-odt.zip). Das Paket enthält editierbare Bürofassungen, den filterbaren Offline-Index und das Maschinenmanifest.
- **Alle Markdown-Hauptvorlagen:** [Markdown-Komplettpaket herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagensammlung-recht-markdown.zip). Das Paket enthält die prüfbaren Quellen, ihre READMEs, den filterbaren Offline-Index und das Maschinenmanifest.
- **Gerichtsleitender Sonderbereich:** [Alle gerichtlichen und staatsanwaltschaftlichen Markdown-Vorlagen herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagen-gerichtsleitend-markdown.zip). Auch dieses Paket enthält `index.html` und `manifest.json`.
- **Prüfsummen kontrollieren:** [`SHA256SUMS.txt` herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/SHA256SUMS.txt).
- **Einzelne Vorlage bearbeiten:** In der README der Vorlage auf „ODT herunterladen“ klicken. Die ODT-Datei ist die editierbare Bürofassung.
- **Markdown zuverlässig herunterladen:** Den Link „Markdown (ZIP) herunterladen“ verwenden. GitHub zeigt rohe Markdown-Dateien häufig nur im Browser an; die ZIP-Fassung erzwingt den Download und enthält genau die gleichnamige `.md`-Datei.
- **Vor dem Download ansehen:** Die Links „Vorschau im Repository“ öffnen ODT und Markdown am kanonischen Speicherort.
- **Gesamte Sammlung herunterladen:** [Gesamtarchiv der Vorlagensammlung herunterladen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagensammlung-recht-gesamt.zip). Das Archiv enthält die Vorlagen, ODT-Dateien, Markdown-ZIPs, READMEs und Prüfskripte des in seinem Manifest ausgewiesenen Paketstands.
- **Veröffentlichten Stand verwenden:** [Komplettpakete und Prüfsummen öffnen](https://github.com/Klotzkette/claude-fuer-deutsches-recht/tree/main/docs/experimentell/vorlagensammlung-recht/dist). Die Pakete enthalten die Vorlagen zum Herunterladen.

### Welche Fassung passt?

| Arbeitsweise | Empfohlener Einstieg |
| --- | --- |
| Einzelne Vorlage in LibreOffice oder Word bearbeiten | ODT-Link in der Vorlagen-README oder im [Gesamtindex](DOWNLOADS.md) |
| Einzelne Vorlage versionieren, vergleichen oder automatisiert prüfen | Markdown-ZIP-Link in der Vorlagen-README oder im [Gesamtindex](DOWNLOADS.md) |
| Gesamten Kanzleibestand offline in Office bereitstellen | [ODT-Komplettpaket](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagensammlung-recht-odt.zip) |
| Gesamte Quellenfassung offline durchsuchen | [Markdown-Komplettpaket](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagensammlung-recht-markdown.zip) |
| Bestand in Kanzleisuche, Skript oder Dokumentenmanagement einlesen | `manifest.json` im passenden Komplettpaket |
| Quellen und Prüfskripte für die lokale Arbeit beziehen | [Gesamtarchiv](https://github.com/Klotzkette/claude-fuer-deutsches-recht/raw/main/docs/experimentell/vorlagensammlung-recht/dist/vorlagensammlung-recht-gesamt.zip) oder Git-Klon |

## Eigene Vorlagen pflegen

Für eine eigene Vorlagensammlung lassen sich die Gliederung, das Dateiformat und die mitgelieferten Prüfskripte übernehmen. Wer eine Vorlage bearbeitet, füllt die eckigen Platzhalter aus und prüft die Klauseln am konkreten Sachverhalt. Für die Pflege stehen folgende Werkzeuge zur Verfügung.

- Strukturvorgaben je Vorlage (Anwendungsbereich, Pflichtangaben, Mustertext mit Platzhaltern, Hinweise zur Verwendung), durchgängige Dezimalgliederung, einheitliche Tonalität.
- Konventionen für Dateinamen und Slugs (ASCII), Fließtext (echte Umlaute), Anführungszeichen, Paragrafenschreibung sowie die Trennung zwischen Hauptbestand und gerichtsleitendem Sonderbereich.
- Validatoren als CI-Checks, die diese Konventionen automatisch durchsetzen (`validate-vorlagen`, `check-kategorien-index`, `check-gerichtsleitend`, `check-umlauthygiene`, `check-odt-integrity`, `check-odt-spaltenlayout`, `check-md-zip-integrity`, `check-rechtsprechungshygiene`, `check-gliederung`, `run-eval`).
- Eval-Harness (`run-eval`), das jede Vorlage gegen ein Rubric prüft und einen All-Pass-Score über den gesamten Bestand liefert; ein eigener Testakten-Korpus kontrolliert dabei sämtliche deklarativen Checktypen und wichtige Fehlerfälle des Harness.
- Skripte für Pflege und Massenarbeit: `md-to-odt.py`, `build-md-zips.py`, `build-download-index.py`, `build-release-assets.py`, `check-all.py` und Hygiene-Sweeps.
- Eine automatisch erzeugte, zweisprachige Erstseiten-Fußzeile kennzeichnet jede ODT-Arbeitsfassung als KI-generiertes experimentelles Dokument zur Benutzung auf eigene Gefahr und eigenes Risiko; die Integritätsprüfung verhindert fehlende, doppelte oder auf Folgeseiten wiederholte Hinweise.
- Versionierung und Workflow über Pull Requests, Codex-Review und Admin-Merge.

<a id="pausenkarte-für-lange-redaktionsläufe"></a>

Für Redaktionstermine steht außerdem die [Pausenkarte der Vorlagensammlung](https://github.com/Klotzkette/vorlagensammlung-recht/blob/55d1750657fbb09b1b322bd3b26df8d3e1f4e35d/README.md#pausenkarte-für-lange-redaktionsläufe) zur Verfügung.

## Bitte zuerst lesen

Diese Sammlung enthält unverbindliche Muster. Es handelt sich nicht um Rechtsberatung, nicht um Empfehlungen für einen konkreten Fall und nicht um geprüftes Vertragswerk. Jede Vorlage ist ein Anregungs- und Diskussionsbeitrag, der vor jedem Einsatz im Einzelfall geprüft, an den konkreten Sachverhalt angepasst und durch eine fachkundige Person freigegeben werden muss.

Eine Haftung des Autors für Inhalte, Aktualität, Vollständigkeit oder Eignung der Vorlagen für einen konkreten Zweck ist ausgeschlossen, soweit gesetzlich zulässig. Volltext: siehe [DISCLAIMER.md](DISCLAIMER.md) und [RECHTLICHE-HINWEISE.md](RECHTLICHE-HINWEISE.md).

Verbesserungsvorschläge, Korrekturen und neue Muster sind ausdrücklich willkommen — siehe [CONTRIBUTING.md](CONTRIBUTING.md).

## Eine Vorlage verwenden

Vor dem Ausfüllen ist die README der konkreten Vorlage zu lesen. Danach wird die ODT-Arbeitsfassung geöffnet oder die Markdown-Quelle für einen versionskontrollierten Arbeitsablauf verwendet. Eckige Platzhalter werden bewusst ersetzt oder gestrichen. Wer eine Vorlage ändert, bearbeitet die Markdown-Fassung, erzeugt bei Hauptvorlagen die ODT-Fassung neu, baut die Markdown-ZIP neu und lässt anschließend den vollständigen lokalen Gate laufen:

```bash
python3 scripts/check-all.py
```

Der Sammellauf führt die neun nur lesenden Prüfungen standardmäßig mit vier parallelen Prozessen aus. Im zehnten Schritt laufen die Testakten des Eval-Harness und die vollständige Rubric-Bewertung parallel. Die Standardausgabe meldet nur Zusammenfassung und Fehler; `python3 scripts/run-eval.py --verbose` zeigt bei Bedarf zusätzlich jede erfolgreiche Vorlage. Für Fehlersuche oder Laufzeitvergleiche erzwingt `python3 scripts/check-all.py --jobs 1` eine serielle Ausführung der ersten neun Prüfungen.

Der kompakte Arbeitszettel für Finden, Benutzen, Ändern, Neuanlage, Sonderbereich und Release steht in [WORKFLOWS.md](WORKFLOWS.md).

Für die tägliche Arbeit gilt eine einfache Reihenfolge:

1. Die `README.md` der konkreten Vorlage klärt zuerst, ob der Dokumenttyp passt.
2. Die ODT-Fassung ist die lesbare Büroarbeitsfassung für Entwurf, Prüfung und Abstimmung.
3. Die Markdown-Fassung bleibt die Quelle für Änderungen, Versionsvergleich und automatisierte Prüfung.
4. Die ZIP-Datei ist nur die portable Markdown-Mitnahme, nicht die führende Bearbeitungsfassung.
5. Rechtsprechungsanker bleiben Rechercheanker, bis sie in einer amtlichen oder anerkannten Quelle für den konkreten Fall geprüft sind.

Für kurze Rechtsstandsprüfungen gibt es zusätzlich den Arbeitszettel
[Rechtsstands-Sanity-Check](references/rechtsstands-sanity-check.md). Er
beschreibt, wie veraltete Normbezüge, Formanforderungen, Übergangsregeln und
Rechtsprechungsanker gezielt geprüft werden, ohne gute Vorlagen durch
mechanische Ersetzungen zu verschlechtern.

Das [Rechtsprechungsaudit vom August 2026](references/rechtsprechungsaudit-2026.md) umfasst 954 Hauptvorlagen und 113 Sondervorlagen. Der [Rechtsstandsabgleich vom 9. Oktober 2026](references/rechtsstandsabgleich-2026-10-09.md) nennt die untersuchten Normen, Fundstellen und Grenzen der fachlichen Prüfung.

## Rechtsgebiete und Dokumenttypen

Die Sammlung ist nach 41 Rechtsbereichen geordnet, die sich an klassischen Spezialisierungsfeldern und zusätzlichen Praxisfeldern orientieren — ohne berufsrechtlich geschützte Bezeichnungen zu verwenden.

Zusätzlich gibt es eine Drei-Ordner-Sicht nach Dokumenttyp. Diese
Ordner sind Inhaltsverzeichnisse, keine zweite Ablage der Dateien:

| Sicht | Inhalt | Anzahl |
|---|---|---:|
| [Vertragliche Vorlagen](kategorien/01-vertragliche-vorlagen/) | Verträge, Satzungen, AGB, Vollmachten, Sicherheiten und Vergleiche | 365 |
| [Prozessuale Vorlagen und Formulare](kategorien/02-prozessuale-vorlagen-und-formulare/) | Klagen, Anträge, Rechtsmittel, Widersprüche, Formulare und Verfahrensdokumente | 512 |
| [Sonstige Vorlagen](kategorien/03-sonstige-vorlagen/) | Vermerke, Pläne, Prüfpapiere, Risikomatrizen und weitere Arbeitshilfen | 104 |

Die kanonische Ablage bleibt der jeweilige Rechtsgebietsordner. Dort liegen
README, Markdown, Markdown-ZIP, ODT und Rubric; die Drei-Ordner-Sicht verweist
nur auf diese Originalorte.

Als vierter, technisch getrennter Arbeitsbereich steht
[`vorlagen-gerichtsleitend/`](vorlagen-gerichtsleitend/) bereit. Dieser Ordner
enthält gerichtsleitende sowie staatsanwaltschaftliche und
amtsanwaltschaftliche Schriftvorlagen für Verfügungen, Beschlüsse,
Tenor-Entwürfe, Ladungen, Hinweise, Anklageschriften, Einstellungs- und
Abschlussverfügungen, Strafbefehlsanträge, Beweisanträge, Rechtsmittel,
Plädoyergerüste und Begründungsskelette. Er ist Markdown-only, steht für
sich und wird mit `scripts/check-gerichtsleitend.py` gesondert geprüft.
Stand: 113 Vorlagen in 18 Bereichen einschließlich Familiengericht,
staatsanwaltschaftlicher sowie amtsanwaltschaftlicher Bereiche.

| Bereich | Ordner |
|---|---|
| AGB-Recht | [`agb-recht/`](agb-recht/) |
| Allgemeines und Bereichsübergreifendes | [`allgemeines-und-bereichsuebergreifendes/`](allgemeines-und-bereichsuebergreifendes/) |
| Arbeitsrecht | [`arbeitsrecht/`](arbeitsrecht/) |
| Aufsichtsrecht, BaFin und europäische Aufsichtsbehörden | [`aufsichtsrecht-und-bafin/`](aufsichtsrecht-und-bafin/) |
| Bank- und Kapitalmarktrecht | [`bank-und-kapitalmarktrecht/`](bank-und-kapitalmarktrecht/) |
| Bau- und Architektenrecht | [`bau-und-architektenrecht/`](bau-und-architektenrecht/) |
| Beamten-, Soldaten- und Wehrrecht | [`beamten-und-soldatenrecht/`](beamten-und-soldatenrecht/) |
| Energierecht | [`energierecht/`](energierecht/) |
| Erbrecht | [`erbrecht/`](erbrecht/) |
| Europarecht | [`europarecht/`](europarecht/) |
| Familienrecht | [`familienrecht/`](familienrecht/) |
| Gewerblicher Rechtsschutz | [`gewerblicher-rechtsschutz/`](gewerblicher-rechtsschutz/) |
| Handels- und Gesellschaftsrecht | [`handels-und-gesellschaftsrecht/`](handels-und-gesellschaftsrecht/) |
| Informationstechnologierecht | [`informationstechnologierecht/`](informationstechnologierecht/) |
| Insolvenzrecht | [`insolvenzrecht/`](insolvenzrecht/) |
| Internationales Wirtschaftsrecht | [`internationales-wirtschaftsrecht/`](internationales-wirtschaftsrecht/) |
| Kartell- und Marktrecht | [`kartell-und-marktrecht/`](kartell-und-marktrecht/) |
| KI- und Plattformregulierung | [`ki-und-plattformregulierung/`](ki-und-plattformregulierung/) |
| Medizinrecht | [`medizinrecht/`](medizinrecht/) |
| Mergers and Acquisitions | [`mergers-and-acquisitions/`](mergers-and-acquisitions/) |
| Mietrecht und Wohnungseigentumsrecht | [`mietrecht-und-wohnungseigentumsrecht/`](mietrecht-und-wohnungseigentumsrecht/) |
| Migrationsrecht | [`migrationsrecht/`](migrationsrecht/) |
| Öffentliches Baurecht | [`oeffentliches-baurecht/`](oeffentliches-baurecht/) |
| Prozessvorlagen | [`prozessvorlagen/`](prozessvorlagen/) |
| Restrukturierungsrecht und StaRUG | [`restrukturierungsrecht-starug/`](restrukturierungsrecht-starug/) |
| Sozialrecht | [`sozialrecht/`](sozialrecht/) |
| Sportrecht | [`sportrecht/`](sportrecht/) |
| Steuerrecht | [`steuerrecht/`](steuerrecht/) |
| Strafrecht | [`strafrecht/`](strafrecht/) |
| Strafvollzugsrecht | [`strafvollzugsrecht/`](strafvollzugsrecht/) |
| Transport- und Speditionsrecht | [`transport-und-speditionsrecht/`](transport-und-speditionsrecht/) |
| Umweltrecht und Emissionshandel | [`umweltrecht-und-emissionshandel/`](umweltrecht-und-emissionshandel/) |
| Urheber- und Medienrecht | [`urheber-und-medienrecht/`](urheber-und-medienrecht/) |
| Vergaberecht | [`vergaberecht/`](vergaberecht/) |
| Verkehrsrecht | [`verkehrsrecht/`](verkehrsrecht/) |
| Verwaltungsrecht | [`verwaltungsrecht/`](verwaltungsrecht/) |
| Versicherungsrecht | [`versicherungsrecht/`](versicherungsrecht/) |
| Vertriebs- und Handelsrecht | [`vertriebs-und-handelsrecht/`](vertriebs-und-handelsrecht/) |
| Verfassungsrecht | [`verfassungsrecht/`](verfassungsrecht/) |
| Weltraumrecht | [`weltraumrecht/`](weltraumrecht/) |
| Zoll- und Außenwirtschaftsrecht | [`zoll-und-aussenwirtschaftsrecht/`](zoll-und-aussenwirtschaftsrecht/) |

## Aufbau einer Vorlage

Jede Vorlage liegt in einem eigenen Unterordner ihres Themenbereichs und enthält:

```
<themenbereich>/<vorlagen-slug>/
  <vorlagen-slug>.md     Bearbeitbare Markdown-Fassung
  <vorlagen-slug>.md.zip Direktdownload der Markdown-Fassung
  <vorlagen-slug>.odt    Editierbare ODT-Bürofassung
  README.md               Menüseite mit Downloads, Vorschau und Hinweisen
  rubric.yaml             Prüfkriterien für den Eval-Harness
```

Die Vorlagedateien tragen denselben sprechenden Dateistamm wie ihr Vorlagenordner. Im Ordner `grundschuldbestellung-notariell/` liegen also `grundschuldbestellung-notariell.md` und `grundschuldbestellung-notariell.odt`, nicht `vertrag.md`, `text.odt`, `vorlage.md` oder ein sonstiger generischer Name.

Ausnahme: Der Sonderbereich `vorlagen-gerichtsleitend/` enthält keine
Kanzlei- oder Mandatsvorlagen, sondern gerichtsleitende Markdown-Bausteine.
Dort gibt es keine ODT-, ZIP- oder Rubric-Pflicht; stattdessen gelten die
Sonderregeln des eigenen Validators.

Direktdownload-Links in den Vorlagen-READMEs werden ebenfalls kurz und sprechend nach dem konkreten Dokument beschriftet, etwa „Rahmenliefervertrag B2B – ODT herunterladen“ oder „AGB Online-Shop B2C – Markdown (ZIP) herunterladen“. Linktext und Dateiname dürfen nie nur `vertrag`, `text`, `VORLAGE`, `SkillMD` oder ähnlich generisch sein.

Sowohl die Markdown- als auch die ODT-Version beginnen nur mit einem kurzen Hinweis auf Experiment, Unverbindlichkeit, eigene Prüfung und README. Der ausführliche Vorspruch mit Haftungs-, Berufsrechts-, Strafrechts-, Datenschutz- und Lizenzhinweisen steht in der jeweiligen `README.md` der Vorlage. Anwendungsbereich, Einsatzgrenzen, Normen- und Quellenanker sowie Downloadlinks stehen ebenfalls dort.

Die ODT-Fassungen verwenden Zeilenabstand und Absatzabstände für die Arbeit am Bildschirm und im Ausdruck. Breite Berechnungs-, Bewertungs- und Anlagenmatrizen stehen je nach Spalten- und Zeilenzahl im A4-Querformat. Der Integritätscheck gleicht das Seitenprofil mit der Markdown-Quelle ab, die Inhalt und Aufbau der ODT-Datei vorgibt.

Die Gliederung in jeder Vorlage folgt dauerhaft und ausnahmslos der
dezimalen Form `1`, `1.1`, `1.1.1`, `1.1.1.1` (verbindlich, siehe
[gliederung.md](references/gliederung.md)). Römische Ziffern,
Buchstabenebenen, Buchstaben-Zahlen-Mischungen und Verlagsstil-Gliederungen
sind nicht zulässig. Zwischen Gliederungspunkt und Inhalt steht eine
Leerzeile; Einrückung bleibt maßvoll.

## Beispiel — Paradevorlage

Asset Deal in kleinem Umfang im Insolvenzverfahren, mit ausführlichen Hinweisen in der README:

- [`asset-deal-klein-im-insolvenzverfahren/`](insolvenzrecht/asset-deal-klein-im-insolvenzverfahren/)

## Eval-Harness

Die Vorlagen werden automatisiert auf Vollständigkeit, Layout-Konformität,
Sprach- und Quellenhygiene geprüft. Aktueller Stand: 981 validierte
Hauptvorlagen, 113 gerichtsleitende Sondervorlagen und All-Pass 981/981
im Eval-Harness (siehe [EVAL_RESULTS.md](EVAL_RESULTS.md)). Der
Testakten-Korpus unter [`tests/testakten/`](tests/testakten/) stellt sicher,
dass keine dokumentierte Checkart nur auf dem Papier existiert und kein
Themenordner unbemerkt aus der Evaluation fällt.

Lokal nachvollziehen:

```
python3 scripts/check-all.py
```

Einzelchecks, wenn ein Fehler eingegrenzt werden soll:

```
python3 scripts/validate-vorlagen.py
python3 scripts/check-kategorien-index.py
python3 scripts/check-gerichtsleitend.py
python3 scripts/check-umlauthygiene.py
python3 scripts/check-rechtsprechungshygiene.py
python3 scripts/build-md-zips.py
python3 scripts/check-md-zip-integrity.py
python3 scripts/check-odt-integrity.py
python3 scripts/check-odt-spaltenlayout.py
python3 scripts/check-gliederung.py
python3 scripts/run-eval.py --report
# optional mit sämtlichen PASS-Zeilen:
python3 scripts/run-eval.py --verbose
```

Für Modellvergleiche, LLM-Judges und das Schema der `rubric.yaml` siehe
[CLAUDE](CLAUDE.md), [kautelarstandard.md](references/kautelarstandard.md),
[gegenstandsindividualisierung.md](references/gegenstandsindividualisierung.md),
[zitierweise.md](references/zitierweise.md),
[Prüfquellen.md](references/pruefquellen.md),
[Rechtsprechungsaudit 2026](references/rechtsprechungsaudit-2026.md),
[Rechtsprechungsradar amtliche Prüfanker.md](references/rechtsprechungsradar-amtliche-pruefanker.md)
und [Leitentscheidungen anker.md](references/leitentscheidungen-anker.md).

## Lizenz

Diese Sammlung ist unter zwei freien Lizenzen wahlweise verfügbar. Nutzer können frei wählen, unter welcher der beiden Lizenzen sie eine Vorlage übernehmen, weiterbearbeiten und verbreiten wollen:

- Apache-2.0 — siehe [LICENSE-APACHE](LICENSE-APACHE)
- MIT — siehe [LICENSE-MIT](LICENSE-MIT)

## Prüfmaßstab für die Mandatsarbeit

Die Vorlagen dienen als Ausgangspunkt für Entwürfe. Der [Prüflauf](scripts/run-eval.py) bewertet formale und inhaltliche Merkmale anhand der Prüfkriterien jeder Vorlage. Im Mandat prüft die bearbeitende Person, ob der Sachverhalt, die Rechtslage und die gewählten Klauseln zusammenpassen. Sie dokumentiert Form, Vollzug, Beweisfragen, Anlagen und gegebenenfalls den Vorrang einer Sprachfassung in der Akte. Die [Quellenübersicht](references/pruefquellen.md) führt zu den Fundstellen für die Prüfung von Rechtsprechungsankern.

## Hinweise nach Berufs-, Straf- und Datenschutzrecht

Wer als Berufsträger Mandatsunterlagen in eine Vorlage übernimmt oder eine ausgefüllte Vorlage in einer KI-Umgebung verarbeitet, beachtet insbesondere:

- § 43a Abs. 2 BRAO / § 2 BORA — Verschwiegenheitspflicht: Personenbezogene und mandatsbezogene Inhalte vor Verarbeitung anonymisieren oder verschlüsseln.
- § 203 Abs. 1 Nr. 3 StGB — Strafbarkeit der Offenbarung fremder Geheimnisse: Drittdienste nur einsetzen, wenn die Voraussetzungen des § 203 Abs. 3 und 4 StGB (mitwirkende Personen, Verschwiegenheitsverpflichtung) gewahrt sind.
- DSGVO Art. 5, 6, 28 — Rechtsgrundlage und Auftragsverarbeitung: Bei Einsatz eines KI-Dienstes Auftragsverarbeitungsvertrag prüfen, Datenkategorien und Löschkonzept dokumentieren.

Die jeweiligen Vorlagen verweisen im Kurz-Hinweis auf die ausführlichen README-Hinweise.
