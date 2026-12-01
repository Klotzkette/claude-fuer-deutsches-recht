#!/usr/bin/env python3
"""Validate plugin release ZIPs before publishing them."""

from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

from plugin_package import package_readmes, source_files, verify_zip
from prompt_profiles import PROMPT_SUFFIXES
from release_routing import validate_plugin_version


def fail(message: str) -> None:
    print(f"validate-release-zips failed: {message}", file=sys.stderr)
    raise SystemExit(1)


def zip_names(zip_path: Path) -> set[str]:
    try:
        with zipfile.ZipFile(zip_path) as archive:
            return {name.replace("\\", "/") for name in archive.namelist()}
    except zipfile.BadZipFile as exc:
        fail(f"{zip_path}: invalid ZIP: {exc}")


# Marketplace-Upload-Limit liegt offiziell bei 50 MB. Die frühere
# Hypothese eines 1-MB-Limits war falsch — der eigentliche Bug war eine
# Zahl-Komma-Zahl-Sequenz im description-Feld (siehe validate-plugin-structure.mjs).
# Wir bleiben mit einem komfortablen Sicherheitsabstand bei 10 MB.
MAX_ZIP_BYTES = 10 * 1024 * 1024


def validate_plugin_zip(dist_dir: Path, plugin_name: str, expected_version: str) -> None:
    zip_path = dist_dir / f"{plugin_name}.zip"
    if not zip_path.exists():
        fail(f"{zip_path}: missing plugin ZIP")

    size = zip_path.stat().st_size
    if size > MAX_ZIP_BYTES:
        fail(
            f"{zip_path}: {size} bytes überschreitet die Uploadgrenze ({MAX_ZIP_BYTES} bytes). "
            "Große Binärdateien (z. B. PDFs) entfernen und durch Online-Verweise ersetzen."
        )

    names = zip_names(zip_path)
    if ".claude-plugin/plugin.json" not in names:
        fail(f"{zip_path}: .claude-plugin/plugin.json must be at ZIP root")
    if f"{plugin_name}/.claude-plugin/plugin.json" in names:
        fail(f"{zip_path}: ZIP is nested under {plugin_name}/; upload ZIPs must be flat")
    if any(name.startswith(f"{plugin_name}/") for name in names):
        fail(f"{zip_path}: contains nested {plugin_name}/ root")
    if "CLAUDE.md" in names:
        fail(f"{zip_path}: root CLAUDE.md must not be shipped; the upload validation may reject it")
    auxiliary_prompts = sorted(
        name for name in names if name.endswith(PROMPT_SUFFIXES)
    )
    if auxiliary_prompts:
        fail(
            f"{zip_path}: Werkstatt und Schnellstart sind nur direkte Markdown-Downloads, "
            f"nicht Bestandteil des installierbaren Plugins: {', '.join(auxiliary_prompts)}"
        )
    if any("__pycache__/" in name or name.endswith(".pyc") for name in names):
        fail(f"{zip_path}: contains Python cache files")

    with zipfile.ZipFile(zip_path) as archive:
        manifest = json.loads(archive.read(".claude-plugin/plugin.json"))
    if manifest.get("name") != plugin_name:
        fail(f"{zip_path}: manifest name {manifest.get('name')!r} does not match {plugin_name!r}")
    if manifest.get("version") != expected_version:
        fail(
            f"{zip_path}: manifest version {manifest.get('version')!r} "
            f"does not match marketplace version {expected_version!r}"
        )
    description = manifest.get("description", "")
    if len(description) > 300:
        fail(f"{zip_path}: manifest description has {len(description)} chars; Marketplace bevorzugt <= 300")
    # Letzte Verteidigung gegen den 'Zahl-Komma-Zahl'-Validator-Bug.
    import re
    if re.search(r"\d\s*,\s*\d", description):
        fail(f"{zip_path}: manifest description enthaelt Zahl-Komma-Zahl-Sequenz; nutze 'Rn', 'und' oder '/'")

    if plugin_name == "liquiditaetsplanung":
        generator = "skills/liquiditaetsvorschau-3-6-12-monate/werkzeuge/build_liquiditaetsplan.py"
        if generator not in names:
            fail(f"{zip_path}: missing standalone Liquiditätsplan generator {generator}")


