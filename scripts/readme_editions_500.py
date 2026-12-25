"""Rekonstruiert belegte README-Fassungen für die Prüfung eingefrorener Bestände."""
from base64 import b64decode
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from insolvenzpraxis_paket import vor_scheme_ausgabe

REGISTER = Path("scripts/data/plattform-500-readme-vorfassungen.json")
REGISTER_SHA256 = "309d36ebbae63e3ce8c4faa2f91f298c4935d2773ebad9376b623ef74b8b2058"


@lru_cache(maxsize=4)
def _load(path, size, mtime, ctime):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != REGISTER_SHA256:
        raise ValueError(f"{path}: Prüfsumme des README-Erhaltungsnachweises weicht ab")
    return json.loads(raw)


def rows(root):
    path = root / REGISTER
    if not path.is_file():
        return {}
    stat = path.stat()
    return _load(path, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


# Nur diese zwei Downloadumstellungen betreffen den belegten Plattformstand.
FACHSTAND_22 = {
    "fachanwalt-arbeitsrecht/README.md": "a46d835d56db16fb7afe02a2b9ef66ea31da86e3503c39f1b65e0de2633abff4",
    "steuerrecht-anwalt-und-berater/README.md": "be0660c3c8cf581a2390377a30f04d53e400e559aeaea833d6b4cc2febf4fcb8",
}


def before_fachstand_22(root: Path, name: str, content: bytes) -> bytes:
    if name not in FACHSTAND_22 or sha256(content).hexdigest() != FACHSTAND_22[name]:
        return content
    slug = Path(name).parent.name
    original = content.replace(
        f"/download/qualitaetsrunde-v445.36.22/{slug}.zip".encode(),
        f"/download/paketpflege-20261122-v445.36.9/{slug}.zip".encode(),
    )
    row = rows(root).get(name)
    if row is None or sha256(original).hexdigest() != row["after_sha256"]:
        raise ValueError(f"{name}: Vorfassung der Paketverweise weicht ab")
    return original


def before_platform500(root: Path, name: str, content: bytes) -> bytes:
    """Nur die exakt dokumentierten Endbytes am registrierten Pfad zurückführen."""
    if Path(name).name not in {"README.md", "README.txt"}:
        return content
    content = before_fachstand_22(root, name, content)
    # Die Fachrevision liegt zeitlich nach der Ausgabe 500.
    from werkstatt_edition import before_followup
    content = before_followup(root, name, vor_scheme_ausgabe(name, content))
    row = rows(root).get(name)
    if row is None or sha256(content).hexdigest() != row["after_sha256"]:
        return content
    original = bytearray()
    cursor = 0
    for start, end, prior in row["reverse"]:
        if not cursor <= start <= end <= len(content):
            raise ValueError(f"{name}: ungültiger Bytebereich im README-Erhaltungsnachweis")
        original.extend(content[cursor:start])
        original.extend(b64decode(prior, validate=True))
        cursor = end
    original.extend(content[cursor:])
    if sha256(original).hexdigest() != row["before_sha256"]:
        raise ValueError(f"{name}: Vorfassung stimmt nicht mit ihrem SHA-256-Nachweis überein")
    return bytes(original)
