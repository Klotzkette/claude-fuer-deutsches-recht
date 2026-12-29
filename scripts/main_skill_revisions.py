"""Geprüfte Hauptskill-Fortschreibung bei unveränderten historischen Nachweisen.

Historische Hashes werden gegen die archivierte Vorfassung geprüft. Die neue
Fassung, ihre konkrete Redaktion und ihre lokalen Quellenkarten sind separat
gebunden. Dieser Nachweis behauptet weder eine Vollprüfung sämtlicher Quellen
noch einen Live-Modelltest und gilt ausschließlich für benannte Hauptskills.
"""
from __future__ import annotations

from consolidation_editions import previous as previous_edition, previous_file, register as edition_register, retained_entries

import hashlib
import json
import os
import re
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

REGISTRY = "quality/hauptskills-2026-11-18/revisionen.json"
ARCHIVE = "quality/hauptskills-2026-11-18/bestand/"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inside(root, relative):
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise ValueError("Hauptskill-Nachweis: ungültiger Pfad")
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts or (root / path).is_symlink():
        raise ValueError("Hauptskill-Nachweis: unzulässiger Pfad")
    target = (root / path).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("Hauptskill-Nachweis: Pfadausbruch")
    return target


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Hauptskill-Nachweis: doppeltes Feld {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def index(root):
    path = root / REGISTRY
    if not path.is_file():
        return {}
    record = load(path)
    if record.get("schema_version") != 1 or record.get("method") != "main_workflow_revision":
        raise ValueError("Hauptskill-Nachweis: falsche Version oder Prüfmethode")
    result = {}
    for row in record.get("files", []):
        relative = row.get("path")
        if relative in result:
            raise ValueError("Hauptskill-Nachweis: doppelte Datei")
        inside(root, relative)
        result[relative] = row
    if not result:
        raise ValueError("Hauptskill-Nachweis: leere Fortschreibung")
    return result


def before_notariat_marketplace_count(root, path, current, *, plugin=None):
    """Rekonstruiert die zwei generierten Zähler vor Aufnahme des allgemeinen Notariats."""
    if path.name != "README.md" or b"<!-- BEGIN direkt-loslegen (autogen) -->" not in current:
        return current
    catalog = load(root / ".claude-plugin/marketplace.json")["plugins"]
    catalog += retained_entries(root, catalog)
    additions = {"allgemeines-notariat", "aktenanleger", "umwandlungssteuerrecht"}
    present = {row["name"] for row in catalog} & additions
    # Nur die zwei tatsächlich dokumentierten Erweiterungsstände sind umkehrbar.
    count = 315 if present == additions else 313
    sentence = f"Dieses Plugin gehört zum Marketplace mit {count} Plugins.".encode()
    if sentence not in current:
        return current
    begin = b"<!-- BEGIN direkt-loslegen (autogen) -->\n"
    end = b"\n<!-- END direkt-loslegen (autogen) -->"
    if current.count(begin) != 1 or current.count(end) != 1:
        return current
    prefix, _, rest = current.partition(begin)
    block, delimiter, suffix = rest.partition(end)
    start = b"\n" + sentence + " Für die Installation nimm das Einzel-ZIP.".encode()
    notice = b"\n> Marketplace-Hinweis: " + sentence + b" Das Sammelpaket "
    if not delimiter or block.count(start) != 1 or block.count(notice) != 1:
        return current

    if "allgemeines-notariat" not in present:
        return current
    relative = path.relative_to(root).as_posix()
    if not any((not plugin or item["name"] == plugin)
               and item["name"] not in additions
               and relative == (Path(item["source"]) / "README.md").as_posix()
               for item in catalog):
        return current
    for anchor in (start, notice):
        block = block.replace(anchor, anchor.replace(str(count).encode(), b"312"), 1)
    return prefix + begin + block + end + suffix


def before_case_index_addition(root, path, current, addition):
    """Entfernt nur den belegten Falltabelleneintrag und setzt dessen Zähler zurück."""
    from release_routing import RELEASE_BASE, case_asset_url, scoped_asset_url

    slug = addition["slug"]
    count = addition["previous_count"]
    urls = {suffix: case_asset_url(slug, suffix, root=root) for suffix in ("", "-einzelpdfs")}
    revision = addition.get("download_revision")
    if revision:
        previous_tag = revision["previous_tag"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", previous_tag):
            raise ValueError("Ungültiger historischer Release-Tag der Fallzeile")
        historical = {suffix: f"{RELEASE_BASE}/download/{previous_tag}/testakte-{slug}{suffix}.zip"
                      for suffix in urls}
        if digest(current) == revision["after_sha256"]:
            for suffix, url in urls.items():
                # Der geprüfte Release-Link bleibt auch bei einer lokalen Neuausgabe im Register.
                url = scoped_asset_url(f"testakte-{slug}{suffix}.zip", root=root) or url
                if current.count(url.encode()) != 1:
                    raise ValueError("Downloadlink der fortgeschriebenen Fallzeile nicht eindeutig")
                current = current.replace(url.encode(), historical[suffix].encode(), 1)
        urls = historical
    # Der Neuralis-Nachtrag aktualisiert auch die vier ausgeschriebenen
    # Zähler der Anleitung. Die rekonstruierte Fassung muss anschließend
    # unverändert zum bereits registrierten Hash des Tabellen-Nachtrags passen.
    if "summary_sha256" in addition and digest(current) == addition["summary_sha256"]:
        if slug != "neuralis-medtech-erlangen-gestaltungsakte" or count != 12:
            raise ValueError("Unbekannte Fortschreibung der Aktenzahlen")
        for updated, previous in (
            ("13 zugeordneten Fallakten", "zwölf zugeordneten Fallakten"),
            ("Die 13 Fallakten", "Die zwölf Fallakten"),
            ("13 practice cases", "Twelve practice cases"),
            ("13 gesonderte Fallakten", "zwölf gesonderte Fallakten"),
        ):
            if current.count(updated.encode()) != 1:
                raise ValueError("Aktenzahl im Überblick weicht vom geprüften Nachtrag ab")
            current = current.replace(updated.encode(), previous.encode(), 1)
    if (not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug)
            or type(count) is not int or count < 2 or digest(current) != addition["after_sha256"]):
        raise ValueError("Unbelegte Erweiterung des Testaktenindexes")
    case = inside(root, "testakten/" + slug)
    title = (case / "README.md").read_text(encoding="utf-8").splitlines()[0]
    if title != "# " + addition["title"]:
        raise ValueError("Titel der registrierten Testakte stimmt nicht")
    base = Path(os.path.relpath(case, path.parent)).as_posix()
    cells = [f"[{title[2:]}]({base}/README.md)",
             f"[Gesamt-PDF]({base}/gesamt-pdf/{slug}_gesamt.pdf)"]
    for suffix in ("", "-einzelpdfs"):
        name = f"testakte-{slug}{suffix}.zip"
        cells.append(f"[`{name}`]({urls[suffix]})")
    line = ("| " + " | ".join(cells) + " |\n").encode()
    def counter(n):
        return f"[{n} zugeordnete Akten](#zugeordnete-testakten)".encode()
    if current.count(line) != 1 or current.count(counter(count + 1)) != 1:
        raise ValueError("Fallzeile oder Aktenzähler weichen vom geprüften Index ab")
    return current.replace(line, b"", 1).replace(counter(count + 1), counter(count), 1)


def before_skill_overview_revision(current, archived, revision):
    """Rekonstruiert den archivierten Wortlaut einer einzelnen Tabellenzelle."""
    begin = b"<!-- BEGIN SKILLS-OVERVIEW (auto-generated) -->"
    end = b"<!-- END SKILLS-OVERVIEW (auto-generated) -->"
    row = re.compile(
        rb"^\| \[`" + re.escape(revision["skill"].encode()) + rb"`\]\([^)\r\n]+\) \| "
        rb"((?:\\\||[^|\r\n])+?) \| \[MD herunterladen / Download MD\]\([^)\r\n]+\) \|$", re.M
    )

    def description_cell(content):
        if content.count(begin) != 1 or content.count(end) != 1:
            raise ValueError("Skillübersicht fehlt oder ist nicht eindeutig")
        matches = list(row.finditer(content, content.index(begin) + len(begin), content.index(end)))
        if len(matches) != 1:
            raise ValueError("Beschreibungszelle des registrierten Skills fehlt oder ist nicht eindeutig")
        return matches[0]

    if digest(current) != revision["after_sha256"]:
        raise ValueError("README weicht von der belegten Skillübersicht ab")
    start, stop = description_cell(current).span(1)
    previous = current[:start] + description_cell(archived).group(1) + current[stop:]
    if previous == current or digest(previous) != revision["before_sha256"]:
        raise ValueError("README-Fortschreibung verändert mehr als die registrierte Beschreibungszelle")
    return previous


def replace_readme_package_urls(content, urls):
    from release_routing import RELEASE_BASE
    pattern = re.compile(re.escape(RELEASE_BASE) + r"/(?:latest/download|download/[^/\s)]+)/([a-z0-9.-]+\.zip)")
    return pattern.sub(lambda match: urls.get(match[1]) or match[0], content.decode()).encode()


def metadata_previous_bytes(root, path, *, plugin=None, expected_hash=None):
    """Rekonstruiert belegte README- und Manifeststände samt Veröffentlichungslinks."""
    relative = path.relative_to(root).as_posix()
    registry = root / REGISTRY
    if not registry.exists():
        return None
    matches = [r for r in load(registry).get("integration_files", []) if r.get("path") == relative]
    if not matches:
        return None
    if len(matches) != 1:
        raise ValueError("Doppelte Metadatenfortschreibung")
    row = matches[0]
    if row.get("method") != "release_metadata_only" or (plugin and row.get("plugin") != plugin):
        raise ValueError("Unzulässige Metadatenfortschreibung")
    entry = next((p for p in load(root / ".claude-plugin/marketplace.json")["plugins"] if p["name"] == row["plugin"]), None)
    if entry is None:
        raise ValueError("Metadatenplugin fehlt")
    source = inside(root, entry["source"])
    if row.get("archive") != ARCHIVE + relative + ".txt":
        raise ValueError("Falscher Metadatenarchivpfad")
    old = inside(root, row["archive"]).read_bytes()
    current = previous_file(root, path)
    package_revision = row.get("package_route_revision")
    if path == source / "README.md":
        from release_routing import RELEASE_BASE, scoped_asset_url
        native = entry["name"] + ".zip"
        names = (native, entry["name"] + "-portable.zip")
        urls = {name: scoped_asset_url(name, root=root) for name in names}
        if package_revision is not None:
            previous_tag = package_revision["previous_tag"]
            published_tag = package_revision["published_tag"]
            if not all(re.fullmatch(r"[a-z0-9][a-z0-9.-]*", tag) for tag in (previous_tag, published_tag)):
                raise ValueError("Unbelegte Fortschreibung der README-Paketziele")
            previous_urls = {name: f"{RELEASE_BASE}/download/{previous_tag}/{name}" for name in names}
            published_urls = {name: f"{RELEASE_BASE}/download/{published_tag}/{name}" for name in names}
            prior = replace_readme_package_urls(current, previous_urls)
            published = replace_readme_package_urls(prior, published_urls)
            if prior == published or digest(published) != package_revision["after_sha256"]:
                raise ValueError("Geplante Umschaltung der README-Paketziele weicht vom Nachweis ab")
            if (urls[native] not in {previous_urls[native], published_urls[native]}
                    or current not in (prior, published) or replace_readme_package_urls(prior, urls) != current):
                raise ValueError("README-Paketziele weichen vom aktiven Release ab")
            current, urls = prior, previous_urls
    elif package_revision is not None:
        raise ValueError("README-Paketziele außerhalb des Plugin-README")
    before_package_route = current
    overview = row.get("skill_overview_revision")
    if overview is not None:
        if path != source / "README.md":
            raise ValueError("Skillübersicht außerhalb des Plugin-README")
        current = before_skill_overview_revision(current, old, overview)
    before_overview = current
    if path == source / "README.md":
        current = before_notariat_marketplace_count(root, path, current, plugin=row["plugin"])
    before_count = current
    addition = row.get("case_index_addition")
    if addition is not None:
        if path != source / "README.md":
            raise ValueError("Aktenindex außerhalb des Plugin-README")
        current = before_case_index_addition(root, path, current, addition)
    last_reviewed = current
    followup = row.get("publication_followup")
    if followup is not None:
        archive = "quality/paketnavigation-2026-11-19/bestand/" + relative + ".txt"
        if followup.get("previous_archive") != archive or digest(current) != followup.get("after_sha256"):
            raise ValueError("Unbelegte Fortschreibung der Paketmetadaten")
        last_reviewed = inside(root, archive).read_bytes()
    if digest(old) != row.get("before_sha256") or digest(last_reviewed) != row.get("after_sha256"):
        raise ValueError("Metadatenfortschreibung seit Prüfung verändert")
    if path == source / "README.md":
        if replace_readme_package_urls(old, urls) != current:
            raise ValueError("README-Fortschreibung verändert mehr als eigene Paketlinks")
    elif path in {source / p for p in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "plugin.json")}:
        before = json.loads(old, object_pairs_hook=unique_object)
        after = json.loads(current, object_pairs_hook=unique_object)
        before["version"] = entry["version"]
        if before != after or after.get("name") != entry["name"]:
            raise ValueError("Manifest-Fortschreibung verändert mehr als die Paketversion")
    else:
        raise ValueError("Keine zulässige Release-Metadatendatei")
    if (overview is not None or package_revision is not None) and expected_hash is not None:
        for edition in (before_package_route, before_overview, before_count):
            if digest(edition) == expected_hash:
                return edition
    if addition is not None and digest(current) == expected_hash:
        return current
    if expected_hash is not None and digest(last_reviewed) == expected_hash:
        return last_reviewed
    return old


