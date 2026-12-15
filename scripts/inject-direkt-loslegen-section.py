#!/usr/bin/env python3
"""Fügt pro Plugin einen Direkt-loslegen-Block für Prompt-Downloads ein.

Der Block steht direkt nach dem H1.
Alte Megaprompt-Hinweisblöcke werden entfernt, damit die README nicht zwei
konkurrierende Ein-Datei-Pfade beschreibt.
"""

from __future__ import annotations


if __name__ == "__main__":
    from generator_cli import parse_generator_cli

    parse_generator_cli(__doc__)

import json
import re
from os.path import relpath
from pathlib import Path
from release_routing import case_asset_url, rewrite_case_asset_urls, plugin_asset_url

from prompt_profiles import enabled, formats, standalone_kinds
from urllib.parse import quote

from plugin_case_files import has_plugin_local_testakte, combined_pdf
from testakte_disclaimer import NOTICE_MARKDOWN
from testakte_download_notices import ensure_download_notices
from readme_decimal_headings import OPT_IN, normalize_decimal_headings, title_text


REPO = Path(__file__).resolve().parent.parent
MARKETPLACE = REPO / ".claude-plugin" / "marketplace.json"
TESTAKTEN_DIR = REPO / "testakten"

BEGIN = "<!-- BEGIN direkt-loslegen (autogen) -->"
END = "<!-- END direkt-loslegen (autogen) -->"
OLD_MEGA_BEGIN = "<!-- BEGIN megaprompt-und-vorlagen (autogen) -->"
OLD_MEGA_END = "<!-- END megaprompt-und-vorlagen (autogen) -->"
OLD_SOFORT_BEGIN = "<!-- BEGIN plugin-sofort-download-section (autogen) -->"
OLD_SOFORT_END = "<!-- END plugin-sofort-download-section (autogen) -->"
RELEASE_BASE = "https://github.com/Klotzkette/claude-fuer-deutsches-recht/releases/latest/download"
DOWNLOAD_BASE = "https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path="
DISALLOWED_ABBR = chr(75) + chr(73)
DISALLOWED_MIXED = chr(75) + "i"
PROSE_REPLACEMENTS = {
    "Kuendigungsschutzklagen": "Kündigungsschutzklagen",
    "Antraege": "Anträge",
    "Kuendigungsgruende": "Kündigungsgründe",
    "Weiterbeschaeftigung": "Weiterbeschäftigung",
    "Verguetung": "Vergütung",
    "Verfahrensfuehrung": "Verfahrensführung",
    "Nachpruefung": "Nachprüfung",
    "Ruegen": "Rügen",
    "Eigenbedarfskuendigungen": "Eigenbedarfskündigungen",
    "Haertewiderspruch": "Härtewiderspruch",
    "begruendeten": "begründeten",
    "tragfaehigen": "tragfähigen",
    "Miethoehen": "Miethöhen",
    "Mieterhoehung": "Mieterhöhung",
    "pruefen": "prüfen",
    "oertlicher": "örtlicher",
    "fuehren": "führen",
    "Klaerung": "Klärung",
    "Faellen": "Fällen",
    "Praesentationen": "Präsentationen",
    "Laienerklaerung": "Laienerklärung",
    "serioese": "seriöse",
    "Wirtschaftsvertraege": "Wirtschaftsverträge",
    "Geschaeftsauftrag": "Geschäftsauftrag",
    "Geschaefte": "Geschäfte",
    "Geschaeftsentscheidungen": "Geschäftsentscheidungen",
    "Liquiditaetsfragen": "Liquiditätsfragen",
    "Nachtraege": "Nachträge",
    "ausfuehrende": "ausführende",
    "Ansprueche": "Ansprüche",
    "Vertraege": "Verträge",
    "vollstaendigen": "vollständigen",
    "ueber": "über",
    "Oeffentliches": "Öffentliches",
    "Strassenverkehrsverwaltungsrecht": "Straßenverkehrsverwaltungsrecht",
    "Strassen": "Straßen",
    "Schulstrassen": "Schulstraßen",
    "Fahrraeder": "Fahrräder",
    "Geldwaeschepruefung": "Geldwäscheprüfung",
    "Fachablaeufe": "Fachabläufe",
    "GmbH-Gruendung": "GmbH-Gründung",
    "Kapitalerhoehung": "Kapitalerhöhung",
    "Geschaeftsfuehrerwechsel": "Geschäftsführerwechsel",
    "Anteilsgeschaefte": "Anteilsgeschäfte",
    "Abschleppschaeden": "Abschleppschäden",
    "Aussenbriefen": "Außenbriefen",
    "Abwaegung": "Abwägung",
    "Aerzte": "Ärzte",
    "Aktenlektuere": "Aktenlektüre",
    "Ampel-Einschaetzung": "Ampel-Einschätzung",
    "Anwaelte": "Anwälte",
    "Anwaelten": "Anwälten",
    "Ausfluegen": "Ausflügen",
    "Bautraegervertraege": "Bauträgerverträge",
    "Bautraeger": "Bauträger",
    "Beschluesse": "Beschlüsse",
    "Bewaehrung": "Bewährung",
    "Big-Law-Anfaenger": "Big-Law-Anfänger",
    "Buergergeld": "Bürgergeld",
    "Bruessel": "Brüssel",
    "Duesseldorfer": "Düsseldorfer",
    "EPUe": "EPÜ",
    "Eigentuemerversammlung": "Eigentümerversammlung",
    "Einschaetzung": "Einschätzung",
    "Entschaedigung": "Entschädigung",
    "Erfuellungsaufwand": "Erfüllungsaufwand",
    "Ergaenzend": "Ergänzend",
    "Erklaerungen": "Erklärungen",
    "Ermittlungsfuehrung": "Ermittlungsführung",
    "Empfaenger": "Empfänger",
    "Geschaeftsgeheimnis": "Geschäftsgeheimnis",
    "Gesetzentwuerfen": "Gesetzentwürfen",
    "Guetetermin": "Gütetermin",
    "Hinweisverfuegung": "Hinweisverfügung",
    "IP-Lizenzvertraege": "IP-Lizenzverträge",
    "Loeschung": "Löschung",
    "Luecken-Ampel": "Lücken-Ampel",
    "Lueckenliste": "Lückenliste",
    "Luecken": "Lücken",
    "Maengelhaftung": "Mängelhaftung",
    "Mieterhoehungs-Widerspruch": "Mieterhöhungs-Widerspruch",
    "Parteivortraege": "Parteivorträge",
    "Patentanwaelte": "Patentanwälte",
    "Plaedoyer": "Plädoyer",
    "Praezedenzarbeit": "Präzedenzarbeit",
    "Prueft": "Prüft",
    "fuehrt": "führt",
    "Rechtswegerschoepfung": "Rechtswegerschöpfung",
    "Referentenentwuerfen": "Referentenentwürfen",
    "Sachschaeden": "Sachschäden",
    "Schluessigkeit": "Schlüssigkeit",
    "Schriftsaetze": "Schriftsätze",
    "Subsidiaritaet": "Subsidiarität",
    "Suedafrika": "Südafrika",
    "Syndikus-Anwaelten": "Syndikus-Anwälten",
    "Taetigkeiten": "Tätigkeiten",
    "Taetigkeitsbild": "Tätigkeitsbild",
    "Teilungserklaerung": "Teilungserklärung",
    "Umstaende": "Umstände",
    "Universitaetsstaedte": "Universitätsstädte",
    "UrhG-Bezuege": "UrhG-Bezüge",
    "VVG-Bezuege": "VVG-Bezüge",
    "Veraenderungen": "Veränderungen",
    "Verknuepft": "Verknüpft",
    "Versaeumnisurteil": "Versäumnisurteil",
    "Verspaetung": "Verspätung",
    "Verstoessen": "Verstößen",
    "Widersprueche": "Widersprüche",
    "Wuerfel": "Würfel",
    "Zwischenverfuegung": "Zwischenverfügung",
    "Zwoelf-Monats-Liquidität": "Zwölf-Monats-Liquidität",
    "außergewoehnliche": "außergewöhnliche",
    "buergerlichen": "bürgerlichen",
    "ergaenzbar": "ergänzbar",
    "europaeische": "europäische",
    "foermlich": "förmlich",
    "fuenf": "fünf",
    "fuer": "für",
    "gefuehrte": "geführte",
    "hoefliche": "höfliche",
    "prueft": "prüft",
    "papsttreues": "papsttreues",
}
SKIP_TESTAKTEN_DIRS = {
    "formatvorlagen-paradebeispiele",
    "megaprompts",
}
PLUGIN_ALIASES = {
    "bauplanungsrecht": ["normenkontrolle-bauleitplanung"],
    "cisg-handelskauf": ["urteilsbauer-relationsmacher"],
    "dsgvo": ["datenschutzrecht"],
    "internationales-privatrecht": ["urteilsbauer-relationsmacher"],
}
CONSOLIDATIONS = REPO / "scripts/plugin-consolidations.json"
if CONSOLIDATIONS.is_file():
    for _pair in json.loads(CONSOLIDATIONS.read_text(encoding="utf-8"))["consolidations"]:
        PLUGIN_ALIASES.setdefault(_pair["legacy"], []).append(_pair["canonical"])
PUBLIC_VERGABERECHT_ROLES = {
    "bieter-unternehmen",
    "konkurrenten-rechtsschutz",
    "vergabestelle-behoerden",
}
# Diese READMEs haben eigene Einstiege mit den veröffentlichten Downloads.
PRESERVED_README_ENTRIES = PUBLIC_VERGABERECHT_ROLES | {
    "bauunternehmer-einkauf",
    "e-rechnung-werkstatt",
    "jugendmedienschutz-und-medienangebote",
    "zahlungsunfaehigkeits-und-ueberschuldungspruefer",
}


def prompt_stem(plugin_name: str) -> str:
    return plugin_name


def human_title(slug: str) -> str:
    words = [w for w in re.split(r"[-_]+", slug) if w]
    out = []
    for word in words:
        if word in {"und", "oder", "mit", "im", "am", "zur", "zum", "der", "die", "das"}:
            out.append(word)
        elif word == "fuer":
            out.append("für")
        elif len(word) <= 3:
            out.append(word.upper())
        else:
            out.append(word[:1].upper() + word[1:])
    return " ".join(out)


