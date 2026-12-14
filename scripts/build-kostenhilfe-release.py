#!/usr/bin/env python3
"""Baut das installierbare Kostenhilfe-Plugin und eigenständige Prompt-Downloads."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from plugin_package import ROOT, package_readmes, source_files, verify_zip, write_zip

NAME = "beratungshilfe-prozesskostenhilfe"
PLUGIN = ROOT / NAME
BUNDLE = PLUGIN / f"{NAME}-referenzen.md"
REFERENZEN = ("quellen", "rechenwerte", "vermoegen-und-haerte", "verfahrensordnungen",
              "formular-ausfuellhilfe", "zitierweise", "arbeitsoberflaeche-und-visualisierung")
LINK = re.compile(r"\]\((?!https?://|mailto:)([^)]*)\)")


def version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_bytes())["version"]


def references_bundle():
    """Bündelt die Referenzen für Chats, die die Links der Vollprüfung nicht öffnen."""

    def link(stem, match):
        target = match.group(1)
        if target.startswith("#"):
            target = f"references/{stem}.md{target}"
        elif target.startswith("../"):
            target = target[3:]
        else:
            target = "references/" + target
        return f"]({target})"

    parts = [
        "# Referenzen gebündelt: Beratungshilfe und Prozesskostenhilfe\n\n"
        "Diese Datei enthält die sieben Referenzen des Plugins in einer Datei. Lade sie zusammen mit der "
        "Vollprüfung hoch, wenn der Chat deren Links nicht öffnen kann. Inhalt und Stand entsprechen den Dateien "
        "im Ordner `references`; Verweise zeigen auf diese Einzeldateien. Die Datei wird aus den Einzeldateien "
        "erzeugt und beim Release geprüft.\n\n"
        + "".join(f"{n}. `references/{stem}.md`\n" for n, stem in enumerate(REFERENZEN, 1))
    ]
    for stem in REFERENZEN:
        text = (PLUGIN / "references" / f"{stem}.md").read_text(encoding="utf-8").rstrip("\n")
        text = LINK.sub(lambda m, stem=stem: link(stem, m), text)
        parts.append(f"---\n\n**Datei: references/{stem}.md**\n\n{text}\n")
    return "\n".join(parts).encode("utf-8")


def check_reference():
    compact = PLUGIN / f"{NAME}-kompakt.md"
    if compact.read_bytes() != compact.with_suffix(".txt").read_bytes():
        raise ValueError("Markdown und TXT der Kompaktprüfung weichen ab")
    reference = (PLUGIN / "references/rechenwerte.md").read_text(encoding="utf-8")
    table = reference[reference.index("| Freibetrag | Bund |"):].split("\n\n", 1)[0]
    if table not in compact.read_text(encoding="utf-8"):
        raise ValueError("Kompaktprüfung und kanonische Freibetragstabelle weichen ab")
    if not BUNDLE.is_file() or BUNDLE.read_bytes() != references_bundle():
        raise ValueError("Referenzbündel veraltet; neu erzeugen mit: python3 scripts/build-kostenhilfe-release.py --referenzen")


def build(dest):
    check_reference()
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise ValueError("Das Ausgabeverzeichnis muss leer sein")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    files = source_files(ROOT, PLUGIN)
    documents = package_readmes(ROOT, PLUGIN, files, commit)
    target = dest / f"{NAME}.zip"
    write_zip(target, files, documents=documents)
    verify_zip(target, files, documents=documents)
    for kind in ("schnellstart", "kompakt", "werkstatt"):
        for suffix in ("md", "txt"):
            source = PLUGIN / f"{NAME}-{kind}.{suffix}"
            shutil.copyfile(source, dest / source.name)
    source = ROOT / "testakten/megaprompts" / f"{NAME}.md"
    shutil.copyfile(source, dest / f"{NAME}-vollpruefung.md")
    shutil.copyfile(BUNDLE, dest / BUNDLE.name)
    sums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                   for p in sorted(dest.iterdir()))
    (dest / "checksums-sha256.txt").write_text(sums, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path, nargs="?")
    parser.add_argument("--referenzen", action="store_true", help="Referenzbündel aus den Einzeldateien neu schreiben")
    args = parser.parse_args()
    if args.referenzen:
        BUNDLE.write_bytes(references_bundle())
    elif args.dist:
        build(args.dist)
    else:
        parser.error("Ausgabeverzeichnis oder --referenzen angeben")
