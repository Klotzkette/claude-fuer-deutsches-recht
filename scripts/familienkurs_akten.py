"""Quellen und Navigation der fallweise gestuften Familienrechts-Kursausgabe."""

from pathlib import PurePosixPath
import re

from testakte_disclaimer import NOTICE_MARKDOWN


FAMILIENAKTEN = (
    "elternunterhalt-pflegeheim-sozialamtsregress-aachen",
    "familienrecht-sorge-umgang-gewaltschutz-essen",
    "familienrecht-unterhalt-zugewinn-bad-nauheim",
    "familienrecht-wechselmodell-unterhalt-selbststaendige-kiel",
    "familienrecht-zugewinn-kryptowerte-ferienwohnung-passau",
    "nachehelicher-unterhalt-befristung-1578b-muenster",
    "scheidungsdrama",
    "strafrecht-stalking-digitales-kontaktverbot-hannover",
    "unterhalt-berechnungsakte-vollstaendig-rosenheim",
    "unterhalt-stufenklage-selbststaendiger-hamburg",
    "versausgleich-haerte-bgh-schaefer-nuernberg",
    "zugewinnausgleich-familie-bergmann-potsdam",
)
KURSORDNER = {"Grundakte", "Nachlieferung"}
DOWNLOADS = "docs/downloads/familienrecht"
PAKET = "familienrecht-einfuehrungskurs.zip"
README_START = "<!-- BEGIN familienrecht-kursakte -->"
README_ENDE = "<!-- END familienrecht-kursakte -->"


def aktenzip(slug):
    return f"kursakte-{slug}.zip"


def bestandsakte_url(slug):
    """Dieselbe veröffentlichte Vollakte wie in der Downloadtabelle der Fallseite."""
    from akteneingang.verweise import links

    native, _ = links(f"testakten/{slug}")
    url = re.fullmatch(r"\[[^\]]+\]\((https://[^)]+)\)", native)
    if not url or not url[1].endswith(f"/lebensakte-{slug}.zip"):
        raise ValueError(f"{slug}: keine eindeutige öffentliche Bestandsakte")
    return url[1]


def kursabschnitt(slug):
    return (
        f"\n{README_START}\n## Diese Akte im Familienrechtskurs\n\n"
        "Kopieren Sie den Prompt aus dem [Kursstart](Grundakte/Kursstart.md) in einen leeren Chat. "
        "Der kurze Sachverhalt reicht für die erste Antwort. Für die Arbeit mit Unterlagen enthält "
        "derselbe Prompt den GitHub-Download der Bestandsakte. Das Kurspaket bietet zusätzlich "
        "eine ausgewählte Grundakte und eine getrennte Nachlieferung. Darin liegt `Kursstart.md` "
        "direkt im Hauptordner.\n\n"
        f"{NOTICE_MARKDOWN}\n\n"
        f"[Kursakte mit Grundakte und Nachlieferung (ZIP)](../../{DOWNLOADS}/{aktenzip(slug)})\n"
        f"{README_ENDE}\n\n"
    )


def kursreadme_slug(path):
    parts = PurePosixPath(path).parts
    if len(parts) == 3 and parts[0] == "testakten" and parts[1] in FAMILIENAKTEN and parts[2] == "README.md":
        return parts[1]
    return None


def vor_kursverweis(name, content):
    """Löst nur die genau definierte fallbezogene Navigation aus dem späteren Stand."""
    slug = kursreadme_slug(name)
    if not slug or README_START.encode() not in content:
        return content
    data = kursabschnitt(slug).encode()
    if content.count(data) != 1:
        raise ValueError(f"{name}: abweichender oder mehrdeutiger Kursverweis")
    return content.replace(data, b"", 1)