def previous_bytes(root, path, *, plugin=None):
    """Validierte Vorfassung oder None; kein allgemeines Hash-Override."""
    root, path = Path(root).resolve(), Path(path).resolve()
    relative = path.relative_to(root).as_posix()
    row = index(root).get(relative)
    if row is None:
        metadata = metadata_previous_bytes(root, path, plugin=plugin)
        if metadata is not None:
            return metadata
        from package_link_revisions import previous_bytes as package_previous_bytes
        return package_previous_bytes(root, path, plugin=plugin)
    name = row.get("plugin")
    if plugin is not None and name != plugin:
        raise ValueError(f"{relative}: Hauptskill-Nachweis gehört zu anderem Plugin")
    catalog = load(root / ".claude-plugin/marketplace.json")["plugins"]
    sources = {p["name"]: p["source"] for p in catalog + retained_entries(root, catalog)}
    profiles = load(root / "scripts/data/werkstatt-visualisierung-profile.json")["plugins"]
    for retired, entry in edition_register(root).get("retired", {}).items():
        profiles[retired] = {"entry_skills": [entry["entry_skill"]]}
    try:
        expected = inside(root, sources[name]) / "skills" / profiles[name]["entry_skills"][0] / "SKILL.md"
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(f"{relative}: Hauptskill ist nicht registriert") from exc
    if path != expected.resolve():
        raise ValueError(f"{relative}: Fortschreibung darf nur den registrierten Hauptskill betreffen")
    archive_name = ARCHIVE + relative + ".txt"
    if row.get("archive") != archive_name:
        raise ValueError(f"{relative}: falscher Archivpfad")
    old = inside(root, archive_name).read_bytes()
    current = previous_file(root, path)
    last_reviewed = before_fachaufnahme(root, path, current, plugin=name)
    last_reviewed = before_patentanmelder(root, path, last_reviewed, plugin=name)
    followup = row.get("publication_followup")
    if followup is not None:
        archive = "quality/paketnavigation-2026-11-19/bestand/" + relative + ".txt"
        if followup.get("previous_archive") != archive or digest(current) != followup.get("after_sha256"):
            raise ValueError("Unbelegte Fortschreibung der Paketmetadaten")
        last_reviewed = inside(root, archive).read_bytes()
    if digest(old) != row.get("before_sha256") or digest(last_reviewed) != row.get("after_sha256"):
        raise ValueError(f"{relative}: Hauptskill-Vorfassung oder Neufassung seit Prüfung verändert")
    if old == current:
        raise ValueError(f"{relative}: unveränderte Datei als Fortschreibung deklariert")
    review_path = row.get("review_path", "")
    if not review_path.startswith("quality/hauptskills-2026-11-18/") or not review_path.endswith(("-review.json", "-reviews.json", "-pruefungen.json")):
        raise ValueError(f"{relative}: unzulässiger Einzelprüfungsbeleg")
    raw = inside(root, review_path).read_bytes()
    if digest(raw) != row.get("review_sha256"):
        raise ValueError(f"{relative}: Einzelprüfungsbeleg verändert")
    reviews = json.loads(raw, object_pairs_hook=unique_object)
    matches = [r for r in reviews if r.get("path") == relative and r.get("plugin") == name]
    if len(matches) != 1:
        raise ValueError(f"{relative}: eindeutige Einzelprüfung fehlt")
    review = matches[0]
    if any(review.get(key) != row.get(key) for key in ("before_sha256", "after_sha256")):
        raise ValueError(f"{relative}: Einzelprüfung erfasst nicht die Fortschreibung")
    if (not isinstance(review.get("changes"), list) or not review["changes"]
            or any(not isinstance(s, str) or not s.strip() for s in review["changes"])):
        raise ValueError(f"{relative}: konkrete redaktionelle Änderungen fehlen")
    scenario = review.get("scenario", {})
    if any(not isinstance(scenario.get(k), str) or not scenario[k].strip()
           for k in ("input", "expected_result", "new_information")):
        raise ValueError(f"{relative}: fachlicher Fortsetzungsfall fehlt")
    if not review.get("source_scope") or not review.get("review_method"):
        raise ValueError(f"{relative}: Prüfverfahren oder Quellengrenze fehlt")
    references = row.get("references", {})
    if not references and review.get("inline_source_cards") is not True:
        raise ValueError(f"{relative}: lokale oder ausdrücklich integrierte Quellenkarte fehlt")
    if references and (review.get("reference") not in references
                       or references[review["reference"]] != review.get("reference_sha256")):
        raise ValueError(f"{relative}: Quellenkarte nicht in der Einzelprüfung gebunden")
    source = inside(root, sources[name])
    for ref, expected_hash in references.items():
        refpath = inside(root, ref)
        if not refpath.is_relative_to(source / "references") or refpath.suffix != ".md":
            raise ValueError(f"{relative}: Quellenkarte liegt außerhalb des Plugins")
        reference = previous_edition(root, ref, refpath.read_bytes(), plugin=name)
        if digest(reference) != expected_hash:
            raise ValueError(f"{relative}: lokale Arbeits- und Quellenkarte verändert")
    return old


