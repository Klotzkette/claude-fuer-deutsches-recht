"""Kurze Arbeitswege für Plugin-READMEs und die zugehörigen Skill-Seiten."""
from functools import lru_cache
import json
from os.path import relpath
from pathlib import Path
import re
from urllib.parse import quote

from readme_decimal_headings import title_text
from werkstatt_visualisierung import load_profiles

DOWNLOAD = "https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path="
BEGIN, END = "<!-- BEGIN skill-einstieg -->", "<!-- END skill-einstieg -->"
SPECIAL_CASES = {
    "arbeitszeugnisgenerator": "personalakten-für-die-zeugniserstellung",
    "bauunternehmer-einkauf": "2-die-drei-krimpfort-akten",
    "zahlungsunfaehigkeits-und-ueberschuldungspruefer": "3-testakten-zur-vorbereitung-einer-insolvenzanfechtung",
}


@lru_cache(maxsize=4)
def entries(root):
    source = root / "scripts/data/werkstatt-visualisierung-profile.json"
    return load_profiles(source) if source.is_file() else {}


@lru_cache(maxsize=4)
def case_routes(root):
    source = root / "scripts/data/fallwerkstatt.json"
    if not source.is_file():
        return {}
    result = {}
    for slug, case in json.loads(source.read_text(encoding="utf-8")).items():
        for plugin in case["wege"]:
            if plugin in result:
                raise ValueError(f"{plugin}: mehrere Einstiegsakten in der Fallwerkstatt")
            result[plugin] = root / "docs/fallwerkstatt" / slug / "README.md"
    return result


# Diese eigenständigen Pakete enthalten weder den zentralen Skill-Index
# noch die getrennten Übungsakten. Querverweise bleiben auch im Archiv nutzbar.
SEPARATE_PACKAGES = {
    "rechtsabteilung-forderungsmanagement-immobilienunternehmen",
    "schriftsatzwerkstatt-bea",
    "jugendmedienschutz-und-medienangebote",
}


def guide_target(root, directory, page, target):
    if directory.name in SEPARATE_PACKAGES:
        url = "https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/"
        return url + quote(target.relative_to(root).as_posix(), safe="/")
    return Path(relpath(target, page.parent)).as_posix()


def practice_link(root, name, directory, page):
    """Fallseiten verlinken. Die Downloadgruppen mit den Hinweisen bleiben beim Fall."""
    target = case_routes(root).get(name)
    if target:
        return f"[Testakte mit Grundakte und Nachlieferung]({guide_target(root, directory, page, target)})"
    for folder in ("testakten", "testakte"):
        local = directory / folder / "README.md"
        if local.is_file():
            return f"[Testakten]({guide_target(root, directory, page, local)})"
    readme = directory / "README.md"
    text = readme.read_text(encoding="utf-8")
    section = SPECIAL_CASES.get(name)
    if not section and ('id="zugeordnete-testakten"' in text or "## Zugeordnete Testakten" in text):
        section = "zugeordnete-testakten"
    if not section:
        return ""
    target = "" if page == readme else Path(relpath(readme, page.parent)).as_posix()
    return f"[Testakten]({target}#{section})"


def guide(root, directory, page):
    name = directory.name
    profile = entries(root).get(name)
    if not profile:  # Einzelne Generator-Fixtures haben kein Workflow-Verzeichnis.
        return ""
    slug = profile["entry_skills"][0]
    source = directory / "skills" / slug / "SKILL.md"
    heading = re.search(r"^# (.+)$", source.read_text(encoding="utf-8"), flags=re.M)
    if not heading:
        raise ValueError(f"{source}: Titel des Hauptskills fehlt")
    main_title = title_text(heading[1])
    link = DOWNLOAD + quote(source.relative_to(root).as_posix(), safe="/")
    choices = (guide_target(root, directory, page, root / "skills-index" / f"{name}.md")
               if page.parent == directory else "") + "#skills-in-diesem-plugin"
    if name == "landesverfassungsrecht":
        start = (f"**Hauptskill nach Bundesland wählen** · [Alle 16 Länder]({choices}). "
                 "Jeder Länderskill bearbeitet den vollständigen Auftrag.")
    else:
        start = f"**Hauptskill** · [{main_title} (Markdown)]({link})"
        if len(list((directory / "skills").glob("*/SKILL.md"))) > 1:
            start += f" · [Einzelaufgabe wählen]({choices})"
    case = practice_link(root, name, directory, page)
    return start + (" · " + case if case else "")


def with_guide(root, path, text):
    # Die Vergabe-Rollen haben einen eigenen Generator und eigene Startabschnitte.
    # Auf den zentralen Skill-Seiten erscheinen auch diese Arbeitswege.
    if path.parent.parent.name == "vergaberecht-werkstatt":
        return text
    content = guide(root, path.parent, path)
    if not content:
        return text
    marker = f"{BEGIN}\n{content}\n{END}"
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
            raise ValueError(f"{path}: Markierung des Skill-Einstiegs ist nicht eindeutig")
        return text[:text.index(BEGIN)] + marker + text[text.index(END) + len(END):]
    title = re.search(r"^# .+$", text, flags=re.M)
    if not title:
        raise ValueError(f"{path}: Seitentitel fehlt")
    return text[:title.end()] + "\n\n" + marker + text[title.end():]
