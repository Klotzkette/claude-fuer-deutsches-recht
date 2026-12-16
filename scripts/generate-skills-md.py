#!/usr/bin/env python3
"""Generiert die globale SKILLS.md (Skill-Gesamtübersicht) aus dem Repo.

Wird bei jeder Release-Vorbereitung gelaufen. Garantiert, dass jeder neue
Skill, der irgendwo unter <plugin>/skills/<skill>/SKILL.md angelegt wird,
automatisch in der SKILLS.md auftaucht — mit:

- Direkter Dateidownload des unveränderten SKILL.md-Inhalts über die
  statische Downloadseite des Repositorys.
- Pro Plugin: ZIP-Download-Link auf das Release-Asset
  https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download/<plugin>.zip
- Oben prominenter Hinweis: Skills sind reine Markdown-Prompts und
  funktionieren per Copy-Paste in jedem Chatbot.

Idempotent: schreibt SKILLS.md neu. Liest Version aus marketplace.json.
"""
from __future__ import annotations


if __name__ == "__main__":
    from generator_cli import parse_generator_cli

    parse_generator_cli(__doc__)

from release_routing import marketplace_version, catalog_plugin_asset_url
import json
import re
import sys
from pathlib import Path

from consolidation_editions import register as consolidation_edition
from prompt_profiles import enabled, formats, standalone_kinds
from urllib.parse import quote

from skill_overview_text import description
from skill_guide import guide
from werkstatt_visualisierung import load_profiles as load_workflow_profiles

REPO_ROOT = Path(__file__).resolve().parent.parent
GH_OWNER = "Klotzkette"
GH_REPO = "claude-fuer-deutsches-recht"
GH_RELEASE = f"https://github.com/{GH_OWNER}/{GH_REPO}/releases/latest/download"
DOWNLOAD_BASE = f"https://{GH_OWNER.lower()}.github.io/{GH_REPO}/download.html?path="
SKILLS_INDEX_DIR = REPO_ROOT / "skills-index"


def markdown_download_url(repo_path: str) -> str:
    return DOWNLOAD_BASE + quote(repo_path, safe="/")


def skill_count_label(skills: list[str]) -> str:
    return "1 Skill" if len(skills) == 1 else f"{len(skills)} Skills"


def natural_key(text: str) -> list[object]:
    normalized = text.lower()
    if re.match(r"^lph\d", normalized):
        normalized = f"lphz-{normalized}"
    normalized = re.sub(r"(?<=[a-z])(?=\d)", "-", normalized)
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", normalized)]


def collect_plugins() -> list[tuple[str, list[str]]]:
    """Liest marketplace.json und scannt jeden Plugin-Ordner alphabetisch."""
    market = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text())
    out: list[tuple[str, list[str]]] = []
    for plugin in market["plugins"]:
        name = plugin["name"]
        source = plugin.get("source", f"./{name}")
        rel = source[2:] if source.startswith("./") else source
        skills_dir = REPO_ROOT / rel / "skills"
        if not skills_dir.is_dir():
            continue
        skills = sorted(
            (
                d.name
                for d in skills_dir.iterdir()
                if d.is_dir() and (d / "SKILL.md").is_file()
            ),
            key=natural_key,
        )
        if skills:
            out.append((name, skills))
    return sorted(out, key=lambda item: natural_key(item[0]))


def group_label(name: str) -> str:
    first = name[:1].upper()
    return first if first.isalpha() else "0-9"


def grouped_plugins(
    plugins: list[tuple[str, list[str]]],
) -> list[tuple[str, list[tuple[str, list[str]]]]]:
    groups: dict[str, list[tuple[str, list[str]]]] = {}
    for plugin in plugins:
        groups.setdefault(group_label(plugin[0]), []).append(plugin)
    labels = sorted(groups, key=lambda value: (value != "0-9", value))
    return [(label, groups[label]) for label in labels]