def plugin_dir(plugin: dict) -> Path:
    source = plugin.get("source") or f"./{plugin['name']}"
    if source.startswith("./"):
        source = source[2:]
    return REPO / source


def readme_title(directory: Path, fallback: str) -> str:
    readme = directory / "README.md"
    if readme.is_file():
        content = readme.read_text(encoding="utf-8", errors="ignore")
        for line in content.splitlines():
            if line.startswith("# "):
                return title_text(line[2:]) if OPT_IN in content else line[2:].strip()
    return human_title(fallback)


def add_mapping(mapping: dict[str, set[str]], plugin_names: set[str], slug: str, text: str) -> None:
    tokens = set(re.findall(r"`([^`]+)`", text))
    for token in tokens:
        if token in plugin_names:
            mapping.setdefault(token, set()).add(slug)
        for alias_target in PLUGIN_ALIASES.get(token, []):
            if alias_target in plugin_names:
                mapping.setdefault(alias_target, set()).add(slug)


def discover_testakten_mapping(plugins: list[dict]) -> dict[str, list[str]]:
    mapping: dict[str, set[str]] = {}
    plugin_names = {p["name"] for p in plugins}
    if not TESTAKTEN_DIR.exists():
        return {}
    for sub in sorted(TESTAKTEN_DIR.iterdir()):
        if not sub.is_dir() or sub.name in SKIP_TESTAKTEN_DIRS:
            continue
        readme = sub / "README.md"
        if readme.is_file():
            add_mapping(mapping, plugin_names, sub.name, readme.read_text(encoding="utf-8"))
    overview = TESTAKTEN_DIR / "README.md"
    if overview.is_file():
        for line in overview.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\| \[`([^/]+)/`\]\(\./\1/\) \|", line)
            if m:
                add_mapping(mapping, plugin_names, m.group(1), line)
    return {plugin: sorted(akten) for plugin, akten in mapping.items()}


def get_akte_title(akte_slug: str) -> str:
    readme = TESTAKTEN_DIR / akte_slug / "README.md"
    if not readme.is_file():
        return akte_slug
    content = readme.read_text(encoding="utf-8")
    for line in content.splitlines():
        if line.startswith("# "):
            title = title_text(line[2:]) if OPT_IN in content else line[2:].strip()
            title = re.sub(
                r"^(Akte|Beispielakte|Testakte|Mandantenakte)\s*[:–-]\s*",
                "",
                title,
                flags=re.IGNORECASE,
            )
            return title.replace(chr(167) * 2, "Paragrafen").replace(chr(167), "Paragraf")
    return akte_slug


def display_akte_title(title: str) -> str:
    text = title.replace("|", "-")
    text = text.replace(DISALLOWED_ABBR + "-Training", "Trainingsdaten")
    text = text.replace(DISALLOWED_ABBR + " Training", "Trainingsdaten")
    text = text.replace("Musik " + DISALLOWED_MIXED + " Songstreit", "Musik-Songstreit")
    text = re.sub(r"\b" + re.escape(DISALLOWED_ABBR) + r"\b", "digitale Systeme", text)
    text = re.sub(r"\b" + re.escape(DISALLOWED_MIXED) + r"\b", "digitale Systeme", text)
    return text


def relative_link(directory: Path, target: Path) -> str:
    return Path(relpath(target, start=directory)).as_posix()


def markdown_download_url(repo_path: str) -> str:
    return DOWNLOAD_BASE + quote(repo_path, safe="/")


def navigation(plugin_name: str, directory: Path) -> str:
    root = relative_link(directory, REPO / "README.md")
    skills = relative_link(directory, REPO / "SKILLS.md")
    detail = relative_link(directory, REPO / "skills-index" / f"{plugin_name}.md")
    assets = relative_link(directory, REPO / "ASSET_INDEX.md")
    installation = relative_link(directory, REPO / "INSTALLATION_EINFACH.md")
    testakten = relative_link(directory, TESTAKTEN_DIR / "README.md")
    entry_link = "[30-Sekunden-Start](#in-30-sekunden-starten)" if enabled(plugin_name, "schnellstart") else "[Werkstatt verwenden](#werkstatt-verwenden)"
    return (
        "Direktnavigation: "
        f"{entry_link} · "
        f"[Startseite]({root}) · "
        f"[Plugin-Katalog]({root}#was-ist-drin) · "
        f"[Skill-Gesamtübersicht]({skills}) · "
        f"[Skills dieses Plugins]({detail}) · "
        "[Plugin-Dateien](.) · "
        f"[Download-Index]({assets}) · "
        f"[Installation]({installation}) · "
        f"[Testakten]({testakten})"
    )


def compact_prompt_fragment(value: str, limit: int = 210) -> str:
    text = re.sub(r"[`*_#]", "", value)
    text = re.sub(r"\s+", " ", text).strip().rstrip(" .;:")
    if len(text) <= limit:
        return text
    clipped = text[: limit + 1].rsplit(" ", 1)[0].rstrip(" ,;:")
    return clipped + " ..."


HANDCURATED_FIRST_PRODUCTS = {
    "kommunale-haftpflicht": "Bearbeite den kommunalen Haftpflichtfall anhand der Originalbelege; trenne Haftung, Schadenhöhe, Versicherungsdeckung und Rückdeckung, ordne die Anspruchsinhaber und formuliere die beauftragte Regulierungsvorlage oder Unterlagenanfrage vollständig",
    "gesellschafterstreit": "Bearbeite den konkreten Gesellschafterstreit aus Mandatsrolle, Satzung und Originalbelegen; rechne Stimmrecht und Mehrheit für jeden Beschluss, sichere Fristen und formuliere die beauftragten Anträge, Briefe und Vergleichsregelungen vollständig",
    "playbook-pruefer": "Erstelle den vollständigen Prüfbericht zum aktuellen Vertrag und seinen Anlagen anhand des freigegebenen Playbooks; bewerte jede Regel mit Originalfundstelle, zähle rote Linien wörtlich und formuliere die beauftragten Änderungen aus",
    "berliner-schulrecht-eltern-schueler": "das beauftragte Elternschreiben, den Schulplatzantrag oder den Rechtsbehelfsentwurf aus Bescheid und Belegen; trenne Kita, Grundschule und Sekundarstufe, prüfe Schuljahr, Zuständigkeit und Frist und frage nur entscheidende fehlende Angaben nach",
    "berliner-hochschulrecht-professoren": "die beauftragte Umsetzung einer Berufungszusage, Deputatsberechnung oder Stellungnahme zum Forschungseingriff; kläre Status, konkrete Hochschulregel und anstehenden Termin aus den Belegen und führe Rückantworten im selben Entwurf fort",
    "antidiskriminierung-agg": "Prüfe meine Absage und die beiden Anzeigen, sichere die AGG-Fristen und erstelle das passende Anspruchs- oder Nachfrageschreiben; unterscheide belegte Auswahlgründe und offene Tatsachen",
    "jura-in-einfacher-sprache": "Lies meinen Text und kläre nur, ob ich eine Erklärung, einfache Sprache, juristische Standardsprache oder eine Antwort brauche; erhalte Bedingungen, Ausnahmen und Fristen",
    "sozialrecht-fuer-laien": "Lies meinen Brief, prüfe zuerst Frist und dringenden Bedarf und hilf mir mit dem nächsten Antrag oder Antwortentwurf; frage nur entscheidende fehlende Tatsachen nach und erkläre den Einreichungsweg einfach",
    "pflegerecht-sgb-xi": "Erstelle den beauftragten Pflegeantrag, Leistungsplan oder Rechtsbehelf aus Bescheid, Gutachten und Belegen; trenne Pflegegrad, Kosten und Versicherungsart, kläre nur entscheidende Lücken und führe den Entwurf nach Rückantwort fort",
    "sozialversicherungspflicht-pruefer": "den beauftragten Sozialversicherungsbefund oder das konkrete Schreiben aus den vorhandenen Unterlagen; trenne Status, Versicherungszweige, Befreiung und Beiträge nach Tätigkeit und Zeitraum und frage nur nach entscheidenden Lücken",
    "gmbh-gesellschafterversammlung": "die beauftragte Einladung, Ergänzung, Beschlussvorlage oder den Versammlungsleitfaden aus Satzung und vorhandenen Unterlagen; frage nur nach entscheidenden Lücken, trenne geplante Sprechtexte vom tatsächlichen Protokoll und führe Rückantworten im selben Vorgang fort",
    "startup-gruender": "eine vollständig formulierte Satzung und die beauftragte Gesellschaftervereinbarung auf Deutsch und Englisch aus den vorhandenen Gründerangaben; kläre nur die dafür entscheidenden offenen Tatsachen und führe die Entwürfe nach Rückantwort fort",
    "juristische-praesentationen": "einen juristisch genauen Vortrag mit lesbaren Folien, ausformulierten Sprechernotizen und Zeitplanung; übernimm Anlass, Publikum und Dauer aus dem Auftrag, frage nur Fehlendes nach und liefere bei vorhandenen Werkzeugen eine bearbeitbare PowerPoint, sonst ein vollständiges Folienmanuskript",
    "bauwirtschaft": "Erstelle den benötigten Bauprojektstand mit belegten Kosten, Terminen und Zuständigkeiten. Erarbeite daraus den konkreten Vergabevermerk, Kostenbericht, Rechnungsabgleich oder Brief und arbeite Rückantworten in denselben Stand ein",
    "anwaltschaft-generell": "das konkret beauftragte Mandanten- oder Gegnerschreiben, die Vertragsänderung oder den Schriftsatz aus den vorhandenen Belegen; kläre nur die dafür entscheidenden offenen Tatsachen",
    "corporate-contract-law": "einen vollständigen Wirtschaftsvertrag, eine konkrete Gegenfassung oder den vereinbarten Nachtrag; verbinde Leistungsbeschreibung, Vergütung, Risikoverteilung und Anlagen widerspruchsfrei",
    "vertragserstellung": "den bestellten Vertrag oder Nachtrag aus Angebot, Leistungsunterlagen und Verhandlungsstand; kläre nur die noch offene wirtschaftliche Entscheidung und führe denselben Entwurf bis zur Endfassung fort",
    "wirtschaftsanwalt": "das beauftragte Schreiben oder die Vereinbarung für das Unternehmen; trenne Gesellschaft und handelnde Personen, prüfe die tatsächlich berührten Zahlungs-, Vertrags- und Organfragen und arbeite nach Rückantwort am selben Dokument weiter",
    "betriebskosten-hausverwaltung": "eine aus Mietvertrag, Rechnungen, Gutschriften, Vorauszahlungen und Heizverbrauch nachgerechnete Betriebskostenabrechnung oder den beauftragten Antwortbrief",
    "geldwaeschepraevention-aml-kyc": "einen belegten Prüfvermerk zum konkreten Mandat, Kaufpreis oder Zahlungsvorgang samt gezielter Nachforderung und gegebenenfalls sofortiger Meldeprüfung",
    "notariat-alltag": "einen aus den Kundenunterlagen vorbereiteten Urkunden- oder Registerentwurf mit Beteiligtenblatt und offenen Freigaben für den Notar",
    "schadensregulierung": "den nächsten Entwurf aus Ihrer Rolle als Unternehmen oder regulierender Versicherer, mit belegtem Ereignis, gefährdeten Belegen und getrenntem Deckungsstand",
    "grundsteuerrecht": "die Verfügungssätze der Grundsteuerpost, ihren Zugang und die belegte Flächen- oder Rechendifferenz auf der richtigen Bescheidstufe; daraus den nächsten erforderlichen Antrag entwerfen",
    "mietrecht": "eine Anspruchs- und Fristenmatrix mit nächstem Schreiben",
    "arbeitsrecht": "Antrag, Sachverhalt, Beweisplan und nächste Frist",
    "fachanwalt-familienrecht": "eine Rechnung, Verfahrensroute oder einen antragsfähigen Text",
    "fachanwalt-erbrecht": "eine Erbfolge-, Auskunfts- oder Pflichtteilsroute",
    "richter-familiengericht": "eine verfahrensleitende Verfügung oder einen belastbaren Entscheidungsentwurf",
    "staatsanwaltschaft-amtsanwaltschaft": "eine Dezernatsverfügung mit Tat-, Beweis- und Fristenkontrolle",
    "bautraegervertragspruefer": "eine Klauselmatrix mit Mandantengutachten und Änderungswünschen",
    "bautraegervertrag-pruefer": "eine Klauselmatrix mit Mandantenvermerk und Verhandlungsposition",
    "urteilsbauer-relationsmacher": "eine Zergliederung, Relation oder einen Entscheidungsentwurf",
    "anlagen-zu-schriftsaetzen": "eine Produktionsmatrix und kontrollierte Gerichtsmappe",
    "schriftsatz-versandwerkstatt": "eine Produktionsmatrix und kontrollierte Versandmappe",
    "arbeitszeugnispruefer": "die vollständige Arbeitnehmerprüfung mit ausführlicher Analyse, konkreten Ersatzsätzen, kurzem Mandantenschreiben und – bei tragfähiger Änderung oder wirklichem Verhandlungswunsch – abgestuftem Arbeitgeberschreiben",
    "zugewinnausgleich": "die Vermögensrechnung beider Ehegatten mit belegten Stichtagen, Erbschaften, Eigentumsanteilen und Schulden bis zum beauftragten Gutachten oder Schreiben",
    "strassennutzung-genehmigungen": "die konkrete Zufahrt, Ladefläche oder Pollerregelung nach Widmung, Landesrecht und Verkehrszeichen prüfen; daraus den beauftragten Erlaubnisantrag, die Stellungnahme oder den Rechtsbehelf ausformulieren",
}


