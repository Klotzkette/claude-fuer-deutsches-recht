#!/usr/bin/env python3
"""Baut die fiktive Stromforderungsakte aus ihren redaktionellen Quellen."""
import argparse
import json

from akteneingang.fallausgaben import case_files
from akteneingang.quellen import ROOT

PLUGIN = "fachanwalt-bank-kapitalmarktrecht"
SLUG = "schufa-meldeakte"
DATA = ROOT / "scripts" / "data" / PLUGIN / f"{SLUG}.json"
BASE = ROOT / PLUGIN / "testakten"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Ausgaben neu erzeugen")
    args = parser.parse_args()
    proof = BASE / "aktenbestand.json"
    previous = None if args.write else json.loads(proof.read_text())
    spec = json.loads(DATA.read_text())
    if spec["id"] != SLUG:
        raise ValueError(f"Unerwartete Aktenkennung: {spec['id']}")
    _, stats = case_files(
        spec, BASE, args.write, previous, source=DATA, prefix="testakte-",
        overview="Testakte und SCHUFA-Praxisprompt",
    )
    if args.write:
        proof.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    print(f"{stats['aktenstuecke']} Aktenstücke und {stats['seiten']} PDF-Seiten geprüft")


if __name__ == "__main__":
    main()
