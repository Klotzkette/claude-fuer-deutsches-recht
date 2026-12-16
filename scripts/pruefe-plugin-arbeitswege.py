#!/usr/bin/env python3
"""Verknüpft die aktiven Einstiege im Marketplace mit lokalen Übungsakten."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote, unquote
from zipfile import ZipFile, BadZipFile

from readme_decimal_headings import title_text
from skill_guide import DOWNLOAD, case_routes, entries
from skill_limits import MAX_ACTIVE_SKILLS_PER_PLUGIN

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/plugin-arbeitswege.md"
LAND = "landesverfassungsrecht"
UFERWERK = "arbeitsrecht-kuendigungsschutzklagewerkstatt"
# Besondere Ablagen bzw. fachlich gezielte Einstiege in umfangreiche Bestände.
LOKAL = {
    UFERWERK: "testakte/uferwerk-berufung",
    "arbeitszeugnisgenerator": "testakte/personalakten-fuer-zeugniserstellung",
    "beamtenrecht": "testakten/schulverwaltung/remonstration-schulamt-berlin",
    "bieter-unternehmen": "../testakten/03-bauleistung-stadthalle-musterstadt",
    "konkurrenten-rechtsschutz": "../testakten/06-konkurrentenrechtsschutz-rechenzentrum-musterkreis",
    "patentrecht": "Patentanmelder/01-moebel-schnappfuss",
    "vergabestelle-behoerden": "Interstate AG/09-brueckenneubau",
}
# Nur unter den im Plugin verlinkten Akten wählen. Bei gelöschten
# Zuordnungen abbrechen, statt unbemerkt eine andere Akte zu verlinken.
BEVORZUGT = {
    "aktenanleger": "forderung-lichtwerft",
    "berliner-schulrecht-eltern-schueler": "berlin-schule-klassenchat",
    "betreuungsrecht": "betreuung-hildegard-sauer",
    "fachanwalt-familienrecht": "unterhalt-berechnungsakte-vollstaendig-rosenheim",
    "fachanwalt-insolvenz-sanierungsrecht": "insolvenz-asset-deal-chaincortex-ai-berlin",
    "fachanwalt-sozialrecht": "rentenrecht-erwerbsminderung-long-covid-pots-koeln",
    "fachanwalt-urheber-medienrecht": "urheberrecht-musik-ki-songstreit-auerbach",
    "fachanwalt-verwaltungsrecht": "windpark-drittanfechtung-buergerinitiative-uckermark",
    "grundsteuerrecht": "steuer-grundsteuer-wolkenfels-berlin",
    "insolvenzverwaltung": "insolvenzverwaltung-moebelwerk-havelberg-regelverfahren",
    "kartellrecht-marktabgrenzung-pruefung": "kartell-zusammenschlusskontrolle-bahnbetonschwellen-grosskopf-westfalen",
    "ki-vo-ai-act-pruefer": "ki-hochrisiko-bewerbungsauswahl-kassel",
    "prozessrecht": "zivilprozess-werkvertragsstreit-saalbau-rosenheim-bgh-revision-pohlmann",
    "rentenpruefer": "rentenrecht-erwerbsminderung-orthopaedie-psyche-kassel",
    "umwandlungssteuerrecht": "heidenheim-kranhalle",
    "verfassungsrecht": "verfassungsbeschwerde-versammlungsfreiheit-klimacamp-saarbruecken-art-8-gg-tannenberg",
}


def lesen(path: Path) -> str:
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"Ziel außerhalb des Repositorys: {path}")
    return path.read_text(encoding="utf-8")


def titel(path: Path) -> str:
    match = re.search(r"^# (.+)$", lesen(path), re.M)
    if not match:
        raise ValueError(f"{path}: Titel fehlt")
    return title_text(match[1]).replace("[", "").replace("]", "").replace("|", "·")


def link(path: Path, label: str | None = None) -> str:
    target = path.relative_to(ROOT).as_posix()
    return f"[{label or titel(path)}](../{quote(target)})"


def zentral(page: Path):
    # Nur unmittelbare Fallseiten verknüpfen, keine Sammlung und keinen Release-Link.
    for ref in re.findall(r"\]\(((?:\.\.?/)*testakten/[^/)]+/(?:README\.md)?)\)", lesen(page)):
        path = (page.parent / unquote(ref)).resolve()
        if path.name != "README.md":
            path /= "README.md"
        if path.parent.parent == ROOT / "testakten":
            yield path


def akte(name: str, folder: Path) -> Path:
    if name in LOKAL:
        return (folder / LOKAL[name] / "README.md").resolve()
    if name in case_routes(ROOT):
        return case_routes(ROOT)[name]
    local = folder / "testakte/README.md"
    if local.is_file():
        return next(zentral(local), local)
    pages = sorted((folder / "testakten").glob("*/README.md"))
    pages = pages or list(zentral(folder / "README.md"))
    if name in BEVORZUGT:
        pages = [page for page in pages if page.parent.name == BEVORZUGT[name]]
    if not pages:
        raise ValueError("Keine eindeutige Fallseite für den Einstieg")
    subject = name.removeprefix("fachanwalt-").split("-")[0]
    return next((p for p in pages if p.parent.name.startswith(subject + "-")), pages[0])


def beleg(datei: Path) -> bool:
    if not datei.resolve().is_relative_to(ROOT):
        raise ValueError(f"Beleg außerhalb des Repositorys: {datei}")
    suffix = datei.suffix.lower()
    if suffix == ".pdf":
        with datei.open("rb") as stream:
            return stream.read(5) == b"%PDF-"
    if suffix in (".docx", ".xlsx", ".zip"):
        with ZipFile(datei) as z:
            if suffix == ".zip":
                return any(Path(i.filename).suffix.lower() in {".docx", ".xlsx", ".pdf", ".eml"}
                           and i.file_size > 0 for i in z.infolist())
            part = "word/document.xml" if suffix == ".docx" else "xl/workbook.xml"
            return part in z.namelist() and z.getinfo(part).file_size > 0
    return datei.name == "personalakte.md" and bool(lesen(datei).strip())


def aktenlink(page: Path, name: str) -> str:
    title = titel(page)
    if name == UFERWERK:
        material = ROOT / "docs/downloads/kuendigungsschutz/arbeitsrecht-muster-uferwerk-berufung-mit-nachtrag.zip"
        found = material.name in lesen(page) and beleg(material)
    else:
        found = any(beleg(file) for file in sorted(page.parent.rglob("*")) if file.is_file())
    if not found:
        raise ValueError(f"{page}: kein lokaler Aktenbeleg")
    return link(page, re.sub(r"^(?:Testakte|Akte)[: ]+", "", title))


def verlinkt(path: Path, text: str, base: Path) -> bool:
    return (f"]({DOWNLOAD}{quote(path.relative_to(ROOT).as_posix())})" in text
            or f"]({quote(path.relative_to(base).as_posix())})" in text)


def zeile(name: str, folder: Path, profiles: dict) -> tuple[int, str]:
    readme = folder / "README.md"
    text = lesen(readme)
    index = ROOT / "skills-index" / f"{name}.md"
    overview = lesen(index)
    active = {p.parent.name: p for p in sorted((folder / "skills").glob("*/SKILL.md"))}
    total = len(active)
    if not 1 <= total <= MAX_ACTIVE_SKILLS_PER_PLUGIN:
        raise ValueError(f"{total} aktive Skills")
    for slug, path in active.items():
        doc = lesen(path)
        fields, sep, body = doc.removeprefix("---\n").partition("\n---\n")
        if not (doc.startswith("---\n") and sep and re.search(r"^# .+", body, re.M)
                and re.search(rf"""^name: ['"]?{re.escape(slug)}['"]?\s*$""", fields, re.M)
                and re.search(r"^description: .+", fields, re.M)):
            raise ValueError(f"{path}: Name, Beschreibung oder Titel prüfen")
        if f"]({DOWNLOAD}{quote(path.relative_to(ROOT).as_posix())})" not in overview:
            raise ValueError(f"{path}: Link im Skill-Index fehlt")
    main = profiles[name]["entry_skills"][0]
    if main not in active:
        raise ValueError(f"Hauptskill {main} fehlt")
    intro = next((line for line in overview.splitlines() if line.startswith("**Hauptskill")), "")
    if name == LAND:
        if "16 Länder" not in intro:
            raise ValueError("Länderauswahl im Skill-Index fehlt")
        if total != 16:
            raise ValueError("16 Länderskills erwartet")
        selection = lesen(folder / "testakten/README.md")
        for slug, path in active.items():
            state = slug.removesuffix("-verfassung-pruefen")
            page = folder / f"testakten/landesrecht-{state}/README.md"
            if not all(verlinkt(p, text, folder) for p in (path, page)):
                raise ValueError(f"{state}: Link zu Skill oder Fall fehlt")
            if not verlinkt(page, selection, folder / "testakten"):
                raise ValueError(f"{state}: Link in der Fallauswahl fehlt")
            aktenlink(page, name)
        start = link(index, "16 Länder")
        case = link(folder / "testakten/README.md")
        comparison = "Länderwahl"
    else:
        path = active[main]
        if not verlinkt(path, intro, folder):
            raise ValueError(f"{main} im Skill-Index nicht als Hauptskill ausgewiesen")
        if not verlinkt(path, text, folder):
            raise ValueError(f"Hauptskill {main} in der README nicht verlinkt")
        start = link(path)
        case = aktenlink(akte(name, folder), name)
        comparison = f"{total - 1} + 1"
    return total, f"| {link(readme, name)} | {start} | {case} | {link(index, str(total))} | {comparison} |"