# Beispielaufträge aus den Auswahlprofilen zeigen nur den Auftrag, nie die Lösung.
# Bei ähnlichen Nachbargebieten die konkrete Rolle bzw. das Ergebnis benennen.
EXAMPLE_REQUESTS = {
    "bauvergabe-bieter": "Vergleiche die Eignungskriterien mit unseren Referenzen und entwirf die noch nötige Bieterfrage.",
    "bauvergabe-rechtsschutz": "Prüfe, wie wir den angekündigten Zuschlag an die Konkurrenz angreifen können. Welche Frist läuft zuerst?",
    "bauvergabe-unterlagen": "Gleiche das Leistungsverzeichnis mit den Planständen ab und entwirf die fehlenden Positionen.",
    "bauvergabe-verfahren": "Berechne aus dem Versanddatum und der Verfahrensart den frühesten vertretbaren Abgabetermin. Begründe die Annahmen im Vergabevermerk.",
    "diesel-schadensersatz": "Prüfe Motorsteuerung, Rückruf und Verjährung bei meinem EA288. Welcher nächste Schritt ist wirtschaftlich sinnvoll?",
    "fachanwalt-gewerblicher-rechtsschutz": "Prüfen Sie die Abrechnung zur Nutzung unseres Möbeldesigns und berücksichtigen Sie dabei Retouren und Gemeinkosten. Entwerfen Sie eine Zahlungsaufforderung, soweit die Zahlen sie tragen.",
    "insiderrecht-compliance": "Prüfe, welche Pflichten die Marktmissbrauchsverordnung bei diesem vertraulichen Zwischenschritt des Unternehmenskaufs auslöst.",
    "ki-verordnung-konformitaet": "Prüfe anhand der technischen Unterlagen, welches Konformitätsbewertungsverfahren für unser System in Betracht kommt. Wo fehlen Nachweise?",
    "ki-verordnung-register-meldungen": "Welche Registereinträge benötigen wir vor dem Einsatz unseres Systems? Bereite die Angaben anhand der Produktunterlagen vor.",
    "landesverfassungsrecht": "Prüfe, welches Organ über den Wahleinspruch entscheiden darf und wie sich der dokumentierte Fehler auf die Sitzverteilung auswirken könnte.",
}


def example_request(plugin_name: str) -> str:
    if plugin_name in EXAMPLE_REQUESTS:
        return EXAMPLE_REQUESTS[plugin_name]
    path = REPO / "quality/evals" / f"{plugin_name}.json"
    if not path.is_file():
        return ""
    examples = json.loads(path.read_text(encoding="utf-8")).get("selection", {}).get("positive", [])
    if not examples:
        return ""
    request = " ".join(examples[0].split())
    request = re.sub(r"; (\w)", lambda m: ". " + m[1].upper(), request)
    if not re.fullmatch(r"[^<>\[\]`|]{12,260}[.?!]", request):
        return ""
    return request


def task_start(plugin_name: str, directory: Path) -> str:
    title = readme_title(directory, plugin_name)
    example = example_request(plugin_name)
    detail = relative_link(directory, REPO / "skills-index" / f"{plugin_name}.md")
    opening = f"""## In 30 Sekunden starten

Nennen Sie Ihr Ziel und geben Sie die passenden Unterlagen in einer dafür freigegebenen Umgebung hinzu. Bei installiertem Plugin führt der Hauptskill durch den gesamten Vorgang. Für eine einzelne Aufgabe wählen Sie den [passenden Skill]({detail}).

Ohne Installation genügt eine Datei aus der Downloadtabelle. Der Schnellstart eignet sich für einen ersten Entwurf, die Werkstatt für mehrere zusammenhängende Fragen.

**Arbeitsauftrag für {title}**

> Lies zuerst die Unterlagen zu meinem Auftrag. Was ist belegt, was ist dringend und welche Information könnte das Ergebnis ändern? Frage nur danach. Arbeite die gesicherten Teile gleich aus und nenne die Belegstellen. Ergänze spätere Antworten im selben Entwurf."""
    if example:
        opening += f"\n\n**Beispiel für ein konkretes Ziel**\n\n> {example}"
    return opening


def first_product(directory: Path, plugin_name: str) -> str:
    if plugin_name in HANDCURATED_FIRST_PRODUCTS:
        return HANDCURATED_FIRST_PRODUCTS[plugin_name]
    path = directory / f"{plugin_name}-schnellstart.md"
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8", errors="ignore")
    patterns = (
        r"^\d+\. Erstes Arbeitsprodukt liefern:\s*(.+?)\.?$",
        r"^\d+\.\d+\. Ausgang:\s*(.+?)\.?$",
        r"Das Endprodukt ist\s+(.+?)\.",
        r"Ergebnis ist\s+(.+?)\.",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.MULTILINE | re.IGNORECASE)
        if match:
            product = re.sub(r"\s+liefern;.*$", "", match.group(1), flags=re.IGNORECASE)
            return compact_prompt_fragment(product)
    return ""


