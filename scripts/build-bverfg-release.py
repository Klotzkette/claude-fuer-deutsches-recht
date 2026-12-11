#!/usr/bin/env python3
"""Baut das installierbare BVerfG-Plugin und die separat angebotene Lesefassung."""
from argparse import ArgumentParser
import json
from pathlib import Path
import shutil
import subprocess

from plugin_package import ROOT, package_readmes, source_files, verify_zip, write_zip


def build(dist: Path) -> None:
    plugin = ROOT / "gerichtsplugins/richter-bverfg-verfassungsbeschwerden"
    version = json.loads((plugin / ".claude-plugin/plugin.json").read_bytes())["version"]
    notes = ROOT / "docs/releases" / f"richter-bverfg-v{version}.md"
    pdf_name = "BVerfG-Testakte-Sauer.pdf"
    if f"/richter-bverfg-v{version}/{pdf_name}" not in notes.read_text(encoding="utf-8"):
        raise ValueError(f"{notes}: Downloadlink für die Testakte fehlt")

    dist.mkdir(parents=True, exist_ok=True)
    if any(dist.iterdir()):
        raise ValueError(f"{dist}: Ausgabeordner muss leer sein")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    files = source_files(ROOT, plugin)
    documents = package_readmes(ROOT, plugin, files, commit)
    target = dist / (plugin.name + ".zip")
    write_zip(target, files, documents=documents)
    verify_zip(target, files, documents=documents)

    pdf = plugin / "testakte/gesamt-pdf/testakte_gesamt.pdf"
    shutil.copyfile(pdf, dist / pdf_name)
    if (dist / pdf_name).read_bytes() != pdf.read_bytes():
        raise ValueError(f"{pdf_name}: Aktenfassung weicht vom Quellstand ab")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    build(parser.parse_args().dist)
