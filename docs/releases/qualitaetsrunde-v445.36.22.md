# Arbeitsrecht, Lohnabrechnung und Vergaberecht 445.36.22

## Die vier Plugin-Pakete

- **fachanwalt-arbeitsrecht.zip** prüft bei Leiharbeit die Erlaubnis, die Offenlegung und Konkretisierung sowie die zulässige Einsatzdauer. Aus dem jeweiligen Tatbestand ergeben sich Fristbeginn und mögliche Folgen für das Arbeitsverhältnis. Für die Anzeige und den Erlaubnisantrag ist der Übergang zum BA-Fachportal ab 2027 ausgewiesen.
- **arbeitsrecht.zip** ordnet die geleisteten Stunden dem jeweiligen Mindestlohnsatz zu. Das Rechenbeispiel über den Jahreswechsel 2026/2027 trennt Bruttoanspruch, anrechenbare Zahlung und offenen Betrag.
- **steuerrecht-anwalt-und-berater.zip** prüft die Minijobgrenze, unvorhersehbare Überschreitungen und mehrere Beschäftigungen. Die DRV-Prüfung behandelt Zahlungspflicht, Verjährung und Prüfungshemmung gesondert.
- **fachanwalt-vergaberecht.zip** unterscheidet bei der Losbildung das Recht vor und ab dem 1. Juli 2026. Die Prüfung umfasst die gesetzlichen Ausnahmen, den Fachmarkt, den Vergleich möglicher Zuschnitte und die Anforderungen an eine Rüge.

## Anwendung und Prüfung

Importieren Sie die ZIP-Datei des gewünschten Fachbereichs. Zur Kontrolle dokumentiert `release-bestand.json` den Quellcommit und die im jeweiligen Paket enthaltenen Dateien. `checksums-sha256.txt` enthält die Prüfsummen.

Die 19 Fallproben stehen im Repository unter `quality/evals/` in den vier gleichnamigen JSON-Dateien. Verwenden Sie für jede Probe nur den Text im Feld `request`. Vergleichen Sie die Antwort anschließend mit den Kriterien im Feld `criteria`. Der Quellenstand der Arbeitsunterlagen ist der 25. Dezember 2026.
