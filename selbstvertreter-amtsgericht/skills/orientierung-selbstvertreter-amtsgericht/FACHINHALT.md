---
name: orientierung-selbstvertreter-amtsgericht
description: "Für Orientierung: Sie wollen sich selbst vor dem Amtsgericht vertreten: ordnet Norm, Beweislast und Gegenargument; Ergebnis: Prüfprodukt mit Risiko und nächstem Schritt."
---

# Orientierung: Sie wollen sich selbst vor dem Amtsgericht vertreten

## Worum geht es?

Im normalen Zivilprozess vor dem Amtsgericht (AG) können Sie sich grundsätzlich selbst vertreten. Prüfen Sie vor der ersten Erklärung, ob die Klage tatsächlich zum AG gehört und welche Fristen laufen.

## Wann brauchen Sie diese Skill?

- Sie wissen noch nicht, ob Sie klagen oder sich verteidigen.
- Sie wollen verstehen, was vor dem Amtsgericht ueberhaupt passiert.
- Sie wollen wissen, ob ein Anwalt zwingend ist.
- Sie suchen eine Reihenfolge, in der Sie die Skills lesen.
- Sie wollen einen Anfänger-Modus oder einen Sanity-Check vor dem Absenden.

## Fachbegriffe (kurz erklaert)

- **Amtsgericht (AG)**: Das kleinste Gericht der ordentlichen Gerichtsbarkeit. Es entscheidet über zivile Streitigkeiten bis zu einer bestimmten Wertgrenze und über bestimmte Materien (Miete, Familie, kleine Geldforderungen).
- **Streitwert**: Der Geldwert dessen, worum Sie streiten. Bei einer Forderung von 2.000 EUR ist der Streitwert 2.000 EUR.
- **Kläger**: Wer eine Klage erhebt.
- **Beklagter**: Wer verklagt wird.
- **Anwaltszwang**: Vorschrift, dass Sie sich nur durch einen Anwalt vertreten lassen können. Vor dem AG gibt es ihn **nicht** (mit wenigen Ausnahmen, siehe Skill `anwaltszwang-pruefen-78-zpo`).

## Rechtsgrundlagen

- **§ 78 ZPO** — Anwaltszwang vor Landgericht und hoeher; e contrario kein Anwaltszwang vor AG.
- **§ 23 GVG** — Sachliche Zuständigkeit des AG.
- Familien-, Betreuungs- und Nachlasssachen richten sich gesondert nach § 23a GVG und FamFG. Prüfen Sie in Familiensachen die Vertretungspflicht nach § 114 FamFG.
- **§§ 12 ff. ZPO** — Oertliche Zuständigkeit.
- **§ 495a ZPO** — Vereinfachtes Verfahren bis 1.000 EUR Streitwert (Stand 2026, vorher 600 EUR).

## Schritt-für-Schritt-Anleitung

### Schritt 1 — Klären Sie Ihre Rolle

Sind Sie

- **Kläger** (Sie wollen jemand verklagen)? → Block B-E, dann F-L bei Fortschritt.
- **Beklagter** (Sie wurden verklagt)? → Block F, dann G, H, I, J, K.

Wenn Sie Anfänger sind, starten Sie zuerst mit `anfaenger-workflow-amtsgericht`. Dieser Skill erklärt die Reihenfolge in kleineren Schritten.

### Schritt 2 — Streitwert bestimmen

Schaetzen Sie, um welche Geldsumme es geht. Das ist Ihr Streitwert. Bei Sachen ohne Geldforderung (z. B. "Sie sollen die Garage raeumen") schaetzt das Gericht. Skill `klage-streitwert-angabe-3-zpo` hilft.

### Schritt 3 — Zuständigkeit prüfen

- Bei Klagen wegen Äußerungen zuerst den damaligen Adressatenkreis sichern. Für seit dem 01.01.2026 anhängige Klagen zum Schutz der Persönlichkeit gegen eine öffentliche Rezension oder einen frei lesbaren Kommentar ist regelmäßig ausschließlich das Landgericht zuständig (§ 71 Abs. 2 Nr. 7 GVG), selbst bei 500 Euro. Dort gilt grundsätzlich Anwaltszwang (§ 78 Abs. 1 ZPO).
- Für Direktnachrichten und tatsächlich abgrenzbare Gruppen greift Nr. 7 nicht. Ohne andere Sonderzuweisung entscheidet bis einschließlich 10.000 Euro das Amtsgericht, darüber das Landgericht (§ 23 Nr. 1, § 71 Abs. 1 GVG). War das Verfahren vor dem 01.01.2026 anhängig, gilt die frühere Wertgrenze von 5.000 Euro. Die neue Nr. 7 greift dann nicht (§ 44 EGGVG). Wohnraummiete und die in § 43 Abs. 2 WEG genannten Streitigkeiten gehören wertunabhängig ans AG.
- Welches AG raeumlich? Wohnort Beklagter ist der Hauptfall. Skill `oertliche-zuständigkeit-12-37-zpo`.