def quickstart_section(plugin_name: str, directory: Path) -> str:
    if plugin_name == "fachanwalt-familienrecht":
        from familienkurs_akten import bestandsakte_url

        url = bestandsakte_url("familienrecht-zugewinn-kryptowerte-ferienwohnung-passau")
        return f"""## In 30 Sekunden starten

Kopieren Sie den Absatz in einen leeren Chat. Für den ersten Durchgang genügt der geschilderte Fall. Wenn die Gruppe anschließend mit Belegen arbeiten möchte, laden Sie die öffentliche Bestandsakte über den Link im Prompt herunter und wählen die Unterlagen selbst aus.

{NOTICE_MARKDOWN}

> Milena Krammer will wissen, ob ihr Mann Sebastian Bitcoin beiseitegeschafft hat. Auf seinem Konto erscheint eine Zahlung über 9.500 Euro an einen Zahlungsdienst für Kryptobörsen. Erkläre Milena, was sie aus dieser Buchung ableiten kann. Nenne zwei Belege, die ihr bei der Klärung helfen. Wenn ich anschließend Unterlagen hochlade, ergänze dieselbe Antwort um Fundstelle, gesicherte Erkenntnis und verbleibende Frage. GitHub-Download der Bestandsakte (ZIP) · [{url}]({url})

Im [Kursführer](KURS.md) finden Sie entsprechende Einstiege zu allen zwölf Akten. Für ein eigenes Mandat verwenden Sie Ihren Sachverhalt und die dazugehörigen Belege."""
    if plugin_name == "betriebsvereinbarungen":
        return """## In 30 Sekunden starten

Wählen Sie `betriebsvereinbarung-verhandeln` oder öffnen Sie die Werkstatt aus der Downloadtabelle. In der [Copilot-Akte](../testakten/betriebsvereinbarung-copilot-maschinenbau-kassel/README.md) beginnen Sie mit dem Projektauftrag, der Nachricht des Betriebsrats und den technischen Unterlagen der Grundakte.

> Ich begleite den Betriebsrat. Formuliere unsere Fragen für das erste Gespräch mit der Geschäftsleitung und einen Auftrag für die sachverständige Person. Entwirf anschließend die Pilotvereinbarung. Halte die offenen Punkte zur Einzelpersonenauswertung für die Verhandlung fest."""
    if plugin_name == "fachanwalt-insolvenz-sanierungsrecht":
        return """## In 30 Sekunden starten

Für ChainCortex/Voracis öffnen Sie den [leeren Asset-Deal-Vertrag und die Vollzugsliste](#arbeitsvorlagen). Bei den übrigen Fällen stehen die passenden Word- und Excel-Dateien jeweils in der [Aktenauswahl](#zugeordnete-testakten). Speichern Sie eine Arbeitskopie und beginnen Sie mit den Belegen aus der Grundakte.

> Fülle die Blankovorlage anhand der bereitgestellten Akte aus. Ordne jede wesentliche Eintragung einem Beleg zu und markiere offen gebliebene Angaben im Entwurf.

Für ein eigenes Mandat wählen Sie einen [Fachskill](../skills-index/fachanwalt-insolvenz-sanierungsrecht.md). Ohne Installation können Sie den Schnellstart oder für eine mehrstufige Prüfung die Werkstatt aus der Downloadtabelle verwenden."""
    if plugin_name == "patentrecht":
        return """## In 30 Sekunden starten

Öffnen Sie den [Hauptskill für den Patentanmelder](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=patentrecht/skills/juristischer-argumentationskern/SKILL.md) und die Grundakte einer [Werkstattakte](Patentanmelder/README.md). Ohne Installation können Sie denselben Auftrag mit dem Werkstatt- oder Mini-Prompt aus der Downloadtabelle bearbeiten.

> Ich vertrete den Anmelder. Prüfe unseren Anspruch 1 am tatsächlichen Liefergegenstand. Stelle mir die technische Frage, deren Antwort für den Wortlaut entscheidend ist. Überarbeite anschließend denselben Anspruchssatz und zeige, was die Änderung für den Schutzumfang bedeutet."""
    if plugin_name in {"aktenanleger", "umwandlungssteuerrecht"}:
        example = {
            "aktenanleger": "Öffnen Sie die Grundakte zur Werklohnforderung. Ordnen Sie jede Anlage einer Person und Forderung zu. Erstellen Sie die Aktenanlage, prüfen Sie den Auftrag und halten Sie im ersten Schreiben fest, welcher Nachweis noch fehlt.",
            "umwandlungssteuerrecht": "Öffnen Sie die Grundakte zur Kranhalle. Prüfen Sie anhand von Vertrag und Bilanz, welche Gegenstände die GmbH erhält und wie sich ein Rückbehalt auf den Ansatz der stillen Reserven auswirken kann.",
        }[plugin_name]
        return ("## In 30 Sekunden starten\n\nWählen Sie eine [Übungsakte](testakten/README.md) und laden Sie zunächst nur den Ordner `Grundakte`.\n\n> "
                + example + "\n\nGeben Sie anschließend die Nachreichung hinzu und lassen Sie die betroffene Passage im selben Entwurf überarbeiten.")
    if plugin_name == "allgemeines-notariat":
        return """## In 30 Sekunden starten

Öffnen Sie die [Notariatsakten](testakten/README.md), wählen Sie einen Fall und laden Sie zunächst nur dessen Ordner `Grundakte`. Arbeiten Sie mit dem Hauptskill `amtsgeschaeft-fuehren` oder mit dem eigenständigen Mini-Prompt.

> Prüfen Sie für die Notarin den Willen der Beteiligten und die vorliegenden Nachweise. Entwerfen Sie das Schreiben, das wir heute an die Beteiligten richten können. Nennen Sie im getrennten Vermerk die Entscheidungen, die noch das persönliche Gespräch oder einen weiteren Nachweis erfordern.

Geben Sie anschließend eine Nachreichung aus derselben Akte hinzu und lassen Sie die betroffene Passage im Entwurf anpassen."""
    if plugin_name == "sektorenvergabe-workflow":
        return """## In 30 Sekunden starten

Wählen Sie `sektorenvergabe-steuern` oder unmittelbar einen der zehn Fachschritte. Ohne Installation verwenden Sie Werkstatt oder Mini-Prompt. Einzelne Skills lassen sich mit der dokumentierten Übergabenotiz manuell als Workflow verbinden.

> Flächenliste, Reinigungsintervalle und Altvertrag liegen im Ordner. Bereite Leistungsbeschreibung und Preisblatt für die Stationsreinigung vor. Prüfe den Sektorenbezug und frage nur nach Angaben, die Mengen, Kalkulation oder Verfahrenswahl verändern.

Fünf Schritte erstellen die Vergabeunterlagen, fünf weitere begleiten Eingang, Rügen, Wertung, Zuschlag und Nachprüfung. Rechtsschutz kann bereits vor Zuschlag einsetzen. Veröffentlichung, Einreichung und Zuschlag bleiben ausdrücklich freizugebende externe Handlungen. Dies ist ein Experiment und keine Rechtsberatung."""
    if plugin_name == "insolvenzforderungen-checker":
        return """## In 30 Sekunden starten

Für eine Gläubigerin oder einen Gläubiger wählen Sie `forderung-zur-insolvenztabelle-anmelden`. In der Insolvenzverwaltung beginnen Sie mit `forderungen-pruefen-und-tabelle-vorbereiten`. Ohne Installation verwenden Sie den Mini-Prompt oder die Werkstatt aus der Downloadtabelle.

> Eröffnungsbeschluss, zehn Forderungsanmeldungen und Belege liegen im Ordner. Gleiche Beträge, Verträge, Zahlungen und Sicherheiten ab. Erstelle begründete Tabellenvorschläge und die dazugehörigen Gläubigerbriefe. Frage nur nach entscheidenden fehlenden Unterlagen.

Für die Gläubigerseite entstehen eine individualisierte Anmeldung mit Anlagen und eine Fristennotiz. Für die Verwaltung dokumentieren Sie die Prüfung und den Tabellenvorschlag. Die Feststellung richtet sich nach dem Prüfungstermin oder dem schriftlichen Verfahren. Verspätete und nachrangige Anmeldungen sowie Sicherheiten erhalten eigene Prüfwege. Elektronische Exporte werden vorbereitet, aber nicht automatisch versandt. Dies ist ein Experiment und keine Rechtsberatung."""
    if plugin_name == "eigenbedarfskuendigungschecker":
        return """## In 30 Sekunden starten

Wählen Sie `eigenbedarf-pruefen-und-klaeren`. Ohne Installation genügt der Mini-Prompt oder die ausführliche Werkstatt aus der Downloadtabelle.

> Mietvertrag, Kündigung und Nachweise liegen im Ordner. Prüfe Eigenbedarf, Fristen und mögliche Härtegründe und entwirf eine sachliche Antwort. Frage nur nach entscheidenden fehlenden Angaben.

Das Paket arbeitet für Mieter und Vermieter. Kündigungsgrund, Erklärung, örtliche Sperrfrist und Fortsetzungsverlangen bleiben getrennt. Es versendet nichts und empfiehlt keinen Auszug ohne Prüfung. Dies ist ein Experiment und keine Rechtsberatung."""
    if plugin_name == "mietchecker":
        return """## In 30 Sekunden starten

Wählen Sie `miete-pruefen-und-klaeren`. Ohne Installation verwenden Sie den Mini-Prompt oder die ausführliche Werkstatt aus der Downloadtabelle.

> Vertrag, Mietkonto und Aufmaß liegen im Ordner. Prüfe die Miete nach dem örtlichen Mietspiegel und hilf uns mit einer sachlichen Klärung. Frage nur nach entscheidenden fehlenden Belegen.

Das Paket trennt Vergleichsmiete, zulässige Anfangsmiete und Erhöhung im Bestand. Berlin und Regensburg haben eigene Rechenwege. Eine günstige Miete muss nicht erhöht werden. Dies ist ein Experiment und keine Rechtsberatung."""
    if plugin_name == "antidiskriminierung-agg":
        return """## In 30 Sekunden starten

Wählen Sie im Plugin `agg-fall-zum-schreiben-fuehren`. Ohne Installation genügt der Mini-Prompt oder die ausführliche Werkstatt aus der Downloadtabelle. Beispiel:

> Die Absage und zwei Fassungen der Stellenanzeige liegen im Ordner. Prüfe zuerst die Fristen und hilf mir mit einem sachlichen Anspruchsschreiben. Frage nur nach entscheidenden fehlenden Angaben.

Der Arbeitsweg trennt Bewerbung, Arbeitsplatz und Zivilverkehr. Vorhandene Angaben werden weiterverwendet; nach Ihrer Antwort wird am selben Entwurf gearbeitet. Das Paket ist ein Experiment und keine Rechtsberatung."""
    if plugin_name in {"jura-in-einfacher-sprache", "sozialrecht-fuer-laien"}:
        entry = "juristischen-text-uebertragen" if plugin_name == "jura-in-einfacher-sprache" else "meinen-sozialfall-starten"
        example = (
            "Bitte schreiben Sie diesen Text einfacher. Bedingungen, Ausnahmen und Fristen sollen erhalten bleiben. Fragen Sie nur nach, wenn etwas dafür fehlt."
            if plugin_name == "jura-in-einfacher-sprache" else
            "Bitte lesen Sie meinen Brief. Prüfen Sie zuerst die Frist. Helfen Sie mir dann mit dem nächsten Antrag oder einer Antwort. Fragen Sie nach, wenn eine wichtige Angabe fehlt."
        )
        reverse = (
            "\n\nFür die Rückrichtung: „Bitte formulieren Sie meine einfache Erklärung als juristischen Brief, ohne neue Zusagen hinzuzufügen.“"
            if plugin_name == "jura-in-einfacher-sprache" else ""
        )
        return f"""## In 30 Sekunden starten

Das Paket ist ein Experiment und keine Rechtsberatung. Prüfen Sie die Ergebnisse vor dem Verwenden.

Mit installiertem Plugin wählen Sie `{entry}`. Geben Sie den Brief oder Ihre Frage dazu. Ohne Installation laden Sie den Mini-Prompt oder den ausführlichen Werkstatt-Prompt aus der Downloadtabelle. Ein Prompt genügt.

Ein möglicher Auftrag:

> {example}{reverse}

Wenn Sie danach antworten, wird am begonnenen Text weitergearbeitet. Sie müssen nicht alles neu erklären."""
    if not enabled(plugin_name, "schnellstart"):
        detail = relative_link(directory, REPO / "skills-index" / f"{plugin_name}.md")
        return f"""## Werkstatt verwenden

Bei installiertem Plugin den Skill aus der [Skill-Liste]({detail}) mit dem konkreten Auftrag und den zugehörigen Unterlagen verwenden.

Ohne Installation den vollständigen Werkstatt-Prompt unten als MD oder TXT herunterladen und mit den benötigten Unterlagen bereitstellen. Beide Dateien enthalten denselben Arbeitsablauf; eine davon genügt. Die Bedienung und Fortsetzung richten sich nach diesem Werkstatt-Prompt."""
    title = readme_title(directory, plugin_name)
    product = first_product(directory, plugin_name)
    if not product or plugin_name in {"ki-verordnung-verbotene-praktiken", "richter-amtsgericht-zivil"}:
        return task_start(plugin_name, directory)
    detail = relative_link(directory, REPO / "skills-index" / f"{plugin_name}.md")
    start_rule = (
        "Lies die für den Auftrag tragenden Unterlagen; ergänze die Lektüre gezielt bei offenen "
        "Belegfragen. Stelle der sichtbaren Ausgabe weder einen Statuskopf noch einen Datei-, "
        "Metadaten-, Rollen-, Aktenstands- oder Bearbeitungsblock voran. Beginne unmittelbar mit "
        f"folgendem Arbeitsschritt: {product}. Fehlt ein klarer Gegenhinweis, arbeite auf "
        "Arbeitnehmerseite. Ein in den Chat kopierter Prompt wird interaktiv bearbeitet und ist "
        "kein automatischer Einmalauftrag. Auch eine einzelne hochgeladene Promptdatei startet "
        "ohne Plugin oder zusätzliche Startformel; fasse sie nicht ungefragt zusammen. Fehlt das "
        "Zeugnis, bitte um die vollständige Fassung, das Prüfziel und eine erkennbare dringende Frist."
        if plugin_name == "arbeitszeugnispruefer"
        else "Sichte den ausgewählten Ordner intern, ohne seine Inhalte ungefragt aufzulisten. Lies die für "
        "den Auftrag tragenden Unterlagen; ergänze die Lektüre gezielt bei offenen Belegfragen. "
        f"Beginne mit folgendem Arbeitsschritt: {product}."
    )
    question_rule = (
        "Stelle nur entscheidungserhebliche Rückfragen zusammengehörig, nenne ihre Folgen und warte "
        "auf die tatsächliche Antwort; gesicherte Teile dürfen vorläufig weiterbearbeitet werden. "
        "Setze danach am bestehenden Stand fort und liefere die vollständige Analyse sowie die "
        "angezeigten Schreiben ohne neuen Auftrag. Übernimm Teilantworten und kläre nur entscheidende "
        "Restlücken oder Widersprüche. Ist ein Beleg endgültig nicht beschaffbar, begrenze das Begehren "
        "und beende die Suchschleife. Neue Arbeitgeberantworten und Korrekturfassungen führen zur "
        "gezielten Nachprüfung und zu den nötigen Folgeschreiben. Bei ausdrücklich nichtinteraktiver Bearbeitung verwende "
        "Platzhalter oder bedingte Varianten, nie erfundene Antworten. Ist keine Änderung vertretbar "
        "und keine Verhandlung gewünscht, erläutere dies im Mandantenschreiben und erzeuge kein "
        "künstliches Arbeitgeberschreiben."
        if plugin_name == "arbeitszeugnispruefer"
        else "Frage gezielt nach entscheidenden offenen Punkten und arbeite an den unabhängigen Teilen weiter. "
        "Verarbeite die Antwort im bestehenden Entwurf; weitere Rückfragen nur bei neuen entscheidenden Lücken."
    )
    document_rule = (
        "Bei vollständigen Angaben beginne unmittelbar mit den Ergebnissen. Fehlt eine "
        "entscheidungserhebliche Tatsache, beginne mit der Rückfrage."
        if plugin_name == "arbeitszeugnispruefer"
        else "Wenn bereits ein konkretes Dokument verlangt ist, beginne unmittelbar damit."
    )
    return f"""## In 30 Sekunden starten

| Ausgangslage | Schnellster Weg |
| --- | --- |
| Plugin installiert | Passenden Fachskill in der [alphabetisch sortierten Skill-Liste]({detail}) wählen und den untenstehenden Startsatz mit dem Arbeitsordner absenden. |
| Noch keine Installation | Den Schnellstart unten als Markdown herunterladen und mit den Unterlagen in einer freigegebenen Arbeitsoberfläche bereitstellen. |
| Umfangreicher oder mehrstufiger Vorgang | Die Werkstatt laden; sie führt tiefer durch Fachrouten, Gegenposition und Endprodukt. |

Startsatz für {title}:

> {start_rule} {document_rule} {question_rule}

Bei einem Folgewunsch den bisherigen Aktenstand fortführen. Bereits festgestellte Tatsachen, Berechnungen und Quellen nicht erneut abfragen oder ohne Anlass neu aufbauen."""