FACHKORREKTUREN = "quality/fachkorrekturen-2026-11-23"
FACHRUNDE_NOVEMBER = "quality/fachkorrekturen-2026-11-24"
FACHKORREKTUR_PFADE = dict.fromkeys(("gesellschaft-und-gruendung", "migrationsrecht"), FACHRUNDE_NOVEMBER)
FACHKORREKTUR_PFADE["schufa"] = "quality/fachkorrekturen-2026-12-02"
FACHKORREKTUR_PFADE["kostenhilfe"] = "quality/fachkorrekturen-2026-12-13"
FACHKORREKTUR_PFADE["steuerrecht"] = "quality/fachkorrekturen-2026-12-16"
FACHRUNDE_DEZEMBER = "quality/fachkorrekturen-2026-12-16"
FACHKORREKTUR_PFADE["sozialrecht-grundsicherung"] = FACHRUNDE_DEZEMBER
FACHKORREKTUR_PFADE["wirtschaftsrecht-rechtsstand"] = FACHRUNDE_DEZEMBER
FACHKORREKTUR_PFADE["vergaberecht"] = FACHRUNDE_DEZEMBER
FACHKORREKTUR_PFADE["bekanntgabe-einladung"] = FACHRUNDE_DEZEMBER
FACHKORREKTUR_PFADE["zivilprozess-schwellen"] = FACHRUNDE_DEZEMBER
FACHKORREKTUR_PFADE["oeffentliche-fristen"] = FACHRUNDE_DEZEMBER
FACHKORREKTUR_PFADE["scheme-anerkennung"] = "quality/fachkorrekturen-2026-12-22"
FACHKORREKTUR_PFADE["aueg-rechtsfolgen"] = "quality/fachkorrekturen-2026-12-25"
FACHKORREKTUR_PFADE["mindestlohn-minijob-drv"] = "quality/fachkorrekturen-2026-12-25"
FACHKORREKTUR_PFADE["gwb-losbildung"] = "quality/fachkorrekturen-2026-12-25"
FACHKORREKTUR_REGISTER = {
    "aueg-rechtsfolgen": {"fachanwalt-arbeitsrecht"},
    "mindestlohn-minijob-drv": {"arbeitsrecht", "steuerrecht-anwalt-und-berater"},
    "gwb-losbildung": {"fachanwalt-vergaberecht"},
    "scheme-anerkennung": {"fachanwalt-insolvenz-sanierungsrecht"},
    "oeffentliche-fristen": {"fachanwalt-agrarrecht", "fachanwalt-verwaltungsrecht", "strafbefehl-verteidiger", "verkehrsowi-verteidiger"},
    "sozialrecht-grundsicherung": {"fachanwalt-sozialrecht", "selbstvertreter-sozialgericht"},
    "wirtschaftsrecht-rechtsstand": {"fachanwalt-insolvenz-sanierungsrecht", "kanzlei-allgemein", "steuerrecht-anwalt-und-berater", "zwangsvollstreckung"},
    "vergaberecht": {"fachanwalt-vergaberecht"},
    "bekanntgabe-einladung": {"steuerrecht-anwalt-und-berater", "fachanwalt-verwaltungsrecht", "buerokratieversteher-entbuerokratisierer", "kanzlei-allgemein", "vereinsrecht-vereinsmanager"},
    "zivilprozess-schwellen": {"prozessrecht"},
    "steuerrecht": {"steuerrecht-anwalt-und-berater"},
    "kostenhilfe": {"arbeitsrecht", "buerokratieversteher-entbuerokratisierer", "fachanwalt-sozialrecht",
                   "selbstvertreter-amtsgericht", "selbstvertreter-sozialgericht"},
    "schufa": {"fachanwalt-bank-kapitalmarktrecht"},
    "sozialrecht-erstattung": {"fachanwalt-sozialrecht", "krankenkassenrecht-krankenversicherung",
                               "selbstvertreter-sozialgericht"},
    "aufbewahrung-und-gruender": {"datenschutzrecht", "gesellschaftsgruender", "influencer-recht",
                                  "kanzlei-allgemein", "mittelstand-corporate-ma", "nda-abgleich",
                                  "weg-hausverwaltung"},
    "gesellschaft-und-gruendung": {"gesellschaftsgruender", "gesellschaftsrecht", "fachanwalt-handels-gesellschaftsrecht"},
    "migrationsrecht": {"fachanwalt-migrationsrecht"},
}
# Die Einzelregister binden Pfad und beide Hashes an genau diese Prüfung.
FACHKORREKTUR_HASHES = {
    "aueg-rechtsfolgen": "4c8acd14ef80ffc12c1eea021b96d9f842aea46d88ff492d5ebeaf3207d37054",
    "mindestlohn-minijob-drv": "365143f13b8df9486808b576f9e4be2d149375cec6b75bbb237917f442344199",
    "gwb-losbildung": "19fde31222982b3f98aa6f5efa36759887fb2bad4c7a94a9aafa2fa7883c1182",
    "scheme-anerkennung": "a734e5961bd9cb2fc242019fdc81b08cebbddc95486261c6ca5130a26ae2a867",
    "oeffentliche-fristen": "772cd9fe508ba8efb34ba959c975131fd8098b449decfd56d62b7e9623adc934",
    "sozialrecht-grundsicherung": "d09548fea605ce3bd59d04042a5339ce22922a6b45e454680ad5a711467dde0f",
    "wirtschaftsrecht-rechtsstand": "4f56eca4e0b360786ae3195eeda6d616e4bd55c2d0e1a8b881e340a86f51658b",
    "vergaberecht": "3d2513bb4872b42b3f366330e3e69a2c4c90ddbd6d8be5690bb407803b478e69",
    "bekanntgabe-einladung": "e32b4e58bc3aff741996d4a68a7f0b9f3475b6f6eb374b57b5fda3c2deeebfdb",
    "zivilprozess-schwellen": "7b196802211702827a93ac7f403346e72927c9dd1f6111c089ee6fa1a7f2c167",
    "steuerrecht": "80d9f568a8236b16cd332c1c3cf3ae0b6fb13576914cfa222603ad135eba79c4",
    "kostenhilfe": "828a1acadc10db143e884876da2aed70c5d06a42c43a4afca23546b27197c389",
    "schufa": "1f0810eebe0f78a19e2d15f038c93e43eb3f2def09c69791b7eb885edca03dd1",
    "sozialrecht-erstattung": "b87b3e34cfd940cd967a88f2edd3df9569f85f8d09f89c68b6a52e657f6fb7f8",
    "aufbewahrung-und-gruender": "01478a5d5aecac24b999de7ab80a14baac5371910d1c26c8320c54510e4ba973",
    "gesellschaft-und-gruendung": "68e1e23066597ccca907d398ed1457a95de3652968f8a44186e2519944e8d1d9",
    "migrationsrecht": "61cecdf004720d51106a5b10483a4fc6690cd7cbb9283237438ea75bbc59f21f",
}


