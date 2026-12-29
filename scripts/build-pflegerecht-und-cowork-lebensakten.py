#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Erzeugt deterministisch die drei Multi-Format-Lebensakten für Pflegerecht SGB XI und Cowork
inklusive Grundakte/ in Original-ZIP UND Einzel-PDF-ZIP sowie Gesamt-PDF."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

from lebenswelt_engine import assemble_case_bundle


def main() -> None:
    dist_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "dist"
    spec_path = SCRIPTS / "data" / "lebensakten-2026-12" / "pflegerecht_und_cowork_lebensakten.json"
    specs = json.loads(spec_path.read_text(encoding="utf-8"))
    for sp in specs:
        res = assemble_case_bundle(sp, REPO_ROOT / "testakten", dist_dir)
        print(
            f"[OK] {res['slug']}: {res['native_files']} Originaldateien, "
            f"{res['pdf_files']} Einzel-PDFs, {res['pages']} Seiten"
        )


if __name__ == "__main__":
    main()