def testakte_count(directory: Path, akten_slugs: list[str]) -> int:
    return len(akten_slugs) + int(has_plugin_local_testakte(directory))


def testakte_download_cell(directory: Path, akten_slugs: list[str]) -> str:
    if (directory / "testakten/README.md").is_file():
        return "[Fallauswahl und Akten-Downloads](testakten/README.md)"
    count = testakte_count(directory, akten_slugs)
    if count:
        label = "eine zugeordnete Akte" if count == 1 else f"{count} zugeordnete Akten"
        return f"[{label}](#zugeordnete-testakten) mit Gesamt-PDF, Originaldateien und Einzel-PDFs"
    return (
        f"[`alle-testakten.zip`]({RELEASE_BASE}/alle-testakten.zip) und "
        f"[`alle-testakten-einzelpdfs.zip`]({RELEASE_BASE}/alle-testakten-einzelpdfs.zip) "
        "(zentrale Sammlung)"
    )


def testakten_section(plugin_name: str, directory: Path, akten_slugs: list[str]) -> str:
    if not testakte_count(directory, akten_slugs):
        return ""

    lines = [
        "## Zugeordnete Testakten",
        "",
        "Jede Akte ist getrennt als lesbares Gesamt-PDF, ZIP mit Originaldateien und ZIP mit einzelnen PDFs erreichbar.",
        "",
        NOTICE_MARKDOWN,
        "",
        "| Akte | Gesamt-PDF | Originaldateien | Einzel-PDFs |",
        "| --- | --- | --- | --- |",
    ]
    if plugin_name == "fachanwalt-insolvenz-sanierungsrecht":
        lines[2:2] = [
            "[Grundakten für Insolvenzrecht mit Eingangspost, Rückfragen und Belegen]"
            "(../docs/grundakten-lebenswelt/Fachakten.md#insolvenzrecht)",
            "",
        ]
    if has_plugin_local_testakte(directory):
        pdf = combined_pdf(directory / "testakte")
        pdf_link = f"[Gesamt-PDF]({pdf.relative_to(directory).as_posix()})" if pdf.is_file() else "nicht vorhanden"
        lines.append(
            "| Pluginlokale Akte | "
            f"{pdf_link} | "
            f"[`{plugin_name}-testakte.zip`]({RELEASE_BASE}/{plugin_name}-testakte.zip) | "
            f"[`{plugin_name}-testakte-einzelpdfs.zip`]({RELEASE_BASE}/{plugin_name}-testakte-einzelpdfs.zip) |"
        )
    for slug in akten_slugs:
        title = display_akte_title(get_akte_title(slug)).replace("[", "").replace("]", "")
        pdf_rel = relative_link(
            directory,
            TESTAKTEN_DIR / slug / "gesamt-pdf" / f"{slug}_gesamt.pdf",
        )
        lines.append(
            f"| [{title}]({relative_link(directory, TESTAKTEN_DIR / slug / 'README.md')}) | "
            f"[Gesamt-PDF]({pdf_rel}) | "
            f"[`testakte-{slug}.zip`]({case_asset_url(slug, root=REPO, from_directory=directory)}) | "
            f"[`testakte-{slug}-einzelpdfs.zip`]({case_asset_url(slug, '-einzelpdfs', root=REPO, from_directory=directory)}) |"
        )
    testakten_overview = relative_link(directory, TESTAKTEN_DIR / "README.md")
    lines.extend(["", f"[Alle Testakten und Fachzuordnungen]({testakten_overview})"])
    return "\n".join(lines)


def markdown_text(value: str) -> str:
    text = re.sub(r"\s+", " ", value).strip().replace("|", "-")
    text = text.replace(chr(167) * 2, "Paragrafen").replace(chr(167), "Paragraf")
    for old, new in sorted(PROSE_REPLACEMENTS.items(), key=lambda item: len(item[0]), reverse=True):
        text = text.replace(old, new)
    return text