def alphabetical_navigation(plugins: list[tuple[str, list[str]]]) -> str:
    labels = [label for label, _ in grouped_plugins(plugins)]
    return " · ".join(f"[{label}](#{label.lower()})" for label in labels)


def header(total_skills: int, total_plugins: int, version: str) -> str:
    megazip = f"{GH_RELEASE}/alle-plugins-megazip.zip"
    komplett = f"{GH_RELEASE}/alles-komplettpaket.zip"
    alle_md = f"{GH_RELEASE}/alle-skills-markdown.zip"
    return f"""# Skill-Gesamtübersicht

Gesamtübersicht aller **{total_skills} Skills** in **{total_plugins} Plugins**. Wähle in der Tabelle ein Plugin, um seine Skills zu lesen oder herunterzuladen.

Stand: `{version}` (Basisversion des Marketplaces).

[Repository-Start](README.md) · [Download-Index](ASSET_INDEX.md) · [Werkstatt und Schnellstart](docs/werkstatt-und-schnellstart-coverage.md) · [Testakten](testakten/README.md) · [Plugin-Katalog](README.md#was-ist-drin) · [Detailseiten](skills-index/)

## Alle Skills auf einmal herunterladen

| Paket | Inhalt | Download |
| --- | --- | --- |
| **Alle Skills als Markdown** | Skilltexte, Markdown-Referenzen und Plugin-READMEs des Sammelreleases | [`alle-skills-markdown.zip`]({alle_md}) |
| **Alle Plugins (installierbar)** | Installierbare Einzel-ZIPs des Sammelreleases | [`alle-plugins-megazip.zip`]({megazip}) |
| **Komplettpaket (alles)** | Plugins + Skill-Markdowns + Testakten + Übersichten | [`alles-komplettpaket.zip`]({komplett}) |

Für ein bestimmtes Plugin führt die [Plugin-Tabelle](#alle-plugins) zum zugehörigen Einzel-ZIP. Werkstatt und Schnellstart kannst du dort als einzelne Promptdateien herunterladen.

## Einzelnen Skill oder eigenständigen Prompt verwenden

1. **Einzelne Aufgabe bearbeiten.** Öffne beim gewünschten Plugin **Skills ansehen**. Wähle anhand der Beschreibung einen Skill und lade seine Markdown-Datei herunter. Verlinkte Referenzen und benötigte Werkzeuge findest du in der Plugin-README.
2. **Direkt im Chat beginnen.** Wähle in der Plugin-Tabelle einen verfügbaren **Schnellstart** für einen ersten Entwurf oder eine **Werkstatt** für einen mehrstufigen Vorgang. Gib den Prompt zusammen mit deinem Auftrag und den relevanten Unterlagen in den Chat.
3. **Regelmäßig mit einem Plugin arbeiten.** Die [Installationsanleitung](INSTALLATION_EINFACH.md) erklärt den Marketplace und den ZIP-Import für die jeweilige Anwendung.

English: Select **Skills ansehen** to browse a plugin’s workflows. **Download MD** saves the Markdown file for the selected skill or standalone prompt.

"""


