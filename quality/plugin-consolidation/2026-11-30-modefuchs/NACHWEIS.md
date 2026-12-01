# Vorfassungen der ModeFuchs-Akte

Der Erhaltungsnachweis verbindet die bearbeiteten ModeFuchs-Unterlagen mit den geschützten Dateien der Plugin-Zusammenführung. Der Vergleichspunkt ist der Checkout von `3950cc90f7a8fa061a57deaa22312ef1c842dcb0`. Für E-Mails gelten die Zeilenenden des Checkouts gemäß `.gitattributes`.

[Das Register](bestand.json) bindet 48 Dateipfade jeweils an den SHA-256 der bearbeiteten Datei und ihrer unmittelbaren Vorfassung. Die Byteposition und Länge bezeichnen das frühere Aktenstück im dekomprimierten [Archiv](urkunden.xz). Die Archivbytes ergeben sich aus den Vorfassungen in alphabetischer Pfadreihenfolge. Jeder unterschiedliche Inhalt kommt einmal vor. Die Kompression verwendet das XZ-Format mit LZMA-Preset 9.

Beim gemeinsamen Testaktenkatalog werden zuerst die beiden Neuralis-Zeilen zurückgeführt. Der ModeFuchs-Schritt ersetzt anschließend genau die belegte ModeFuchs-Zeile. Die Hashes des gesamten Katalogs vor und nach diesem Schritt sichern auch die übrigen Zeilen. Danach prüft `python scripts/validate-plugin-consolidation.py` dieselben historischen Vergleichswerte wie für die vorangegangene Ausgabe.