# Bei allgemeinen Werbeformeln im Manifest zeigen die Leser- und Katalogseiten
# stattdessen den tatsächlichen Arbeitsauftrag und die benötigten Unterlagen.
INTRODUCTIONS = {
    "agb-recht-pruefer": "Prüfen Sie vorformulierte Vertragsbedingungen für Privat- oder Geschäftskunden. Legen Sie Vertrag, AGB und die Mitteilung zur Einbeziehung vor. Das Plugin ordnet die Klauseln nach den Paragrafen 305 bis 310 BGB ein und entwirft bei Bedarf Alternativen.",
    "apothekenrecht": "Apotheken und Kanzleien können Betriebserlaubnis, Rezeptabgabe, Versand und Abrechnung prüfen. Legen Sie die betroffene Verordnung, den Arbeitsablauf oder das Schreiben der Aufsicht vor, um eine begründete Antwort oder Verfahrensanweisung zu entwerfen.",
    "bundeswehrrecht-wehrrecht": "Für Anliegen von Soldatinnen, Soldaten und Reservisten wertet das Plugin Entscheidungen und Zustellbelege aus. Es hilft bei Wehrbeschwerden, Disziplinarverfahren und Fragen der Versorgung sowie bei Bescheiden zur Wehrpflicht.",
    "deutsche-rechtsgeschichte": "Ordnen Sie Rechtsquellen nach Entstehungszeit, Geltungsgebiet und Überlieferung ein. Das Plugin unterstützt die Quellenkritik und den Vergleich von Rechtsordnungen bis zur Bundesrepublik und zur DDR. Geben Sie die historische Fragestellung und den Textauszug mit.",
    "ecommerce-recht": "Shopbetreiber, Plattformen und Kanzleien prüfen damit den Weg vom Angebot bis zur Vertragsbestätigung. Geben Sie Produktseite, Bestellansicht und zugehörige Texte hinzu. Das Plugin ordnet die Pflichten zu und schlägt konkrete Änderungen vor.",
    "factoring-recht": "Prüfen Sie Forderungskauf, Abtretung und Zahlungsweg anhand von Vertrag, Rechnung und Buchungsbelegen. Das Plugin hilft beim Entwurf von Vertragsklauseln oder Schreiben an Zahlungspflichtige und ordnet Fragen der Aufsicht oder Insolvenz ein.",
    "festlandchina-wirtschaftsverkehr": "Unternehmen und Kanzleien können Geschäfte mit Partnern in Festlandchina vorbereiten. Vertrag, Lieferkette und Zahlungsweg bilden die Grundlage für die Prüfung von Beschaffung, Einfuhr, Ausfuhr, Investitionen, Schutzrechten und Datenverkehr.",
    "goae-gebuehrenordnung-aerzte": "Praxen, Patienten und ihre Vertretungen können private Arztrechnungen nach der GOÄ erstellen oder prüfen. Mit Rechnung und Behandlungsnachweis lässt sich jede Position den dokumentierten Leistungen zuordnen und eine Nachfrage oder Begründung formulieren.",
    "internationales-handelsrecht-lex-mercatoria": "Ordnen Sie grenzüberschreitende Warenlieferungen anhand von Vertrag, Bestellung, Lieferbedingungen und Zahlungsbelegen ein. Das Plugin behandelt UN-Kaufrecht, Incoterms, Handelsbräuche, UNIDROIT-Grundsätze, Finanzierung und Schiedsverfahren.",
    "kanzlei-management": "Die Kanzleileitung kann Personalbedarf, Auslastung, offene Leistungen, Honorare und Liquidität gemeinsam betrachten. Geben Sie Zeitraum, verfügbare Zahlen und die anstehende Entscheidung an. Das Ergebnis dient als Grundlage für eine Besprechung im Partnerkreis.",
    "krankenhausrecht": "Kliniken und Kanzleien prüfen hier Planung, Finanzierung, Vergütung und Qualitätssicherung. Bescheide, Abrechnungen und Prüfberichte bilden die Grundlage für einen Entscheidungsvermerk, eine Stellungnahme oder einen Schriftsatz.",
    "roemisches-recht": "Für Studium und Forschung erschließen Sie römische Rechtsquellen vom Zwölftafelgesetz bis zur Rezeption. Legen Sie Textstelle und Fragestellung vor. Das Plugin hilft bei der Auslegung und ordnet Institute, Klagen und Rechtsfolgen nach Epoche ein.",
}


def description_with_current_count(description: str, directory: Path) -> str:
    """Zahlen in der Anzeige aus dem Quellbestand statt aus alter Prosa beziehen."""
    if not (directory / "skills").is_dir():
        return description
    count = sum(1 for _ in (directory / "skills").glob("*/SKILL.md"))
    return re.sub(r"\b(?:über |ueber |mehr als )?\d+ Skills\b", f"{count} Skills", description)