def archived_fachtext(root, base, relative, row, current, plugin):
    if plugin and relative.parts[0] != plugin:
        raise ValueError("Falsches Plugin der belegten Fachtextfortschreibung")
    old = inside(root, f"{base}/bestand/{relative.as_posix()}.txt").read_bytes()
    if digest(current) != row["nachher"] or digest(old) != row["vorher"] or old == current:
        raise ValueError("Fachtext oder Vorfassung verändert: " + str(relative))
    return old


PATENT_PROOF = "quality/patentanmelder-2026-11-24"
PATENT_REGISTER_HASH = "333c76ab9da83faa40e4b9468607952546df1a3b75368d76d11ab61fedc57028"


def patent_register(root):
    raw = inside(root, PATENT_PROOF + "/fassungen.json").read_bytes()
    if digest(raw) != PATENT_REGISTER_HASH:
        raise ValueError("Fassungsnachweis der Patentanmelder-Werkstatt verändert")
    return json.loads(raw, object_pairs_hook=unique_object)


def before_patentanmelder(root, path, current, *, plugin=None):
    """Verbindet die Fachredaktion mit den älteren Patent- und Konsolidierungsprüfungen."""
    relative = path.relative_to(root)
    if relative.parts[0] != "patentrecht" or not (root / PATENT_PROOF).is_dir():
        return current
    row = patent_register(root).get(relative.as_posix())
    if row is None:
        return current
    if row.get("aenderung") != "fristenspalte":
        return archived_fachtext(root, PATENT_PROOF, relative, row, current, plugin)
    if plugin is not None and plugin != "patentrecht":
        raise ValueError("Anmeldetag-Korrektur gehört zu anderem Plugin")
    old = "PatG § 34 Anmeldetag, § 41 Priorität 12 Monate".encode()
    new = ("PatG § 35 Abs. 1 Anmeldetag, Prioritätsjahr (§ 40 Abs. 1 PatG bzw. Art. 4 C Abs. 1 PVÜ), "
           "Nachweise ausländischer Priorität (§ 41 Abs. 1 PatG) vor Ablauf des 16. Monats nach dem Prioritätstag").encode()
    previous = current.replace(new, old, 1)
    if current.count(new) != 1 or digest(current) != row["nachher"] or digest(previous) != row["vorher"]:
        raise ValueError(f"{relative}: Anmeldetag-Korrektur oder historischer Fachtext weicht ab")
    return previous


