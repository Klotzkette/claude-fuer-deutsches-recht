"""Grenzen der Insolvenz-Arbeitsmaterialien innerhalb der installierbaren Pakete."""

from hashlib import sha256

PLUGIN = "fachanwalt-insolvenz-sanierungsrecht"
BESTAND = {
    "KI in der Insolvenzpraxis – Prüfung der Insolvenzreife": (
        "Bestandsakte – Keramikfabrik Cottbus", "lebensakte-insolvenzreife-keramikfabrik-cottbus.zip"),
    "KI in der Insolvenzpraxis – Forderungsprüfung": (
        "Bestandsakte – Rheinsteg Handwerk Köln", "lebensakte-insolvenzforderungen-handwerk-koeln.zip"),
    "KI in der Insolvenzpraxis – Schlussbericht": (
        "Bestandsakte – Nordlicht Handels GmbH Kiel", "lebensakte-insolvenzverwaltung-nordlicht-handels-kiel.zip"),
}
SEPARATE_ARCHIVE = frozenset(f"{thema}/Testakten/{fall}/{datei}" for thema, (fall, datei) in BESTAND.items())


# Die geschützte Ausgabe des Fachbereichs bleibt neben dem aktiven Einzelpaket
# reproduzierbar. Nur diese beiden exakt belegten Fassungen zurückführen.
SCHEME_TAG = "qualitaetsrunde-v445.36.21"


def vor_scheme_ausgabe(name, data):
    if name == f"{PLUGIN}/README.md" and sha256(data).hexdigest() == (
        "d34b39dd2c252a3cf0e6669c2244640cbee64053046861bf5a7fcf16dcc10178"
    ):
        old = data.replace(f"/download/{SCHEME_TAG}/{PLUGIN}.zip".encode(),
                           f"/download/insolvenz-fachbereich-v445.36.10/{PLUGIN}.zip".encode())
        expected = "cc0aa8245482efb990504f0c53d9fcf6d3f0d628feafbcd1bd825dab397dbd9a"
    elif name == f"{PLUGIN}/.claude-plugin/plugin.json" and sha256(data).hexdigest() == (
        "e3ea23a3b54081f3a06d0c3c631e23508c2f0f325233816bed4dbea8f614a095"
    ):
        old = data.replace(b'"version": "445.36.21"', b'"version": "445.36.10"', 1)
        expected = "60309cb2bac8fbf8e10bf5691530ad16306e9e2fe59794f58ab5e6a60f28970c"
    else:
        return data
    if sha256(old).hexdigest() != expected:
        raise ValueError(f"{name}: Vorfassung der Insolvenz-Ausgabe weicht ab")
    return old


if __name__ == "__main__":
    for path in sorted(SEPARATE_ARCHIVE):
        print(path)