def block(plugin: dict, directory: Path, akten_slugs: list[str], marketplace_count: int) -> str:
    plugin_name = plugin["name"]
    if not standalone_kinds(plugin_name):
        readme = directory / "README.md"
        text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
        curated = re.search(re.escape(BEGIN) + r"[\s\S]*?" + re.escape(END), text)
        if curated:
            return curated.group(0)
        return f"""{BEGIN}
## App verwenden

Starten Sie die lokale App nach der Anleitung in dieser README. Die Installation allein startet keinen Server und garantiert keine eingebettete Browseransicht.

[Plugin als ZIP]({plugin_asset_url(plugin_name, root=REPO)}) · [Plugin-Dateien](.)
{END}"""
    stem = prompt_stem(plugin_name)
    werkstatt_file = f"{stem}-werkstatt.md"
    schnellstart_file = f"{stem}-schnellstart.md"
    plugin_rel = directory.relative_to(REPO).as_posix()
    werkstatt_url = markdown_download_url(f"{plugin_rel}/{werkstatt_file}")
    schnellstart_url = markdown_download_url(f"{plugin_rel}/{schnellstart_file}")
    marketplace_install_note = ""
    werkstatt_download_link = f"[MD herunterladen / Download MD]({werkstatt_url})"
    schnellstart_download_link = f"[MD herunterladen / Download MD]({schnellstart_url})"
    if plugin_name in PUBLIC_VERGABERECHT_ROLES:
        marketplace_install_note = (
            "\n\nClaude Code installiert diese Rolle mit "
            f"`/plugin install {plugin_name}@klotzkette-german-legal-skills` "
            "aus dem öffentlichen Vergaberecht-Marketplace."
        )
        werkstatt_download_link = (
            f'<a href="{werkstatt_url}" download="{werkstatt_file}">'
            "MD herunterladen / Download MD</a>"
        )
        schnellstart_download_link = (
            f'<a href="{schnellstart_url}" download="{schnellstart_file}">'
            "MD herunterladen / Download MD</a>"
        )
    focus_explanation = ""
    focus_download = ""
    focus_file = f"{stem}-hauptproblem.md"
    if (directory / focus_file).is_file():
        focus_url = markdown_download_url(f"{plugin_rel}/{focus_file}")
        focus_explanation = f'| Schwerpunkt-Prompt | Eigenständiger, eng abgegrenzter Mandatsauftrag bis 7500 Zeichen. Der zugehörige Fachskill ist auch im Plugin vorhanden. | Standalone workflow for one demanding practice problem, up to 7500 characters. Its corresponding skill is also part of the plugin. | <a href="{focus_url}" download>MD herunterladen / Download MD</a> |\n'
        focus_download = f'| Schwerpunkt-Prompt (Hauptproblem) | Markdown | <a href="{focus_url}" download>{focus_file}</a> |\n'
    testakte_cell = testakte_download_cell(directory, akten_slugs)
    practice_row = (
        "| Testakten | Separate Übungsunterlagen in PDF- und Originalformaten; sie werden nicht mit dem Plugin installiert. "
        "| Separate practice files in PDF and original formats; they are not installed with the plugin. "
        f"| [Testakten-Übersicht / Test-file index]({relative_link(directory, TESTAKTEN_DIR / 'README.md')}) |"
    )
    description = markdown_text(description_with_current_count(
        INTRODUCTIONS.get(plugin_name) or plugin.get("description") or readme_title(directory, plugin_name), directory
    ))
    assets = relative_link(directory, REPO / "ASSET_INDEX.md")
    skill_detail = relative_link(directory, REPO / "skills-index" / f"{plugin_name}.md")
    testakten = testakten_section(plugin_name, directory, akten_slugs)
    testakten_block = f"\n\n{testakten}" if testakten else ""
    quickstart = quickstart_section(plugin_name, directory)
    skill_note = "Die Skill-Liste bildet den Quellbestand ab. Im installierten Paket werden umfangreiche Spezialserien teilweise über einen Fachrouter bei Bedarf geladen und erscheinen dann nicht als eigene auswählbare Skills. Beim manuellen Einsatz eines einzelnen Skills müssen zusätzlich benötigte Referenzen oder Werkzeuge verfügbar sein."
    skill_note_en = "The skill index lists the source collection. In the installed package, some specialist series are accessed through a topic router rather than separate menu entries. A standalone skill may need additional reference files or tools. Choose one entry point, then add only what the matter requires."
    if not enabled(plugin_name, "schnellstart") and len(list((directory / "skills").glob("*/SKILL.md"))) == 1:
        skill_note = "Das Plugin enthält genau einen unmittelbar installierten Skill. Der Werkstatt-Prompt ist derselbe eigenständig nutzbare Arbeitsablauf als separater Download; MD und TXT enthalten denselben Text. Benötigte Referenzen oder Werkzeuge müssen beim manuellen Einsatz zusätzlich verfügbar sein."
        skill_note_en = "The plugin contains exactly one directly installed skill. The separate workshop download provides the same standalone workflow; MD and TXT contain identical text. Required references or tools must also be available when used manually."
    if plugin_name in {"kommunale-haftpflicht", "vertragserstellung", "wirtschaftsanwalt", "antidiskriminierung-agg", "mietchecker", "eigenbedarfskuendigungschecker"}:
        skill_note = "Alle zehn Skills sind im Plugin unmittelbar enthalten. Der Hauptskill bearbeitet den Auftrag selbst; die übrigen Skills vertiefen konkrete Teilfragen. Bei einem einzelnen Skill-Download müssen seine verlinkten Referenzen zusätzlich verfügbar sein."
        skill_note_en = "All ten skills are included directly in the plugin. The main skill carries out the assignment; the others address specific issues. A downloaded individual skill also needs its linked references."
    elif plugin_name in {"gesellschafterstreit", "transparenzregister-assistent", "handelsregister-assistent", "grundbuchamt-assistent", "markenamt-assistent", "berliner-schulrecht-eltern-schueler", "berliner-hochschulrecht-professoren"}:
        skill_note = "Alle elf Skills sind unmittelbar enthalten: zehn Fachskills und der Hauptproblem-Skill. Werkstatt, Mini und Hauptproblem-Prompt sind getrennte eigenständige Downloads. Beim Einzel-Download eines Skills müssen die verlinkten Referenzen zusätzlich verfügbar sein."
        skill_note_en = "All eleven skills are directly included: ten task workflows and one main problem workflow. Workshop, mini and focus prompts are separate standalone downloads. A downloaded individual skill also needs its linked references."
    elif plugin_name == "sektorenvergabe-workflow":
        skill_note = "Elf Skills sind direkt enthalten: fünf zur Unterlagenerstellung, fünf zur Verfahrensführung und ein Hauptskill. Jeder Fachskill enthält Eingaben, Normen, Entscheidungsanker und eine Übergabe für die manuelle Sequenz. Referenzen vertiefen die Quellenprüfung; Werkstatt und Mini sind separate eigenständige Downloads."
        skill_note_en = "Eleven skills are included: five for tender documents, five for procedure management and one coordinating skill. Each task skill provides inputs, legal anchors and a handover for manual sequencing. References add source detail; workshop and mini prompt are separate standalone downloads."
    elif plugin_name == "betriebsvereinbarungen":
        skill_note = "Zehn Skills führen von der Zuständigkeitsprüfung über die Verhandlung bis zur Durchführung. Der Hauptskill begleitet den gesamten Auftrag."
        skill_note_en = "Ten skills cover jurisdiction, negotiation, adoption and implementation of a works agreement. The main skill guides the complete assignment."
    elif plugin_name == "insolvenzforderungen-checker":
        skill_note = "Die zwölf Skills decken die Anmeldung auf Gläubigerseite und die Prüfung durch die Insolvenzverwaltung ab. Das Paket enthält die Arbeitsvorlagen und den optionalen Exporthelfer."
        skill_note_en = "The twelve skills cover filing a claim for a creditor and reviewing claims for the insolvency administrator. The package includes the working forms and the optional export tool."
    elif plugin_name == "gmbh-gesellschafterversammlung":
        skill_note = "Alle sechs Skills sind unmittelbar enthalten: fünf Fachskills und der Hauptproblem-Skill gesellschafterversammlung-organisieren. Die Werkstatt und der Mini-Prompt sind gesonderte eigenständige Downloads. Referenzen, Ausgabebausteine und Stimmenprüfer gehören zum Plugin-ZIP; beim Einzel-Download eines Skills müssen seine Hilfsdateien zusätzlich verfügbar sein."
        skill_note_en = "All six skills are included directly: five task skills and one main workflow. The workshop and mini prompt are separate standalone downloads. References, drafting blocks and the vote calculator are included in the plugin ZIP; an individual skill download does not include its supporting files."
    elif plugin_name in {"jura-in-einfacher-sprache", "sozialrecht-fuer-laien"}:
        count = 5 if plugin_name == "jura-in-einfacher-sprache" else 10
        skill_note = f"Alle {count} Skills sind unmittelbar enthalten. Werkstatt und Mini-Prompt sind separate eigenständige Markdown-Downloads. Einzelne Skill-Downloads benötigen ihre verlinkten Referenzen zusätzlich. Die Sprachbearbeitung orientiert sich an Einfacher Sprache, ist aber nicht zertifiziert. Das Paket ist ein Experiment und keine Rechtsberatung."
        skill_note_en = f"All {count} skills are directly included. Workshop and mini prompt are separate standalone Markdown downloads. Individual skill downloads need their linked references. The language workflow aims at plain language without certified conformity. This is an experiment, not legal advice."
    elif plugin_name == "pflegerecht-sgb-xi":
        skill_note = "Alle zehn Skills sind unmittelbar enthalten, einschließlich des Hauptskills pflegefall-bearbeiten. Werkstatt und Mini-Prompt sind separate eigenständige Downloads. Über die Aktenübersicht gelangen Sie zu den Pflegefällen. Einzelne Skill-Downloads benötigen ihre verlinkten Referenzen zusätzlich."
        skill_note_en = "All ten skills are directly included, including the main care-case workflow. Workshop and mini prompt are separate standalone downloads. Existing care cases remain linked at their original locations. Individual skill downloads need their supporting references."
    elif plugin_name == "sozialversicherungspflicht-pruefer":
        skills_total = len(list((directory / "skills").glob("*/SKILL.md")))
        cases_total = testakte_count(directory, akten_slugs)
        description = re.sub(r"\b(?:zwölf|\d+)(?= (?:zugeordneten )?Fallakten\b)", str(cases_total), description)
        skill_note = f"Alle {skills_total} Skills sind unmittelbar im Plugin enthalten, einschließlich des Hauptskills sozialversicherungspflicht-pruefen. Werkstatt und Mini-Prompt sind eigenständige separate Downloads. Die {cases_total} Fallakten werden unabhängig vom Plugin bereitgestellt. Beim Einzel-Download eines Skills müssen benötigte Referenzen zusätzlich verfügbar sein."
        skill_note_en = f"All {skills_total} skills are included directly, including the main workflow. The workshop and mini prompt are separate standalone downloads. {cases_total} practice cases are provided separately. An individual skill download does not include its supporting references."
    elif plugin_name == "juristische-praesentationen":
        skill_note = "Alle zwölf Skills sind unmittelbar enthalten: zehn Kernskills sowie zwei nur auf Wunsch verwendete Bonus-Skills für Animation und jugendgerechte Sprache. Beginne mit praesentation-starten oder einem passenden Fachskill. Vorlage, Referenzen und Paketprüfer sind im Plugin-ZIP enthalten; beim Einzel-Download müssen sie bei Bedarf zusätzlich bereitgestellt werden."
        skill_note_en = "All twelve skills are directly included: ten core workflows and two opt-in bonuses for animation and youth-friendly language. Start with praesentation-starten or the relevant task skill. The plugin ZIP includes the template, references and package checker; a standalone skill download does not."
    elif plugin_name == "bauwirtschaft":
        skill_note = "Zehn auswählbare Skills führen zu allen 29 vollständigen Fachmodulen: zwanzig für konkrete Projektaufgaben und neun für die HOAI-Leistungsphasen bei Gebäuden und Innenräumen. Wähle den Arbeitsweg nach dem verlangten Ergebnis; er lädt die passende Projekt- oder Phasenvertiefung. Die [Fachbibliothek](FACHMODULE.md) enthält sämtliche Fachtexte. Die neun zusätzlichen Phasen-Werkstätten und ihre eigenen Schulungsakten stehen in der [Phasenübersicht](../docs/bauwirtschaft-hoai-phasen.md). Technische Prüfungen und Freigaben bleiben bei den dafür zuständigen Fachleuten."
        skill_note_en = "Ten selectable skills cover all 29 complete specialist modules: twenty project tasks and nine building-planning phases. Choose the workflow for the requested result; it loads the relevant task or phase guidance. The [specialist library](FACHMODULE.md) retains every module. The [phase index](../docs/bauwirtschaft-hoai-phasen.md) links nine separate workshops and practice files. Technical inspections and approvals remain with the responsible professionals."
    if plugin_name == "fachanwalt-familienrecht":
        description = (
            "Bearbeiten Sie ein familienrechtliches Mandat von der ersten E-Mail bis zur Berechnung, "
            "zum Antrag oder zur Vertragsklausel. Für die Arbeit mit einer Gruppe stehen zwölf "
            "gestufte Fälle zur Verfügung. Jeder Fallprompt beginnt mit einem kurzen Sachverhalt. "
            "Er enthält einen Auftrag für den leeren Chat und den direkten GitHub-Download "
            "für die anschließende Arbeit mit Belegen. "
            "[Kursführer](KURS.md) · [Plugin für die Kursakten](../docs/downloads/familienrecht/fachanwalt-familienrecht.zip) "
            "· [Kurs-Werkstatt](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=fachanwalt-familienrecht/fachanwalt-familienrecht-werkstatt.md)"
        )
    if plugin_name == "patentrecht":
        description = (
            "Für Patentanmelder, Patentabteilungen und ihre Vertretung. Prüfen Sie einen vorhandenen Anspruchssatz "
            "oder entwickeln Sie aus der Erfindungsmeldung eine DE- oder EP-Patentanmeldung.\n\n"
            "Beginnen Sie mit dem [Hauptskill](https://klotzkette.github.io/claude-fuer-deutsches-recht/download.html?path=patentrecht/skills/juristischer-argumentationskern/SKILL.md) "
            "oder erproben Sie das Erfindergespräch an einer [von drei Werkstattakten](Patentanmelder/README.md)."
        )
        practice_row = (
            "| Testakten | Drei Anmeldeakten liegen im Plugin. Die beiden zentralen Akten sind separat verfügbar. "
            "| Three drafting cases are included. The two central case files are separate downloads. "
            "| [Anmeldeakten](Patentanmelder/README.md) · [Zentrale Akten](#zugeordnete-testakten) |"
        )
        testakte_cell = f"[Drei Anmeldeakten im Plugin](Patentanmelder/README.md) · {testakte_cell}"
        skill_note = "Alle zehn Skills sind im Plugin enthalten. Der Hauptskill begleitet die Anspruchsprüfung und den Anmeldeentwurf vom Erfindergespräch bis zur überarbeiteten Fassung."
        skill_note_en = "All ten skills are included. The main workflow handles claim review and patent drafting from the inventor interview through revision."
    result = ensure_download_notices(f"""{BEGIN}
## Was ist das hier?

{description}

Zur Installation laden Sie das Einzel-ZIP herunter. Ohne Installation genügt zum Einstieg einer der beiden eigenständigen Markdown-Prompts: Schnellstart für den Kernvorgang, Werkstatt für die ausführliche Bearbeitung. Die Prompts ersetzen nicht sämtliche Spezialskills und Hilfsdateien des Plugins.{marketplace_install_note}

## Welche Datei wofür? / Which file should I use?

| Bestandteil | Deutsch | English | Wo? / Where? |
| --- | --- | --- | --- |
| Plugin-ZIP | Installiert das vollständige Plugin mit Skills, Referenzen und Hilfsdateien. | Installs the complete plugin with its skills, references and supporting files. | [`{plugin_name}.zip`]({plugin_asset_url(plugin_name, root=REPO)}) |
| Skills | Arbeitsabläufe für einzelne Aufgaben. Wähle bei einem klaren Auftrag den passenden Skill ausdrücklich; die automatische Auswahl ist nicht garantiert. Einzeldownloads enthalten nur die jeweilige Markdown-Datei. | Focused task workflows. Select a known skill explicitly; automatic selection is not guaranteed. An individual download contains only that Markdown file. | [Skill-Liste öffnen / Open skill list]({skill_detail}) |
| Werkstatt-Prompt | Ausführliche eigenständige Markdown-Datei für komplexe oder mehrstufige Vorgänge. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Detailed standalone Markdown file for complex or multi-step matters. It is not a skill and is not included in the plugin ZIP. | {werkstatt_download_link} |
| Schnellstart / Mini-Prompt | Kompakte eigenständige Markdown-Datei für einen schnellen ersten Arbeitsstand. Sie ist kein Skill und nicht im Plugin-ZIP enthalten. | Compact standalone Markdown file for a fast first work product. It is not a skill and is not included in the plugin ZIP. | {schnellstart_download_link} |
{focus_explanation}{practice_row}

Links mit „MD herunterladen / Download MD“ starten einen Dateidownload. Navigationslinks zu README- und Übersichtsseiten bleiben dagegen als GitHub-Seiten geöffnet.

Links labelled “MD herunterladen / Download MD” start a file download. Navigation links to README and index pages remain normal GitHub pages.

{skill_note}

{skill_note_en}

{navigation(plugin_name, directory)}

{quickstart}

## Downloads

| Was | Format | Direkt-Download |
| --- | --- | --- |
| Plugin als Komplett-ZIP (Hauptweg) | ZIP | [`{plugin_name}.zip`]({plugin_asset_url(plugin_name, root=REPO)}) |
| Kompakter Prompt (Schnellstart) | Markdown | [`{schnellstart_file}`]({schnellstart_url}) |
| Großer Prompt (Werkstatt) | Markdown | [`{werkstatt_file}`]({werkstatt_url}) |
{focus_download}| Zugeordnete Testakten | PDF / ZIP | {testakte_cell} |

> Das Sammelpaket [`alle-plugins-megazip.zip`]({RELEASE_BASE}/alle-plugins-megazip.zip) enthält die Plugins der ausgewiesenen Ausgabe. Die Einzelpakete finden Sie im [Download-Index]({assets}). Werkstatt und Schnellstart stehen als Markdown bereit.{testakten_block}
{END}""")
    if not enabled(plugin_name, "schnellstart"):
        result = "\n".join(line for line in result.split("\n") if not line.startswith(("| Schnellstart / Mini-Prompt |", "| Kompakter Prompt (Schnellstart) |")))
        result = result.replace("einer der beiden eigenständigen Markdown-Prompts: Schnellstart für den Kernvorgang, Werkstatt für die ausführliche Bearbeitung", "der eigenständige Werkstatt-Prompt für die vollständige Bearbeitung")
        result = result.replace("Die Prompts ersetzen nicht sämtliche Spezialskills und Hilfsdateien des Plugins.", "Verknüpfte Hilfsdateien müssen beim eigenständigen Einsatz zusätzlich bereitstehen.")
        result = result.replace("Werkstatt und Schnellstart stehen als Markdown bereit", "Die Werkstatt steht als Markdown bereit")
    if "txt" in formats(plugin_name):
        txt_file = f"{stem}-werkstatt.txt"
        txt_url = markdown_download_url(f"{plugin_rel}/{txt_file}")
        result = result.replace(f"[MD herunterladen / Download MD]({werkstatt_url}) |", f"[MD herunterladen / Download MD]({werkstatt_url}) · [TXT herunterladen / Download TXT]({txt_url}) |", 1)
        result = result.replace(f"| Großer Prompt (Werkstatt) | Markdown | [`{werkstatt_file}`]({werkstatt_url}) |", f"| Großer Prompt (Werkstatt) | Markdown / identisches TXT | [`{werkstatt_file}`]({werkstatt_url}) · [`{txt_file}`]({txt_url}) |")
        if enabled(plugin_name, "schnellstart"):
            mini_txt_file = f"{stem}-schnellstart.txt"
            mini_txt_url = markdown_download_url(f"{plugin_rel}/{mini_txt_file}")
            result = result.replace(f"[MD herunterladen / Download MD]({schnellstart_url}) |", f"[MD herunterladen / Download MD]({schnellstart_url}) · [TXT herunterladen / Download TXT]({mini_txt_url}) |", 1)
            result = result.replace(f"| Kompakter Prompt (Schnellstart) | Markdown | [`{schnellstart_file}`]({schnellstart_url}) |", f"| Kompakter Prompt (Schnellstart) | Markdown / identisches TXT | [`{schnellstart_file}`]({schnellstart_url}) · [`{mini_txt_file}`]({mini_txt_url}) |")
        if (directory / focus_file).is_file():
            focus_txt_file = f"{stem}-hauptproblem.txt"
            if (directory / focus_txt_file).is_file():
                focus_txt_url = markdown_download_url(f"{plugin_rel}/{focus_txt_file}")
                result = result.replace(f'<a href="{focus_url}" download>MD herunterladen / Download MD</a> |', f'<a href="{focus_url}" download>MD herunterladen / Download MD</a> · [TXT herunterladen / Download TXT]({focus_txt_url}) |')
                result = result.replace(f'| Schwerpunkt-Prompt (Hauptproblem) | Markdown | <a href="{focus_url}" download>{focus_file}</a> |', f'| Schwerpunkt-Prompt (Hauptproblem) | Markdown / identisches TXT | <a href="{focus_url}" download>{focus_file}</a> · [`{focus_txt_file}`]({focus_txt_url}) |')
    return result


