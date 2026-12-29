"""Frühere Werkstatttexte und zugehörige Quellennachweise bytegenau rekonstruieren."""
import gzip
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from readme_editions_500 import before_platform500

PIN = json.loads((Path(__file__).parent / "data/werkstatt-vorfassungen-20261127.json").read_bytes())
PROOF = Path(PIN["path"])
PROOF_SHA256 = PIN["sha256"]
FAMILY_PIN = json.loads((Path(__file__).parent / "data/familienrecht-kurs-vorfassungen.json").read_bytes())
KOSTENHILFE_PIN = json.loads((Path(__file__).parent / "data/kostenhilfe-20261225.json").read_bytes())
CASELAW_PIN = json.loads((Path(__file__).parent / "data/rechtsprechung-20261226.json").read_bytes())
URTEILE_PIN = json.loads((Path(__file__).parent / "data/urteile-20261228.json").read_bytes())
ANKER_PIN = json.loads((Path(__file__).parent / "data/anker-korrektur-20261229.json").read_bytes())
GVG_PIN = json.loads((Path(__file__).parent / "data/gvg-20261229.json").read_bytes())
FORMAT_PIN = json.loads((Path(__file__).parent / "data/formatvorlagen-20261229.json").read_bytes())
HAERTE_PIN = json.loads((Path(__file__).parent / "data/kostenhilfe-haerte-20261229.json").read_bytes())
BEITRAEGE_PIN = json.loads((Path(__file__).parent / "data/beitraege-20261229.json").read_bytes())
SCHREIBWEISE_PIN = json.loads((Path(__file__).parent / "data/werkstatt-schreibweise-20261229.json").read_bytes())
VORSORGE_PIN = json.loads((Path(__file__).parent / "data/kostenhilfe-vorsorge-20261229.json").read_bytes())
FOLLOWUP_PIN = json.loads((Path(__file__).parent / "data/nachpruefung-entscheidungen.json").read_bytes())
CITATION_PIN = json.loads((Path(__file__).parent / "data/entscheidungsnachweise-20261217.json").read_bytes())
FAMILY_PLUGIN = "fachanwalt-familienrecht"
FAMILY_MEGAPROMPT = f"testakten/megaprompts/{FAMILY_PLUGIN}.md"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def is_workshop(name):
    path = Path(name)
    return (path.name in ("werkstatt.md", "werkstatt.txt")
            or path.name.endswith(("-werkstatt.md", "-werkstatt.txt"))
            or (path.parent.name == "werkstattprompts" and path.suffix in (".md", ".txt")
                and path.name != "README.md"))


@lru_cache(maxsize=10)
def _load(path, size, mtime, ctime, expected):
    data = gzip.decompress(path.read_bytes())
    if digest(data) != expected:
        raise ValueError("Prüfbeleg der Werkstatttexte verändert")
    return json.loads(data)


def proof(root, pin=PIN):
    path = root / pin["path"]
    if not path.exists() and not path.parent.exists():
        return {}
    stat = path.stat()
    return _load(path, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, pin["sha256"])


# Die eigenständigen Vergabe-Rollenprompts liegen außerhalb der drei Plugin-Verzeichnisse.
COMPONENT = "vergaberecht-werkstatt"
ROLES = {"bieter": "bieter-unternehmen", "konkurrenten": "konkurrenten-rechtsschutz",
         "vergabestelle": "vergabestelle-behoerden"}
PUBLICATIONS = {
    "insolvenzsachbearbeitung/README.md": "insolvenzsachbearbeitung",
    "strafvollzug-jva/README.md": "strafvollzug-jva",
    f"{COMPONENT}/README.md": COMPONENT,
    "references/leitentscheidungen-anker.md": "repository",
    "ki-native-kanzlei/references/repository/references/leitentscheidungen-anker.md": "ki-native-kanzlei",
    "testakten/megaprompts/richter-verwaltungsgericht.md": "richter-verwaltungsgericht",
    "gerichtsplugins/richter-verwaltungsgericht/references/hauptworkflow-fachpruefung.md": "richter-verwaltungsgericht",
    "gerichtsplugins/richter-verwaltungsgericht/skills/juristischer-argumentationskern/SKILL.md": "richter-verwaltungsgericht",
    "gerichtsplugins/richter-verwaltungsgericht/skills/prozessuale-kniffe-und-rechtsprechungsanker/SKILL.md": "richter-verwaltungsgericht",
}
for suffix, role in ROLES.items():
    PUBLICATIONS[f"{COMPONENT}/vergaberecht-arbeitsprompt-{suffix}.md"] = role
    PUBLICATIONS[f"{COMPONENT}/{role}/README.md"] = role
    PUBLICATIONS[f"{COMPONENT}/skills-index/{role}.md"] = role


