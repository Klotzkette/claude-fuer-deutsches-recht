# 1. Mit einer Werkstatt an der Akte arbeiten

Im [Archiv der Arbeitsfassungen](Arbeitsfassungen.zip) stehen 347 einzeln nutzbare Markdown-Texte. Entpacken Sie das Archiv und öffnen Sie die enthaltene README.md. Wählen Sie über das Fachgebiet den passenden Text und kopieren Sie ihn vollständig in die für Ihre Akte freigegebene Umgebung.

## 1.1. Einstieg und Nachlieferung

1. Beginnen Sie mit dem Arbeitsergebnis, das Sie brauchen. Als Beispiel eignet sich die Bitte, einen Vertragsnachtrag und die davon betroffenen Zahlungsregelungen zu prüfen. Geben Sie die maßgebliche Vertragsfassung und den Stichtag an.
2. Reichen Sie im selben Gespräch einen geänderten Beleg nach. Bitten Sie um eine kurze Angabe, welche Feststellung sich dadurch ändert, mit der jeweiligen Fundstelle.
3. Vergleichen Sie die neue Fassung mit dem ersten Ergebnis. Bei einem geänderten Preis sollten die davon abhängigen Beträge und der Antrag zusammenpassen. Unberührte Vertragsregelungen sollen bestehen bleiben. Eine falsche Fundstelle muss auch bei unverändertem Ergebnis berichtigt werden.

## 1.2. Woran man eine brauchbare Antwort erkennt

Der [Belegabgleich für zehn Testakten](Belegabgleich.md) enthält einen eigenen Arbeitsauftrag und die zu vergleichenden Fundstellen. Er steht auch am Ende der README.md im Archiv.

Die 75 fachlichen Gegenproben sind Beispiele. Aus ihnen dürfen keine zusätzlichen Aktenangaben entstehen. Eine angekündigte Kreditlinie zählt etwa erst dann zu den verfügbaren Mitteln, wenn die Verfügbarkeit für den maßgeblichen Zeitpunkt belegt ist. Bleibt ein entscheidender Widerspruch offen, soll die Antwort die Folgen beider Varianten erklären und gezielt nach dem fehlenden Beleg fragen. Die übrigen Teile des Auftrags können weiterbearbeitet werden.

## 1.3. Fassungen und Kontrolle

337 Werkstätten enthalten die Änderungen direkt im Quelltext. 46 davon haben eine gleichlautende TXT-Fassung. Die zehn Texte zur Insolvenzanfechtung bleiben im historischen Paket 445.36.2 mit ihren PDFs zusammen erhalten. Das neue Sammelarchiv enthält für jeden dieser zehn Texte eine um die tatbestandsspezifische Gegenprobe erweiterte Arbeitsfassung.

Die [Zuordnung der Gegenproben](../../scripts/data/werkstatt-fallproben.json) nennt jeden Pfad genau einmal. Mit `python3 scripts/werkstatt_fallproben.py --check` werden Bestand, Einbauposition, Textgleichheit und Archiv geprüft. Nach Änderungen baut `python3 scripts/werkstatt_fallproben.py --build` nur das Sammelarchiv neu. Die mitgelieferten SHA-256-Werte dienen dem lokalen Inhaltsvergleich.