def validate_focus_skill(zip_path: Path, plugin_directory: Path, profile_path: Path) -> None:
    """Der separate Schwerpunkt-Download ersetzt niemals den installierten Skill."""
    if not (plugin_directory / f"{plugin_directory.name}-hauptproblem.md").exists():
        return
    if not profile_path.is_file():
        fail(f"{profile_path}: Schwerpunktprofil fehlt")
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    target = profile.get("selection", {}).get("target_skill")
    import re
    if not isinstance(target, str) or not re.fullmatch(r"[a-z0-9-]{1,64}", target):
        fail(f"{profile_path}: Schwerpunkt-Skill nicht eindeutig zugeordnet")
    relative = f"skills/{target}/SKILL.md"
    source = plugin_directory / relative
    with zipfile.ZipFile(zip_path) as archive:
        if relative not in archive.namelist():
            fail(f"{zip_path}: installierbarer Schwerpunkt-Skill fehlt: {relative}")
        if not source.is_file() or archive.read(relative) != source.read_bytes():
            fail(f"{zip_path}: Schwerpunkt-Skill weicht vom geprüften Quelltext ab")


def validate_skill_sources(zip_path: Path, plugin_directory: Path, *, rendered_readmes=None) -> None:
    """Gleiche Versionsnummern beweisen noch keinen gleichen Skill-Stand."""
    sources = {
        path.relative_to(plugin_directory).as_posix(): path
        for path in (plugin_directory / "skills").rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
        and path.suffix != ".pyc" and path.name != ".DS_Store"
        and not path.name.endswith(PROMPT_SUFFIXES)
    }
    with zipfile.ZipFile(zip_path) as archive:
        entries = [name for name in archive.namelist() if name.startswith("skills/") and not name.endswith("/")]
        if len(entries) != len(set(entries)) or set(entries) != set(sources):
            fail(f"{zip_path}: Skill-Dateiliste weicht vom Quellstand ab")
        for name, path in sources.items():
            if path.is_symlink():
                fail(f"{zip_path}: Symlink als Skill-Datei unzulässig: {name}")
            expected = path.read_bytes()
            if path.name == "README.md" and rendered_readmes and name in rendered_readmes:
                expected = rendered_readmes[name]
            if archive.read(name) != expected:
                fail(f"{zip_path}: Skill-Datei weicht vom Quellstand ab: {name}")


def main() -> None:
    dist_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist")
    marketplace_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".claude-plugin/marketplace.json")

    marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))
    root = marketplace_path.resolve().parents[1]
    plugins = marketplace["plugins"]
    for plugin in plugins:
        validate_plugin_version(plugin, marketplace["version"], root=root)
        validate_plugin_zip(dist_dir, plugin["name"], plugin["version"])
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    for plugin in plugins:
        directory = root / plugin["source"]
        archive = dist_dir / (plugin["name"] + ".zip")
        files = source_files(root, directory)
        documents = package_readmes(root, directory, files, commit)
        verify_zip(archive, files, documents=documents)
        validate_focus_skill(archive, directory, root / "quality/evals" / f"{plugin['name']}.json")

    marketplace_zip_copy = dist_dir / "marketplace.json"
    if not marketplace_zip_copy.exists():
        fail(f"{marketplace_zip_copy}: missing marketplace.json release asset")
    json.loads(marketplace_zip_copy.read_text(encoding="utf-8"))

    print(f"validate-release-zips OK ({len(plugins)} plugin ZIPs)")


if __name__ == "__main__":
    main()
