#!/usr/bin/env python3
"""Build a self-contained search page from the same sources as the offline bundles."""
import argparse
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/experimentell/vorlagensammlung-recht"
SOURCE = ROOT / "uebersicht-fachanwaltschaften/formulare.html"
MARKER = '<script id="katalog" type="application/json">[]</script>'
SECTIONS = {
    "01-vertragliche-vorlagen": "Verträge und Vollmachten",
    "02-prozessuale-vorlagen-und-formulare": "Prozessvorlagen und Formulare",
    "03-sonstige-vorlagen": "Arbeitshilfen",
}


def catalogue():
    # Keep the distribution independent of the installed plugins.
    assets = runpy.run_path(str(BASE / "scripts/build-release-assets.py"))
    categories = runpy.run_path(str(BASE / "scripts/check-kategorien-index.py"))
    types = {}
    for folder, links in categories["indexlinks"]().items():
        for path in links:
            if path in types:
                raise ValueError(f"Doppelte Zuordnung: {path}")
            types[path] = SECTIONS[folder]
    rows = []
    for item in assets["haupt_eintraege"](assets["hauptvorlagen"](), "md") + assets["sonder_eintraege"]():
        path = Path(item.datei)
        if not re.fullmatch(r"[a-zA-Z0-9._/-]+\.md", item.datei) or ".." in path.parts:
            raise ValueError(item.datei)
        md = BASE / path
        if not (BASE / item.hinweise).is_file() or not md.is_file():
            raise FileNotFoundError(item.datei)
        category = "Gericht und Staatsanwaltschaft"
        if path.parts[0] != "vorlagen-gerichtsleitend":
            category = types.pop(path.parent.as_posix())
            with ZipFile(md.with_suffix(".md.zip")) as archive:
                if archive.namelist() != [md.name] or archive.read(md.name) != md.read_bytes():
                    raise ValueError(f"Markdown-ZIP weicht ab: {item.datei}")
            with ZipFile(md.with_suffix(".odt")) as archive:
                if not archive.read("content.xml"):
                    raise ValueError(f"ODT leer: {item.datei}")
        rows.append(dict(title=item.titel, area=item.rechtsgebiet, group=category,
                         aliases=assets["SUCHNAMEN"].get(path.parent.name, ""),
                         file=item.datei, notes=item.hinweise, keywords=item.suchbegriffe))
    if types or not rows or len({row["file"] for row in rows}) != len(rows):
        raise ValueError("Unvollständige oder doppelte Einträge im Formularkatalog")
    return rows


def render():
    template = SOURCE.read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Datenfeld im Seitenentwurf fehlt oder ist nicht eindeutig")
    data = json.dumps(catalogue(), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace(MARKER, MARKER.replace("[]", data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    target = parser.parse_args().output
    if target.resolve() == SOURCE:
        parser.error("Die Vorlage darf nicht überschrieben werden.")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render(), encoding="utf-8")
