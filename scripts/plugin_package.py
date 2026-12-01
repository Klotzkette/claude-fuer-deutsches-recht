"""Installable marketplace packages and their source-file inventory."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat
import subprocess
import zipfile

from insolvenzpraxis_paket import PLUGIN as INSOLVENZPLUGIN, SEPARATE_ARCHIVE
from package_readme import render_readme
from prompt_profiles import PROMPT_SUFFIXES

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", ".venv", "node_modules", "__pycache__", "testakte", "testakten"}
STAMP = (2026, 11, 14, 0, 0, 0)


def package_path(name: str) -> bool:
    path = Path(name)
    return (not SKIP_PARTS.intersection(path.parts) and name != "CLAUDE.md"
            and path.name != ".DS_Store" and path.suffix != ".pyc"
            and not path.name.endswith(PROMPT_SUFFIXES))


def source_files(root: Path, directory: Path) -> dict[str, Path]:
    files = {}
    for path in sorted(directory.rglob("*")):
        name = path.relative_to(directory).as_posix()
        if not package_path(name) or (directory.name == INSOLVENZPLUGIN and name in SEPARATE_ARCHIVE):
            continue
        if path.is_symlink():
            raise ValueError(f"Symlink wird nicht paketiert: {path}")
        if path.is_file():
            files[name] = path
    for name in ("LICENSE", "LICENSE-APACHE", "LICENSE-MIT", "NOTICE"):
        if name not in files and (root / name).is_file() and not (root / name).is_symlink():
            files[name] = root / name
    return files


def write_zip(target: Path, files: dict[str, Path], prefix: str = "", *, readme: bytes | None = None, documents=None) -> None:
    rendered = dict(documents or {})
    if readme is not None:
        rendered["README.md"] = readme
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, path in sorted(files.items()):
            item = zipfile.ZipInfo(prefix + name, STAMP)
            item.compress_type = zipfile.ZIP_DEFLATED
            item.external_attr = (stat.S_IFREG | stat.S_IMODE(path.stat().st_mode)) << 16
            archive.writestr(item, rendered[name] if name in rendered else path.read_bytes())


def verify_zip(target: Path, files: dict[str, Path], prefix: str = "", *, readme: bytes | None = None, documents=None) -> dict[str, str]:
    rendered = dict(documents or {})
    if readme is not None:
        rendered["README.md"] = readme
    with zipfile.ZipFile(target) as archive:
        expected = {prefix + name: path for name, path in files.items()}
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError(f"{target.name}: Dateiliste weicht vom Quellstand ab")
        hashes = {}
        for name, path in sorted(expected.items()):
            data = archive.read(name)
            if data != (rendered[name[len(prefix):]] if name[len(prefix):] in rendered else path.read_bytes()):
                raise ValueError(f"{target.name}/{name}: Inhalt weicht vom Quellstand ab")
            hashes[name] = hashlib.sha256(data).hexdigest()
        return hashes


def package_readmes(root: Path, directory: Path, files: dict[str, Path], commit: str) -> dict[str, bytes]:
    return {
        name: render_readme(root, directory, files, commit, name=name)
        for name, path in files.items() if path.name == "README.md"
    }


def build_marketplace(dist: Path, root: Path = ROOT) -> None:
    marketplace = root / ".claude-plugin/marketplace.json"
    plugins = json.loads(marketplace.read_bytes())["plugins"]
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dist.mkdir(parents=True, exist_ok=True)
    for plugin in plugins:
        directory = (root / plugin["source"]).resolve()
        files = source_files(root, directory)
        documents = package_readmes(root, directory, files, commit)
        path = dist / (plugin["name"] + ".zip")
        write_zip(path, files, documents=documents)
    shutil.copyfile(marketplace, dist / "marketplace.json")
    print(f"{len(plugins)} installierbare Plugin-ZIPs gebaut.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    build_marketplace(parser.parse_args().dist)
