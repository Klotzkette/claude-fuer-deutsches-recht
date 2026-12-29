"""Plattformunabhängige, ausschließlich lesende Bindung von bAV-Quellen und PDFs."""
from __future__ import annotations
import hashlib
import io
import json
import re
from pathlib import Path
import zipfile

from pypdf import PdfReader
from testakte_disclaimer import NOTICE_BYTES
from testakte_einzelpdf_common import document_arcname_pairs
from testakte_zip_common import working_dump_archive_pairs

INVENTORY = "bav-strategie-konzern/testakten/pruefung/bestand.json"
GENERATOR_PATHS = (
    "scripts/build-bav-konzern-akten.py", "scripts/bav_konzern_render.py",
    "scripts/bav_konzern_office.mjs", "scripts/build-bav-konzern-exports.py",
    "scripts/build-testakten-einzelpdf-zips.py", "scripts/build-testakte-gesamt-pdf.py",
    "scripts/testakte_office_pdf.py", "scripts/testakte_einzelpdf_common.py",
)
# Die beiden Standardbuilder haben nach der bAV-Freigabe ausschließlich neue
# Fallzweige erhalten. Je Datei sind der vollständige Nachfolger und die
# hinzugefügten Zeilen (beidseitig einschließlich, ab 1) fest gebunden.
# Ohne diese Zeilen müssen sich exakt die Bytes des freigegebenen Generators
# ergeben. Das historische Inventar gilt so auch in einem Checkout ohne Git.
PARTNERAKTEN_ADDITIONS = {
    "scripts/build-testakten-einzelpdf-zips.py": (
        "a2c9736564f156de55b287c1700771ec3b19d7ef997112fe6872f5dd4c01b7aa", 205, 214,
    ),
    "scripts/build-testakte-gesamt-pdf.py": (
        "2ebe7db530d5ec38878295e34176a10201b4b37cda2cd9d069595672bc0bf15b", 1146, 1147,
    ),
}
EXPECTED_SLUGS = frozenset({"bav-strategie-konzern-meissner-rheinwerk-ag", "bav-carve-out-rheinbogen-automation",
                           "bav-rentnergesellschaft-rheinhafen-logistik", "bav-pensionskasse-niederrhein-verbund"})


def sha(data):
    return hashlib.sha256(data).hexdigest()


def vor_lebensakten(path: str, data: bytes) -> bytes:
    """Rekonstruiert exakt die zwei PDF-Werkzeuge aus d0e8404a5 vor der Grundaktenausgabe."""
    if (path == "scripts/build-testakten-einzelpdf-zips.py"
            and sha(data) == "9fe87a109ef611648a2ccfadedf6a22149d1f0ef84e6a58962ee179f30ff9b02"):
        # Die frühere Einleitung und die serielle Schleife wieder einsetzen.
        # Die neuen Importe, der Fallzweig und die Parallelisierung entfallen.
        lines = data.splitlines(keepends=True)
        intro = b"""eigene PDF gerendert. Alle PDFs liegen unmittelbar auf der ZIP-Wurzelebene;
ehemalige Pfadbestandteile stehen lesbar im Dateinamen.
"""
        batch = b"""        for d in dirs:
            out = dist / f"testakte-{d.name}-einzelpdfs.zip"
            tmp = out.with_name(f".{out.name}.tmp")
            try:
                with zipfile.ZipFile(
                    tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1
                ) as individual:
                    count = add_testakte(individual, d)
                if count == 0:
                    tmp.unlink(missing_ok=True)
                    out.unlink(missing_ok=True)
                    skipped.append(d.name)
                    continue
                pending.append((tmp, out))
            except Exception:
                tmp.unlink(missing_ok=True)
                raise
            built.append(d)
            total_pdfs += count
            print(f"Baue {out.name}: {count} PDFs")
        for tmp, out in pending:
            tmp.replace(out)
"""
        previous = b"".join(lines[:7] + [intro] + lines[9:21] + lines[24:25] + lines[26:208]
                            + lines[220:272] + lines[276:308] + [batch] + lines[327:])
        expected = PARTNERAKTEN_ADDITIONS[path][0]
    elif (path == "scripts/testakte_einzelpdf_common.py"
          and sha(data) == "52b74c2aada9f97a6b146672d86ac0db7a9b6c89691d7d305352bc9d5fe844cd"):
        lines = data.splitlines(keepends=True)
        imports = b'from testakte_zip_common import flat_archive_pairs, preserves_directories, structured_archive_pairs\n'
        mapping = b'    return structured_archive_pairs(desired) if preserves_directories(testakte_dir) else flat_archive_pairs(desired)\n'
        previous = b"".join(lines[:16] + [imports] + lines[22:104] + [mapping] + lines[106:])
        expected = "ffc6ffe64ae04ddf0e0d863e479ef0e3b780572da812553933b4ae7b4aadd1dc"
    else:
        return data
    if sha(previous) != expected:
        raise ValueError(f"Generator vor den Lebensakten nicht bytegleich rekonstruierbar: {path}")
    return previous