def plugin_overview_table(plugins: list[tuple[str, list[str]]]) -> str:
    lines = [
        "## Alle Plugins",
        "",
        "Wähle einen Anfangsbuchstaben. Unter **Skills ansehen** findest du die Arbeitsabläufe des Plugins. Die letzten drei Spalten führen zu den verfügbaren Prompts und zum installierbaren Einzelpaket.",
        "",
        alphabetical_navigation(plugins),
        "",
    ]
    platform_version = marketplace_version(REPO_ROOT)
    for label, items in grouped_plugins(plugins):
        lines.extend(
            [
                f"### {label}",
                "",
                "| Plugin | Skills | Detailseite | Werkstatt (Markdown) | Schnellstart (Markdown) | Plugin-ZIP |",
                "| --- | ---: | --- | --- | --- | --- |",
            ]
        )
        for name, skills in items:
            source_rel = _source_rel_for(name)
            zip_url = catalog_plugin_asset_url(name, platform_version, root=REPO_ROOT)
            werkstatt_url = markdown_download_url(f"{source_rel}/{name}-werkstatt.md")
            schnellstart_url = markdown_download_url(f"{source_rel}/{name}-schnellstart.md")
            workshop_download = " · ".join(f"[Werkstatt-{ext.upper()} herunterladen]({markdown_download_url(f'{source_rel}/{name}-werkstatt.{ext}')})" for ext in formats(name)) if enabled(name, "werkstatt") else "Nicht vorgesehen"
            quickstart_download = " · ".join(f"[Schnellstart-{ext.upper()} herunterladen]({markdown_download_url(f'{source_rel}/{name}-schnellstart.{ext}')})" for ext in formats(name)) if enabled(name, "schnellstart") else "Nicht vorgesehen"
            detail = f"skills-index/{name}.md"
            lines.append(
                f"| **{name}** | {len(skills)} | [Skills ansehen]({detail}) | {workshop_download} | {quickstart_download} | [Plugin]({zip_url}) |"
            )
        lines.append("")
    return "\n".join(lines)


def _source_rel_for(name: str) -> str:
    market = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text())
    for p in market["plugins"]:
        if p["name"] == name:
            src = p.get("source", f"./{name}")
            return src[2:] if src.startswith("./") else src
    return name


