"""Setzt den Kursleitfaden und paketiert die aktuellen installierbaren Familienrechts-Skills."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import sys
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from akteneingang.ausgabe import archive

PLUGIN = ROOT / "fachanwalt-familienrecht"
OUT = ROOT / "docs/downloads/familienrecht"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def inline(line):
    parts = []
    pos = 0
    for match in LINK.finditer(line):
        parts.append(escape(line[pos:match.start()]))
        label, dest = match.groups()
        if dest.startswith("https://"):
            visible = escape(label)
            if label == dest:
                parts.append("<br/>")
                visible = f'<font size="8.5">{visible}</font>'
            parts.append(f'<link href={quoteattr(dest)} color="#006764"><u>{visible}</u></link>')
        else:
            parts.append(f'<font color="#006764">{escape(label)}</font>')
        pos = match.end()
    parts.append(escape(line[pos:]))
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", "".join(parts))


def guide(output):
    styles = {name: ParagraphStyle(name, fontName=font, fontSize=size, leading=leading,
                                   spaceBefore=before, spaceAfter=after, textColor=color,
                                   keepWithNext=name in ("title", "section", "case"))
              for name, font, size, leading, before, after, color in (
                  ("title", "Helvetica-Bold", 26, 30, 1, 13, "#143D48"),
                  ("section", "Helvetica-Bold", 18, 22, 3, 12, "#143D48"),
                  ("case", "Helvetica-Bold", 13, 16, 10, 7, "#006764"),
                  ("body", "Times-Roman", 11.6, 15.2, 0, 7, "#24383C"),
                  ("prompt", "Helvetica", 10.5, 14.3, 4, 13, "#163F45"),
                  ("notice", "Times-Italic", 9.5, 12, 0, 4, "#506264"),
              )}
    style = styles["prompt"]
    style.leftIndent, style.rightIndent = 12, 12
    style.borderPadding, style.backColor = 8, colors.HexColor("#EAF4F1")
    story = []
    for line in (PLUGIN / "KURS.md").read_text(encoding="utf-8").splitlines():
        if not line or line == ">":
            continue
        if line == "<!-- Druckseite -->":
            story.append(PageBreak())
            continue
        kind = "body"
        for prefix, key in (("### ", "case"), ("## ", "section"), ("# ", "title"), ("> ", "prompt")):
            if line.startswith(prefix):
                kind, line = key, line[len(prefix):]
                break
        if line.startswith(("Diese Testakte", "This test case")):
            kind = "notice"
        story.append(Paragraph(inline(line.removeprefix("- ")), styles[kind]))

    def furniture(canvas, doc):
        width, height = A4
        canvas.setFillColor(colors.HexColor("#006764"))
        canvas.rect(0, height - 9, width, 9, stroke=0, fill=1)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(52, height - 43, "FAMILIENRECHT")
        canvas.setFont("Helvetica", 9)
        canvas.drawRightString(width - 52, height - 43, "Unterlagen für die Kursleitung")
        canvas.setStrokeColor(colors.HexColor("#ABBFBD"))
        canvas.line(52, 42, width - 52, 42)
        canvas.setFont("Helvetica", 8.5)
        canvas.drawString(52, 27, "Fallwerkstatt  /  Vorführprompts und Gegenproben")
        canvas.drawRightString(width - 52, 27, f"Seite {doc.page}")

    doc = SimpleDocTemplate(str(output), pagesize=A4, invariant=1, leftMargin=52, rightMargin=52,
                            topMargin=61, bottomMargin=54, title="Familienrecht mit KI unterrichten",
                            author="Familienrechtswerkstatt")
    doc.build(story, onFirstPage=furniture, onLaterPages=furniture)


def installer(output):
    spec = spec_from_file_location("skillrelease", SCRIPTS / "build-skill-quality-release.py")
    release = module_from_spec(spec)
    spec.loader.exec_module(release)
    files = release.source_files(ROOT, PLUGIN)
    files.pop("KURS.md", None)  # Die Kursmappe enthält die fallbezogene Navigation und alle Prompts.
    manifest = json.loads(files[".claude-plugin/plugin.json"].read_bytes())
    release.check_manifests(files, PLUGIN.name, manifest["version"])
    skills = release.verify_reachability(files)
    if len(skills) != 10:
        raise ValueError(f"Der Familienrechtskurs erwartet zehn aktive Skills, gefunden: {len(skills)}")
    payload = {name: path.read_bytes() for name, path in files.items()}
    payload["README.md"] = (
        "# Fachanwalt Familienrecht\n\n"
        "Für den Kurs kopieren Sie einen Fallprompt in einen leeren Chat. Die kurze Schilderung "
        "reicht für die erste Antwort. Über den Link im Prompt können Sie die Bestandsakte "
        "herunterladen und mit ausgewählten Belegen weiterarbeiten. Die Kursmappe enthält den "
        "Leitfaden, die kopierbaren Prompts und zwölf gestufte Übungsakten. Für ein eigenes Mandat "
        "wählen Sie den Hauptskill oder einen passenden Fachskill.\n\n"
        "[Hauptskill](skills/juristischer-argumentationskern/SKILL.md) · "
        "[Fachmodule und Arbeitswege](FACHMODULE.md)\n"
    ).encode()
    output.write_bytes(archive(payload))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ziel", type=Path, default=OUT)
    parser.add_argument("--nur", choices=["leitfaden", "plugin"])
    args = parser.parse_args()
    args.ziel.mkdir(parents=True, exist_ok=True)
    if args.nur != "plugin":
        guide(args.ziel / "Kursleitfaden.pdf")
    if args.nur != "leitfaden":
        installer(args.ziel / "fachanwalt-familienrecht.zip")