def vor_formatvorlagen(path: str, data: bytes) -> bytes:
    """Nur den zusätzlichen ODT-Zweig aus #790 vor der älteren Prüfung zurückführen."""
    if (path != "scripts/build-testakte-gesamt-pdf.py"
            or sha(data) != "6d09ab31eda764035fcb41465bc9a106917e21223c82688f1268806608fa91b9"):
        return data
    lines = data.splitlines(keepends=True)
    previous = b"".join(lines[:889] + lines[897:])
    if sha(previous) != "8c4aa814ca1754a281b2f6c8c2586edc29066ec52e79962adfb48da3b816155e":
        raise ValueError(f"Generator vor den Formatvorlagen nicht bytegleich rekonstruierbar: {path}")
    return previous


def vor_scheidungsdrama(path: str, data: bytes) -> bytes:
    """Exakte Generatorstände aus 8af94edac auf die unmittelbare Vorfassung zurückführen."""
    if (path == "scripts/build-testakte-gesamt-pdf.py"
            and sha(data) == "8c4aa814ca1754a281b2f6c8c2586edc29066ec52e79962adfb48da3b816155e"):
        # Nur der zusätzliche Fallzweig in Zeile 1147. Der ältere Nachweis
        # für Autohaus und Neuralis wird anschließend unverändert geprüft.
        lines = data.splitlines(keepends=True)
        previous = b"".join(lines[:1146] + lines[1147:])
        expected = PARTNERAKTEN_ADDITIONS[path][0]
    elif (path == "scripts/testakte_office_pdf.py"
          and sha(data) == "2faf0bb06fd71be4a855b7129d58fed8738138a4a62798ca96911512aa5fda74"):
        # Import in Zeile 23 und der Excel-Sonderweg in Zeilen 162 bis 171.
        lines = data.splitlines(keepends=True)
        selection = (
            b"    candidates = [\n"
            b"        p\n"
            b"        for p in paths\n"
            b'        if p.suffix.lower().lstrip(".") in OFFICE_EXTS and valid_office_container(p)\n'
            b"    ]\n"
        )
        previous = b"".join(lines[:22] + lines[23:161] + [selection] + lines[171:])
        expected = "6db5ba03c30f388ae80d17eda040dd85ca9c08acdc6b0b8d17c3b1c7dfac9473"
    else:
        return data
    if sha(previous) != expected:
        raise ValueError(f"Generator vor dem Familienkurs nicht bytegleich rekonstruierbar: {path}")
    return previous


def pdf_facts(data):
    reader = PdfReader(io.BytesIO(data))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return {"sha256": sha(data), "pages": len(reader.pages), "text_sha256": sha(text.encode())}


def checked_file(root, record, *, generator=False):
    path = Path(record["path"])
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsicherer Inventarpfad {path}")
    file = root / path
    if not file.resolve().is_relative_to(root.resolve()) or any(p.is_symlink() for p in (file, *file.parents) if p != root.parent):
        raise ValueError(f"Quelle außerhalb des Checkouts oder Symlink: {path}")
    if not file.is_file():
        raise ValueError(f"Reguläre Quelle fehlt: {path}")
    data = file.read_bytes()
    if generator and sha(data) != record["sha256"]:
        data = vor_lebensakten(path.as_posix(), data)
        data = vor_formatvorlagen(path.as_posix(), data)
        data = vor_scheidungsdrama(path.as_posix(), data)
    digest = sha(data)
    if digest != record["sha256"]:
        addition = PARTNERAKTEN_ADDITIONS.get(path.as_posix()) if generator else None
        if addition is None or digest != addition[0]:
            raise ValueError(f"Quellhash abweichend: {path}")
        _, first, last = addition
        lines = data.splitlines(keepends=True)
        historical = b"".join(lines[: first - 1] + lines[last:])
        if sha(historical) != record["sha256"]:
            raise ValueError(f"Historischer Generator nicht bytegleich rekonstruierbar: {path}")
        return historical
    return data


