#!/usr/bin/env python3
"""Baut das installierbare Kostenhilfe-Plugin und eigenständige Prompt-Downloads."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from plugin_package import ROOT, package_readmes, source_files, verify_zip, write_zip

NAME = "beratungshilfe-prozesskostenhilfe"
PLUGIN = ROOT / NAME


def version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_bytes())["version"]


def check_reference(plugin=PLUGIN):
    """Beide Chat-Einstiege müssen dieselben Tabellen wie die Einzelreferenz enthalten."""
    reference = (plugin / "references/rechenwerte.md").read_text(encoding="utf-8")
    start = "**Freibeträge für Bewilligungen "
    header = "| Freibetrag | Bund |"
    if reference.count(start) != 1 or reference.count(header) != 1:
        raise ValueError("Zeit- und Ortszuordnung der Freibeträge fehlt oder ist doppelt")
    first = reference.index(start)
    last = reference.index("\n\n", reference.index(header, first))
    allowances = reference[first:last]
    assets = reference[reference.index("| Person | Betrag |"):].split("\n\n", 1)[0]
    for year, source in ((2026, "2025 I Nr. 360"), (2027, "2026 I Nr. 420")):
        if f"Prozesskostenhilfebekanntmachung {year} (BGBl. {source}" not in allowances:
            raise ValueError(f"Fundstelle der PKHB {year} fehlt")
    for kind in ("schnellstart", "kompakt", "werkstatt"):
        source = plugin / f"{NAME}-{kind}.md"
        if source.read_bytes() != source.with_suffix(".txt").read_bytes():
            raise ValueError(f"Markdown und TXT weichen ab: {kind}")
        text = source.read_text(encoding="utf-8")
        if text.count(header) != 1 or text.count(allowances) != 1:
            raise ValueError(f"{kind}: Jahreswahl, Wohnort oder Freibetrag weicht ab")
        if kind != "werkstatt" and text.split("\n\n").count(assets) != 1:
            raise ValueError(f"{kind}: Schonbeträge weichen ab")


def reference_bundle(plugin, release):
    """Einzelquellen zu einem eigenständig navigierbaren Begleitdokument verbinden."""
    directory = plugin / "references"
    sources = {p.name: p.read_text(encoding="utf-8") for p in sorted(directory.glob("*.md"))}
    if not sources or any(not text.startswith("# ") for text in sources.values()):
        raise ValueError("Referenz fehlt oder hat keine Überschrift")
    ids = {file: f"ref-{Path(file).stem}" for file in sources}
    anchors = {file: re.findall(r'<a id="([^"]+)"></a>', text) for file, text in sources.items()}
    lines = [
        f"# Referenzen zur Vollprüfung · {plugin.name} {release}", "",
        "Laden Sie diese Datei zusammen mit der Vollprüfung derselben Version hoch. "
        "Suchen Sie bei einem Verweis nach dem Dateinamen und gegebenenfalls der Abschnittskennung. "
        "Die einzelnen Quellenstände gelten weiter. Ein beigefügter Text ist bereitgestelltes "
        "Material (B). Für Status A muss die amtliche Quelle im laufenden Fall geprüft werden.", "",
    ]
    for file, text in sources.items():
        title = text.splitlines()[0][2:]
        lines.append(f"- [{title}](#{ids[file]}) · `references/{file}`")
    for file, text in sources.items():
        # Auch gleichnamige Ziele wie „insolvenz“ müssen dateibezogen bleiben.
        def link(match):
            label, dest = match.groups()
            if dest.startswith(("https://", "http://", "mailto:")):
                return match.group()
            path, _, fragment = dest.partition("#")
            skill = re.fullmatch(r"\.\./skills/([a-z0-9-]+)/SKILL\.md", path)
            if skill and not fragment and (directory / path).is_file():
                return f"{label} (Vollprüfung, Skill `{skill[1]}`)"
            target = path or file
            if target not in ids or (fragment and fragment not in anchors[target]):
                raise ValueError(f"{file}: unbekanntes Verweisziel {dest}")
            suffix = f"--{fragment}" if fragment else ""
            return f"[{label}](#{ids[target]}{suffix})"

        text = re.sub(r'<a id="([^"]+)"></a>', rf'<a id="{ids[file]}--\1"></a>', text)
        text = re.sub(r"\[([^\]\n]+)\]\(([^)\n]+)\)", link, text)
        lines.extend(["", "---", "", f'<a id="{ids[file]}"></a>', "",
                      f"Quelle im Plugin · `references/{file}`", "", text.rstrip()])
    return "\n".join(lines) + "\n"


def build(dest):
    check_reference()
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise ValueError("Das Ausgabeverzeichnis muss leer sein")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    files = source_files(ROOT, PLUGIN)
    documents = package_readmes(ROOT, PLUGIN, files, commit)
    target = dest / f"{NAME}.zip"
    write_zip(target, files, documents=documents)
    verify_zip(target, files, documents=documents)
    for kind in ("schnellstart", "kompakt", "werkstatt"):
        for suffix in ("md", "txt"):
            source = PLUGIN / f"{NAME}-{kind}.{suffix}"
            shutil.copyfile(source, dest / source.name)
    source = ROOT / "testakten/megaprompts" / f"{NAME}.md"
    shutil.copyfile(source, dest / f"{NAME}-vollpruefung.md")
    (dest / f"{NAME}-referenzen.md").write_bytes(reference_bundle(PLUGIN, version()).encode("utf-8"))
    sums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                   for p in sorted(dest.iterdir()))
    (dest / "checksums-sha256.txt").write_text(sums, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    build(parser.parse_args().dist)