def plugin_detail_page(name: str, skills: list[str], version: str) -> str:
    _source_rel = _source_rel_for(name)
    skills_dir = REPO_ROOT / _source_rel / "skills"
    plugin_zip = catalog_plugin_asset_url(name, marketplace_version(REPO_ROOT), root=REPO_ROOT)
    werkstatt_md = markdown_download_url(f"{_source_rel}/{name}-werkstatt.md")
    schnellstart_md = markdown_download_url(f"{_source_rel}/{name}-schnellstart.md")
    md_zip = f"{GH_RELEASE}/alle-skills-markdown.zip"
    plugin_readme = f"../{_source_rel}/README.md"
    lines = [
        f"# {name}",
        "",
        f"**{skill_count_label(skills)}** · Stand `{version}`",
        "",
        f"[Repository-Start](../README.md) · [Skill-Gesamtübersicht](../SKILLS.md) · [Plugin-README]({plugin_readme}) · [Download-Index](../ASSET_INDEX.md) · [Testakten](../testakten/README.md)",
        "",
        "## Downloads",
        "",
        "| Paket | Format | Link |",
        "| --- | --- | --- |",
        f"| **Großer Prompt (Werkstatt)** | Markdown | [`{name}-werkstatt.md` herunterladen]({werkstatt_md}) |",
        f"| **Kleiner Prompt (Schnellstart)** | Markdown | [`{name}-schnellstart.md` herunterladen]({schnellstart_md}) |",
        f"| **Alle Skills als Markdown** | ZIP | [alle-skills-markdown.zip]({md_zip}) |",
        f"| **Plugin (installierbar)** | ZIP | [{name}.zip]({plugin_zip}) |",
        "",
        "## So benutzt man einen Skill",
        "",
        "Diese alphabetische Liste zeigt alle Skills im Quellbestand. Umfangreiche Spezialserien werden im installierten Paket teilweise über einen Fachrouter geöffnet und sind dann keine eigenen Menüeinträge. Werkstatt und Schnellstart sind eigenständige Ein-Datei-Prompts außerhalb des Plugin-ZIPs.",
        "",
        "English: This index lists source skills, including specialist series accessed through topic routers in the installed package. Workshop and quick-start files are separate standalone prompts. A skill download provides unchanged Markdown, not an installation; additional references or tools may be required.",
        "",
        "- **Schnelltest mit einer Datei:** oben auf den Schnellstart-Markdown klicken, die `.md` als Anhang in den Chatbot ziehen.",
        "- **Volle Ein-Datei-Tiefe:** oben auf den Werkstatt-Markdown klicken, die `.md` als ausführlichen Arbeitsmodus verwenden.",
        "- **Volle Skill-Tiefe:** das Sammel-ZIP `alle-skills-markdown.zip` herunterladen und entpacken. Es enthält neben jeder `SKILL.md` auch deren Markdown-Referenzen; beim manuellen Einsatz die benötigten Dateien gemeinsam bereitstellen.",
        "- **Einzelnen Skill laden:** in der Tabelle auf den Skillnamen oder auf `MD herunterladen` klicken. Beide Wege speichern dieselbe Markdown-Datei.",
        "",
        *([
            "Zehn auswählbare Skills erschließen die [29 Fachmodule der Bauwirtschaft](../bauwirtschaft/FACHMODULE.md). Die [HOAI-Phasenübersicht](../docs/bauwirtschaft-hoai-phasen.md) führt für jede der neun Leistungsphasen zum passenden Fachmodul, zur Werkstatt und zur Schulungsakte.",
            "",
        ] if name == "bauwirtschaft" else []),
        "## Skills in diesem Plugin",
        "",
        "| Skill | Beschreibung | Markdown-Datei |",
        "| --- | --- | --- |",
    ]
    entry = guide(REPO_ROOT, skills_dir.parent, SKILLS_INDEX_DIR / f"{name}.md")
    if entry:
        lines[2:2] = [entry, ""]
    if name == "vergabestelle-behoerden":
        start = lines.index("## Downloads")
        lines[start:start] = [
            f"[Die acht Aufträge der Vergabestelle]({plugin_readme}#skills) · [Fachfragen nachschlagen](../{_source_rel}/FACHMODULE.md)", "",
        ]
    if not standalone_kinds(name):
        start = lines.index("## So benutzt man einen Skill")
        end = lines.index("## Skills in diesem Plugin")
        lines[start:end] = [
            "## App verwenden", "",
            f"Die Skills begleiten die lokale App. Start, Voraussetzungen und Zugriffsgrenzen stehen in der [Plugin-README]({plugin_readme}). Ein einzelner Skill-Download enthält weder Server noch Abhängigkeiten.", "",
        ]
        lines = [line for line in lines if not line.startswith(("| **Großer Prompt", "| **Kleiner Prompt"))]
        lines = [line.replace(" · [Testakten](../testakten/README.md)", "") for line in lines]
    elif not enabled(name, "schnellstart"):
        lines = [line for line in lines if not line.startswith(("| **Kleiner Prompt", "- **Schnelltest mit einer Datei:"))]
        lines = [line.replace("Werkstatt und Schnellstart sind eigenständige Ein-Datei-Prompts", "Der Werkstatt-Prompt ist ein eigenständiger Ein-Datei-Prompt").replace("Workshop and quick-start files are separate standalone prompts.", "The workshop is a separate standalone prompt.") for line in lines]
        if len(skills) == 1:
            lines = ["Das Plugin enthält genau einen unmittelbar installierten Skill. Der Werkstatt-Prompt ist ein eigenständiger Download außerhalb des Plugin-ZIPs; MD und TXT enthalten denselben Text."
                     if line.startswith("Diese alphabetische Liste zeigt alle Skills") else
                     "English: This plugin contains one directly installed skill. The workshop is a separate standalone download with identical Markdown and TXT content. Required references or tools must also be available when used manually."
                     if line.startswith("English: This index lists source skills") else line for line in lines]
    if enabled(name, "werkstatt") and "txt" in formats(name):
        index = next(i for i, line in enumerate(lines) if line.startswith("| **Großer Prompt")) + 1
        txt_url = markdown_download_url(f"{_source_rel}/{name}-werkstatt.txt")
        lines.insert(index, f"| **Derselbe Werkstatt-Prompt als Text** | TXT | [`{name}-werkstatt.txt` herunterladen]({txt_url}) |")
        if enabled(name, "schnellstart"):
            mini_txt_url = markdown_download_url(f"{_source_rel}/{name}-schnellstart.txt")
            mini_index = next(i for i, line in enumerate(lines) if line.startswith("| **Kleiner Prompt (Schnellstart)**")) + 1
            lines.insert(mini_index, f"| **Derselbe Schnellstart-Prompt als Text** | TXT | [`{name}-schnellstart.txt` herunterladen]({mini_txt_url}) |")
    focus_file = REPO_ROOT / _source_rel / f"{name}-hauptproblem.md"
    if enabled(name, "hauptproblem") and focus_file.is_file():
        index = next(i for i, line in enumerate(lines) if line.startswith("| **Alle Skills als Markdown**"))
        for ext in formats(name):
            if focus_file.with_suffix("." + ext).is_file():
                url = markdown_download_url(f"{_source_rel}/{name}-hauptproblem.{ext}")
                lines.insert(index, f"| **Schwerpunkt-Prompt (Hauptproblem)** | {ext.upper()} | [`{name}-hauptproblem.{ext}` herunterladen]({url}) |")
                index += 1
    for s in skills:
        skill_md = skills_dir / s / "SKILL.md"
        desc = description(skill_md)
        rel_md = f"{_source_rel}/skills/{s}/SKILL.md"
        download_url = markdown_download_url(rel_md)
        label = f"`{s}`"
        if name == "vergabestelle-behoerden":
            title = re.search(r"^# (.+)$", skill_md.read_text(encoding="utf-8"), re.M)[1]
            label = f"{title} (`{s}`)"
        lines.append(
            f"| [{label}]({download_url}) | {desc} | [MD herunterladen / Download MD]({download_url}) |"
        )
    lines.append("")
    return "\n".join(lines)


