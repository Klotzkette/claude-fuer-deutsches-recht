#!/usr/bin/env python3
"""Baut die Fallakten zu Beratungshilfe und Prozesskostenhilfe aus ihren Quellen.

Ohne --write-cases wird nur geprüft, ob der abgelegte Aktenstand zur Quelle passt.
"""
import argparse
import json

from akteneingang.fallausgaben import case_files
from akteneingang.quellen import ROOT

PLUGIN = "beratungshilfe-prozesskostenhilfe"
BASE = ROOT / PLUGIN
DATA = ROOT / "scripts/data" / PLUGIN
PREFIX = "testakte-kostenhilfe-"
CASES = (
    "erinnerung-oldenburg",
    "verguetung-regensburg",
    "pkh-beschwerde-dortmund",
    "pkh-entscheidung-kassel",
    "mietkaution-kiel",
    "ratenvergleich-bielefeld",
    "strafbefehl-erfurt",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write-cases",
        action="store_true",
        help="Fallakten im Repository aus den Quellen neu setzen",
    )
    args = parser.parse_args()
    proof = BASE / "testakten/aktenbestand.json"
    old = {} if args.write_cases else json.loads(proof.read_text())
    if not args.write_cases and set(old) != set(CASES):
        raise ValueError("Unvollständiger Fallnachweis")
    stats = {}
    for slug in CASES:
        source = DATA / (slug + ".json")
        case = json.loads(source.read_text())
        if case["id"] != slug:
            raise ValueError(slug)
        _, stats[slug] = case_files(
            case, BASE / "testakten", args.write_cases, old.get(slug),
            source=source, prefix=PREFIX,
            overview="Alle Fälle zu Beratungshilfe und Prozesskostenhilfe",
        )
    if args.write_cases:
        proof.parent.mkdir(parents=True, exist_ok=True)
        proof.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(stats)} Fallakten geprüft")


if __name__ == "__main__":
    main()