def is_reviewed_source(name):
    # Die Registry bindet jeden einzelnen Dateipfad; andere Dateien bleiben unverändert.
    return (is_workshop(name) or name in PUBLICATIONS
            or (name.startswith(COMPONENT + "/") and name.endswith(".md"))
            or name == f"{COMPONENT}/scripts/generate-megaprompt.py")


PRIOR_TAGS = {
    "vergabestelle-behoerden": "qualitaetsrunde-v445.36.18",
    "bieter-unternehmen": "paketpflege-20261122-v445.36.9",
    "konkurrenten-rechtsschutz": "paketpflege-20261122-v445.36.9",
}


def edition_links(name, content, *, activating):
    """Exakte Downloadziele und Versionszeile der drei veröffentlichten Rollenpakete."""
    for role, tag in PRIOR_TAGS.items():
        old = f"/releases/download/{tag}/{role}.zip".encode()
        new = f"/releases/download/qualitaetsrunde-v445.36.19/{role}.zip".encode()
        content = content.replace(old, new) if activating else content.replace(new, old)
        if name == f"{COMPONENT}/skills-index/{role}.md":
            old = f"Pluginstand `v{tag.rsplit('-v', 1)[1]}`".encode()
            new = b"Pluginstand `v445.36.19`"
            content = content.replace(old, new) if activating else content.replace(new, old)
    return content


def family_source(name):
    return name.startswith(FAMILY_PLUGIN + "/") or name == FAMILY_MEGAPROMPT


def followup_rows(root):
    rows = proof(root, FOLLOWUP_PIN).get("files", {})
    updates = proof(root, KOSTENHILFE_PIN).get("files", {})
    # Den Dezember-Nachweis einschließlich seines alten Inhalts-Hashes erhalten.
    rows = rows.copy()
    for name, row in updates.items():
        prior = rows[name]
        if (row["plugin"] != "beratungshilfe-prozesskostenhilfe" or prior["plugin"] != row["plugin"]
                or prior["after_sha256"] != row["before_sha256"]):
            raise ValueError(f"{name}: Kostenhilfe-Fassungen passen nicht zusammen")
        rows[name] = dict(row, prior=prior)
    for pin in (CASELAW_PIN, URTEILE_PIN, ANKER_PIN, GVG_PIN, FORMAT_PIN, HAERTE_PIN, BEITRAEGE_PIN, SCHREIBWEISE_PIN,
                VORSORGE_PIN):
        for name, row in proof(root, pin).get("files", {}).items():
            prior = rows.get(name)
            if prior is not None:
                if row["plugin"] != prior["plugin"] or prior["after_sha256"] != row["before_sha256"]:
                    raise ValueError(f"{name}: Quellenprüfung passt nicht zur Vorfassung")
                row = dict(row, prior=prior)
            rows[name] = row
    return rows


def before_followup(root, name, content, *, plugin=None, expected=None):
    """Nur die konkrete Ausgabe zurückführen. Ältere Prüfketten liefern bereits Zwischenstände."""
    row = followup_rows(root).get(name)
    if row is not None and digest(content) == row["after_sha256"]:
        return restore_reviewed(name, content, row, plugin, expected=expected)
    return content


def citation_rows(root):
    return proof(root, CITATION_PIN).get("files", {})


def before_citations(root, name, content, *, plugin=None):
    """Den exakten Stand vor dem Austausch der Entscheidungsnachweise prüfen."""
    content = before_followup(root, name, content, plugin=plugin)
    row = citation_rows(root).get(name)
    return content if row is None else restore_reviewed(name, content, row, plugin)


def previous(root, name, content, *, plugin=None):
    # Akten-READMEs werden bereits vor der historischen Aktenausgabe geprüft.
    if not (name.startswith("testakten/") and name.endswith("/README.md")):
        content = before_citations(root, name, content, plugin=plugin)
    content = before_platform500(root, name, content)
    if family_source(name):
        record = proof(root, FAMILY_PIN).get("files", {}).get(name)
        if record is not None:
            content = restore_reviewed(name, content, record, plugin)
    if not is_reviewed_source(name):
        return content
    row = proof(root).get("files", {}).get(name)
    if row is None:
        return content
    if "activated_sha256" in row and digest(content) == row["activated_sha256"]:
        content = edition_links(name, content, activating=False)
    return restore_reviewed(name, content, row, plugin)