def verify_inventory(root: Path) -> dict:
    """Prüft exakten Quellbestand, Generatoren, Fixture und jeden PDF-Mitgliedsinhalt.

    Keine Satzschriften, LibreOffice, Netzverbindung oder Artefakt-Runtime nötig.
    Ein aktualisierter äußerer ZIP-Hash allein genügt ausdrücklich nicht.
    """
    root = Path(root).resolve()
    inventory = json.loads((root / INVENTORY).read_text())
    if inventory.get("schema_version") != 1 or len(inventory.get("cases", [])) != 4:
        raise ValueError("bAV-Inventar muss alle vier Fälle im Schema 1 enthalten")
    if {c["slug"] for c in inventory["cases"]} != EXPECTED_SLUGS:
        raise ValueError("Falsche oder doppelte bAV-Fallzuordnung")
    if {r["path"] for r in inventory["generators"]} != set(GENERATOR_PATHS):
        raise ValueError("Unvollständige Generatorbindung")
    if len(inventory["generators"]) != len(GENERATOR_PATHS):
        raise ValueError("Doppelte Generatorbindung")
    for record in inventory["generators"]:
        checked_file(root, record, generator=True)
    for case in inventory["cases"]:
        slug = case["slug"]
        directory = root / "testakten" / slug
        if case["fixture"]["path"] != f"scripts/data/bav-konzern-faelle/{slug}.json":
            raise ValueError("Falscher Fixturepfad")
        fixture = json.loads(checked_file(root, case["fixture"]))
        if fixture["slug"] != slug:
            raise ValueError("Fixture gehört zu anderem Fall")
        expected = {str(p.relative_to(root)): p for p, _ in working_dump_archive_pairs(directory, include_gesamt_pdf=False)}
        if set(expected) != {r["path"] for r in case["sources"]}:
            raise ValueError(f"Nativer Bestand weicht ab: {slug}")
        if len(expected) != len(case["sources"]):
            raise ValueError("Doppelte native Quelle")
        fixture_items = [r for group in ("documents", "workbooks", "slides") for r in fixture.get(group, [])]
        fixture_paths = {str(directory.relative_to(root) / r["path"]) for r in fixture_items}
        if len(fixture_paths) != len(fixture_items):
            raise ValueError("Doppelte Fixturequelle")
        if fixture_paths != set(expected):
            raise ValueError(f"Fixture und native Auslieferung weichen ab: {slug}")
        for record in case["sources"]:
            checked_file(root, record)
        singles = case["pdf_zip"]
        if singles["path"] != f"bav-strategie-konzern/testakten/downloads/testakte-{slug}-einzelpdfs.zip":
            raise ValueError("PDF-ZIP-Pfad gehört nicht zum Fall")
        data = checked_file(root, singles)
        pairs = dict((n, p) for p, n in document_arcname_pairs(directory))
        records = {r["path"]: r for r in singles["members"]}
        if len(records) != len(singles["members"]):
            raise ValueError("Doppeltes PDF-Mitglied im Inventar")
        if set(records) != set(pairs):
            raise ValueError(f"Unvollständige PDF-Quellzuordnung: {slug}")
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if len(z.namelist()) != len(set(z.namelist())) or set(z.namelist()) != {"README.txt", *pairs}:
                raise ValueError(f"PDF-ZIP-Bestand weicht ab: {slug}")
            if not z.read("README.txt").startswith(NOTICE_BYTES):
                raise ValueError("Pflichthinweis fehlt")
            for name, source in pairs.items():
                pdf = z.read(name)
                facts = pdf_facts(pdf)
                if facts != {k: records[name][k] for k in facts}:
                    raise ValueError(f"PDF-Inventar stimmt nicht: {slug}/{name}")
                if not facts["pages"]:
                    raise ValueError(f"Leere PDF: {name}")
                if source.suffix.lower() == ".pdf" and pdf != source.read_bytes():
                    raise ValueError(f"Original-PDF verändert: {name}")
        combined = case["gesamt_pdf"]
        if combined["path"] != f"testakten/{slug}/gesamt-pdf/{slug}_gesamt.pdf":
            raise ValueError("Gesamt-PDF-Pfad gehört nicht zum Fall")
        facts = pdf_facts(checked_file(root, combined))
        if facts != {k: combined[k] for k in facts} or facts["pages"] != sum(r["pages"] for r in records.values()):
            raise ValueError(f"Gesamt-PDF-Seiten/-Inhalt weichen ab: {slug}")
    return inventory
