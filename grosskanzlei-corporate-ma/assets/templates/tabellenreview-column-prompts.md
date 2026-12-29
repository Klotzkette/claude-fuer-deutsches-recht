# Tabellenreview Column Prompts

## 1. Vorgang und Nachweise

Erfassen Sie für jeden Vorgang den konkreten Befund und die zugehörige Fundstelle. Kennzeichnen Sie fehlende Angaben als offen.

| Spalte | Prompt | Datentyp | Pflichtbeleg | Fehlerwarnung |
| --- | --- | --- | --- | --- |
| Change of Control | Enthält das Dokument eine Change-of-Control-Klausel? | Ja/Nein/Text | Klauselnummer | Kündigungsrecht übersehen |
| Laufzeit | Welche Laufzeit und Verlängerung gelten? | Datum/Text | Klauselnummer | Datum ohne Jahr |
| Kündigung | Ordentliche und außerordentliche Kündigungsrechte? | Text | Klauselnummer | Frist ohne Startpunkt |
| Exklusivität | Besteht Exklusivität, Non-Compete oder Preferred Supplier? | Text | Klauselnummer | kartellrechtlicher Bezug |
| Haftung | Haftungsdeckel, Ausschlüsse, Freistellung? | Betrag/Text | Klauselnummer | Währung fehlt |
| IP/IT | Rechteübertragung, Lizenz, Source Code, Escrow? | Text | Klauselnummer | Rechtekette unklar |
| Datenschutz | AVV, TOM, Drittlandtransfer, DPA? | Text | Anlage/Klausel | DSGVO-Lücke |
| Net Debt | Relevanter Debt-like Item? | Betrag | Bilanz/Vertrag | Doppelzählung |
| CP-Relevanz | Muss vor Signing/Closing etwas erledigt werden? | Text | SPA/Anlage | Frist fehlt |

## 2. Entscheidung

Aus [maßgeblicher Befund] folgt [konkrete Maßnahme]. [Name] übernimmt die Bearbeitung bis [Datum]. Die Frist ergibt sich aus [Quelle und Berechnung].