def restore_reviewed(name, content, row, plugin, *, expected=None):
    if plugin is not None and plugin != row["plugin"]:
        raise ValueError(f"{name}: Werkstatttext gehört zu anderem Plugin")
    if digest(content) != row["after_sha256"]:
        raise ValueError(f"{name}: Werkstatttext seit der dokumentierten Prüfung verändert")
    pieces = []
    cursor = 0
    for start, end, old_text in row["reverse"]:
        if not cursor <= start <= end <= len(content):
            raise ValueError(f"{name}: ungültige Position im Nachweis der Vorfassung")
        pieces.extend((content[cursor:start], old_text.encode("utf-8")))
        cursor = end
    pieces.append(content[cursor:])
    original = b"".join(pieces)
    if digest(original) != row["before_sha256"]:
        raise ValueError(f"{name}: Vorfassung des Werkstatttexts nicht bytegleich rekonstruierbar")
    if "prior" in row:
        # Auch für ein Prüfprofil mit Zwischenstand die ganze Kette validieren.
        earliest = restore_reviewed(name, original, row["prior"], plugin, expected=expected)
        return original if row["before_sha256"] == expected else earliest
    return original


def vor_beitraegen(root, name, content, plugin):
    for pin in (VORSORGE_PIN, SCHREIBWEISE_PIN, BEITRAEGE_PIN):
        record = proof(root, pin).get("files", {}).get(name)
        if record is not None:
            content = restore_reviewed(name, content, record, plugin)
    return content


def prompt_review_digest(root, path, plugin):
    """Den Stand des Prüfprofils vor den Gegenproben mit beiden Hashes belegen."""
    name = path.relative_to(root).as_posix()
    return digest(vor_beitraegen(root, name, path.read_bytes(), plugin))


def preserved_in_release(root, scope, source, expected, plugin):
    """Einen erhaltenen Prompt nur im unveränderten, früher veröffentlichten Scope prüfen."""
    canonical = json.dumps(scope, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    name = source.relative_to(root).as_posix()
    if digest(canonical) == BEITRAEGE_PIN["prior_scopes"].get(scope["tag"]):
        record = proof(root, BEITRAEGE_PIN).get("files", {}).get(name)
        if record and record["before_sha256"] == expected:
            return digest(vor_beitraegen(root, name, source.read_bytes(), plugin)) == expected
    if digest(canonical) == CASELAW_PIN["prior_scopes"].get(scope["tag"]):
        record = proof(root, CASELAW_PIN).get("files", {}).get(name)
        if not record or record["before_sha256"] != expected:
            return False
        data = vor_beitraegen(root, name, source.read_bytes(), plugin)
        return digest(restore_reviewed(name, data, record, plugin)) == expected
    prior = proof(root).get("prior_scopes", {}).get(scope["tag"])
    if digest(canonical) != prior:
        return False
    record = proof(root)["files"].get(name)
    if record is None or record["before_sha256"] != expected:
        return False
    return digest(previous(root, name, source.read_bytes(), plugin=plugin)) == expected


def validate_family(root):
    family = proof(root, FAMILY_PIN).get("files", {})
    for name, row in family.items():
        if not family_source(name) or row["plugin"] != FAMILY_PLUGIN:
            raise ValueError(f"{name}: kein zulässiger Nachweis für den Familienrechtskurs")
        reviewed = before_citations(root, name, (root / name).read_bytes(), plugin=FAMILY_PLUGIN)
        current = before_platform500(root, name, reviewed)
        restore_reviewed(name, current, row, FAMILY_PLUGIN)
    return len(family)


def validate_all(root):
    for name, row in followup_rows(root).items():
        restore_reviewed(name, (root / name).read_bytes(), row, row["plugin"])
    validate_family(root)
    for name, row in citation_rows(root).items():
        before_citations(root, name, (root / name).read_bytes(), plugin=row["plugin"])
    rows = proof(root).get("files", {})
    for name, row in rows.items():
        if not is_reviewed_source(name):
            raise ValueError(f"{name}: kein registrierbarer Werkstatttext oder Downloadverweis")
        previous(root, name, (root / name).read_bytes(), plugin=row["plugin"])
    return len(rows)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(f"{validate_all(root)} Werkstatt-Vorfassungen und {validate_family(root)} Familienkurs-Fassungen geprüft.")
