#!/usr/bin/env python3
"""Baut editierbare Fallkorrespondenz, Druckfassungen und den Quellenbestand."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from aktenarbeit_inhalte import akte, postquellen
from aktenbestand import ROOT, fallquellen
from testakten_schriftstueck_satz import render_pair

ZIEL = Path("docs/downloads/aktenarbeit")


def schreiben(ziel, inhalt):
    if not ziel.is_file() or ziel.read_bytes() != inhalt:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        handle = NamedTemporaryFile(dir=ziel.parent, prefix=".schriftstueck-", delete=False)
        tmp = Path(handle.name)
        try:
            with handle:
                handle.write(inhalt)
            tmp.replace(ziel)
        finally:
            tmp.unlink(missing_ok=True)


def arbeitsvermerk_aktualisieren(ident):
    """Setzt genau einen Arbeitsvermerk aus dem bestehenden Fallbestand neu."""
    inventar = ROOT / ZIEL / "bestand.json"
    manifest = json.loads(inventar.read_text(encoding="utf-8"))
    fall = next((eintrag for eintrag in manifest["faelle"] if eintrag["id"] == ident), None)
    if fall is None:
        raise ValueError(f"Unbekannte Aktenkennung: {ident}")
    key = fall["fallpfad"]
    quelle = fallquellen()[key]
    titel, _, vermerk, familie, belege = akte(ROOT, key, quelle, postquellen(ROOT))
    if (quelle["id"], quelle["seite"], titel, familie) != (ident, fall["quelle"], fall["titel"], fall["familie"]):
        raise ValueError(f"Aktendaten weichen vom Bestandsverzeichnis ab: {ident}")
    dateien = {d["format"]: d for d in fall["dateien"] if d["typ"] == "arbeitsvermerk"}
    ziel = ZIEL / ident
    for ext in ("docx", "pdf"):
        if dateien.get(ext, {}).get("pfad") != (ziel / f"arbeitsvermerk.{ext}").as_posix():
            raise ValueError(f"Arbeitsvermerk fehlt im Bestandsverzeichnis: {ident} ({ext})")
    for ext, payload in zip(("docx", "pdf"), render_pair(vermerk)):
        schreiben(ROOT / dateien[ext]["pfad"], payload)
        dateien[ext]["sha256"] = hashlib.sha256(payload).hexdigest()
    fall["fundstellen"] = belege
    schreiben(inventar, (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode())
    print(f"{ident}: Word- und PDF-Arbeitsvermerk aktualisiert.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arbeitsvermerk", metavar="AKTENKENNUNG",
                        help="Nur den Word- und PDF-Arbeitsvermerk dieses Falls aktualisieren.")
    args = parser.parse_args()
    if args.arbeitsvermerk:
        arbeitsvermerk_aktualisieren(args.arbeitsvermerk)
        return
    faelle = []
    posts = postquellen(ROOT)
    for key, quelle in fallquellen().items():
        try:
            titel, korrespondenz, vermerk, familie, belege = akte(ROOT, key, quelle, posts)
            dateien = []
            for typ, document in (("korrespondenz", korrespondenz), ("arbeitsvermerk", vermerk)):
                for ext, payload in zip(("docx", "pdf"), render_pair(document)):
                    ziel = ZIEL / quelle["id"] / (typ + "." + ext)
                    schreiben(ROOT / ziel, payload)
                    dateien.append({
                        "pfad": ziel.as_posix(), "typ": typ, "format": ext,
                        "sha256": hashlib.sha256(payload).hexdigest(),
                    })
            faelle.append({
                "id": quelle["id"], "titel": titel, "quelle": quelle["seite"],
                "fallpfad": key, "familie": familie, "dateien": dateien, "fundstellen": belege,
            })
        except Exception as exc:
            raise RuntimeError(f"Akte {key}: {exc}") from exc
        if len(faelle) % 100 == 0:
            print(f"{len(faelle)} Akten gesetzt", flush=True)
    manifest = {"schema_version": 1, "faelle": faelle}
    schreiben(ROOT / ZIEL / "bestand.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode())
    print(f"{len(faelle)} Akten mit {sum(len(f['dateien']) for f in faelle)} Schriftfassungen.")


if __name__ == "__main__":
    main()
