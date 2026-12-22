#!/usr/bin/env python3
"""Baut die beiden zusammengeführten Fachplugins und prüft jedes Archivmitglied gegen seinen Quelltext."""
import argparse
import hashlib
import importlib
import io
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from readme_editions_500 import before_platform500
from werkstatt_edition import before_citations
from package_readme import render_readme
from consolidation_editions import before_praxismaterial
from insolvenzpraxis_paket import BESTAND, PLUGIN, vor_scheme_ausgabe
from main_skill_revisions import before_fachkorrektur

ROOT = Path(__file__).resolve().parents[1]
TAG = "insolvenz-fachbereich-v445.36.10"
VERSION = "445.36.10"
PLUGINS = ("fachanwalt-insolvenz-sanierungsrecht", "insolvenzforderungen-checker")
builder = importlib.import_module("build-skill-quality-release")


def package(plugin, root=ROOT, *, portable=False):
    directory = root / plugin
    files = builder.source_files(root, directory)
    if plugin == PLUGIN:
        # Diese drei Themenordner gehören zur Arbeitsausgabe nach v445.36.10.
        files = {name: path for name, path in files.items() if name.split("/", 1)[0] not in BESTAND}
        notice = files.get("README.txt")
        if notice is not None:
            previous_notice = before_platform500(root, notice.relative_to(root).as_posix(), notice.read_bytes())
            if hashlib.sha256(previous_notice).hexdigest() != "71780231755d9aa92f021a41bfc8b51df9acf2fd5a1502a0d9c1b3f2e89c8165":
                raise ValueError(f"{notice}: Arbeitsausgabe hat einen unbekannten Wurzelhinweis")
            del files["README.txt"]
    builder.check_manifests(files, plugin, "445.36.21" if plugin == PLUGIN else VERSION)
    builder.verify_reachability(files)
    prefix = plugin + "/" if portable else ""
    archive = io.BytesIO()
    with ZipFile(archive, "w") as output:
        for name, source in sorted(files.items()):
            if source.name == "README.md":
                data = render_readme(root, directory, files, None, name=name, release_tag=TAG,
                                     read_source=lambda path: before_praxismaterial(
                                         root, path.relative_to(root).as_posix(), path.read_bytes()))
            else:
                # Der veröffentlichte Tag muss trotz neuer Entscheidungslinks bytegleich bleiben.
                data = before_citations(root, source.relative_to(root).as_posix(),
                                        source.read_bytes(), plugin=plugin)
                if name == ".claude-plugin/plugin.json":
                    data = vor_scheme_ausgabe(f"{plugin}/{name}", data)
                if source.name == "FACHINHALT.md":
                    # Die beiden ZIPs bilden den fest veröffentlichten Tag ab.
                    data = before_fachkorrektur(root, source, data, plugin=plugin)
            info = ZipInfo(prefix + name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            mode = 0o755 if source.stat().st_mode & 0o111 else 0o644
            info.external_attr = (0o100000 | mode) << 16
            info.compress_type = ZIP_STORED
            output.writestr(info, data)
    result = archive.getvalue()
    if plugin == PLUGIN:
        expected = ("8a78c814515c81c65ba0f1e978a46d54d62892eca787cfc4693f3212519ff45b" if portable else
                    "038e2d622fab58d7edd2a4a52002ca049bc281743c9188d06638c6ebdd4d5c10")
        if hashlib.sha256(result).hexdigest() != expected:
            raise ValueError(f"{plugin}: Archiv weicht von {TAG} ab")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", required=True, type=Path)
    parser.add_argument("--verify", action="store_true", help="Vorhandene Pakete bytegenau mit dem Neubau vergleichen")
    parser.add_argument("--portable", action="store_true", help="Portable ZIPs mit umschließendem Pluginordner bearbeiten")
    args = parser.parse_args()
    if not args.verify:
        args.dist.mkdir(parents=True, exist_ok=True)
    for plugin in PLUGINS:
        data = package(plugin, portable=args.portable)
        suffix = "-portable" if args.portable else ""
        target = args.dist / f"{plugin}{suffix}.zip"
        if args.verify:
            if not target.is_file() or target.read_bytes() != data:
                raise SystemExit(f"Fachpaket weicht vom Quellenstand ab: {target}")
        else:
            target.write_bytes(data)
        print(plugin, len(data), "Bytes")


if __name__ == "__main__":
    main()
