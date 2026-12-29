#!/usr/bin/env python3
"""Prüft die Werkstattfassungen und verpackt alle Arbeitsfassungen für den Offline-Einsatz."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from werkstatt_lesbarkeit import ROOT, rows

CONFIG = ROOT / "scripts/data/werkstatt-fallproben.json"
ARCHIVE = ROOT / "docs/werkstattprompts/Arbeitsfassungen.zip"
HINWEIS = "Gegenprobe nur bei passendem Sachverhalt."
FORTSETZUNG = (
    "Die Fallprobe liefert keine Tatsachen für die Akte. Einen neuen Beleg mit der bisherigen "
    "Aussage vergleichen und die Fundstelle auch bei gleichem Ergebnis berichtigen. Ändert sich die "
    "Bewertung, die betroffenen Stellen samt Folgewirkungen neu fassen. Bleibt ein Widerspruch "
    "entscheidend, beide Folgen knapp erklären und gezielt nach dem fehlenden Beleg fragen. Die "
    "übrige Arbeit im selben Entwurf abschließen. Interne Prüfnotizen getrennt halten."
)


def einbetten(text, probe):
    """Ersten Fachabsatz und Quellenanker erhalten, keine Überschrift oder Tabelle aufbrechen."""
    block = f"{HINWEIS} {probe}\n\n{FORTSETZUNG}\n\n"
    if HINWEIS in text:
        if text.count(HINWEIS) != 1 or block not in text:
            raise ValueError("Fallprobe verändert oder doppelt")
        if einbetten(text.replace(block, "", 1), probe) != text:
            raise ValueError("Fallprobe im falschen Abschnitt")
        return text
    # In manchen Texten ist bereits die erste Zeile nach dem Titel eine Abschnittsüberschrift.
    fence = None
    pos = 0
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
        if not fence and pos >= 550 and line.startswith("## ") and text[:pos].endswith("\n\n"):
            return text[:pos] + block + text[pos:]
        pos += len(line)
    raise ValueError("Kein geeigneter Abschnitt für die Gegenprobe")


def ausgaben():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    zuordnung = config["zuordnung"]
    proben = config["proben"]
    inventory = {row["pfad"] for row in rows()}
    if inventory != set(zuordnung):
        raise ValueError(f"Werkstattbestand abweichend: {sorted(inventory ^ set(zuordnung))}")
    if set(zuordnung.values()) != set(proben):
        raise ValueError("Fehlende oder nicht verwendete Fallprobe")
    for name in sorted(inventory):
        path = ROOT / name
        text = path.read_bytes().decode("utf-8")
        try:
            result = einbetten(text, proben[zuordnung[name]]).encode("utf-8")
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
        # Die zehn Texte gehören zum eigenständig geprüften PDF- und Quellenstand 445.36.2.
        # Die aktuellen Arbeitsfassungen stehen getrennt davon im neuen Sammelarchiv.
        archiviert = path.parent == ROOT / "insolvenzanfechtung/werkstattprompts"
        if not archiviert and result != path.read_bytes():
            raise ValueError(f"{name}: Fallprobe fehlt")
        twin = path.with_suffix(".txt")
        if twin.exists() and twin.read_bytes() != result:
            raise ValueError(f"{twin}: TXT weicht ab")
        yield name, result


def packen(ziel):
    daten = dict(ausgaben())
    infos = ["# Werkstatt-Prompts für die Arbeit an einer Akte", "",
             "Wählen Sie anhand des Fachgebiets einen Text aus. Kopieren Sie den gesamten Text "
             "in die zugelassene Umgebung und beschreiben Sie Ihren Auftrag. "
             "Für eine Nachlieferung bleiben Sie im selben Gespräch. "
             "Die Gegenprobe ist ein Beispiel und gehört nicht zu den Aktenangaben.", "",
             "Die zehn Anfechtungstexte enthalten hier die zusätzlichen Gegenproben. "
             "Die separat erhältlichen historischen PDFs bilden die frühere Fassung ab. "
             "Der Rechtsstand muss im Einzelfall geprüft werden.", "",
             "Für die zehn Testakten mit abweichenden Belegen steht am Ende dieser Datei ein "
             "eigener Arbeitsauftrag samt Vergleichstabelle.", "",
             "| Fachgebiet und Datei | SHA-256 |", "| --- | --- |"]
    for name, data in daten.items():
        infos.append(f"| [{name}]({name}) | {hashlib.sha256(data).hexdigest()} |")
    infos.extend(["", (ARCHIVE.parent / "Belegabgleich.md").read_text(encoding="utf-8").rstrip()])
    with ZipFile(ziel, "w") as archive:
        for name, data in [("README.md", ("\n".join(infos) + "\n").encode()), *daten.items()]:
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    return len(daten)


def pruefen():
    with tempfile.TemporaryDirectory() as work:
        candidate = Path(work) / ARCHIVE.name
        count = packen(candidate)
        with ZipFile(ARCHIVE) as before, ZipFile(candidate) as after:
            if before.namelist() != after.namelist() or any(
                before.read(name) != after.read(name) for name in after.namelist()
            ):
                raise ValueError("Arbeitsfassungen stimmen nicht mit den Quellen überein")
        return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--build", action="store_true", help="Nur das Sammelarchiv aktualisieren")
    args = parser.parse_args()
    if args.build:
        with tempfile.TemporaryDirectory(dir=ARCHIVE.parent) as work:
            temp = Path(work) / ARCHIVE.name
            packen(temp)
            temp.replace(ARCHIVE)
    print(f"{pruefen()} Arbeitsfassungen geprüft")
