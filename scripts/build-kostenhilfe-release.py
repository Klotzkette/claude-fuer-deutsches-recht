#!/usr/bin/env python3
"""Baut das installierbare Kostenhilfe-Plugin und eigenständige Prompt-Downloads."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from plugin_package import ROOT, package_readmes, source_files, verify_zip, write_zip

NAME = "beratungshilfe-prozesskostenhilfe"
PLUGIN = ROOT / NAME


def version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_bytes())["version"]


def check_reference():
    compact = PLUGIN / f"{NAME}-kompakt.md"
    if compact.read_bytes() != compact.with_suffix(".txt").read_bytes():
        raise ValueError("Markdown und TXT der Kompaktprüfung weichen ab")
    reference = (PLUGIN / "references/rechenwerte.md").read_text(encoding="utf-8")
    table = reference[reference.index("| Freibetrag | Bund |"):].split("\n\n", 1)[0]
    if table not in compact.read_text(encoding="utf-8"):
        raise ValueError("Kompaktprüfung und kanonische Freibetragstabelle weichen ab")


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
    sums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                   for p in sorted(dest.iterdir()))
    (dest / "checksums-sha256.txt").write_text(sums, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    build(parser.parse_args().dist)