def fachkorrektur_owner(relative):
    if relative.parts[:2] == ("testakten", "megaprompts"):
        return relative.stem
    return relative.parts[0] if relative.parts else None


def fachkorrektur_register(root, topic, *, required=False):
    base = FACHKORREKTUR_PFADE.get(topic, FACHKORREKTUREN)
    registry = root / base / (topic + ".json")
    if not registry.is_file():
        if required:
            raise ValueError(f"{topic}: Register der Fachkorrekturen fehlt")
        return {}
    raw = registry.read_bytes()
    if digest(raw) != FACHKORREKTUR_HASHES[topic]:
        raise ValueError(f"{topic}: Register der Fachkorrekturen verändert")
    rows = json.loads(raw, object_pairs_hook=unique_object)
    for name in rows:
        relative = Path(name)
        parts = relative.parts
        owner = fachkorrektur_owner(relative)
        if owner not in FACHKORREKTUR_REGISTER[topic]:
            raise ValueError(f"{name}: Plugin gehört nicht zur Fachkorrektur")
        if len(parts) == 4 and parts[1] == "skills" and parts[3] == "FACHINHALT.md":
            continue
        if len(parts) == 2 and parts[1] == owner + "-werkstatt.md":
            continue
        if topic == "sozialrecht-grundsicherung" and name == (
                "selbstvertreter-sozialgericht/skills/kaltstart-triage/references/fachmodule.md"):
            continue
        if topic == "mindestlohn-minijob-drv" and name == (
                "steuerrecht-anwalt-und-berater/skills/lohnabrechnung-und-arbeitgeberpflichten/"
                "references/meldung-02.md"):
            continue
        if topic == "wirtschaftsrecht-rechtsstand" and relative.parent.as_posix() == (
                "steuerrecht-anwalt-und-berater/skills/bwa-analyse-und-mandantenbericht/references"
        ) and relative.name in {"bwa-01.md", "bwa-04.md"}:
            continue
        if topic == "bekanntgabe-einladung" and name == "testakten/megaprompts/vereinsrecht-vereinsmanager.md":
            continue
        if base == FACHRUNDE_NOVEMBER and (
            len(parts) == 3 and parts[:2] == ("testakten", "megaprompts") and parts[2] == owner + ".md"
            or len(parts) == 5 and parts[1] == "skills" and parts[3] == "references" and relative.suffix == ".md"
            or len(parts) == 2 and parts[1] == owner + "-schnellstart.md"
        ):
            continue
        raise ValueError(f"{name}: unzulässiger Pfad im Fachkorrekturregister")
    return rows


