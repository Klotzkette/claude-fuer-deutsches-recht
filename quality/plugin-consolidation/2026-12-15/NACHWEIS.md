# Vorfassungen der BVerfG-Akte und des Scheidungsdramas

Das [Register](bestand.json) ordnet neun Dateien der Verfassungsbeschwerde aus [#754](https://github.com/Klotzkette/claude-fuer-deutsches-recht/pull/754) und das Gesamt-PDF zum Scheidungsdrama aus [#764](https://github.com/Klotzkette/claude-fuer-deutsches-recht/pull/764) ihren jeweiligen Elterncommits zu. Jeder Eintrag bindet Dateipfad, SHA-256 der beiden Fassungen sowie Start und Länge im entpackten [Archiv](urkunden.xz). Für die BVerfG-README folgt auf diesen Schritt die Rekonstruktion aus dem [älteren Nachweis](../2026-11-27/NACHWEIS.md).

Für die README des Scheidungsdramas reichen die belegten Umkehrschritte für Plattform und Kursverweis sowie der SHA-256 der damaligen Zeile „Vollakte mit Eingangspost“ ohne Zeilenumbruch. Nur die exakt passende Zeile unmittelbar unter dem Tabellenkopf des Gesamt-PDF-Abschnitts kommt in Betracht. In allen elf Fällen muss die Rückführung den ursprünglichen Git-Blob aus dem [Erhaltungsbestand](../2026-11-15/erhaltungsbestand.json) ergeben.

## Reproduktion

Mit lokal vorhandenen Commits lässt sich das Archiv aus dem Stammverzeichnis des Repositorys überprüfen. Die Python-Standardbibliothek verkettet die unveränderten Git-Inhalte in alphabetischer Pfadreihenfolge und komprimiert sie mit der Standardvorgabe für XZ.

```python
import hashlib
import json
import lzma
from pathlib import Path
import subprocess

ort = Path("quality/plugin-consolidation/2026-12-15")
register = json.loads((ort / "bestand.json").read_bytes())
daten = bytearray()
for name, eintrag in sorted(register["dateien"].items()):
    for stand, digest in (("commit", "nachher"), ("vorgaenger", "vorher")):
        inhalt = subprocess.check_output(["git", "show", eintrag[stand] + ":" + name])
        assert hashlib.sha256(inhalt).hexdigest() == eintrag[digest]
    assert eintrag["archivposition"] == [len(daten), len(inhalt)]
    daten.extend(inhalt)
archiv = (ort / "urkunden.xz").read_bytes()
assert hashlib.sha256(archiv).hexdigest() == register["archiv_sha256"]
assert lzma.decompress(archiv) == daten
```

Der vollständige Bestandsabgleich läuft mit `python3 scripts/validate-plugin-consolidation.py`. Die Gegenproben in `python3 scripts/test-plugin-consolidation.py` verändern jede Datei in einem temporären Verzeichnis und prüfen auch ein beschädigtes Archiv.
