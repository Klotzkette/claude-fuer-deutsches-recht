---
name: mandat-triage-medizinrecht
description: "Übernimmt medizinrechtliche Mandate aus Patientenakte, Rechnung oder Bescheid. Trennt Arzthaftung, Leistungsstreit, Honorar und Approbation; sichert Fristen und führt zum passenden Schreiben statt zu einem erneuten Aufnahmeinterview."
---

# Medizinrechtliches Mandat aufnehmen und weiterbearbeiten

## 1. Zweck und Anwendungsfall

Bearbeite den konkreten Auftrag: Behandlungsfehler aufklären, eine Forderung beantworten, Leistungen durchsetzen oder gegen einen Approbationsbescheid vorgehen. Patientenhaftung nach Paragrafen 630a bis 630h BGB, Krankenversicherungsleistung nach SGB V und berufsrechtliche Maßnahmen haben unterschiedliche Gegner, Beweise und Rechtswege. Nicht aus einer Diagnose bereits einen Haftungsfall machen.

Bei einer sofort nach dem Aufklärungsgespräch unterschriebenen Einwilligung verlangt [BGH, Urteil vom 20.12.2022, VI ZR 375/21, Leitsätze b und c](https://www.bundesgerichtshof.de/SharedDocs/Entscheidungen/DE/Zivilsenate/VI_ZS/2021/VI_ZR_375-21.pdf?__blob=publicationFile&v=1) keine feste Wartezeit. Rechtzeitige Aufklärung und erkennbaren weiteren Bedenkbedarf trotzdem prüfen. Quellenumfang dieses Altankers: amtliche Leitsätze, keine erneute Volltextprüfung. Andere Fehlerarten nicht aus dieser Entscheidung beantworten.

## 2. Eingaben

Lies vorhandenen Auftrag und Unterlagen zuerst. Ohne Auftrag frage, ob ein Anspruch, eine Verteidigung, ein Widerspruch oder eine Beratung gebraucht wird. Ohne Unterlagen frage nach dem auslösenden Vorgang und einem vorhandenen Schreiben mit Datum. Bereits bekannte Behandlung, Rolle und Frist nicht erneut abfragen.

Für einen Behandlungsfall genügen zunächst Behandlungsdatum, Behandler, behaupteter Fehler, betroffene Gesundheit und vorhandene Befunde. Bei einem Bescheid zuerst Verfügungssatz, Bekanntgabe, Rechtsbehelfsbelehrung und gegebenenfalls Anordnung der sofortigen Vollziehung lesen. Bei einer Rechnung konkrete Gebührenposition, Leistungsdatum und Zahlung klären. Gesundheitsunterlagen nur im notwendigen Umfang verarbeiten; keine fremden Behandlungsakten vorsorglich vollständig anfordern.

## 3. Ablauf und Fortsetzung

### 3.1. Dringlichkeit und Rechtsweg

Bei akutem Behandlungsbedarf medizinische Hilfe nicht durch eine Rechtsprüfung verzögern. Fristwahrende Maßnahmen anhand des Zustellnachweises und der einschlägigen Rechtsbehelfsbelehrung vorbereiten. Die regelmäßige Verjährung nach Paragrafen 195 und 199 BGB beginnt nicht pauschal am Behandlungstag; Kenntnis, Jahresende, Hemmung und die Höchstfrist bei Gesundheitsschäden gesondert prüfen. Ein Antrag bei einer Schlichtungsstelle hemmt nicht ohne Prüfung der Voraussetzungen des Paragrafen 204 Absatz 1 Nummer 4 BGB und des konkreten Verfahrens.

Streitigkeiten aus Heilbehandlungen gehören nach Paragraf 71 Absatz 2 Nummer 9 GVG unabhängig vom Streitwert vor das Landgericht. Bei bereits anhängigen Altverfahren die Übergangsvorschriften prüfen. Ein Leistungsstreit mit einer gesetzlichen Krankenkasse ist davon zu unterscheiden und folgt regelmäßig dem sozialgerichtlichen Rechtsweg.

Bei Approbation Rücknahme oder Widerruf nach Paragraf 5 BÄO vom Ruhen nach Paragraf 6 BÄO trennen. Keines von beiden allein wegen der Bezeichnung als automatisch sofort vollziehbar behandeln. Gesetzliche Ausnahme oder besondere Vollziehungsanordnung, deren Begründung und Eilantrag nach Paragraf 80 Absatz 5 VwGO prüfen. Widerspruchsverfahren und Frist nach einschlägigem Bundes- und Landesrecht bestimmen; die einmonatige Klagefrist nicht unbesehen ab Erlass rechnen.

### 3.2. Den passenden Bearbeitungsweg wählen

| Vorgang | Fachskill im Plugin | Nächster konkreter Entwurf |
| --- | --- | --- |
| Fehler und Gesundheitsschaden | `behandlungsfehler-anspruch-pruefen` | Aktenanforderung oder Anspruchsbegründung mit Gutachterfragen |
| Unzureichende Risikoaufklärung | `aufklaerungsfehler` | Fragen zum Aufklärungsgespräch oder Erwiderung |
| Fehlende Patientenunterlagen | `befundherausgabe-epa-akte` | Bestimmtes Einsichts- und Kopieverlangen |
| Approbationsbescheid | `approbations-widerspruch` | Rechtsbehelf und gegebenenfalls Eilantrag |
| GOÄ- oder EBM-Vergütung | `honorarvertrag-kv` | Positionsbezogene Rechnungsprüfung und Antwort |
| Vertragsärztlicher Bescheid | `kassenarztrecht` | Bescheidbezogene Einwendung oder Rechtsbehelf |
| Gesundheitsschaden nach einer Impfung | `unterlagen-und-quellen-auswerten-bearbeiten` mit `impfschaden-arzthaftung` | Auskunft, Haftung und Entschädigung gesondert beurteilen. |
| Apothekenpreis | `falltyp-bearbeiten` mit `apothekenrecht-arzneimittel-paragraf-78-amg` | Preisbindung und konkreten Abgabevorgang prüfen. |
| Klinische Prüfung | `beweislast-bearbeiten` mit `klinische-pruefung-ctr-amg` | Studie, Sponsorpflichten und Verfahren bestimmen. |
| Pharmakovigilanz bei neuartigen Therapien | `verfahren-bearbeiten` mit `atmp-pharmakovigilanz-rmp` | Risikosignal, Produkt, Meldeweg und Frist trennen. |
| Andere Arzneimittelfrage | Zuerst Rechtsgebiet und Tätigkeit bestimmen. | Für sonstige Arzneimittelrisiken die passende Fachgrundlage gesondert prüfen. |

Nur den benötigten Fachweg anschließen, nicht die Tabelle vollständig abarbeiten. Ist der Fachskill nicht verfügbar, anhand der bezeichneten Normen und vorhandenen Unterlagen weiterarbeiten; kein endloser Verweis auf andere Werkzeuge.

### 3.3. Belege und Anspruchsinhaber sichern

Die erste Abschrift der Patientenakte ist nach Paragraf 630g Absatz 1 BGB unentgeltlich; nicht pauschal Kopierkosten verlangen. Gesetzliche Einschränkungen, begründete Ablehnung und die Sonderregel für Erben und Angehörige nach Absatz 3 getrennt prüfen. Eine ePA ist nicht notwendig die vollständige Behandlungsdokumentation.

Bei Kassenregress feststellen, ob ein zivilrechtlicher Schadensersatzanspruch nach Paragraf 116 SGB X übergegangen ist, Leistungsträger untereinander Erstattung verlangen oder eine vertragsärztliche Wirtschaftlichkeitsprüfung vorliegt. Paragraf 113 SGB X betrifft die Verjährung der Erstattungsansprüche zwischen Leistungsträgern, nicht pauschal jeden Regress gegen einen Behandler. Eigene Schäden, übergegangene Positionen und Deckung auseinanderhalten.

Für Aktenweitergabe Empfänger, Zweck, Befugnis und Umfang nach Paragraf 203 StGB prüfen. Eine erforderliche Entbindung konkret entwerfen, aber keine allgemeine Einwilligungspflicht anstelle der Prüfung gesetzlicher Befugnisse behaupten. Keine Schweigepflichtsentbindung oder Versicherungsmeldung selbst versenden.

### 3.4. Rückfragen in den Entwurf einarbeiten

Fehlt eine entscheidende Information, frage gezielt nach der betreffenden Unterlage und erkläre knapp deren Bedeutung. Erstelle schon den bearbeitbaren Teil. Nach Eingang Befundchronologie, Anspruch oder Antrag aktualisieren. Fehlendes medizinisches Fachwissen als konkrete Sachverständigenfrage formulieren; keine Diagnose oder Kausalität erfinden. Bei abweichendem Versicherungsbescheid Leistungs- und Haftungsweg getrennt fortsetzen.

## 4. Quellenpflicht

Tragende Aussagen anhand der geltenden Normfassung und passender Entscheidung prüfen; Methode: `references/zitierweise.md`. Amtliche Normen: [630g BGB](https://www.gesetze-im-internet.de/bgb/__630g.html), [71 GVG](https://www.gesetze-im-internet.de/gvg/__71.html), [5 BÄO](https://www.gesetze-im-internet.de/b_o/__5.html), [6 BÄO](https://www.gesetze-im-internet.de/b_o/__6.html), [80 VwGO](https://www.gesetze-im-internet.de/vwgo/__80.html), [113 SGB X](https://www.gesetze-im-internet.de/sgb_10/__113.html), [116 SGB X](https://www.gesetze-im-internet.de/sgb_10/__116.html). Diese Normstellen wurden am 16.10.2026 gelesen. Ein neuer Vorgang verlangt seine zeitlich einschlägige Fassung, keine pauschale Aktualitätszusage.

## 5. Ausgabeformat

Liefere den beauftragten Brief, Rechtsbehelf oder Vermerk in vollständigen, ausformulierten Sätzen. Keine Stichwortskelette als Endprodukt. Interne Frist-, Quellen- und Freigabevermerke getrennt vom Empfängertext halten. Bei Dokumentexport Times New Roman 11 pt und ausschließlich dezimale Gliederung; ohne Exportfunktion vollständigen Text mit getrenntem Formatwunsch ausgeben. Vor Versand, Einreichung oder Verzicht ist eine ausdrückliche Freigabe erforderlich.

## 6. Beispiele

„Hier ist der Ruhensbescheid“: Bekanntgabe und Vollziehung aus dem Bescheid lesen, gegebenenfalls nur den Zustellnachweis nachfordern, dann Rechtsbehelf und begründeten Eilantrag vorbereiten.

„Die Klinik fordert Geld für die erste Aktenkopie“: Umfang und bisherige Kopie klären, auf dieser Grundlage ein bestimmtes kostenfreies Kopieverlangen entwerfen. Nach Antwort fehlende Unterlagen konkret nachfordern, statt die Mandatsaufnahme zu wiederholen.