def fachkorrektur_vorfassung(root, topic, relative, row, current, plugin):
    base = FACHKORREKTUR_PFADE.get(topic, FACHKORREKTUREN)
    owner = fachkorrektur_owner(relative)
    if plugin is not None and plugin != owner:
        raise ValueError("Falsches Plugin der belegten Fachkorrektur")
    # Auch beim direkten Aufruf die nachgelagerte Quellenrevision
    # pfad- und inhaltsgebunden bis zum Stand des Fachregisters zurückführen.
    from werkstatt_edition import before_followup
    current = before_followup(root, str(relative), current, plugin=owner)
    if "ersetzung" not in row:
        return archived_fachtext(root, base, relative, row, current, None)
    previous, revised = (text.encode("utf-8") for text in row["ersetzung"])
    if not previous or not revised or current.count(revised) != 1:
        raise ValueError(f"{relative}: erwartete einmalige Fachkorrektur fehlt")
    old = current.replace(revised, previous, 1)
    if old == current or digest(current) != row["nachher"] or digest(old) != row["vorher"]:
        raise ValueError(f"{relative}: Fachkorrektur oder rekonstruierte Vorfassung verändert")
    return old


def fachkorrektur_vorfassungen(root, path, current, *, plugin=None):
    """Prüft Fachkorrekturen von der jüngsten zur ältesten und liefert jeden belegten Stand."""
    relative = path.relative_to(root)
    owner = fachkorrektur_owner(relative)
    for topic, plugins in FACHKORREKTUR_REGISTER.items():
        if owner in plugins:
            row = fachkorrektur_register(root, topic).get(relative.as_posix())
            if row is not None:
                current = fachkorrektur_vorfassung(root, topic, relative, row, current, plugin)
                yield current


def before_fachkorrektur(root, path, current, *, plugin=None):
    for previous in fachkorrektur_vorfassungen(root, path, current, plugin=plugin):
        current = previous
    return current


def validate_fachkorrekturen(root):
    paths = set()
    for topic in FACHKORREKTUR_REGISTER:
        if (root / FACHKORREKTUR_PFADE.get(topic, FACHKORREKTUREN)).exists():
            paths.update(fachkorrektur_register(root, topic, required=True))
    for name in sorted(paths):
        path = inside(root, name)
        before_fachkorrektur(root, path, previous_file(root, path))


def before_fachaufnahme(root, path, current, *, plugin=None):
    """Liest die einzeln belegte Vorfassung eines redaktionell geänderten Fachtexts."""
    relative = path.relative_to(root)
    allowed = {"geldwaeschebeauftragter", "geldwaeschepraevention-aml-kyc"}
    if len(relative.parts) < 2 or relative.parts[0] not in allowed or path.suffix != ".md":
        return current
    base = "quality/fachaufnahme-2026-11-21/"
    registry = root / base / "fachtexte.json"
    if not registry.is_file():
        return current
    row = load(registry).get(relative.as_posix())
    if row is None:
        return current
    return archived_fachtext(root, base.rstrip("/"), relative, row, current, plugin)


PRUEFER_PROOF = Path("quality/pruefer-fortschreibung-2026-11-21")
PRUEFER_MANIFEST_SHA256 = "c7372d50ab619d49c2a98070b3090bfd9a7f66c895ab9f3f001587bd4d4dd4f4"


