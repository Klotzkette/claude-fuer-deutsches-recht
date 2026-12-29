#!/usr/bin/env python3
"""Fuegt in jede testakten/<name>/README.md prominent ganz oben eine
Akte-komplett-Sektion mit drei getrennten Downloadfassungen ein:

1. Gesamt-PDF (im Repo unter gesamt-pdf/<slug>_gesamt.pdf eingecheckt)
2. Akten-ZIP mit nativen Originaldateien ohne Markdown.
3. Einzel-PDF-ZIP mit getrennten PDFs; bestellte Projektordner bleiben erhalten.

Idempotent ueber HTML-Marker. Position: direkt nach dem H1, vor allen
weiteren Sektionen (insbesondere vor dem Direkt-Download-Block).

Ohne Argumente werden alle Akten bearbeitet und Warnhinweise unmittelbar vor
Testakten-Downloads auch in Root-, Index- und Plugin-READMEs ergaenzt.
Optional koennen konkrete Testakten-Namen angegeben werden, um nur deren
Downloadsektionen zu erneuern.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from release_routing import KUENDIGUNG_PLUGIN_DOWNLOADS, KUENDIGUNG_ZENTRAL, RAW_MAIN, case_asset_url, rewrite_case_asset_urls
from testakte_einzelpdf_common import expected_arcnames
from testakte_disclaimer import NOTICE_MARKDOWN
from testakte_grundakte import selection
from testakte_download_notices import ensure_download_notices, update_download_readmes
from testakte_zip_common import preserves_directories, source_zip_includes_gesamt_pdf

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTAKTEN_DIR = REPO_ROOT / "testakten"

SKIP_DIRS = {
    "formatvorlagen-paradebeispiele",
    "megaprompts",
}

# Hinweis: Die Marker heißen weiterhin "gesamt-pdf-section", damit bestehende
# READMEs idempotent aktualisiert werden. Der Inhalt der Sektion umfasst aber
# inzwischen sowohl das Gesamt-PDF als auch die Akten-ZIP.
MARKER_BEGIN = "<!-- BEGIN gesamt-pdf-section (autogen) -->"
MARKER_END = "<!-- END gesamt-pdf-section (autogen) -->"


from akteneingang.verweise import central_row


def editable_template_rows(slug: str) -> str:
    sources = REPO_ROOT / "scripts/data/insolvenz-arbeitsvorlagen"
    case = sources / "faelle" / f"{slug}.json"
    if not case.is_file():
        return ""
    forms = json.loads(case.read_text(encoding="utf-8"))
    if isinstance(forms, dict):
        forms = [forms]
    agreement = json.loads((sources / "asset-deal.json").read_text(encoding="utf-8"))
    asset_case = slug == "insolvenz-asset-deal-chaincortex-ai-berlin"
    ordered = [agreement, *forms] if asset_case else [*forms, agreement]
    rows = []
    for form in ordered:
        extension = form.get("format", "docx")
        title = form["titel"].replace("|", "–")
        filename = form["slug"] + "." + extension
        label = "Blankovertrag" if form is agreement else "Arbeitsvorlage"
        if form is agreement and not asset_case:
            label = "Zusätzlicher Blankovertrag für einen Asset Deal"
        rows.append(f"| **{label} zum Ausfüllen** | {extension.upper()} | [{title}](Arbeitsvorlagen/{filename}?raw=true) |")
    return "\n".join(rows)


def section_block(slug: str, pdf_rel: str | None, has_einzelpdf: bool = False) -> str:
    from testakte_zip_common import LEBENSAKTEN
    if slug in LEBENSAKTEN:
        from lebenswelt_engine import download_section
        from pypdf import PdfReader

        pdf = TESTAKTEN_DIR / slug / "gesamt-pdf" / f"{slug}_gesamt.pdf"
        return download_section(slug, len(PdfReader(pdf).pages))
    zip_url = case_asset_url(slug, root=REPO_ROOT, from_directory=TESTAKTEN_DIR / slug)
    einzel_url = case_asset_url(slug, "-einzelpdfs", root=REPO_ROOT, from_directory=TESTAKTEN_DIR / slug)
    einzel_row = (
        f"\n| Einzel-PDF-ZIP (jede Unterlage als eigene PDF) | ZIP | [testakte-{slug}-einzelpdfs.zip]({einzel_url}) |"
        if has_einzelpdf
        else ""
    )
    einzel_intro = (
        " Das Einzel-PDF-ZIP liefert jede Unterlage als separate, sauber gerenderte PDF unmittelbar auf der ZIP-Wurzelebene."
        if has_einzelpdf
        else ""
    )
    if pdf_rel is not None:
        rows = (
            f"| Gesamt-PDF (alles in einer Datei) | PDF | [`{pdf_rel}`]({pdf_rel}) |\n"
            f"| Akten-ZIP (alle Einzeldateien) | ZIP | [testakte-{slug}.zip]({zip_url}) |"
            f"{einzel_row}"
        )
        formats = "drei" if has_einzelpdf else "zwei"
        intro = (
            f"Dieses Aktenpaket gibt es in {formats} Formaten. Das Gesamt-PDF eignet sich zum Lesen und Ausdrucken. Das Akten-ZIP enthält die nativen Originaldateien wie DOCX, Tabellen, E-Mails, Fotos und PDFs. Es enthält kein Markdown; sämtliche Dateien liegen ohne Unterordner unmittelbar auf der ZIP-Wurzelebene."
            + einzel_intro
        )
        if source_zip_includes_gesamt_pdf(TESTAKTEN_DIR / slug):
            trailer = "Die ZIP-Links führen zur veröffentlichten Aktenfassung. Das Gesamt-PDF ist auch im Akten-ZIP enthalten; für eine einheitliche Arbeitsfassung genügt deshalb dieses Archiv. Die Fallseite verlinkt die einzelnen Unterlagen."
        else:
            trailer = "Die ZIP-Links führen zur veröffentlichten Aktenfassung. Das Originalformat-ZIP enthält ausschließlich die nativen Aktenstücke und README.txt; das Gesamt-PDF und eine Lösung sind darin nicht enthalten. Die Fallseite verlinkt die einzelnen Unterlagen."
    else:
        rows = (
            f"| Akten-ZIP (alle Einzeldateien) | ZIP | [testakte-{slug}.zip]({zip_url}) |"
            f"{einzel_row}"
        )
        intro = (
            "Dieses Aktenpaket gibt es als Akten-ZIP zum Direkt-Download. Es enthält die nativen Originaldateien wie DOCX, Tabellen, E-Mails, Fotos und PDFs, aber kein Markdown. Sämtliche Dateien liegen ohne Unterordner unmittelbar auf der ZIP-Wurzelebene."
            + einzel_intro
        )
        trailer = "Die ZIP-Links führen zur veröffentlichten Aktenfassung."
    english = "English: The original-format ZIP contains the working files directly at archive root, without subfolders or Markdown."
    if preserves_directories(Path(slug)):
        formats = 'drei' if pdf_rel is not None and has_einzelpdf else 'zwei'
        intro = (f'Diese Projektakte gibt es in {formats} Formaten. Das Originalformat-ZIP erhält die vollständige '
                 'Unterordnerstruktur nach Leistungsphasen und Arbeitsbereichen. Es enthält bearbeitbare Word- und '
                 'Excel-Dateien, E-Mails mit Anlagen sowie die übrigen Originalbelege; Markdown wird nicht mitgeliefert.')
        if pdf_rel is not None:
            intro += ' Das Gesamt-PDF führt die Unterlagen mit einem Dokumentenregister und navigierbaren Lesezeichen zusammen.'
        if has_einzelpdf:
            intro += ' Im Einzel-PDF-ZIP bleibt dieselbe Ordnerstruktur erhalten; jede Originalunterlage liegt als eigene A4-Lesefassung vor.'
        english = ('English: This project-file edition preserves its subfolders in both ZIP formats. '
                   'The original-format ZIP contains editable working documents and supporting records, without Markdown.')
        if slug == 'compliance-hameln-schokolade-charge-k17':
            intro = ('Öffnen Sie im Originalformat-ZIP zuerst `Grundakte`. Dort liegt der Stand der Entdeckung '
                     'vom 6. November 2026, 09:25 Uhr. Die späteren Arbeitsstücke stehen in den Ordnern '
                     '`Interne_Untersuchung`, `Zeugenbefragungen` und `Massnahmen_und_Auswertung`. '
                     'Das Einzel-PDF-ZIP verwendet dieselbe Ordnerstruktur.')
            trailer = ('Die Gesamt-PDF mit Lesezeichen führt durch alle Phasen. Für die erste Bearbeitung '
                       'laden Sie nur die Grundakte aus einem der ZIPs.')
            english = ('English: Both ZIPs preserve the four case folders. For the first exercise, open only '
                       '`Grundakte`, which contains the intake records as of 09:25 on 6 November 2026.')
        if slug == 'fintech-darlehen-vertragsuebernahme-bremen':
            intro = ('Die Verfahrensakte gibt es in drei Formaten. Beide ZIPs erhalten die getrennten Ordner '
                     'für Eingang, Klageerwiderung und Korrespondenz. Das Originalformat-ZIP enthält PDF, Word, '
                     'E-Mail, Text und CSV, aber kein Markdown. Das Einzel-PDF-ZIP enthält jede Unterlage als '
                     'eigenes PDF. Das Gesamt-PDF enthält auch die Klageerwiderung; sein Register und seine '
                     'Lesezeichen führen zu den getrennten Arbeitsbereichen.')
        if slug == 'forderungsmanagement-baeckerei-behaeltertausch-hamburg':
            intro = ('Öffnen Sie zuerst `Grundakte` mit den Geschäftsunterlagen bis zum 6. November 2026. '
                     'Die zugestellte Klage und die gerichtlichen Unterlagen stehen getrennt in '
                     '`01_Gerichtseingang_2026-11-06`. Öffnen Sie '
                     '`02_Nachlieferung_2026-11-12_und_13` erst für den zweiten Bearbeitungsstand. '
                     'Beide ZIPs erhalten diese Ordner; das Originalformat-ZIP enthält die nativen Dateien.')
            trailer = ('Die Lesezeichen im Gesamt-PDF führen zu allen Aktenstücken. '
                       'Das Originalformat-ZIP enthält weder Gesamt-PDF noch Musterlösung. '
                       'Die ZIP-Links führen zur veröffentlichten Aktenfassung.')
            english = ('English: Start with `Grundakte`, then open the court-intake folder. '
                       'Keep the later delivery separate until the second review. Both ZIPs preserve '
                       'these folders; the combined PDF provides bookmarks for the complete file.')
        if slug in {
            'bav-strategie-konzern-meissner-rheinwerk-ag',
            'bav-carve-out-rheinbogen-automation',
            'bav-rentnergesellschaft-rheinhafen-logistik',
            'bav-pensionskasse-niederrhein-verbund',
        }:
            intro = ('Beginnen Sie im Originalformat-ZIP mit `Grundakte`. Dort liegen die beim ersten '
                     'Auftrag vorhandenen Verträge, Korrespondenzen und Rohdaten. Öffnen Sie `Fortsetzung` '
                     'erst im zweiten Durchgang: Die nachgereichten Belege können die erste Einschätzung '
                     'verändern. Beide ZIPs erhalten diese Ordner. Das Originalformat-ZIP enthält '
                     'bearbeitbare Dokumente; das Einzel-PDF-ZIP bietet die Lesefassungen.')
            trailer = ('Die Gesamt-PDF führt mit Lesezeichen durch beide Bearbeitungsstände. '
                       'Sie und eine Musterlösung sind im Originalformat-ZIP nicht enthalten.')
            english = ('English: Start with `Grundakte` and open `Fortsetzung` only for the second review. '
                       'Both ZIPs preserve these folders. The original-format ZIP includes editable '
                       'source records, without a model answer or combined PDF.')
    if slug in selection()["central"]:
        intro = ("Entpacken Sie das Akten-ZIP und laden Sie für den ersten Arbeitsauftrag nur den Ordner "
                 "`Grundakte`. Dort stehen die ausgewählten Eingangsunterlagen und Belege. Falls ein "
                 "Rechtsbehelf vorzubereiten ist, kann der zugrunde liegende Ausgangsbescheid dazugehören. "
                 "Die weiteren Aktenstücke liegen außerhalb der Grundakte. Die vollständige Lesefassung "
                 "ist separat abrufbar.")
        if has_einzelpdf:
            intro += " Das Einzel-PDF-ZIP dient der Durchsicht der vollständigen Akte."
        trailer = ("Die ZIP-Links führen zu den veröffentlichten Aktenfassungen. Die Gesamt-PDF steht "
                   "für die Nachbesprechung getrennt bereit.")
        english = ("English: Start with the `Grundakte` folder in the original-format ZIP. It contains "
                   "the selected intake records. Later procedural documents are outside that folder.")
    if slug == "scheidungsdrama":
        intro = ("Öffnen Sie zuerst `Grundakte`. Verwenden Sie `Nachlieferung` für die Bankantwort "
                 "und `Mandatsnachreichung` für die Unterlagen zur Mandatsübernahme. "
                 "Beide ZIPs behalten diese Ordnerstruktur.")
        trailer = ("Die drei Fassungen enthalten die Mandatsnachreichung mit den Belegen von Hanna "
                   "und der Gerichtspost. Die Eingangspost der Erstbearbeitung ist separat verfügbar.")
        english = ("English: Start with `Grundakte`, then open the bank response in `Nachlieferung` "
                   "and the records in `Mandatsnachreichung`.")
    if slug == 'inkasso-zahlungsklage-modefuchs':
        intro = ('Beginnen Sie im Originalformat-ZIP mit `Grundakte`. Welche Forderung gibt ModeFuchs '
                 'am 8. Juni an die InkassoZentrale ab? Vergleichen Sie Übergabeblatt, Abtretung und '
                 'erste Zahlungsaufforderung. Verfolgen Sie die 698 Euro anschließend anhand der '
                 'Bankbelege und der Buchungsabstimmung. Für die Prozessarbeit liegen die Word-Entwürfe '
                 'von Klage und Klageerwiderung sowie das Excel-Forderungskonto außerhalb der Grundakte.')
        trailer = ('Das Arbeits-ZIP mit Eingangspost enthält auch das spätere Kontenblatt. '
                   'Die separate Gesamt-PDF zeigt den Aktenstand vor diesem Nachtrag.')
        english = ('Start with the `Grundakte` folder in the original-format ZIP. Use the handover sheet, '
                   'assignment and first collection letter to establish what the retailer transferred. '
                   'Trace the EUR 698 payment through the bank records and reconciliation. '
                   'The editable statement of claim, defence and claim ledger are outside this folder.')
    if slug == 'bauunternehmer-einkauf-brandschutztueren-krimpfort':
        intro = ('Öffnen Sie im Originalformat-ZIP zuerst `Grundakte`. Unter `00_LV_Entstehung` liegen '
                 'Planung, Markterkundung und LV-Freigabe. In der Grundakte finden Sie außerdem das gemeinsame '
                 'LV und die vier ersten Angebote mit GAEB-Dateien. Spätere Rückfragen, Nachträge und '
                 'Verhandlungsunterlagen folgen außerhalb der Grundakte.')
        trailer = ('Das Einzel-PDF-ZIP enthält die Lesefassungen der einzelnen Dokumente. '
                   'Die Lesezeichen im Gesamt-PDF führen zu den Aktenstücken.')
        english = ('English: The original-format ZIP starts with the initial records under `Grundakte`. '
                   'They include planning, market research, the final bill of quantities and the first four bids. '
                   'Later correspondence is available outside that folder.')
    if pdf_rel is not None:
        if source_zip_includes_gesamt_pdf(TESTAKTEN_DIR / slug):
            english += " Choose the combined PDF for reading; it is also included in that ZIP."
        else:
            english += " Choose the combined PDF for reading; it is deliberately excluded from the original-format ZIP."
    if has_einzelpdf:
        english += " Choose the individual-PDF ZIP to review each document separately."
    if slug not in selection()["central"]:
        english += " These are practice documents, not an installable plugin. ZIP links point to the published case files."
    if slug == 'autohaus-boeblingen':
        intro = ('Öffnen Sie im Akten-ZIP zuerst den Ordner `Grundakte`. Geben Sie die weiteren '
                 'Ordner erst für den nächsten Arbeitsauftrag hinzu. Das Einzel-PDF-ZIP bewahrt '
                 'dieselben Aktenstände und enthält jede Unterlage als eigene PDF.')
        trailer = ('Im Gesamt-PDF führen Lesezeichen zu den Aktenständen und einzelnen Belegen. '
                   'Die ZIPs enthalten nur die Arbeitsunterlagen und den Herkunftshinweis.')
        english = ('English: Begin with the initial records in `Grundakte`. Both ZIP editions retain '
                   'the separate stages. The combined PDF includes bookmarks for individual documents.')
    if slug == 'neuralis-medtech-erlangen-gestaltungsakte':
        download_dir = "../../docs/downloads/neuralis"
        inventory = json.loads((REPO_ROOT / "docs/downloads/neuralis/bestand.json").read_text(encoding="utf-8"))
        case = inventory["akten"][slug]
        core_count = len(case["dokumente"])
        full = case["fachausgabe"]
        intro = ('Öffnen Sie zuerst die `Grundakte`. Prüfen Sie an Satzung, Beiratsordnung und Anstellungsvertrag, '
                 'welche Weisungen Vogt mit seinen 32 Prozent verhindern kann. In den Folgeordnern liegen '
                 'die Bescheide, die Vertrags- und Klageentwürfe und die später nachgereichten Registerakten.')
        core_rows = []
        if pdf_rel is not None:
            core_rows.append(f"| Gesamt-PDF der Kernakte | PDF | [{core_count} Belege mit Lesezeichen auf {case['seiten']} Seiten]({pdf_rel}) |")
        core_rows.append(f"| Akten-ZIP der Kernakte | ZIP | [{core_count} Originalunterlagen nach Aktenstand]({zip_url}) |")
        if has_einzelpdf:
            core_rows.append(f"| Einzel-PDF-ZIP der Kernakte | ZIP | [{core_count} Einzel-PDFs in denselben Ordnern]({einzel_url}) |")
        rows = "\n".join(core_rows)
        trailer = (f"Die Vollakte ergänzt die Eingangspost und eine Arbeitskopie des Lohnjournals. "
                   f"Ihr Druckpaket enthält eine Gesamtfassung mit {full['druckseiten']} Seiten und ein ZIP mit "
                   f"{full['aktenstuecke']} Einzel-PDFs. [Bestand und Prüfsummen]({download_dir}/bestand.json)")
        english = ('Start with the July 2023 records and the agreements in force at the time. '
                   'The subsequent folders contain the status decisions, editable contracts and court papers. '
                   'Read the material from the register archive last to see what each party knew at the time.')
    if slug == "betriebsvereinbarung-copilot-maschinenbau-kassel":
        intro = ("Beginnen Sie mit der `Grundakte`. Ziehen Sie die `Nachreichungen` für den weiteren "
                 "Verhandlungsverlauf heran. Im Originalformat-ZIP finden Sie außerdem die bearbeitbaren "
                 "Word- und Excel-Dateien im Ordner `Arbeitsvorlagen`.")
        trailer = ("Die Druckfassungen enthalten die Grundakte und die Nachreichungen. "
                   "Für eigene Entwürfe verwenden Sie die Vorlagen aus dem Originalformat-ZIP.")
        english = ("English: Start with the intake records in `Grundakte` and use `Nachreichungen` "
                   "for the later negotiations. The print files contain these two sets of records. "
                   "The original-format ZIP also includes editable Word and Excel templates in `Arbeitsvorlagen`.")
    if slug in KUENDIGUNG_ZENTRAL:
        intro = ("Öffnen Sie für das erste Mandantengespräch das Arbeits-ZIP mit Eingangspost. Unter "
                 "`Grundakte/00_Posteingang` stehen die ersten Nachrichten und Belege. Die Prozessunterlagen "
                 "in der Vollakte dienen der späteren Bearbeitung. Das kleinere Akten-ZIP enthält den "
                 "ursprünglichen Unterlagenbestand mit einem eigenen Ordner für die Grundakte.")
        trailer = "Das Druckpaket umfasst die vollständige Fallakte als Gesamt-PDF und als einzelne Lesefassungen."
        english = ("English: Start with the correspondence under `Grundakte/00_Posteingang` in the complete working file. "
                   "The smaller source ZIP contains the original records. The print bundle includes the complete case.")
        if slug.startswith("arbeitsrecht-muster-seewerk-"):
            url = f"{RAW_MAIN}/{KUENDIGUNG_PLUGIN_DOWNLOADS}/testakte-{slug}-anlagen-k1-k14.zip"
            rows += f"\n| Anlagen K1 bis K14 | ZIP | [Vierzehn geordnete Anlagen-PDFs]({url}) |"
    intake_row = central_row(slug)
    if intake_row:
        rows = intake_row + "\n" + rows
    templates = editable_template_rows(slug)
    if templates:
        rows = templates + "\n" + rows
        intro = ("Öffnen Sie für Ihren Entwurf die leere Arbeitsvorlage aus der Tabelle und speichern Sie "
                 "eine eigene Kopie. Entnehmen Sie die Angaben der Grundakte und tragen Sie sie "
                 "in die markierten Felder oder freien Tabellenzeilen ein.\n\n" + intro)
    return f"""{MARKER_BEGIN}