def seite() -> str:
    plugins = json.loads(lesen(ROOT / ".claude-plugin/marketplace.json"))["plugins"]
    paths = {p["name"]: ROOT / p["source"] for p in plugins}
    profiles = entries(ROOT)
    if len(plugins) != len(paths) or len({p.resolve() for p in paths.values()}) != len(paths):
        raise ValueError("Doppelter Pluginname oder Quellpfad")
    if LAND not in paths:
        raise ValueError(f"{LAND} fehlt im Marketplace")
    if paths.keys() != profiles.keys():
        raise ValueError(f"Abweichung Profil/Marketplace: {sorted(paths.keys() ^ profiles.keys())}")
    groups, counts, errors = {}, Counter(), []
    for name in sorted(paths):
        try:
            n, row = zeile(name, paths[name], profiles)
            if name != LAND:
                counts[n] += 1
            groups.setdefault(name[0].upper(), []).append(row)
        except (IndexError, KeyError, OSError, ValueError, BadZipFile) as exc:
            errors.append(f"{name}: {exc}")
    if errors:
        raise ValueError("\n".join(errors))
    total = sum(k * v for k, v in counts.items()) + 16
    smaller = sum(v for k, v in counts.items() if k < 11)
    bigger = sum(v for k, v in counts.items() if k > 11)
    jumps = " · ".join(f"[{letter}](#{letter.lower()})" for letter in groups)
    tables = []
    for letter, rows in groups.items():
        tables.append(f"### {letter}\n\n"
                      "| Plugin | Hauptskill | Erste Akte oder Auswahl | Aktiv | Aufbau |\n"
                      "| --- | --- | --- | ---: | ---: |\n" + "\n".join(rows))
    print(f"{len(paths)} Plugins, {total} aktive Skills, {counts[11]} mit 10 + 1, {smaller} darunter, {bigger} darüber")
    return f"""# Vom Auftrag zur ersten Akte

Suchen Sie mit **Strg+F** oder **⌘F** nach Ihrem Thema. Der Pluginname öffnet die Anleitung, der Hauptskill den Arbeitsablauf und der Fall die Seite mit den Übungsunterlagen. Die Zahl verlinkt alle Aufgaben des Plugins.

**Erster Durchgang** · Öffnen Sie die Akte und geben Sie zunächst nur die Eingangsunterlagen in eine dafür freigegebene Umgebung. Verwenden Sie beim installierten Plugin den Hauptskill. Die Anleitung zeigt, welche eigenständigen Prompts sich ohne Installation verwenden lassen.

> Kläre zuerst, wer welches Ergebnis bis wann braucht. Trenne belegte Tatsachen von Behauptungen und nenne für jede entscheidende Lücke die benötigte Unterlage. Beginne mit dem Teil des Auftrags, den du schon ausführen kannst.

**Zweiter Durchgang** · Reichen Sie eine weitere Unterlage nach. Lassen Sie sich zeigen, welche Passage des ersten Entwurfs sich aus welchem Beleg ändert und welche Annahme bestehen bleibt.

## Verteilung und Prüfgrenzen

{len(paths)} Plugins enthalten {total} aktive Skills. {counts[11]} Plugins haben zehn Fachskills und einen Hauptskill. {smaller} liegen darunter und {bigger} darüber. Beim Landesverfassungsrecht übernimmt jeder der 16 Länderskills den vollständigen Auftrag. Die [Repository-Regeln](../AGENTS.md) erlauben insgesamt höchstens {MAX_ACTIVE_SKILLS_PER_PLUGIN} aktive Skills je Plugin.

Die letzte Spalte zeigt die Zahl der Fachskills plus Hauptskill. Die Spalte „Aktiv“ zählt für jeden [Marketplace-Eintrag](../.claude-plugin/marketplace.json) die Dateien unter `skills/*/SKILL.md`. Referenztexte und eigenständige Prompts bleiben bei der Zählung außen vor. Derselbe Fall kann mehrere Berufsrollen abdecken.

[Die Prüfung](../scripts/pruefe-plugin-arbeitswege.py) gleicht Namen, Beschreibungsfelder und Überschriften mit den aktiven Pfaden sowie die Verlinkung mit dem Skill-Index ab. Für Plugins mit einem Hauptskill muss der erste Eintrag im [Einstiegsprofil](../scripts/data/werkstatt-visualisierung-profile.json) als Hauptskill im Skill-Index und als Link in der Plugin-Anleitung stehen. Beim Landesverfassungsrecht wird jeder Länderskill mit der passenden Akte abgeglichen. Für jede gewählte Fallseite wird mindestens ein lokaler Beleg anhand von PDF-Kennung, Dateiverzeichnis im Office- oder ZIP-Archiv oder Personalaktentext geprüft. Das ist eine Strukturprüfung. Rechtliche Richtigkeit, Vollständigkeit der Arbeitsabläufe, Archivintegrität und automatische Auswahl in einer konkreten App bleiben gesondert zu prüfen.

Zum Abgleich im Repository dient `python3 scripts/pruefe-plugin-arbeitswege.py --check`. Ohne Option erzeugt das Skript diese Seite.

## Arbeitswege von A bis Z

{jumps}

""" + "\n\n".join(tables) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true", help="Nur prüfen, keine Datei schreiben")
    args = parser.parse_args()
    try:
        text = seite()
        if args.check:
            if lesen(OUT) != text:
                raise ValueError(f"{OUT}: Abweichung. Ohne --check neu erzeugen.")
        else:
            OUT.write_text(text, encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