def pruefer_release_path(relative):
    parts = relative.parts
    return (len(parts) >= 3 and parts[0] in {"arbeitszeugnispruefer", "bautraegervertrag-pruefer"}
            and (len(parts) == 3 and parts[1] == "references" and relative.suffix == ".md"
                 or len(parts) == 4 and parts[1] == "skills" and parts[3] in {"FACHINHALT.md", "SKILL.md"}))


def pruefer_release_manifest(root):
    record = (root / PRUEFER_PROOF / "nachweis.json").read_bytes()
    if digest(record) != PRUEFER_MANIFEST_SHA256:
        raise ValueError("Nachweis der Prüferfortschreibung verändert")
    return json.loads(record, object_pairs_hook=unique_object)


def pruefer_release_archive(root, proof):
    archive = (root / PRUEFER_PROOF / "vorfassungen.zip").read_bytes()
    if digest(archive) != proof["archive_sha256"]:
        raise ValueError("Archiv der Prüferfortschreibung verändert")
    return ZipFile(BytesIO(archive))


def pruefer_predecessor(files, name, row, current):
    if digest(current) != row["release_sha256"]:
        raise ValueError(f"{name}: Fachtext weicht vom veröffentlichten Prüferpaket ab")
    try:
        previous = files.read(name)
    except (BadZipFile, KeyError) as exc:
        raise ValueError(f"{name}: archivierte Vorfassung fehlt oder ist beschädigt") from exc
    if digest(previous) != row["previous_sha256"] or previous == current:
        raise ValueError(f"{name}: Vorfassung stimmt nicht mit historischem Quellhash überein")
    return previous


def validate_pruefer_release(root):
    """Prüft die vollständige Veröffentlichung, auch einen Rückbau auf alte, gültige Bytes."""
    if (not (root / PRUEFER_PROOF).exists()
            and not (root / "scripts/data/rechtsprechung-pruefer-release.json").exists()):
        return  # Kleiner Testbestand oder Stand vor der Prüferveröffentlichung.
    proof = pruefer_release_manifest(root)
    entries = proof["files"]
    with pruefer_release_archive(root, proof) as files:
        if sorted(files.namelist()) != sorted(entries):
            raise ValueError("Belegte und archivierte Prüferdateien unterscheiden sich")
        for name, row in entries.items():
            if not pruefer_release_path(Path(name)):
                raise ValueError(f"{name}: unzulässiger Fachtext im Prüferarchiv")
            current = previous_file(root, inside(root, name))
            pruefer_predecessor(files, name, row, current)


def before_pruefer_release(root, path, current, expected, *, plugin=None):
    """Belegt die Vorfassung eines in der Konsolidierung erfassten Fachtextes."""
    relative = path.relative_to(root)
    if not pruefer_release_path(relative) or not (root / PRUEFER_PROOF / "nachweis.json").is_file():
        return current
    proof = pruefer_release_manifest(root)
    name = relative.as_posix()
    row = proof["files"].get(name)
    if row is None or row["previous_sha256"] != expected:
        return current
    if plugin is not None and plugin != relative.parts[0]:
        raise ValueError(f"{name}: Prüferfortschreibung gehört zu anderem Plugin")
    with pruefer_release_archive(root, proof) as files:
        return pruefer_predecessor(files, name, row, current)


# Originalhashes der Vorschauen aus der Konsolidierung vom 14. November.
PREVIEW_ORIGINAL_SHA256 = {
    "aussenwirtschaft-zoll-sanktionen": "20c611f68500e8c587edec0f898a11dfb859f42aa7d3e48b49e146de2e2f9c45",
    "common-law-kompass": "66287d53c74db364f15ef8fd6b86996f2adace9e659a7419bfc959a019ae227c",
    "energierecht": "35284bfcc202df215dba205bcc775b6abfdbb8a967ffc2a611a263dfe32cbd48",
    "europarecht-kompass": "bd0fbac7eebb3ca3b06752d0967b2d71a50c8b2a1178cf0984ce6ad6d29afb9f",
    "insolvenzforderungsanmeldungspruefung": "9a5a4f129e1d089d4443620a0f0f94a36ff655afc9c1e18bfde01b64ee5a754f",
    "insolvenzplan-starug-planwerkstatt": "ded0c8678824bd83e2448085715a6204dec487f7eccead7a209b0d3d09508739",
    "insolvenzverwaltung": "e8f15ed760503fcff2eca62013bdd84d22cfea71436f032871e435afece958d2",
    "strafbefehl-verteidiger": "ade68954b7962e07f750027792485f8c86593870e7bf05651c26538edc0110af",
    "umweltrecht": "a5756cec015843a5395354b19cdc2a1878d40250855787b75d610236789a3e00",
    "verkehr-infrastrukturrecht": "13d83aacd91519e48a6e58545f2ec7756ba524178d6afcb5067655bfebd1bbdc",
    "verkehrsowi-verteidiger": "d31c26b3daf94be9f884c5020768c844d2c45e127ea95de98f811a5d2e41b509",
    "vertragsausfueller": "43af7eccf36781bab0ba987d2381ab083801f53ce5b16a9f0cc47a625036d8fa",
    "zwangsverwaltung-zvg": "bc070fb970aa0bf336c8bb6588defaa69a415ba5bffc3243da96209a24292837",
}


DIESEL_INDEX_SHA256 = {
    "assets": "35faf86424f2ee2cc9ce92b73def25db387f3aa7bb11ad387b571be39960b775",
    "references": "5a02e439b8eb7a23a2f8b44aa52e57254e3ad72bd355ff040cdedd5d2656f67d",
    "skills": "2e6746f111a50d84a311d45a2702563727b139ab180f0cfec62d96fcc04e1759",
    "tools": "2d3d131ffda36170fdc8e327b553f4c5a09639f604774d320baab0870f784842",
}