## Akte komplett herunterladen

[Testakten-Übersicht](../README.md) · [Repository-Start](../../README.md) · [Plugin-Katalog](../../README.md#was-ist-drin) · [Download-Index](../../ASSET_INDEX.md)

{intro}

{NOTICE_MARKDOWN}

| Was | Format | Quelle |
| --- | --- | --- |
{rows}

{trailer}

{english}

{MARKER_END}
"""


H1_RE = re.compile(r"^# .+$", re.MULTILINE)


def normalize_marker_spacing(text: str) -> str:
    return re.sub(
        r"(^# .+\n)\n+(?=" + re.escape(MARKER_BEGIN) + r")",
        r"\1\n",
        text,
        count=1,
        flags=re.MULTILINE,
    )


def inject(readme: Path, slug: str) -> str:
    from readme_decimal_headings import normalize_decimal_headings
    pdf = readme.parent / "gesamt-pdf" / f"{slug}_gesamt.pdf"
    if pdf.exists():
        pdf_rel = f"gesamt-pdf/{slug}_gesamt.pdf"
    else:
        pdf_rel = None
    has_einzelpdf = bool(expected_arcnames(readme.parent))
    new_section = section_block(slug, pdf_rel, has_einzelpdf)
    text = readme.read_text(encoding="utf-8")

    # Falls bereits eingefuegt: ersetzen
    pat = re.compile(
        re.escape(MARKER_BEGIN) + r".*?" + re.escape(MARKER_END) + r"\n?",
        re.DOTALL,
    )
    if pat.search(text):
        new_text = ensure_download_notices(
            normalize_marker_spacing(pat.sub(new_section, text, count=1)), case_readme=True
        )
        new_text = rewrite_case_asset_urls(normalize_decimal_headings(new_text), root=REPO_ROOT)
        if new_text == text:
            return "unchanged"
        readme.write_text(new_text, encoding="utf-8")
        return "updated"

    # Erstmaliges Einfuegen nach dem ersten H1
    m = H1_RE.search(text)
    if not m:
        # Kein H1 - oben einfuegen
        new_text = new_section + "\n" + text
    else:
        end = m.end()
        # Falls nach H1 noch eine Leerzeile, dahinter setzen
        rest = text[end:]
        # konsumiere genau eine Leerzeile, falls vorhanden
        if rest.startswith("\n\n"):
            insert_at = end + 2
        elif rest.startswith("\n"):
            insert_at = end + 1
        else:
            insert_at = end
        new_text = text[:insert_at] + "\n" + new_section + "\n" + text[insert_at:]
    new_text = normalize_decimal_headings(ensure_download_notices(normalize_marker_spacing(new_text), case_readme=True))
    new_text = rewrite_case_asset_urls(new_text, root=REPO_ROOT)
    readme.write_text(new_text, encoding="utf-8")
    return "inserted"


def main() -> int:
    if not TESTAKTEN_DIR.exists():
        print(f"Testakten-Verzeichnis nicht gefunden: {TESTAKTEN_DIR}", file=sys.stderr)
        return 1
    targets = set(sys.argv[1:])
    known = {sub.name for sub in TESTAKTEN_DIR.iterdir() if sub.is_dir()}
    unknown = sorted(targets - known)
    if unknown:
        print(f"Unbekannte Testakten: {unknown}", file=sys.stderr)
        return 1
    stats = {"inserted": 0, "updated": 0, "unchanged": 0, "skip": 0}
    for sub in sorted(TESTAKTEN_DIR.iterdir()):
        if not sub.is_dir():
            continue
        if targets and sub.name not in targets:
            continue
        if sub.name in SKIP_DIRS:
            stats["skip"] += 1
            continue
        readme = sub / "README.md"
        if not readme.exists():
            # Fallback: erstes 00_*.md oder aktenuebersicht*.md
            candidates = sorted(sub.glob("00_*.md")) + sorted(sub.glob("aktenuebersicht*.md"))
            if candidates:
                readme = candidates[0]
            else:
                print(f"  SKIP  {sub.name}: keine README.md / 00_*.md")
                stats["skip"] += 1
                continue
        result = inject(readme, sub.name)
        key = result.split()[0] if result.startswith("skip") else result
        if key not in stats:
            key = "skip"
        stats[key] += 1
        print(f"  {result.upper():<9} {sub.name}")
    print(
        f"\nFertig: {stats['inserted']} neu, {stats['updated']} aktualisiert, "
        f"{stats['unchanged']} unveraendert, {stats['skip']} uebersprungen"
    )
    if not targets:
        print(f"Downloadhinweise: {update_download_readmes(REPO_ROOT)} weitere READMEs aktualisiert")
    return 0


if __name__ == "__main__":
    sys.exit(main())
