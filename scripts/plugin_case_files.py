"""Quelldateien und Lesefassungen der eigenständigen pluginlokalen Arbeitsakten."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from testakte_zip_common import working_dump_flat_pairs

WOLKENWERFT = "jugendmedienschutz-und-medienangebote"


def has_plugin_local_testakte(directory: Path) -> bool:
    testakte = directory / "testakte"
    if not testakte.is_dir():
        return False
    return any(
        not {"downloads", "pruefung"} & set(path.relative_to(testakte).parts)
        for path, _ in working_dump_flat_pairs(testakte, include_gesamt_pdf=False)
    )


def combined_pdf(testakte: Path) -> Path:
    if testakte.parent.name == WOLKENWERFT:
        return testakte / "downloads/testakte-jugendmedien-wolkenwerft-gesamt.pdf"
    return testakte / "gesamt-pdf/testakte_gesamt.pdf"


def wolkenwerft_inventory(testakte: Path, group: str) -> list[tuple[Path, str]]:
    """Verwendet die geprüften 34 Originale bzw. ihre 33 gesetzten Einzellesefassungen."""
    inventory = json.loads((testakte / "bestand.json").read_bytes())
    pairs = []
    for row in inventory[group]:
        path = (testakte / row["file"]).resolve()
        if not path.is_relative_to(testakte.resolve()) or hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Wolkenwerft: Aktenbestand weicht ab: {row['file']}")
        pairs.append((path, path.name))
    return pairs


def source_pairs(testakte: Path, *, include_gesamt_pdf: bool) -> list[tuple[Path, str]]:
    if testakte.parent.name == WOLKENWERFT:
        pairs = wolkenwerft_inventory(testakte, "originals")
        if include_gesamt_pdf:
            pdf = combined_pdf(testakte)
            pairs.append((pdf, pdf.name))
        return pairs
    return working_dump_flat_pairs(testakte, include_gesamt_pdf=include_gesamt_pdf)
