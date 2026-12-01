#!/usr/bin/env python3
"""Baut und verifiziert die zwölf Familienrechts-Kursakten und die gemeinsame Offline-Kursmappe."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import posixpath
import re
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urlsplit, urlunsplit
from zipfile import ZipFile

from akteneingang.ausgabe import archive
from familienkurs_akten import (
    DOWNLOADS, FAMILIENAKTEN, KURSORDNER, PAKET, README_ENDE, README_START, aktenzip,
    bestandsakte_url, kursabschnitt,
)
from testakte_disclaimer import NOTICE_BYTES, NOTICE_FILENAME
from testakte_file_filter import include_in_working_dump
from testakte_grundakte import selection
from testakte_zip_common import safe_archive_name

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "fachanwalt-familienrecht"
ZIEL = ROOT / DOWNLOADS
KURSSTART = Path("Grundakte/Kursstart.md")
MARKDOWN_ZIEL = re.compile(r"\]\(([^\s()]+)\)")
PROMPT_DATEI = "Kurs-Prompts.txt"


def check_case_list():
    text = (PLUGIN / "README.md").read_text(encoding="utf-8")
    cases = re.findall(r"\]\(\.\./testakten/([^/)]+)/README\.md\)", text)
    if set(cases) != set(FAMILIENAKTEN):
        raise ValueError("Fallbestand der Kursmappe stimmt nicht mit den Plugin-Testakten überein")


def set_readmes():
    marker = "<!-- BEGIN gesamt-pdf-section (autogen) -->"
    for slug in FAMILIENAKTEN:
        path = ROOT / "testakten" / slug / "README.md"
        text = path.read_text(encoding="utf-8")
        section = kursabschnitt(slug)
        if text.count(section) == 1:
            continue
        if text.count(marker) != 1:
            raise ValueError(f"{path}: abweichender Einstieg oder Downloadblock")
        if README_START in text or README_ENDE in text:
            if text.count(README_START) != 1 or text.count(README_ENDE) != 1 or text.index(README_START) > text.index(README_ENDE):
                raise ValueError(f"{path}: mehrdeutiger Kursabschnitt")
            before, block = text.split(README_START)
            _, after = block.split(README_ENDE)
            text = before + section.strip() + after
        else:
            text = text.replace(marker, section + marker, 1)
        path.write_text(text, encoding="utf-8")


def kopiertexte(guide):
    """Die Eingaben als Klartext exportieren und jeden Link mit der benannten Fallseite abgleichen."""
    expected = {slug: bestandsakte_url(slug) for slug in FAMILIENAKTEN}
    chapters = []
    seen_cases = set()
    standard = 0
    title = None
    slug = None
    for line in guide.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            title = line[4:]
            slug = None
        case = re.search(r"\]\(\.\./testakten/([^/]+)/Grundakte/Kursstart\.md\)", line)
        if case:
            slug = case[1]
        if not title or not line.startswith("> ") or line[2:].startswith(("Diese Testakte", "This test case")):
            continue
        # Der vollständige Link muss auch beim Kopieren aus der gerenderten Fassung erhalten bleiben.
        public = re.findall(r"\[(https://[^\]]+)\]\(\1\)", line)
        if len(public) != 1 or public[0] not in expected.values() or (slug and public[0] != expected[slug]):
            raise ValueError(f"{title}: der kopierbare Download fehlt oder gehört zu einem anderen Fall")
        if slug:
            if slug in seen_cases:
                raise ValueError(f"{title}: Fall kommt zweimal unter den Kopiertexten vor")
            seen_cases.add(slug)
        else:
            standard += 1
        prompt = line[2:].replace(f"[{public[0]}]({public[0]})", public[0])
        if not slug and standard == 1:
            chapters.append("Fünf Arbeitsaufträge mit derselben Akte")
        chapters.append(title + "\n\n" + prompt)
        title = None
    if seen_cases != set(FAMILIENAKTEN) or standard != 5:
        raise ValueError("Kopiertexte: zwölf Fälle und fünf Standardaufträge erwartet")
    return ("Familienrecht · Prompts für den Einführungskurs\n\n"
            "Kopieren Sie jeweils den vollständigen Absatz unter der Überschrift in einen Chat. "
            "Für den Einstieg genügt der Text. Der GitHub-Link führt zur öffentlichen Bestandsakte. "
            "Die zusätzlichen Kursunterlagen finden Sie in der Offline-Kursmappe.\n\n\n"
            + "\n\n\n".join(chapters) + "\n").encode("utf-8")


def offline_links(source, member, destinations):
    """Übersetzt relative Quellenlinks in die tatsächlich beigefügten Dateien."""
    def replace(match):
        url = urlsplit(match[1])
        if url.scheme or url.netloc or not url.path:
            return match[0]
        original = (source.parent / unquote(url.path)).resolve()
        if original not in destinations:
            raise ValueError(f"{source}: Offline-Ziel fehlt für {url.path}")
        path = posixpath.relpath(destinations[original], posixpath.dirname(member) or ".")
        return "](" + urlunsplit(("", "", quote(path, safe="/"), url.query, url.fragment)) + ")"
    return MARKDOWN_ZIEL.sub(replace, source.read_text(encoding="utf-8")).encode("utf-8")


def case_files(slug):
    case = ROOT / "testakten" / slug
    sources = {}
    for path in sorted(case.rglob("*")):
        rel = path.relative_to(case)
        if path.is_symlink():
            raise ValueError(f"{slug}: symbolischer Link {rel}")
        if not path.is_file() or any(p.startswith(".") or p == "__pycache__" for p in rel.parts):
            continue
        if rel == KURSSTART:
            sources[path] = "Kursstart.md"
        elif rel.parts[0] in KURSORDNER:
            if path.suffix.lower() not in {".eml", ".pdf", ".docx", ".xlsx", ".csv", ".txt", ".png", ".jpg", ".jpeg"}:
                raise ValueError(f"{slug}: unerwartetes Format in der Kursakte: {rel}")
            sources[path] = rel.as_posix()
        elif include_in_working_dump(path, case):
            sources[path] = "Bestandsakte/" + rel.as_posix()

    initial = selection()["central"][slug]
    if not set(case / name for name in initial).issubset(sources):
        raise ValueError(f"{slug}: ausgewählter Bestandsbeleg fehlt")
    start = case / KURSSTART
    if start not in sources or not any(n.startswith("Grundakte/") and n.endswith(".eml") for n in sources.values()):
        raise ValueError(f"{slug}: Kursstart oder Eingangsmail fehlt")
    if not any(n.startswith("Nachlieferung/") for n in sources.values()):
        raise ValueError(f"{slug}: zweite Arbeitsrunde fehlt")
    readme = (
        "\n" + case.joinpath("README.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ") + "\n\n"
        "Kopieren Sie den Fallprompt aus Kursstart.md. Er enthält den kurzen Sachverhalt und "
        "funktioniert schon im leeren Chat. Für die Aktenarbeit laden Sie die dort benannten "
        "Belege aus Grundakte hoch. In Nachlieferung liegt das Material für den nächsten Schritt. "
        "Eine Mailanlage und ihr separat "
        "abgelegtes Exemplar zählen als ein Beleg. Bei einer Word-Datei mit Druckkopie genügt "
        "für die erste Auswertung eine Fassung.\n\n"
        "Bestandsakte enthält die Quellen der gesondert erhältlichen Bestandsausgabe in ihrer "
        "fachlichen Ablage. Dort finden Sie die folgenden ausgewählten Eingangsbelege.\n"
        + "".join(f"  Bestandsakte/{name}\n" for name in initial)
    )
    files = {NOTICE_FILENAME: NOTICE_BYTES + readme.encode(), "Kursstart.md": offline_links(start, "Kursstart.md", sources)}
    for path, member in sources.items():
        if path != start:
            files[member] = path.read_bytes()
    return files, sources


def checked_archive(files):
    if len({name.casefold() for name in files}) != len(files) or not all(
        safe_archive_name(name, allow_directories=True) for name in files
    ):
        raise ValueError("Nicht eindeutiger oder nicht portabler Archivpfad")
    for member, content in files.items():
        if not member.endswith(".md"):
            continue
        for link in MARKDOWN_ZIEL.finditer(content.decode("utf-8")):
            url = urlsplit(link[1])
            if url.scheme or url.netloc or not url.path:
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(member), unquote(url.path)))
            if target not in files:
                raise ValueError(f"{member}: Offline-Verweis außerhalb des Pakets: {url.path}")
    result = archive(files)
    with ZipFile(io.BytesIO(result)) as product:
        if product.namelist() != list(files) or product.testzip() or not product.read(NOTICE_FILENAME).startswith(NOTICE_BYTES):
            raise ValueError("ZIP-Inhalt, CRC oder Wurzelhinweis beschädigt")
    return result


def prompt_sources():
    """Ermittelt auch die lokal verlinkten Fachblätter der eigenständigen Prompts."""
    pending = [PLUGIN / f"fachanwalt-familienrecht-{kind}.md" for kind in ("werkstatt", "schnellstart", "hauptproblem")]
    sources = {}
    while pending:
        path = pending.pop()
        if path in sources:
            continue
        sources[path] = "Kursleitung/" + path.relative_to(PLUGIN).as_posix()
        for link in MARKDOWN_ZIEL.finditer(path.read_text(encoding="utf-8")):
            url = urlsplit(link[1])
            if url.scheme or url.netloc or not url.path:
                continue
            target = (path.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(PLUGIN) or not target.is_file() or target.suffix != ".md":
                raise ValueError(f"{path}: lokales Fachblatt fehlt oder verlässt das Plugin: {url.path}")
            pending.append(target)
    return sources


def outputs():
    check_case_list()
    guide = PLUGIN / "KURS.md"
    guide_pdf = ZIEL / "Kursleitfaden.pdf"
    directions = (
        "\nFamilienrecht – Einführungskurs\n\nÖffnen Sie Kursleitung/KURS.md oder "
        "Kursleitung/Kursleitfaden.pdf für Fallauswahl und Kursablauf. In Kursleitung/Kurs-Prompts.txt "
        "können Sie alle Fall- und Standardprompts mit dem direkten GitHub-Link einzeln kopieren. "
        "Unter Akten hat jeder Fall "
        "einen eigenen Ordner mit Kursstart.md, den Quellen für die erste Runde und der "
        "Nachlieferung. Werkstatt, Schnellstart und Schwerpunkt-Prompt zum Zugewinn in Kursleitung lassen sich ohne "
        "Plugin-Installation in einem KI-Chat verwenden.\n"
    )
    all_files = {NOTICE_FILENAME: NOTICE_BYTES + directions.encode()}
    text_member = "Kursleitung/" + PROMPT_DATEI
    destinations = {guide: "Kursleitung/KURS.md", guide_pdf: "Kursleitung/Kursleitfaden.pdf",
                    ZIEL / PAKET: NOTICE_FILENAME, ZIEL / PROMPT_DATEI: text_member}
    packages = {PROMPT_DATEI: kopiertexte(guide)}
    all_files[text_member] = packages[PROMPT_DATEI]
    inventory = {}
    for slug in FAMILIENAKTEN:
        files, sources = case_files(slug)
        name = aktenzip(slug)
        packages[name] = checked_archive(files)
        inventory[slug] = {
            "datei": name,
            "sha256": hashlib.sha256(packages[name]).hexdigest(),
            "grundakte": sum(n.startswith("Grundakte/") for n in files),
            "nachlieferung": sum(n.startswith("Nachlieferung/") for n in files),
            "bestandsakte": sum(n.startswith("Bestandsakte/") for n in files),
        }
        prefix = f"Akten/{slug}/"
        all_files.update((prefix + member, content) for member, content in files.items())
        destinations.update((path, prefix + member) for path, member in sources.items())
        destinations[ROOT / "testakten" / slug / "README.md"] = prefix + "Kursstart.md"
        destinations[ZIEL / name] = prefix + "Kursstart.md"
    for source, member in prompt_sources().items():
        destinations[source] = member
        all_files[member] = source.read_bytes()
    all_files[destinations[guide]] = offline_links(guide, destinations[guide], destinations)
    all_files[destinations[guide_pdf]] = guide_pdf.read_bytes()
    packages[PAKET] = checked_archive(all_files)
    register = {"faelle": inventory, "kursmappe": {"datei": PAKET, "sha256": hashlib.sha256(packages[PAKET]).hexdigest()}}
    packages["bestand.json"] = (json.dumps(register, ensure_ascii=False, indent=2) + "\n").encode()
    return packages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ziel", type=Path, default=ZIEL)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bauen", action="store_true", help="Kursmappe und Einzelakten lokal erzeugen")
    mode.add_argument("--check", action="store_true", help="Vorhandene Pakete byteweise mit einem Neubau vergleichen")
    mode.add_argument("--readmes", action="store_true", help="Fallbezogene Kurseinstiege setzen")
    args = parser.parse_args()
    if args.readmes:
        set_readmes()
        return
    packages = outputs()
    for slug in FAMILIENAKTEN:
        case = ROOT / "testakten" / slug
        if (case / "README.md").read_text(encoding="utf-8").count(kursabschnitt(slug)) != 1:
            raise ValueError(f"{slug}: Kurseinstieg in der Fall-README fehlt")
    if args.check:
        for name, data in packages.items():
            if args.ziel.joinpath(name).read_bytes() != data:
                raise ValueError(f"{name}: Ausgabe weicht vom Neubau ab")
    else:
        args.ziel.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.ziel) as directory:
            for name, data in packages.items():
                Path(directory, name).write_bytes(data)
            for name in packages:
                os.replace(Path(directory, name), args.ziel / name)
    print(f"{len(FAMILIENAKTEN)} native Kursakten und gemeinsame Kursmappe einschließlich Leitfaden geprüft.")


if __name__ == "__main__":
    main()