def strip_old_blocks(text: str) -> str:
    for begin, end in [(BEGIN, END), (OLD_MEGA_BEGIN, OLD_MEGA_END), (OLD_SOFORT_BEGIN, OLD_SOFORT_END)]:
        if begin in text and end in text:
            text = re.sub(
                r"\n*" + re.escape(begin) + r"[\s\S]*?" + re.escape(end) + r"\n*",
                "\n",
                text,
                count=1,
            )
    return text


def insert_position(text: str) -> int:
    match = re.search(r"^# .+$", text, flags=re.MULTILINE)
    if not match:
        return 0
    pos = match.end()
    while pos < len(text) and text[pos] == "\n":
        pos += 1
    return pos


def sync_visible_version(text: str, version: str) -> str:
    pattern = (
        r"(^\*\*Version:\*\*\s*`?|^Version\s+|"
        r"Der Entwicklungsstand ist \d{2}\.\d{2}\.\d{4}, Version\s+)\d+\.\d+\.\d+"
    )
    return re.sub(pattern, lambda match: match[1] + version, text, flags=re.MULTILINE)


def inject(plugin: dict, akten_slugs: list[str], marketplace_count: int) -> str:
    name = plugin["name"]
    directory = plugin_dir(plugin)
    readme = directory / "README.md"
    if not readme.is_file():
        return "SKIPPED"
    original = readme.read_text(encoding="utf-8")
    version = plugin.get("version")
    text = sync_visible_version(original, version) if version else original
    if name in PRESERVED_README_ENTRIES:
        if text != original:
            readme.write_text(text, encoding="utf-8")
            return "UPDATED"
        return "UNCHANGED"
    if not standalone_kinds(name) and text.count(BEGIN) == 1 and text.count(END) == 1 and text.index(BEGIN) < text.index(END):
        if text != original:
            readme.write_text(text, encoding="utf-8")
            return "UPDATED"
        return "UNCHANGED"
    stripped = strip_old_blocks(text)
    pos = insert_position(stripped)
    from skill_guide import BEGIN as GUIDE_START, END as GUIDE_END
    if stripped[pos:].startswith(GUIDE_START):
        pos = stripped.index(GUIDE_END, pos) + len(GUIDE_END)
    new_text = (
        stripped[:pos].rstrip()
        + "\n\n"
        + block(plugin, directory, akten_slugs, marketplace_count)
        + "\n\n"
        + stripped[pos:].lstrip()
    )
    if standalone_kinds(name):
        new_text = ensure_download_notices(new_text)
    new_text = normalize_decimal_headings(new_text)
    if standalone_kinds(name):
        new_text = rewrite_case_asset_urls(new_text, root=REPO)
    if new_text == original:
        return "UNCHANGED"
    readme.write_text(new_text, encoding="utf-8")
    return "UPDATED" if BEGIN in text else "INSERTED"


def main() -> int:
    plugins = json.loads(MARKETPLACE.read_text(encoding="utf-8"))["plugins"]
    marketplace_count = len(plugins)
    mapping = discover_testakten_mapping(plugins)
    counts = {"INSERTED": 0, "UPDATED": 0, "UNCHANGED": 0, "SKIPPED": 0}
    for plugin in plugins:
        status = inject(plugin, mapping.get(plugin["name"], []), marketplace_count)
        counts[status] += 1
        if status in {"INSERTED", "UPDATED"}:
            print(f"{status:8s} {plugin['name']}")
    print(
        f"Fertig: {counts['INSERTED']} neu, {counts['UPDATED']} aktualisiert, "
        f"{counts['UNCHANGED']} unveraendert, {counts['SKIPPED']} uebersprungen"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