def write_detail_index(plugins: list[tuple[str, list[str]]], version: str) -> str:
    """Schreibt skills-index/README.md mit Liste aller Detailseiten."""
    lines = [
        "# Skills-Index: Detailseiten pro Plugin",
        "",
        f"Eine Detailseite pro Plugin mit allen Skills, Beschreibungen und Einzel-Downloads. Stand: `{version}`.",
        "",
        f"Wähle ein Plugin, um unter den {sum(len(skills) for _, skills in plugins)} Skills den passenden Arbeitsablauf zu finden. Jede Detailseite enthält die Beschreibungen und direkten Markdown-Downloads dieses Plugins.",
        "",
        "Each plugin has a page with its skill descriptions and individual Markdown downloads. Select a plugin and choose `Download MD` to save a skill.",
        "",
        "[Hauptskills](#hauptskills) · [Repository-Start](../README.md) · [Skill-Gesamtübersicht](../SKILLS.md) · [Download-Index](../ASSET_INDEX.md) · [Werkstatt und Schnellstart](../docs/werkstatt-und-schnellstart-coverage.md) · [Testakten](../testakten/README.md)",
        "",
        "## Alle Detailseiten",
        "",
        "Alphabetisch sortiert: " + alphabetical_navigation(plugins),
        "",
    ]
    for label, items in grouped_plugins(plugins):
        lines.extend([f"### {label}", ""])
        for name, skills in items:
            lines.append(f"- [{name}](./{name}.md) ({skill_count_label(skills)})")
        lines.append("")
    workflow_profiles = load_workflow_profiles()
    lines.extend([
        "## Hauptskills",
        "",
        "Beginne einen Vorgang mit dem Hauptskill des passenden Plugins. Gib den Auftrag und die vorhandenen Unterlagen mit. Für eine einzelne Teilfrage findest du die Fachskills auf der Plugin-Detailseite.",
        "",
        "| Plugin | Hauptskill als Markdown |",
        "| --- | --- |",
    ])
    if "landesverfassungsrecht" in workflow_profiles:
        lines[-2:-2] = [
            "Beim [Landesverfassungsrecht](./landesverfassungsrecht.md) hat jedes Bundesland einen eigenen Hauptskill. Der Tabelleneintrag führt zur Länderwahl.", "",
        ]
    for name, skills in plugins:
        entry_skill = workflow_profiles[name]["entry_skills"][0]
        if entry_skill not in skills:
            raise ValueError(f"{name}: Hauptskill {entry_skill} ist nicht installierbar")
        download = markdown_download_url(f"{_source_rel_for(name)}/skills/{entry_skill}/SKILL.md")
        lines.append(f"| [{name}](./{name}.md) | [`{entry_skill}` herunterladen]({download}) |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    plugins = collect_plugins()
    total_skills = sum(len(skills) for _, skills in plugins)
    total_plugins = len(plugins)
    catalog = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text())
    version = "v" + catalog["version"]
    component_versions = {entry["name"]: "v" + entry["version"] for entry in catalog["plugins"]}

    # 1) Schlanke Hauptseite SKILLS.md
    main_text = (
        header(total_skills, total_plugins, version)
        + plugin_overview_table(plugins)
    )
    main_text = main_text.rstrip() + "\n"
    out_main = REPO_ROOT / "SKILLS.md"
    out_main.write_text(main_text, encoding="utf-8")

    # 2) Detailseiten pro Plugin
    SKILLS_INDEX_DIR.mkdir(exist_ok=True)
    # Alte Detailseiten loeschen, falls Plugins entfernt wurden
    # Die veröffentlichte Weiterleitungsseite hält alte Direktlinks funktionsfähig.
    archive_registry = REPO_ROOT / "scripts/plugin-consolidations.json"
    consolidations = json.loads(archive_registry.read_text())["consolidations"] if archive_registry.is_file() else []
    current_names = {name for name, _ in plugins} | {"README", "si-native-kanzlei"} | {item["legacy"] for item in consolidations}
    for old in SKILLS_INDEX_DIR.glob("*.md"):
        if old.stem not in current_names:
            old.unlink()
    for name, skills in plugins:
        page = plugin_detail_page(name, skills, component_versions[name])
        (SKILLS_INDEX_DIR / f"{name}.md").write_text(page.rstrip() + "\n", encoding="utf-8")
    # Historische Direktlinks führen zur Fachroute und zum belegten Originaltext.
    archived_readmes = consolidation_edition(REPO_ROOT).get("legacy_readmes", {})
    for item in consolidations:
        legacy, canonical = item["legacy"], item["canonical"]
        if canonical not in {name for name, _ in plugins}:
            raise ValueError(f"Gemeinsames Plugin fehlt: {canonical}")
        archive = archived_readmes.get(f"{legacy}/README.md", f"{legacy}/README-bestand.md")
        archive_link = f"\n[Archivierter Quellbestand](../{archive}).\n" if (REPO_ROOT / archive).is_file() else ""
        (SKILLS_INDEX_DIR / f"{legacy}.md").write_text(
            f"# Fachwege: {canonical}\n\n"
            f"Die gemeinsamen Skills stehen im [Skill-Verzeichnis {canonical}](./{canonical}.md). "
            f"[Anleitung und Testakten](../{canonical}/README.md).\n"
            + archive_link, encoding="utf-8")
    # Index der Detailseiten
    idx = write_detail_index(plugins, version)
    (SKILLS_INDEX_DIR / "README.md").write_text(idx.rstrip() + "\n", encoding="utf-8")

    print(
        f"SKILLS.md: {len(main_text)} Zeichen ({total_plugins} Plugins). "
        f"skills-index/: {total_plugins} Detailseiten + Index. "
        f"Insgesamt {total_skills} Skills, Stand {version}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
