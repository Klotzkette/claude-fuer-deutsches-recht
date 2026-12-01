"""Belegt die ModeFuchs-Vorfassungen für den historischen Aktenvergleich."""

from hashlib import sha256
from pathlib import Path

ORDNER = Path("quality/plugin-consolidation/2026-11-30-modefuchs")
REGISTER_SHA256 = "65ea76ae93071a5dfab1b51b959153a14e8563f5b41afd2f40f2da8d16e7bd00"
KATALOG = "testakten/README.md"
FALL = "testakten/inkasso-zahlungsklage-modefuchs/"
KORRESPONDENZ = "scripts/fixtures/modefuchs/korrespondenz.json"
ZEILENANFANG = b"| [`inkasso-zahlungsklage-modefuchs/`]("


def eintrag(root, name, geprueft):
    if name not in (KATALOG, KORRESPONDENZ) and not name.startswith(FALL):
        return None
    ort = root / ORDNER
    if not ort.exists():  # Historische Checkouts und isolierte Prüffixtures
        if (root / "scripts/modefuchs_erhaltungsfassungen.py").is_file():
            raise ValueError("ModeFuchs-Erhaltungsnachweis fehlt")
        return None
    register = geprueft(ort / "bestand.json", REGISTER_SHA256)
    if name == KATALOG:
        return register["katalog"]
    return register["dateien"].get(name)


def vorher(root, name, data, geprueft):
    beleg = eintrag(root, name, geprueft)
    if beleg is None:
        return data
    if sha256(data).hexdigest() != beleg["nachher"]:
        raise ValueError(f"{name}: Fassung weicht vom ModeFuchs-Erhaltungsnachweis ab")
    if name == KATALOG:
        zeilen = data.splitlines(keepends=True)
        treffer = [i for i, zeile in enumerate(zeilen) if zeile.startswith(ZEILENANFANG)]
        if len(treffer) != 1 or sha256(zeilen[treffer[0]]).hexdigest() != beleg["fallzeile_sha256"]:
            raise ValueError(f"{name}: ModeFuchs-Katalogzeile nicht eindeutig belegt")
        zeilen[treffer[0]] = beleg["vorherige_fallzeile"].encode("utf-8")
        alt = b"".join(zeilen)
    else:
        ort = root / ORDNER
        register = geprueft(ort / "bestand.json", REGISTER_SHA256)
        archiv = geprueft(ort / "urkunden.xz", register["archiv_sha256"])
        start, umfang = beleg["archivposition"]
        if start < 0 or umfang < 1 or start + umfang > len(archiv):
            raise ValueError(f"{name}: ModeFuchs-Archivposition außerhalb des Nachweises")
        alt = archiv[start:start + umfang]
    if sha256(alt).hexdigest() != beleg["vorher"]:
        raise ValueError(f"{name}: ModeFuchs-Vorfassung nicht bytegleich erhalten")
    return alt
