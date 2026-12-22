#!/usr/bin/env python3
"""Belegt den Übergang zur Sammlung v4.93.0 aus dem unveränderten Elternstand.

Auf dem Ausgabestand mit vollständiger Git-Historie in einen neuen Ordner
schreiben und mit dem versionierten Nachweis vergleichen. Die Validierung
selbst ist auch in einem flachen Checkout ohne Git reproduzierbar.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import lzma
from pathlib import Path
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = "cbc2277743c8d13e550b2cce0a2208f87e72c8fb"
SAMMLUNG = "docs/experimentell/vorlagensammlung-recht/"
KATALOGE = {"testakten/README.md", "testakten/formatvorlagen-paradebeispiele/README.md"}


def abschnitte(data):
    """Dateisätze einschließlich ZIP-Header, danach das vollständige Zentralverzeichnis."""
    with ZipFile(BytesIO(data)) as archive:
        starts = [info.header_offset for info in archive.infolist()] + [archive.start_dir]
        if starts[0] != 0 or starts != sorted(starts):
            raise ValueError("ZIP-Reihenfolge nicht unterstützt")
        for start, end in zip(starts, starts[1:] + [len(data)]):
            yield start, data[start:end]


def belegen(name, alt, neu, archiv):
    # Gleiche ZIP-Bytes nur adressieren. Keine Abhängigkeit von zlib beim Rückweg.
    teile = []
    positionen = {block: pos for pos, block in abschnitte(neu)} if name.endswith(".zip") else {}
    for _, block in (abschnitte(alt) if positionen else [(0, alt)]):
        if block in positionen:
            quelle, start = "datei", positionen[block]
        else:
            quelle, start = "archiv", len(archiv)
            archiv.extend(block)
        if teile and teile[-1][0] == quelle and sum(teile[-1][1:]) == start:
            teile[-1][2] += len(block)
        else:
            teile.append([quelle, start, len(block)])
    return {"vorher": sha256(alt).hexdigest(), "nachher": sha256(neu).hexdigest(), "teile": teile}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ziel", type=Path, help="noch nicht vorhandener Ausgabeordner")
    args = parser.parse_args()
    inventory = ROOT / "quality/plugin-consolidation/2026-11-15/erhaltungsbestand.json"
    geaendert = set(subprocess.check_output(
        ["git", "diff", "--name-only", "-z", BASE, "--", SAMMLUNG, *sorted(KATALOGE)], cwd=ROOT
    ).decode().split("\0"))
    archiv = bytearray()
    belege = {}
    for row in json.loads(inventory.read_bytes())["protected_files"]:
        name = row["path"]
        if name not in geaendert or (name not in KATALOGE and not name.endswith(".zip")):
            continue
        neu = (ROOT / name).read_bytes()
        alt = subprocess.check_output(["git", "show", f"{BASE}:{name}"], cwd=ROOT)
        if neu != alt:
            belege[name] = belegen(name, alt, neu, archiv)
    if len(belege) != 11 or not KATALOGE.issubset(belege):
        raise ValueError("Für v4.93.0 werden zwei Kataloge und neun ZIP-Dateien erwartet")
    daten = lzma.compress(archiv)
    register = {"basis": BASE, "archiv_sha256": sha256(daten).hexdigest(), "dateien": belege}
    text = json.dumps(register, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    args.ziel.mkdir(parents=True, exist_ok=False)
    (args.ziel / "urkunden.xz").write_bytes(daten)
    (args.ziel / "bestand.json").write_bytes(text.encode())
    print(sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
