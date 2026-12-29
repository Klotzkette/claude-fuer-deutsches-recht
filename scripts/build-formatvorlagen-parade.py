#!/usr/bin/env python3
"""Erzeugt die 23 bearbeitbaren Beispiele und ihr Gesamt-PDF aus Markdown."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
NAME = "formatvorlagen-paradebeispiele"


def main():
    files = sorted((ROOT / "testakten" / NAME).glob("*/*.md"))
    if len(files) != 23:
        raise ValueError(f"{len(files)} statt 23 Markdown-Vorlagen")
    with tempfile.TemporaryDirectory() as work:
        for md in files:
            target = Path(work) / md.with_suffix(".odt").name
            subprocess.run(["pandoc", "-f", "markdown-smart-yaml_metadata_block",
                            "-t", "odt", str(md), "-o", str(target)],
                           env=dict(os.environ, SOURCE_DATE_EPOCH="1798502400"), check=True)
            with zipfile.ZipFile(target) as doc:
                if doc.testzip() or b"text:outline-level" not in doc.read("content.xml"):
                    raise ValueError(f"Unvollständige ODT-Datei für {md.name}")
        for md in files:
            odt = md.with_suffix(".odt")
            odt.write_bytes((Path(work) / odt.name).read_bytes())
    subprocess.run([sys.executable, str(ROOT / "scripts/build-testakte-gesamt-pdf.py"), NAME],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