### Schritt 4 — Erfolgsaussichten ehrlich prüfen

Klagen kostet Geld, auch wenn Sie keinen Anwalt brauchen — Gerichtskosten, evtl. Sachverstaendiger, im Verlust-Fall die Kosten der Gegenseite. Skill `vorabklaerung-erfolgsaussichten-selbstcheck`.

### Schritt 5 — Verjährung prüfen (Kläger!)

Forderungen verjaehren in der Regel in **drei Jahren** zum Jahresende. Ist Ihr Anspruch noch durchsetzbar? Skill `verjaehrungsfrist-pruefen-195-bgb`.

### Schritt 6 — Naechsten Skill auswaehlen

- Sie sind Anfänger? → `anfaenger-workflow-amtsgericht`.
- Sie wollen vor Versand prüfen? → `sanity-check-selbstvertretung-amtsgericht`.
- Sie sind unsicher wegen Wertgrenze, Berufung oder Anwaltszwang? → `zulassungsgrenzen-check-amtsgericht`.
- Sie brauchen Rechtsprechung zu einem Argument? → `rechtsprechungschat-amtsgericht`.
- Sie wollen Klage erstellen? → `klageschrift-pflichtbestandteile-253-zpo`.
- Sie haben eine Klage bekommen? → `klageerwiderung-fristen-274-zpo`.
- Sie haben einen Termin? → `terminvorbereitung-checkliste`.
- Sie haben ein Urteil und wollen sich wehren? → `berufung-amtsgericht-511-zpo`.

## Worauf Sie besonders achten müssen

- **Fristen ueberleben Versaeumnisse selten.** Wenn das Gericht eine Frist setzt, ist sie ernst. Eine versaeumte Frist kostet Sie meist den Prozess. Skill `fristen-berechnen-187-188-bgb`.
- **Versand durch Dritte ist Ihr Risiko.** Wenn Sie eine Klage durch einen Boten oder Verwandten zum Gericht schicken und die Sendung verspaetet ankommt, traegt das Risiko nach BVerfG-Linie **Sie**. Skill `zurechnungsproblem-versand-durch-dritte`.
- **Bestimmter Antrag.** Eine Klage ohne klaren Antrag ist unzulaessig. Skill `klageschrift-antrag-bestimmt-formulieren`.
- **Mein Justizpostfach (MJP) seit 2024** ermoeglicht Buergern den elektronischen Versand an Gerichte. Skill `einreichung-mein-justizpostfach-mjp-2024`.

## Typische Fehler

- "Ich schreibe nur, dass ich gewinnen will." → Sie brauchen einen **konkreten** Antrag (z. B. "Der Beklagte wird verurteilt, an mich 1.500 EUR nebst Zinsen zu zahlen.").
- "Beweise reiche ich später ein." → Beweismittel müssen Sie **benennen** (mindestens). Skill `klageschrift-beweisangebote-einbauen-373-zpo`.
- "Ich warte ab, was die Gegenseite schreibt." → Beim Beklagten oft toedlich: Wer in der Frist nicht reagiert, kassiert ein Versaeumnisurteil. Skill `saeumnis-vermeiden-330-ff-zpo`.
- "Ich verklage erstmal, einigen kann ich mich später." → Vorgerichtliche Mahnung und Verzug sind Voraussetzung für manche Anspruchspositionen (z. B. Verzugszinsen). Skill `aussergerichtliche-mahnung-286-bgb`.

## Quellen und Aktualitaet

Stand: 12/2026. § 23 Nr. 1 GVG: Wertgrenze 10.000 EUR seit 01.01.2026 (§ 44 EGGVG für Altfälle). § 495a ZPO: Wertgrenze 1.000 EUR (Anhebung von 600 EUR). § 511 II Nr. 1 ZPO: Berufungs-Beschwer 1.000 EUR (Anhebung von 600 EUR). MJP (Mein Justizpostfach) ist seit 2024 im Buerger-Betrieb.
