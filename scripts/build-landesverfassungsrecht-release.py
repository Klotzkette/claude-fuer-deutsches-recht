"""Baut den Installer, die beiden Arbeitsmappen und vier einzelne Promptdateien."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from plugin_package import ROOT, package_readmes, source_files, verify_zip, write_zip
from testakte_disclaimer import NOTICE_BYTES

PLUGIN = ROOT / "landesverfassungsrecht"
HINWEIS = NOTICE_BYTES + (
    "\n\nZuerst die drei Dateien der Grundakte bearbeiten. Erst danach den Rückruf aus dem Ordner "
    "Nachlieferung hinzunehmen. Die Gesamt-PDF enthält beide Stufen.\n"
).encode()


def sammlung(target, files, *, akten=False):
    with ZipFile(target, "x") as archive:
        def write(name, data):
            archive.writestr(ZipInfo(name, (2026, 12, 15, 0, 0, 0)), data, compress_type=ZIP_DEFLATED)
        if akten:
            write("README.txt", HINWEIS)
        for name, path in sorted(files.items()):
            if not path.is_file() or not path.resolve().is_relative_to(PLUGIN):
                raise ValueError(f"Fehlende oder externe Quelle für {name}")
            write(name, path.read_bytes())
    with ZipFile(target) as archive:
        if archive.testzip() or len(archive.namelist()) != len(files) + int(akten):
            raise ValueError(f"Fehlerhafte Archivstruktur in {target}")
        if akten and archive.read("README.txt") != HINWEIS:
            raise ValueError("Herkunftshinweis fehlt")
        for name, path in files.items():
            if archive.read(name) != path.read_bytes():
                raise ValueError(f"{target}: Abweichung in {name}")


def build(dist: Path):
    dist.mkdir(parents=True, exist_ok=True)
    if any(dist.iterdir()):
        raise ValueError("Leeres Ausgabeverzeichnis erforderlich")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    codes = {r["id"] for r in json.loads((ROOT / "scripts/data/landesverfassungsrecht/faelle.json").read_text())}
    skills = {p.parent.name for p in PLUGIN.glob("skills/*/SKILL.md")}
    if len(codes) != 16 or {f"{code}-verfassung-pruefen" for code in codes} != skills:
        raise ValueError("Erwartet werden alle 16 Länder mit je einem Skill")
    files = source_files(ROOT, PLUGIN)
    docs = package_readmes(ROOT, PLUGIN, files, commit)
    installer = dist / f"{PLUGIN.name}.zip"
    write_zip(installer, files, documents=docs)
    verify_zip(installer, files, documents=docs)

    books, cases = {}, {}
    for code in sorted(codes):
        skill = f"skills/{code}-verfassung-pruefen"
        books[f"{code}.pdf"] = files[f"{skill}/{code}.pdf"]
        if f"{skill}/references/verfassung.md" not in files:
            raise ValueError(f"{code}: Verfassungslesefassung fehlt")
        slug = f"landesrecht-{code}"
        for member in ("Grundakte/01-Anfrage.eml", "Grundakte/02-Vermerk.docx", "Grundakte/03-Auszug.csv",
                       "Nachlieferung/04-Rueckruf.eml", f"gesamt-pdf/{slug}_gesamt.pdf"):
            cases[f"{slug}/{member}"] = PLUGIN / "testakten" / slug / member
    sammlung(dist / f"{PLUGIN.name}-handbuecher.zip", books)
    sammlung(dist / f"{PLUGIN.name}-testakten.zip", cases, akten=True)
    for kind in ("werkstatt", "schnellstart"):
        md = PLUGIN / f"{PLUGIN.name}-{kind}.md"
        txt = md.with_suffix(".txt")
        if not md.stat().st_size or md.read_bytes() != txt.read_bytes():
            raise ValueError(f"Promptfassungen prüfen: {kind}")
        for path in (md, txt):
            (dist / path.name).write_bytes(path.read_bytes())
    sums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(dist.iterdir()))
    (dist / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    build(parser.parse_args().dist)
