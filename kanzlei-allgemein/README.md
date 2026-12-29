# Kanzlei-Allgemein-Plugin

<!-- BEGIN skill-einstieg -->
**Hauptskill** · [Kanzleivorgang vom Eingang bis zur kontrollierten Erledigung führen (Markdown)](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/kommandocenter/SKILL.md) · [Einzelaufgabe wählen](../skills-index/kanzlei-allgemein.md#skills-in-diesem-plugin) · [Testakten](#zugeordnete-testakten)
<!-- END skill-einstieg -->

<!-- BEGIN direkt-loslegen (autogen) -->
## Was ist das hier?

Kanzlei-Allgemein-Plugin (fusioniert mit Cowork): edles Kommandocenter Mandatsannahme/GwG Klage/Replik Vertrag Rechtsprechung Handelsregister beA-Journal Rechnung UStVA Fristenbuch Timesheet RVG Versand-Vor-Check Posteingang Mandantenakte Mahnwesen Tagesbrief Geburtstage Weihnachtskarten.

Zur Installation laden Sie das Einzel-ZIP herunter. Ohne Installation genügt zum Einstieg einer der beiden eigenständigen Markdown-Prompts: Schnellstart für den Kernvorgang, Werkstatt für die ausführliche Bearbeitung. Die Prompts ersetzen nicht sämtliche Spezialskills und Hilfsdateien des Plugins.

## Welche Datei wofür? / Which file should I use?

| Bestandteil | Deutsch | English | Wo? / Where? |
| --- | --- | --- | --- |
| Plugin-ZIP | Installiert das vollständige Plugin mit Skills, Referenzen und Hilfsdateien. | Installs the complete plugin with its skills, references and supporting files. | [`kanzlei-allgemein.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/kanzlei-allgemein.zip) |
| Skills | Arbeitsabläufe für einzelne Aufgaben. Wähle bei einem klaren Auftrag den passenden Skill ausdrücklich; die automatische Auswahl ist nicht garantiert. Einzeldownloads enthalten nur die jeweilige Markdown-Datei. | Focused task workflows. Select a known skill explicitly; automatic selection is not guaranteed. An individual download contains only that Markdown file. | [Skill-Liste öffnen / Open skill list](../skills-index/kanzlei-allgemein.md) |
| Werkstatt-Prompt | Ausführliche eigenständige Markdown-Datei für komplexe oder mehrstufige Vorgänge. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Detailed standalone Markdown file for complex or multi-step matters. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/kanzlei-allgemein-werkstatt.md) |
| Schnellstart / Mini-Prompt | Kompakte eigenständige Markdown-Datei für einen schnellen ersten Arbeitsstand. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Compact standalone Markdown file for a fast first work product. It is not a skill and is not included in the plugin ZIP. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/kanzlei-allgemein-schnellstart.md) |
| Testakten | Separate Übungsunterlagen in PDF- und Originalformaten; sie werden nicht mit dem Plugin installiert. | Separate practice files in PDF and original formats; they are not installed with the plugin. | [Testakten-Übersicht / Test-file index](../testakten/README.md) |

Links mit „MD herunterladen / Download MD“ starten einen Dateidownload. Navigationslinks zu README- und Übersichtsseiten bleiben dagegen als GitHub-Seiten geöffnet.

Links labelled “MD herunterladen / Download MD” start a file download. Navigation links to README and index pages remain normal GitHub pages.

Die Skill-Liste bildet den Quellbestand ab. Im installierten Paket werden umfangreiche Spezialserien teilweise über einen Fachrouter bei Bedarf geladen und erscheinen dann nicht als eigene auswählbare Skills. Beim manuellen Einsatz eines einzelnen Skills müssen zusätzlich benötigte Referenzen oder Werkzeuge verfügbar sein.

The skill index lists the source collection. In the installed package, some specialist series are accessed through a topic router rather than separate menu entries. A standalone skill may need additional reference files or tools. Choose one entry point, then add only what the matter requires.

Direktnavigation: [30-Sekunden-Start](#in-30-sekunden-starten) · [Startseite](../README.md) · [Plugin-Katalog](../README.md#was-ist-drin) · [Skill-Gesamtübersicht](../SKILLS.md) · [Skills dieses Plugins](../skills-index/kanzlei-allgemein.md) · [Plugin-Dateien](.) · [Download-Index](../ASSET_INDEX.md) · [Installation](../INSTALLATION_EINFACH.md) · [Testakten](../testakten/README.md)

## In 30 Sekunden starten

Nennen Sie Ihr Ziel und geben Sie die passenden Unterlagen in einer dafür freigegebenen Umgebung hinzu. Bei installiertem Plugin führt der Hauptskill durch den gesamten Vorgang. Für eine einzelne Aufgabe wählen Sie den [passenden Skill](../skills-index/kanzlei-allgemein.md).

Ohne Installation genügt eine Datei aus der Downloadtabelle. Der Schnellstart eignet sich für einen ersten Entwurf, die Werkstatt für mehrere zusammenhängende Fragen.

**Arbeitsauftrag für Kanzlei-Allgemein-Plugin**

> Lies zuerst die Unterlagen zu meinem Auftrag. Was ist belegt, was ist dringend und welche Information könnte das Ergebnis ändern? Frage nur danach. Arbeite die gesicherten Teile gleich aus und nenne die Belegstellen. Ergänze spätere Antworten im selben Entwurf.

**Beispiel für ein konkretes Ziel**

> Prüfe, ob diese beA-Versandmappe organisatorisch abgeschlossen werden kann.

## Downloads

| Was | Format | Direkt-Download |
| --- | --- | --- |
| Plugin als Komplett-ZIP (Hauptweg) | ZIP | [`kanzlei-allgemein.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/paketpflege-20261122-v445.36.9/kanzlei-allgemein.zip) |
| Kompakter Prompt (Schnellstart) | Markdown | [`kanzlei-allgemein-schnellstart.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/kanzlei-allgemein-schnellstart.md) |
| Großer Prompt (Werkstatt) | Markdown | [`kanzlei-allgemein-werkstatt.md`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/kanzlei-allgemein-werkstatt.md) |
| Zugeordnete Testakten | PDF / ZIP | [4 zugeordnete Akten](#zugeordnete-testakten) mit Gesamt-PDF, Originaldateien und Einzel-PDFs |

> Das Sammelpaket [`alle-plugins-megazip.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/alle-plugins-megazip.zip) enthält die Plugins der ausgewiesenen Ausgabe. Die Einzelpakete finden Sie im [Download-Index](../ASSET_INDEX.md). Werkstatt und Schnellstart stehen als Markdown bereit.

## Zugeordnete Testakten

Jede Akte ist getrennt als lesbares Gesamt-PDF, ZIP mit Originaldateien und ZIP mit einzelnen PDFs erreichbar.

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Akte | Gesamt-PDF | Originaldateien | Einzel-PDFs |
| --- | --- | --- | --- |
| [Akte Kanzlei-Allgemein-Plugin](../testakten/kanzlei-allgemein-alltag/README.md) | [Gesamt-PDF](../testakten/kanzlei-allgemein-alltag/gesamt-pdf/kanzlei-allgemein-alltag_gesamt.pdf) | [`testakte-kanzlei-allgemein-alltag.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-kanzlei-allgemein-alltag.zip) | [`testakte-kanzlei-allgemein-alltag-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/akten-v445.35.3/testakte-kanzlei-allgemein-alltag-einzelpdfs.zip) |
| [Falkenried & Partner mbB — Managementakte Q2/2026](../testakten/kanzlei-management-falkenried-partnerkreis-q2-2026/README.md) | [Gesamt-PDF](../testakten/kanzlei-management-falkenried-partnerkreis-q2-2026/gesamt-pdf/kanzlei-management-falkenried-partnerkreis-q2-2026_gesamt.pdf) | [`testakte-kanzlei-management-falkenried-partnerkreis-q2-2026.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-kanzlei-management-falkenried-partnerkreis-q2-2026.zip) | [`testakte-kanzlei-management-falkenried-partnerkreis-q2-2026-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/akten-v445.35.3/testakte-kanzlei-management-falkenried-partnerkreis-q2-2026-einzelpdfs.zip) |
| [Sieglinger gegen Burgwald Energietechnik GmbH](../testakten/sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger/README.md) | [Gesamt-PDF](../testakten/sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger/gesamt-pdf/sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger_gesamt.pdf) | [`testakte-sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-sammlung-v1.0.0/testakte-sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger.zip) | [`testakte-sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/akten-v445.35.3/testakte-sachverstaendigengutachten-ki-vorwurf-lg-regensburg-sieglinger-einzelpdfs.zip) |
| [Klingenhain Musikschule / DRV-Statusprüfung](../testakten/statusfeststellung-drv-musikschule-gf-freelancer-klingenhain/README.md) | [Gesamt-PDF](../testakten/statusfeststellung-drv-musikschule-gf-freelancer-klingenhain/gesamt-pdf/statusfeststellung-drv-musikschule-gf-freelancer-klingenhain_gesamt.pdf) | [`testakte-statusfeststellung-drv-musikschule-gf-freelancer-klingenhain.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/grundakten-pflegerecht-v1.0.0/testakte-statusfeststellung-drv-musikschule-gf-freelancer-klingenhain.zip) | [`testakte-statusfeststellung-drv-musikschule-gf-freelancer-klingenhain-einzelpdfs.zip`](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/akten-v445.35.3/testakte-statusfeststellung-drv-musikschule-gf-freelancer-klingenhain-einzelpdfs.zip) |

[Alle Testakten und Fachzuordnungen](../testakten/README.md)
<!-- END direkt-loslegen (autogen) -->

Wenn du das hier öffnest, willst du deinen Fall strukturieren, die einschlägigen Normen prüfen und ein verwertbares Arbeitsprodukt erhalten.
Technischer Plugin-Name: `kanzlei-allgemein`.

Eigenständiges großes Kanzlei-Plugin für den gesamten Arbeitszyklus einer Kanzlei. **Mit v11.0.0 wurden die Skills des früheren `kanzlei-cowork`-Plugins vollständig in `kanzlei-allgemein` integriert** — Fristenbuch, Timesheet, RVG-Rechnung, Versand-Vor-Check, beA-Versand-Prüfung, Posteingang/Postausgang, Mandantenakte, Aktenbestandspflege, Honorar-Mahnwesen, Mandantenbriefe, Geburtstage, Weihnachtskarten und Sekretariats-Tagesbrief.

Das Plugin deckt: edles Cowork-Kommandocenter, Nachtblau/Silber/Orange-Look, Eingang, Intake, freundliche Menüführung, Mandatsannahme, Geldwäscheprüfung, KYC, PEP-Check, Kontoblatt, Schreib-Canvas, Klage- und Replik-Turbo, Vertragsentwurf, Rechtsprechungsrecherche, Handelsregisterabruf, Qualitätsgate, Konfliktcheck, Aktenanlage, Fristen, Action-Items, beA-Nachrichtenjournal, elektronisches Empfangsbekenntnis, Kanzleikalender, HR, Urlaub, Krankheit, Payroll-Vorbereitung, granulare Zeiterfassung mit Narrative, Mandatsvereinbarung, Honorar, GoBD-nahe Rechnungsvorbereitung, Geschäftskonto, offene Posten, Zahlungseingangs-Matching, E-Rechnung, XRechnung, ZUGFeRD, UStVA-Vorbereitung, Simulation, Output und Versandkontrolle.

Es ist **nicht** auf Großkanzleien beschränkt. Der Name meint den großen Kanzlei-Workflow: vom ersten Eingang bis zum versandfertigen Ergebnis.

### Cowork am Montagmorgen

Öffnen Sie in Cowork zunächst nur `Grundakte/`. Erstellen Sie für Hannover eine Fristenliste und getrennte Aufträge für die drei Konflikte. Ergänzen Sie Ihre Einschätzung mit den `Nachreichungen/` und passen Sie die Schreiben aus `Vorlagen/` an. Mit Münster und Kassel können Sie denselben Ablauf aus Sicht der Versicherten erproben.

> Diese Testakte wurde mit KI generiert und ist ein Experiment. Benutzung auf eigene Verantwortung und eigene Gefahr.
>
> This test case file was generated with AI and is an experiment. Use at your own responsibility and risk.

| Fall | Auftrag | Download |
| --- | --- | --- |
| [Hannover – Pflegedienst Sonnenschein](../testakten/anwaltschaft-cowork-pflegedienst-sonnenschein-hannover/) | Trennen Sie die Anhörung zur Vergütungskürzung und die Corona-Aufrechnung vom Schichtkonflikt und vom Haftpflichtfall. Sichern Sie zuerst die Fristen. | [Gesamt-PDF](../testakten/anwaltschaft-cowork-pflegedienst-sonnenschein-hannover/gesamt-pdf/anwaltschaft-cowork-pflegedienst-sonnenschein-hannover_gesamt.pdf) · [Akten-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/pflegerecht-lebensakten-v1.1.0/testakte-anwaltschaft-cowork-pflegedienst-sonnenschein-hannover.zip) · [Einzel-PDF-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/pflegerecht-lebensakten-v1.1.0/testakte-anwaltschaft-cowork-pflegedienst-sonnenschein-hannover-einzelpdfs.zip) |
| [Münster – Heimkosten und Ersatzpflege](../testakten/sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster/) | Prüfen Sie Einzugstag, Leistungszuschlag, Zusatzentgelt und Ersatzpflegebudget. Klären Sie anhand der Nachreichungen, wann die häusliche Pflege endete. | [Gesamt-PDF](../testakten/sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster/gesamt-pdf/sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster_gesamt.pdf) · [Akten-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/pflegerecht-lebensakten-v1.1.0/testakte-sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster.zip) · [Einzel-PDF-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/pflegerecht-lebensakten-v1.1.0/testakte-sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster-einzelpdfs.zip) |
| [Kassel – Pflegegrad und Badumbau](../testakten/sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel/) | Rechnen Sie die Entscheidungsfrist nach. Ordnen Sie die Hilfen bei Diabetes den Begutachtungsmodulen zu und prüfen Sie Badumbau, Vermieterzustimmung und Beitragsabschlag. | [Gesamt-PDF](../testakten/sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel/gesamt-pdf/sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel_gesamt.pdf) · [Akten-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/pflegerecht-lebensakten-v1.1.0/testakte-sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel.zip) · [Einzel-PDF-ZIP](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/download/pflegerecht-lebensakten-v1.1.0/testakte-sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel-einzelpdfs.zip) |

## Installation

1. ZIP herunterladen.
2. Plugin-Umgebung öffnen.
3. **Customize → Plugins** bzw. **Personal plugins** öffnen.
4. **Upload plugin** wählen und `kanzlei-allgemein.zip` hochladen.
5. In einer neuen Unterhaltung mit einem typischen Auftrag starten, etwa: "Starte das volle Kanzlei-Workflow-Plugin für diese neue Nachricht."

Wichtig: Nicht das komplette Repository-ZIP hochladen. Das Upload-ZIP muss direkt `.claude-plugin/plugin.json`, `skills/` und `assets/` im ZIP-Root enthalten; `references/` ist optional, falls ein Plugin Referenzen mitliefert.

## Was das Plugin abbildet

| Phase | Skill | Zweck |
| --- | --- | --- |
| Kommandocenter | `kanzlei-allgemein-kommandocenter` | Ein-Satz-Schnellstart, Workflow-Routing, Freigabeampel, nächste beste Aktion und nur die nötigsten Rückfragen |
| Look and Feel | `kanzlei-allgemein-look-and-feel` | Cowork-taugliches Designsystem mit Statuskarten, Dashboard, Freigabeampel und Nachtblau/Silber/Orange-Tonwelt |
| Kanzleiprofil | `kanzlei-allgemein-kaltstart` | Kanzleikonventionen, Aktenzeichen, Kanäle, Fristenlogik, Honorarstandard, Versandregeln |
| Freundlicher Copilot | `kanzlei-allgemein-freundlicher-copilot` | Verzeihende Menüführung, kurze Hinweise, Nachziehmodus, Substanzcheck für junge Anwälte |
| Integrationen | `kanzlei-allgemein-integrationen-simulation` | Word, Outlook, beA, Fax, Messenger, DMS, Fristenkalender, Buchhaltung prüfen, anschließen oder simulieren |
| Mandatsannahme/GwG | `kanzlei-allgemein-mandatsannahme-gwg` | Mandatsannahme, KYC, Kataloggeschäft, Identifizierung, wirtschaftlich Berechtigte, PEP, Verdachtsfall, Kontoblatt, Mandatsvereinbarung und BRAK-nahe Dokumentation |
| Schreib-Canvas | `kanzlei-allgemein-schreibcanvas` | Padlet-ähnliches Arbeitsbrett für Entwürfe, Tatsachen, Beweise, Anlagen, Fristen, Versand und Rechnung |
| Qualitätsgate | `kanzlei-allgemein-qualitaetsgate-hardening` | Schnellcheck, Normal- und Profi-Prüfung für Substanz, Beweise, Anlagen, Fristen, Versand, Vertrag und Rechnung |
| Schriftsatz-Turbo | `kanzlei-allgemein-schriftsatz-turbo` | Klage, Replik, Antrag oder Schriftsatzantwort samt Antrag, Sachverhalt, Beweisen, Anlagen und beA-Versand vorbereiten |
| Rechtsprechung | `kanzlei-allgemein-rechtsprechungsrecherche` | Amtliche Bundes- und Länderdatenbanken, OpenJur/dejure-Ergänzung, Fundstellenregister, Verwertungsnotiz und Akten-/Online-Ablage |
| Vertragsentwurf | `kanzlei-allgemein-vertragsentwurf` | Vertragsentwürfe aus Mandantenangaben, Term Sheet oder Vorlage mit Klauselstruktur, Risiken und Registercheck |
| Handelsregister | `kanzlei-allgemein-handelsregisterabruf` | Handelsregisterabruf über offizielle Registerquellen für Partei, Vertretung, Vertrag, Klage und Anlagenprotokoll |
| Eingang | `kanzlei-allgemein-intake` | Brief, Fax, beA, E-Mail, SMS, iMessage, WhatsApp, Telegram, Teams, Screenshot und sonstige Eingänge strukturieren |
| beA-Journal | `kanzlei-allgemein-bea-journal` | Nachrichtenjournal einsehen, Screenshot sichern, eingegangene und versandte beA-Nachrichten als ZIP archivieren, entpacken, EB-Workflow anbieten |
| Akte | `kanzlei-allgemein-akte` | Mandat anlegen, Konfliktcheck, Datenschutz, GwG, Mandatsumfang, Aktenstruktur |
| Aktenzeichen | `kanzlei-allgemein-aktenzeichen` | Eigene Aktenzeichen mit Gericht, Behörde, Gegner, Versicherung und Mandant verknüpfen |
| Fristen | `kanzlei-allgemein-fristen-monitor` | Fristen, Vorfristen, Action-Items und Wiedervorlagen aus Akteninhalt ableiten |
| Kanzleikalender | `kanzlei-allgemein-kanzleikalender` | Termine, Fristen, beA, Postlauf, Urlaub, Krankheit, Payroll, UStVA und Jour fixe zusammenführen |
| HR | `kanzlei-allgemein-hr-personal` | Mitarbeiterstamm, Arbeitsverträge, Onboarding, Offboarding, Rollen, Bonus, Gratifikation und interne Abstimmung |
| Abwesenheiten | `kanzlei-allgemein-abwesenheiten-urlaub` | Urlaub, Krankmeldungen, Fehlzeiten, Resturlaub, Vertretung und Kalenderkonflikte verwalten |
| Lohn/SV | `kanzlei-allgemein-lohn-sv` | Lohnabrechnung, Sozialversicherung, ELStAM, Lohnsteuer, Minijobs, Bonus und Gratifikation für Fachsysteme vorbereiten |
| Tagespost | `kanzlei-allgemein-postlauf` | Täglicher 11-Uhr-Postlauf mit Eingang, Fristen, Aufgaben, Versandbedarf |
| Zeit | `kanzlei-allgemein-zeitnarrative` | Stündliche Zeiterinnerung, Narrative und Aktenzuordnung |
| Mandatsvereinbarung | `kanzlei-allgemein-mandatsvereinbarung` | Mandatsvereinbarung, Haftungsbegrenzung, Honorarvereinbarung, Vollmacht |
| Output | `kanzlei-allgemein-output-versand` | Schriftsatz, Brief, E-Mail, Messenger, Fax, beA, Versandkontrolle |
| Rechnung | `kanzlei-allgemein-rechnung` | Rechnungsvorbereitung nach RVG oder Honorarvereinbarung, Auslagen, Timesheet, GoBD-Protokoll |
| Buchhaltung/Konten | `kanzlei-allgemein-buchhaltung-konten` | Geschäftskonto, offene Posten, Zahlungseingänge, Rechnungsalter, Bankmatching, Klärfälle, Mahnwesen und DATEV-ähnliche Übergabe |
| E-Rechnung | `kanzlei-allgemein-erechnung` | XRechnung als strukturiertes XML, ZUGFeRD als PDF/A-3 mit eingebettetem XML, Validierung und Archivierung |
| UStVA | `kanzlei-allgemein-ustva-buchhaltung` | Ausgangsrechnungen, Eingangsrechnungen, Betriebsausgaben, Vorsteuer, UStVA-Vorbereitung und ELSTER-Übergabe |
| UStVA-Simulation | `kanzlei-allgemein-ustva-simulation` | ELSTER-Ausfall oder fehlender Anschluss: Simulation, manueller Eingabebogen, XML-Upload-Prüfung oder Steuerberater-Paket |
| Simulation | `kanzlei-allgemein-kanzleitag-simulation` | Acht-Stunden-Kanzleitag beschleunigt oder in Echtzeit mit simulierten Integrationen durchspielen |
| Automationen | `kanzlei-allgemein-automationen` | Vorschläge für stündliche Zeiterinnerung, tägliche Postrunde und Ordner-Monitoring |

## Cowork-/Sekretariats-Skills (fusioniert aus `kanzlei-cowork`)

| Skill | Zweck |
| --- | --- |
| `aktenbestand-pflege` | Laufende Pflege des Aktenbestands — Aktualisierung Status (laufend/ruhend/abgeschlossen), Mandatsende mit Schlussrechnung, Archivierung nach Aufbewahrungspflicht |
| `bea-versand-pruefen` | Prüft den beA-Versand nach §§ 130a ZPO; 32d StPO; 65d SGG; 55a VwGO; 52d FGO sowie § 31a BRAO; sicherer Übermittlungsweg, qeS-Optionen, EB-Logik |
| `fristenbuch-fuehren` | Zentrales Fristenbuch mit Haupt- und Vorfristen, Berechnung nach ZPO/StPO/SGG/FGO/VwGO/FamFG/AO/BGB; Vier-Tages-Fiktion PostModG seit 1.1.2025 |
| `geburtstage-feiertage` | Mandanten- und Geschäftspartner-Geburtstagsverteiler, Firmenjubiläen, formell-warme Glückwunsch-Vorlagen |
| `kanzlei-cowork-kaltstart-interview` | Kaltstart-Interview für das Cowork-Profil der Kanzlei (Profil, Rechtsgebiete, Sekretariat, Aktenstruktur, beA-Profil, Versandregeln) |
| `mahnwesen-honorar` | Mahnwesen Honorarforderungen — Stufen Zahlungserinnerung, erste/zweite/dritte Mahnung nach § 286 BGB, Klagedrohung |
| `mandantenakte-anlegen` | Mandantenakte nach Kanzleikonvention — Stammdaten, Vollmacht, Mandatsumfang, Konflikt § 43a IV BRAO/§ 3 BORA, Art. 13 DSGVO, GwG-Identifizierung |
| `mandantenbrief-vorlagen` | Standardvorlagen Mandantenbrief — Anrede, Bezug, Sachstand, Empfehlung, nächste Schritte, Frist, Kostenhinweis, Berufsbezeichnung |
| `posteingang-ausgang` | Postein- und Postausgangsbuch — Empfangstag (Fristbeginn), Absender, Akte, Aktion; Versandbuch mit beA/Brief/Fax/E-Mail |
| `rechnungserstellung-rvg` | Honorarrechnungen nach RVG (Anlage 1 VV RVG, Anlage 2 Gebührentabelle) oder Honorarvereinbarung; Pflichtangaben § 10 RVG |
| `sekretariats-tagesbrief` | Tagesbrief mit Fristen heute und nächste Woche, Vorfristen, Posteingang Vortag, Wiedervorlagen, Termine, beA-Eingang |
| `timesheet-aktenzeitung` | Zeiterfassung pro Mandat (Aktenzeitung) in 6-Minuten-Blöcken, Abrechenbarkeit, Honorarsatz, Reports |
| `versand-vor-check` | Pflicht-Pre-Check vor Versand — Dokumentidentität, Unterschrift, Adressat, Anlagen, Versandweg, qeS bei beA |
| `weihnachtskarten` | Weihnachtskartenverteiler — postalisch oder digital, formell-zurückhaltend bis persönlich, Drucklisten |

## Sicherheitsleitplanken

Dieses Plugin ist eine Experimentier- und Arbeitsstruktur. Es ersetzt keine Kanzleisoftware, keinen Fristenkalender und keine anwaltliche Letztprüfung.

Besonders wichtig:

- **beA-Versand nur nach ausdrücklicher Einzelbestätigung.**
- **Bei beA-Connect Nachrichtenjournal einsehen, Screenshot sichern, jede eingegangene und versandte Nachricht als ZIP herunterladen oder exportieren, entpacken und ablegen.**
- Ein elektronisches Empfangsbekenntnis im Rahmen des Auftrags intern vorbereiten; Abgabe nur nach ausdrücklicher Freigabe. Vorbereitung, tatsächliche Übermittlung und bestätigter Zugang bleiben getrennt.
- **Software-Token, PIN, Zertifikatsdateien und Passwörter nicht in Chat, Skill, Markdown, Log oder Akte speichern.**
- Wenn ein Nutzer trotzdem einen PIN oder Token im Chat nennt: nicht wiederholen, nicht protokollieren, Löschung oder Austausch empfehlen.
- Versand über beA, Fax, Messenger oder E-Mail immer mit Versandprotokoll und Verantwortlichem dokumentieren.
- Fristen nie nur vom Modell führen lassen. Das Plugin erzeugt Prüf- und Vorschlagslisten, die in einen berufsrechtlich geeigneten Fristenkalender übertragen und kontrolliert werden müssen.
- Mandatsannahme nie nur "gefühlt" durchführen. Konfliktcheck, GwG-Anwendbarkeit, Identifizierung, wirtschaftlich Berechtigte, PEP-/Hochrisiko-Prüfung, Honorar, Kontoblatt und Annahmeentscheidung müssen dokumentiert werden.
- Ausweiskopien, Registerauszüge, Transparenzregisterdaten und GwG-Vermerke nur geschützt ablegen. Keine Ausweisnummern, sensiblen Dokumente oder Verdachtsdetails unnötig in Chat, Logs oder ungeschützte Markdown-Dateien kopieren.
- Verdachtsmeldungen, goAML, Unstimmigkeitsmeldungen und Mandatsablehnungen werden nur vorbereitet und zur Berufsträger-Freigabe vorgelegt, nicht automatisch ausgelöst.
- Rechnungen nie automatisch finalisieren, versenden oder buchen. Das Plugin erzeugt Rechnungsdatenblatt, GoBD-Protokoll und E-Rechnungsdatenblatt; Freigabe, technische Validierung und Buchung bleiben beim Nutzer oder Fachsystem.
- Geschäftskonto und Buchhaltung nur nach Freigabe anbinden oder simulieren. Keine Bankzugangsdaten, TANs, PINs oder API-Secrets im Chat speichern. Zahlungsaufträge, endgültige Buchungen und DATEV-Übertragungen nicht still ausführen.
- XRechnung wird als strukturiertes XML behandelt. ZUGFeRD wird als PDF/A-3-Hybrid mit eingebettetem XML behandelt; PDF und XML müssen konsistent sein.
- UStVA wird nur vorbereitet oder simuliert. Elektronische Übermittlung, Steuerberatung, Buchung und Fristenkontrolle bleiben bei Nutzer, Steuerkanzlei oder Fachsystem.
- Für ELSTER gilt: Ein frei erzeugtes PDF oder Markdown-Dokument ist keine echte UStVA-Abgabe. Ein Eingabebogen kann bei manueller Online-Erfassung helfen; XML-Upload nur mit passendem, validiertem ELSTER/ERiC-Datensatz oder Fachsoftware.
- HR, Urlaub, Krankheit und Payroll enthalten sensible Beschäftigtendaten. Diagnosen nicht erfassen, Lohn- und SV-Meldungen nicht still übermitteln, Fachsystem- oder Steuerkanzlei-Übergabe klar markieren.
- Kanzleikalender ist ein Koordinationswerkzeug. Verbindliche Fristenkontrolle, Lohnabrechnung und Steueranmeldungen bleiben in den zuständigen Fachsystemen.
- Klage, Replik, Vertrag und Handelsregisterabruf laufen durch ein Qualitätsgate. Das Plugin darf Entwürfe beschleunigen, aber nicht ohne Freigabe versenden oder als gerichtsfertig garantieren.
- Rechtsprechungsrecherche bevorzugt amtliche Volltexte der Bundesgerichte und Länder. OpenJur und dejure.org sind Ergänzungsquellen; jede Fundstelle braucht Quelle, URL, Abrufdatum, Aktenzeichen/ECLI, Rn./Seite und Aktualitätscheck.
- Handelsregisterdaten aus offiziellen Quellen abrufen und mit Quelle, Zeitstempel und Dokumentart protokollieren.
- Wenn Word, Outlook, beA, Fax, Messenger, DMS, Fristenkalender oder Buchhaltung nicht angeschlossen sind, fragt das Plugin, ob angeschlossen oder simuliert werden soll.
- Der freundliche Copilot darf Hinweise geben, soll aber nicht nerven: kurz, konkret, verzeihend und mit Nachziehmodus.
- Mandatsgeheimnis, § 203 StGB, § 43e BRAO, DSGVO, BORA, Aufbewahrungspflichten und Beschlagnahmeschutz bleiben beim Nutzer.

## Vorschau: Startbild

```text
Kanzlei-Allgemein-Plugin gestartet

| Akte | Ampel | Frist | Nächste Aktion |
| --- | --- | --- | --- |
| offen | GELB | offen | Eingang einordnen und Workflow wählen |

Tonwelt: Nachtblau für Aktenarbeit, Silber für Ablage, Orange für Entscheidungen.

1. Kommandocenter: Ziel erkennen, Ampel setzen, nächste drei Schritte
2. Workflow starten: Mandatsannahme, Post, Klage, Replik, Vertrag, Rechnung oder Simulation
3. Freigabegrenzen zeigen: nicht versenden, nicht annehmen, nicht buchen, nicht melden
```

## Ordner und Vorlagen

Das Plugin bringt Markdown-Vorlagen mit:

- `assets/templates/mandatsblatt-vorlage.md`
- `assets/templates/cowork-designsystem.md`
- `assets/templates/cowork-dashboard.md`
- `assets/templates/cowork-statuskarte.md`
- `assets/templates/cowork-freigabekarte.md`
- `assets/templates/workflow-kommandocenter.md`
- `assets/templates/workflow-schnellstartkarte.md`
- `assets/templates/workflow-freigabeampel.md`
- `assets/templates/workflow-naechste-beste-aktion.md`
- `assets/templates/mandatsannahme-gwg-start.md`
- `assets/templates/gwg-anwendbarkeit-kataloggeschaeft.md`
- `assets/templates/gwg-identifizierung-und-dokumente.md`
- `assets/templates/gwg-risikobewertung-mandat.md`
- `assets/templates/gwg-pep-sanktionen-transparenzregister.md`
- `assets/templates/gwg-verdachtsfall-entscheidungsvermerk.md`
- `assets/templates/mandatskontoblatt.md`
- `assets/templates/mandatsvereinbarung-ki-datenschutz-hinweis.md`
- `assets/templates/freundlicher-copilot-hinweise.md`
- `assets/templates/schreibcanvas.md`
- `assets/templates/qualitaetsgate-checkliste.md`
- `assets/templates/schriftsatz-turbo-geruest.md`
- `assets/templates/klage-replik-pruefmatrix.md`
- `assets/templates/anlagenverzeichnis-schriftsatz.md`
- `assets/templates/rechtsprechungsrecherche-suchplan.md`
- `assets/templates/rechtsprechungsfundstellen-register.md`
- `assets/templates/rechtsprechungsablage-protokoll.md`
- `assets/templates/rechtsprechungsmonitor.md`
- `assets/templates/vertragsentwurf-playbook.md`
- `assets/templates/vertragsrisiken-matrix.md`
- `assets/templates/handelsregisterabruf-protokoll.md`
- `assets/templates/integrationsstatus-und-simulation.md`
- `assets/templates/kanzleitag-simulation.md`
- `assets/templates/bea-nachrichtenjournal.md`
- `assets/templates/fristen-und-action-register.md`
- `assets/templates/zeit-narrative-ledger.md`
- `assets/templates/rechnungsdatenblatt.md`
- `assets/templates/erechnung-datenblatt.md`
- `assets/templates/gobd-rechnungsprotokoll.md`
- `assets/templates/buchhaltung-kontoauszug.md`
- `assets/templates/offene-posten-debitoren.md`
- `assets/templates/zahlungseingang-matching.md`
- `assets/templates/mahn-und-klaerfallregister.md`
- `assets/templates/datev-uebergabe-simulation.md`
- `assets/templates/eingangsrechnungen-register.md`
- `assets/templates/ustva-vorbereitungsblatt.md`
- `assets/templates/ustva-elster-simulation.md`
- `assets/templates/ustva-elster-eingabebogen.md`
- `assets/templates/ustva-xml-upload-pruefung.md`
- `assets/templates/ustva-steuerberater-paket.md`
- `assets/templates/personalstammblatt.md`
- `assets/templates/hr-onboarding-offboarding.md`
- `assets/templates/lohnabrechnung-vorbereitung.md`
- `assets/templates/abwesenheiten-register.md`
- `assets/templates/kanzleikalender.md`
- `assets/templates/jour-fixe-protokoll.md`
- `assets/templates/postlauf-journal.md`
- `assets/templates/output-versandprotokoll.md`

Diese Dateien sind bewusst textbasiert, damit sie in jeder Umgebung lesbar sind. Wenn die Laufzeit echte Automationen, lokale Ordnerüberwachung oder Kalender-Connectoren unterstützt, nutzt der Skill diese nur nach ausdrücklicher Zustimmung.

## Empfohlene Begleitplugins

Das Plugin funktioniert allein. Für fachliche Ausarbeitung sind je nach Mandat zusätzlich hilfreich:

- `prozessrecht` für gerichtliche Schriftsätze und Fristenlogik.
- Verweise auf `kanzlei-cowork` führen zum gemeinsamen Paket `kanzlei-allgemein`.
- `zitierweise-deutsches-recht` und `methodenlehre-buergerliches-recht` für juristische Ausgabequalität.
- Rechtsgebietsplugins wie `arbeitsrecht`, `vertragsrecht`, `fachanwalt-sozialrecht`, `steuerrecht-anwalt-und-berater`, `insolvenzrecht`.

## Lizenz

Apache-2.0 OR MIT — Auswahl beim Empfänger.

## Quellen-Disclaimer

Das Plugin bildet Arbeitsabläufe und Sicherheitsgatter ab. Es ersetzt keine Fristenkontrolle durch Berufsträger, keine Kanzleisoftware und keine Prüfung der Zulässigkeit konkreter Kommunikation im Einzelfall.

<!-- BEGIN FACHMODULE-NAVIGATION -->

Das Plugin bietet **10 auswählbare Skills**. Die **52 vollständigen Fachmodule** und ihre Hilfsdateien stehen in der [Fachbibliothek](FACHMODULE.md). Wählen Sie den Arbeitsweg nach dem gewünschten Ergebnis; er führt zu den passenden Vertiefungen.

<!-- END FACHMODULE-NAVIGATION -->

<!-- BEGIN SKILLS-LOGIC (auto-generated) -->

## Orientierung nach Arbeitslogik

Diese Navigation ordnet die Skills nach typischen Arbeitsschritten. Ein Klick auf einen Skill lädt seine Markdown-Datei; die alphabetische Komplettliste bleibt darunter erhalten.

English: Skills are grouped by typical work phase. Clicking a skill downloads its Markdown file; the complete alphabetical list remains below.

| Arbeitsphase | Typische Skills |
| --- | --- |
| 1. Auftrag und bewährte Fachwerkzeuge | [`juristischer-argumentationskern`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/juristischer-argumentationskern/SKILL.md), [`kommandocenter`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/kommandocenter/SKILL.md), [`rechnungserstellung-rvg`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/rechnungserstellung-rvg/SKILL.md) |
| 2. Mandat eröffnen | [`mandat-eroeffnen-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/mandat-eroeffnen-bearbeiten/SKILL.md) |
| 3. Fristen und Zuständigkeit | [`fristen-und-zustaendigkeit-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/fristen-und-zustaendigkeit-bearbeiten/SKILL.md) |
| 4. Bearbeitung steuern | [`bearbeitung-steuern-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/bearbeitung-steuern-bearbeiten/SKILL.md) |
| 5. Versand und Nachweis | [`versand-und-nachweis-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/versand-und-nachweis-bearbeiten/SKILL.md) |
| 6. Mandat abschließen | [`mandat-abschliessen-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/mandat-abschliessen-bearbeiten/SKILL.md) |
| 7. Unterlagen und Quellen auswerten | [`unterlagen-und-quellen-auswerten-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/unterlagen-und-quellen-auswerten-bearbeiten/SKILL.md) |
| 8. Arbeitsprodukt ausarbeiten und kontrollieren | [`arbeitsprodukt-ausarbeiten-und-kontrollieren-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/arbeitsprodukt-ausarbeiten-und-kontrollieren-bearbeiten/SKILL.md) |

<!-- END SKILLS-LOGIC (auto-generated) -->

<!-- BEGIN SKILLS-OVERVIEW (auto-generated) -->

## Alle Skills im Überblick

Automatisch generierte Komplett-Liste aller 10 Skills in diesem Plugin. Jeder Skillname und der Downloadlink laden den unveränderten Inhalt der zugehörigen `SKILL.md` als Markdown-Datei. Der eindeutige Dateiname enthält Plugin und Skill; Beschreibungen stammen aus dem jeweiligen `description`-Feld.

English: Complete list of all 10 skills in this plugin. Both links in each row download the unchanged `SKILL.md` content as a Markdown file with a unique plugin-and-skill filename.

| Skill | Beschreibung | Markdown-Download |
| --- | --- | --- |
| [`arbeitsprodukt-ausarbeiten-und-kontrollieren-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/arbeitsprodukt-ausarbeiten-und-kontrollieren-bearbeiten/SKILL.md) | Allgemeine Kanzleiorganisation: Arbeitsprodukt ausarbeiten und kontrollieren: Den verlangten Text oder die Berechnung fertigstellen, Gegenposition, Quellenstatus und offene Punkte prüfen und die nächste Handlung erklären. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/arbeitsprodukt-ausarbeiten-und-kontrollieren-bearbeiten/SKILL.md) |
| [`bearbeitung-steuern-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/bearbeitung-steuern-bearbeiten/SKILL.md) | Allgemeine Kanzleiorganisation: Bearbeitung steuern: Arbeitsauftrag, Dokumentstand, Freigabe, Vieraugenkontrolle, Budget, offene Punkte und Mandantenentscheidung führen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/bearbeitung-steuern-bearbeiten/SKILL.md) |
| [`fristen-und-zustaendigkeit-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/fristen-und-zustaendigkeit-bearbeiten/SKILL.md) | Allgemeine Kanzleiorganisation: Fristen und Zuständigkeit: Eingang, Bekanntgabe, Fristart, Fristende, Kalender, Verantwortlicher und Vertretung doppelt dokumentieren. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/fristen-und-zustaendigkeit-bearbeiten/SKILL.md) |
| [`juristischer-argumentationskern`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/juristischer-argumentationskern/SKILL.md) | Schaltet sich ein, wenn in Kanzlei Allgemein ein juristisches Arbeitsprodukt tragfähig begründet werden muss; verbindet konkrete Aktenfundstellen mit Tatbestandsmerkmal, Beweislast, stärkster Gegenposition und Rechtsfolge. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/juristischer-argumentationskern/SKILL.md) |
| [`kommandocenter`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/kommandocenter/SKILL.md) | Kanzleivorgang vom Eingang bis zur kontrollierten Erledigung führen. Verarbeitet vorhandene Unterlagen, verbindet entscheidende Fachprüfungen und belegte Quellen, erstellt das beauftragte Ergebnis und führt denselben Vorgang nach neuen Angaben fort. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/kommandocenter/SKILL.md) |
| [`mandat-abschliessen-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/mandat-abschliessen-bearbeiten/SKILL.md) | Allgemeine Kanzleiorganisation: Mandat abschließen: Ergebnis, offene Vollstreckung, Rechnung, Fremdgeld, Rückgabe, Aufbewahrung und Wiedervorlage dokumentieren. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/mandat-abschliessen-bearbeiten/SKILL.md) |
| [`mandat-eroeffnen-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/mandat-eroeffnen-bearbeiten/SKILL.md) | Allgemeine Kanzleiorganisation: Mandat eröffnen: Beteiligte, Gegenstand, Gegner, Interessenkontrolle, Identität, Vollmacht, Umfang und Vergütung sichern. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/mandat-eroeffnen-bearbeiten/SKILL.md) |
| [`rechnungserstellung-rvg`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/rechnungserstellung-rvg/SKILL.md) | Für Rechnungserstellung Honorar (RVG oder Vereinbarung): ordnet Norm, Beweislast und Gegenargument; Ergebnis: Prüfprodukt mit Risiko und nächstem Schritt. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/rechnungserstellung-rvg/SKILL.md) |
| [`unterlagen-und-quellen-auswerten-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/unterlagen-und-quellen-auswerten-bearbeiten/SKILL.md) | Allgemeine Kanzleiorganisation: Unterlagen und Quellen auswerten: Akte, Belege, Chronologie, Recherche und entscheidende Lücken für den konkreten Fachauftrag nachvollziehbar erschließen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/unterlagen-und-quellen-auswerten-bearbeiten/SKILL.md) |
| [`versand-und-nachweis-bearbeiten`](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/versand-und-nachweis-bearbeiten/SKILL.md) | Für Kanzleibetrieb und Mandatssteuerung: Versand und Nachweis: Signatur, Dateiformat, Anlagen, Übermittlungsweg, Eingangsbestätigung und Fehlerreaktion prüfen. | [MD herunterladen / Download MD](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=kanzlei-allgemein/skills/versand-und-nachweis-bearbeiten/SKILL.md) |

<!-- END SKILLS-OVERVIEW (auto-generated) -->

<a id="fachliche-ki-prüfung"></a>

## 1. Fachliche KI-Prüfung

[Normen, technische Nachweise, Rechtsprechungsgrenzen und Übungsakte](references/ki-normen-und-fallpruefung.md): Trennen Sie Dateiorganisation, interne Entwürfe, Mandantenkommunikation und rechtsverbindliche Außenhandlungen. Technische Autonomie macht ein System nicht automatisch hochriskant und beseitigt keine Verschwiegenheits- oder Kontrollpflicht.

Die KI-Fachvertiefung steht als [Komponentenausgabe 445.35.2](https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/tag/ki-verordnung-v445.35.2) zur Verfügung.
