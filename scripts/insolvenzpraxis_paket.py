"""Grenzen der Insolvenz-Arbeitsmaterialien innerhalb der installierbaren Pakete."""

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


if __name__ == "__main__":
    # Der normale Shell-Paketbau verwendet dieselben exakten Pfade wie der Python-Builder.
    for path in sorted(SEPARATE_ARCHIVE):
        print(path)
