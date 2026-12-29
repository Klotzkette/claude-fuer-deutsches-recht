#!/usr/bin/env python3
"""Plugin-Nachauflagen bauen, prüfen und ihre veröffentlichten Downloads in den Nutzerseiten aktivieren."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen

from package_edition import activate_routes, edition_routes
from release_asset_common import read_checksums
from release_routing import RELEASE_BASE, REPOSITORY

ROOT = Path(__file__).resolve().parents[1]

LEBENSAKTEN_TAG = "pflegerecht-lebensakten-v1.1.0"
LEBENSAKTEN_SCOPE = {
    "tag": LEBENSAKTEN_TAG,
    "version": "1.1.0",
    "title": "Pflegerecht SGB XI und Mandatsaufnahme in Cowork 1.1.0",
}
LEBENSAKTEN_SLUGS = (
    "anwaltschaft-cowork-pflegedienst-sonnenschein-hannover",
    "sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel",
    "sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster",
)


class LebensaktenEdition:
    def __init__(self, publisher):
        self.publisher = publisher
        self.checkout_state = publisher.B.checkout_state

    def build(self, dist: Path, root: Path, expected_commit: str | None = None) -> dict:
        from release_asset_common import sha256_file, write_checksums

        state = self.checkout_state(root, expected_commit)
        if dist.exists() and any(dist.iterdir()):
            raise ValueError("Das Ausgabeverzeichnis muss leer sein")
        dist.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "Pillow"], check=True)
        sys.path.insert(0, str(root / "scripts"))
        rel_builder = self.publisher.B.load_module("build-testakten-release-zips.py")
        pdf_builder = self.publisher.B.load_module("build-testakten-einzelpdf-zips.py")

        assets = {}
        for slug in LEBENSAKTEN_SLUGS:
            case_dir = root / "testakten" / slug
            orig_zip, orig_cnt = rel_builder.build_single(case_dir, dist, include_forms=True)
            pdf_zip, pdf_cnt = pdf_builder.build_single(case_dir, dist)
            if orig_cnt <= 1 or pdf_cnt <= 1:
                raise ValueError(f"Unvollständige Lebensakte: {slug}")
            for zp in (orig_zip, pdf_zip):
                assets[zp.name] = {"bytes": zp.stat().st_size, "sha256": sha256_file(zp)}

        report = {
            "tag": LEBENSAKTEN_TAG,
            "quelle_commit": state["commit"],
            "quelle_sauber": state["clean"],
            "assets": dict(sorted(assets.items())),
        }
        (dist / "release-bestand.json").write_text(
            json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        write_checksums(dist)
        self.validate_assets(dist, LEBENSAKTEN_SCOPE, root, expected_commit=expected_commit)
        return report

    def validate_assets(self, dist: Path, scope: dict, root: Path, *, expected_commit: str | None = None) -> dict:
        from release_asset_common import sha256_file

        sys.path.insert(0, str(root / "scripts"))
        rel_val = self.publisher.B.load_module("validate-testakten-release-zips.py")
        pdf_val = self.publisher.B.load_module("validate-testakten-einzelpdf-zips.py")
        from testakte_disclaimer import NOTICE_FILENAME
        from testakte_einzelpdf_common import expected_arcnames
        from testakte_zip_common import editable_working_forms, original_zip_preserves_directories

        scoped = json.loads((root / "scripts/scoped-release-assets.json").read_text(encoding="utf-8"))["assets"]
        expected_zips = {
            f"testakte-{slug}{suffix}.zip"
            for slug in LEBENSAKTEN_SLUGS
            for suffix in ("", "-einzelpdfs")
        }
        if any(scoped.get(name) != LEBENSAKTEN_TAG for name in expected_zips):
            raise ValueError("Scoped-Release-Zuordnung weicht von pflegerecht-lebensakten-v1.1.0 ab")

        report = json.loads((dist / "release-bestand.json").read_bytes())
        assets = report.get("assets", {})
        if (
            scope != LEBENSAKTEN_SCOPE
            or report.get("tag") != LEBENSAKTEN_TAG
            or set(assets) != expected_zips
            or not re.fullmatch(r"[0-9a-f]{40}", report.get("quelle_commit", ""))
            or (expected_commit and (report["quelle_commit"] != expected_commit or report.get("quelle_sauber") is not True))
            or {p.name for p in dist.iterdir()} != expected_zips | {"release-bestand.json", "checksums-sha256.txt"}
        ):
            raise ValueError("Unvollständige Ausgabe oder abweichende Freigabe")

        sums = read_checksums(dist / "checksums-sha256.txt")
        if set(sums) != expected_zips | {"release-bestand.json"} or any(
            sha256_file(dist / n) != h for n, h in sums.items()
        ):
            raise ValueError("Bestand oder Inhalt weicht von den Release-Prüfsummen ab")

        for slug in LEBENSAKTEN_SLUGS:
            case_dir = root / "testakten" / slug
            orig_zip = dist / f"testakte-{slug}.zip"
            pdf_zip = dist / f"testakte-{slug}-einzelpdfs.zip"

            exp_orig = rel_val.expected_entries(case_dir, include_forms=True)
            act_orig = rel_val.zip_entries(
                orig_zip,
                require_notice=True,
                allow_directories=original_zip_preserves_directories(case_dir)
                or bool(editable_working_forms(case_dir, central_release=True)),
            )
            rel_val.assert_same(orig_zip.name, exp_orig, act_orig)

            exp_pdf = [NOTICE_FILENAME, *expected_arcnames(case_dir)]
            act_pdf = pdf_val.zip_entries(
                pdf_zip,
                expected_suffix=".pdf",
                allow_directories=original_zip_preserves_directories(case_dir),
            )
            pdf_val.assert_same(pdf_zip.name, exp_pdf, act_pdf)

            for zp in (orig_zip, pdf_zip):
                if assets[zp.name] != {"bytes": zp.stat().st_size, "sha256": sha256_file(zp)}:
                    raise ValueError(f"Bestandsnachweis weicht von Archiv ab: {zp.name}")
        return report

    def verify_download(self, dist: Path, scope: dict, root: Path, repo: str, expected_commit: str) -> None:
        from release_asset_common import sha256_file
        from release_rate_limits import require_download_budget

        require_download_budget(len(list(dist.iterdir())))
        with TemporaryDirectory(prefix="pflegerecht-lebensakten-download-") as folder:
            target = Path(folder)
            subprocess.run(
                ["gh", "release", "download", LEBENSAKTEN_TAG, "--repo", repo, "--dir", folder],
                check=True,
                timeout=1800,
            )
            self.validate_assets(target, scope, root, expected_commit=expected_commit)
            if any(sha256_file(p) != sha256_file(target / p.name) for p in dist.iterdir()):
                raise ValueError("Download des Release-Entwurfs weicht vom geprüften Bau ab")


def verify_public(publisher, routes, tags, commit):
    """Prüft für jede Gruppe Publikationsstatus, Git-Tag, Bestandsbeleg und alle GitHub-Assetdigests."""
    public = publisher.B.load_module("validate-public-downloads.py")
    reports = {}
    for tag in tags:
        assets = public.public_assets(tag, public.github_cli_json)
        expected = {name for name, pair in routes.items() if pair[1] == tag}
        report_name, sums_name = publisher.B.REPORT, publisher.B.CHECKSUMS
        if set(assets) != expected | {report_name, sums_name} or publisher.P.tag_commit(REPOSITORY, tag) != commit:
            raise ValueError(f"{tag}: Unvollständiges Release oder abweichender Quellcommit")
        if any(row.get("state") != "uploaded" or not row.get("size") for row in assets.values()):
            raise ValueError(f"{tag}: Leere oder nicht hochgeladene Datei")
        with TemporaryDirectory() as directory:
            for name in (report_name, sums_name):
                request = Request(f"{RELEASE_BASE}/download/{tag}/{name}", headers={"User-Agent": "Paketabgleich"})
                with urlopen(request, timeout=60) as response:
                    data = response.read()
                if assets[name].get("digest") != "sha256:" + hashlib.sha256(data).hexdigest():
                    raise ValueError(f"{tag}/{name}: Öffentliche Prüfsumme weicht ab")
                (Path(directory) / name).write_bytes(data)
            sums = read_checksums(Path(directory) / sums_name)
            report = json.loads((Path(directory) / report_name).read_bytes())
        if (report["tag"] != tag or report["source_state"] != {"commit": commit, "clean": True}
                or set(sums) != expected | {report_name}):
            raise ValueError(f"{tag}: Bestandsnachweis oder Quellenbindung stimmt nicht")
        if any(assets[name].get("digest") != "sha256:" + digest for name, digest in sums.items()):
            raise ValueError(f"{tag}: Öffentliche Asset-Prüfsumme stimmt nicht mit der Freigabe überein")
        if any(sums.get(name) != digest for name, digest in report.get("prompts", {}).items()):
            raise ValueError(f"{tag}: Prompt-Prüfsummen und Bestandsnachweis weichen voneinander ab")
        reports[tag] = report
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tags", action="store_true", help="Vorgesehene Routengruppen als JSON ausgeben")
    parser.add_argument("--tag", help="Eine Versionsgruppe auswählen")
    parser.add_argument("--dist", type=Path, help="Leeres Ausgabe- oder vorhandenes Prüfverzeichnis")
    parser.add_argument("--expected-commit", help="Vollständiger geprüfter Main-Commit")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="Vorhandene Dateien offline prüfen")
    mode.add_argument("--publish", action="store_true", help="Pakete bauen, hochladen und vollständig zurücklesen")
    mode.add_argument("--activate", action="store_true", help="Alle vier öffentlichen Ausgaben prüfen und verlinken")
    parser.add_argument("--repo", default=REPOSITORY)
    args = parser.parse_args()
    if args.tag == LEBENSAKTEN_TAG and args.tags:
        print(json.dumps([LEBENSAKTEN_TAG]))
        return
    routes = edition_routes(ROOT)
    tags = sorted({tag for _, tag in routes.values()})
    if args.tag and args.tag not in {*tags, LEBENSAKTEN_TAG}:
        parser.error("Der ausgewählte Tag gehört nicht zum Ausgabeplan")
    if args.tags:
        print(json.dumps([args.tag] if args.tag else tags))
        return
    if (args.activate or args.publish) and not re.fullmatch(r"[a-f0-9]{40}", args.expected_commit or ""):
        parser.error("Veröffentlichung und Aktivierung benötigen den vollständigen geprüften Main-Commit")

    spec = importlib.util.spec_from_file_location("publisher", ROOT / "scripts/publish-skill-quality-release.py")
    publisher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(publisher)
    if args.activate:
        if args.tag or args.dist or args.repo != REPOSITORY:
            parser.error("Die Aktivierung prüft gemeinsam alle Veröffentlichungen im Quellrepository")
        verify_public(publisher, routes, tags, args.expected_commit)
        print(f"{activate_routes(ROOT, routes)} aktive Dokumentations- und Routingdateien aktualisiert")
        return
    if not args.dist or not args.tag:
        parser.error("Tag und Zielverzeichnis erforderlich")
    if args.tag == LEBENSAKTEN_TAG:
        edition = LebensaktenEdition(publisher)
        dist = args.dist.resolve()
        if args.verify:
            edition.validate_assets(dist, LEBENSAKTEN_SCOPE, ROOT, expected_commit=args.expected_commit)
            return
        edition.build(dist, ROOT, args.expected_commit)
        if args.publish:
            existing = publisher.P.companion_release(args.repo, LEBENSAKTEN_TAG)
            if existing and existing.get("isDraft") is False:
                if publisher.P.tag_commit(args.repo, LEBENSAKTEN_TAG) != args.expected_commit:
                    raise ValueError("Das veröffentlichte Release gehört zu einem anderen Commit")
                edition.verify_download(dist, LEBENSAKTEN_SCOPE, ROOT, args.repo, args.expected_commit)
            else:
                publisher.publish(dist, LEBENSAKTEN_SCOPE, args.expected_commit, args.repo, builder=edition)
        return
    builder = publisher.B
    scope = builder.paketpflege_scope(args.tag, ROOT)
    dist = args.dist.resolve()
    if args.verify:
        builder.validate_assets(dist, scope, ROOT, expected_commit=args.expected_commit)
        return
    builder.build(dist, scope, expected_commit=args.expected_commit)
    if args.publish:
        existing = publisher.P.companion_release(args.repo, args.tag)
        if existing and existing.get("isDraft") is False:
            if publisher.P.tag_commit(args.repo, args.tag) != args.expected_commit:
                raise ValueError("Das veröffentlichte Release gehört zu einem anderen Commit")
            builder.verify_download(dist, scope, ROOT, args.repo, args.expected_commit)
        else:
            publisher.publish(dist, scope, args.expected_commit, args.repo)


if __name__ == "__main__":
    main()