def before_package_download_link(root, path, current, expected, *, plugin=None):
    """Rekonstruiert den einzelnen eigenen Downloadlink in den geprüften Paketdateien."""
    parts = path.relative_to(root).parts
    if len(parts) == 4 and parts[1:] == ("assets", "vorschau", "index.html"):
        original_hash = PREVIEW_ORIGINAL_SHA256.get(parts[0])
        link = 'href="{}"'
    elif len(parts) == 3 and parts[0] == "diesel-schadensersatz" and parts[2] == "README.md":
        original_hash = DIESEL_INDEX_SHA256.get(parts[1])
        link = "[Plugin herunterladen]({})"
    else:
        return current
    if original_hash is None or original_hash != expected:
        return current
    name = parts[0]
    if plugin is not None and plugin != name:
        raise ValueError(f"{name}: Paketdatei gehört zu einem anderen Plugin")

    from release_routing import RELEASE_BASE, plugin_asset_url
    current_href = link.format(plugin_asset_url(name, root=root)).encode()
    latest = link.format(f"{RELEASE_BASE}/latest/download/{name}.zip").encode()
    if current.count(current_href) != 1:
        raise ValueError(f"{name}: genau ein belegter Paketlink in der Datei erforderlich")
    original = current.replace(current_href, latest, 1)
    if digest(original) != expected:
        raise ValueError(f"{name}: Paketdatei weicht über den Paketlink hinaus vom Original ab")
    return original


def historical_bytes(root, path, expected, *, plugin=None):
    """Ein Hash passt entweder unmittelbar oder zu einer vollständig belegten Vorfassung."""
    root, path = Path(root).resolve(), Path(path).resolve()
    live = path.read_bytes()
    current = previous_edition(root, path.relative_to(root).as_posix(), live, plugin=plugin)
    if digest(live) == expected:
        return live
    # Ein Prüfprofil kann sich auf die unmittelbar vor der Nachprüfung
    # veröffentlichte Fassung beziehen, auch wenn davor weitere Editionen liegen.
    from werkstatt_edition import before_followup
    prior = before_followup(root, path.relative_to(root).as_posix(), live, plugin=plugin, expected=expected)
    if digest(prior) == expected:
        return prior
    relative = path.relative_to(root)
    if (len(relative.parts) == 5 and relative.parts[1] == "testakten"
            and relative.parts[3] in {"downloads", "gesamt-pdf"}
            and (not plugin or plugin == relative.parts[0])):
        from akten_erhaltungsfassungen import vor_akteneingang
        prior = vor_akteneingang(root, relative.as_posix(), live, expected)
        if digest(prior) == expected:
            return prior
    if (len(relative.parts) == 4 and relative.parts[0] == "gerichtsplugins"
            and relative.parts[2:] == ("testakte", "README.md")
            and (not plugin or plugin == relative.parts[1])):
        from aktenarbeit_einstiege import mit_verweisen, ohne_verweise
        text = live.decode("utf-8")
        original = ohne_verweise(text)
        if (digest(original.encode("utf-8")) == expected
                and mit_verweisen(original, relative, ["gericht-" + relative.parts[1]]) == text):
            return original.encode("utf-8")
    if current != live and digest(current) == expected:
        return current
    from case_navigation_revision import CASES, previous_case_readme
    patent_previous = before_patentanmelder(root, path, current, plugin=plugin)
    if patent_previous != current and digest(patent_previous) == expected:
        return patent_previous
    for earlier in fachkorrektur_vorfassungen(root, path, current, plugin=plugin):
        if digest(earlier) == expected:
            return earlier
    earlier = before_package_download_link(root, path, current, expected, plugin=plugin)
    if earlier != current:
        return earlier
    earlier = before_pruefer_release(root, path, current, expected, plugin=plugin)
    if earlier != current:
        return earlier
    earlier = before_fachaufnahme(root, path, current, plugin=plugin)
    if earlier != current and digest(earlier) == expected:
        return earlier
    prior = before_notariat_marketplace_count(root, path, current, plugin=plugin)
    if prior != current and digest(prior) == expected:
        return prior
    if path.name == "README.md" and "testakte" in path.parts:
        relative = path.relative_to(root).as_posix()
        if relative in CASES:
            if plugin and plugin != relative.split("/", 1)[0]:
                raise ValueError("Aktenseite gehört zu einem anderen Plugin")
            prior = previous_case_readme(root, relative, current)
            return prior if digest(prior) == expected else current
    old = previous_bytes(root, path, plugin=plugin)
    if old is not None and digest(old) == expected:
        return old
    if old is not None and path.name in {"README.md", "plugin.json"}:
        intermediate = metadata_previous_bytes(root, path, plugin=plugin, expected_hash=expected)
        if intermediate is not None and digest(intermediate) == expected:
            return intermediate
    return current


def validate_all(root):
    from werkstatt_edition import validate_all as validate_workshops
    root = Path(root).resolve()
    validate_workshops(root)
    rows = index(root)
    for relative, row in rows.items():
        previous_bytes(root, inside(root, relative), plugin=row.get("plugin"))
    if (root / REGISTRY).is_file():
        for row in load(root / REGISTRY).get("integration_files", []):
            if row.get("path") in rows:
                raise ValueError("Metadaten und Hauptskill doppelt deklariert")
            metadata_previous_bytes(root, inside(root, row["path"]), plugin=row.get("plugin"))
    from package_link_revisions import validate_all as validate_package_links
    validate_package_links(root)
    validate_pruefer_release(root)
    validate_fachkorrekturen(root)
    if (root / PATENT_PROOF).is_dir():
        for relative in patent_register(root):
            path = inside(root, relative)
            before_patentanmelder(root, path, previous_file(root, path), plugin="patentrecht")
    return len(rows)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(f"{validate_all(args.root)} Hauptskill-Fortschreibungen mit erhaltenen Vorfassungen geprüft.")
