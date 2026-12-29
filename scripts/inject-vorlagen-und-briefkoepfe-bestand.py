#!/usr/bin/env python3
"""Ergänzt bearbeitbare Kopien aus der Formatvorlagensammlung und eindeutige Briefköpfe."""

from __future__ import annotations

import hashlib
import io
import json
import re
from email import policy
from email.parser import BytesParser
from functools import lru_cache
from importlib import import_module
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from docx import Document

from familienkurs_akten import ORIGINALKOPIEN
from testakte_briefkopf import Absender, apply_briefkopf, detect_absender, detect_aktenzeichen
from testakte_grundakte import selection

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
CASES = REPO / "testakten"
PARADE = CASES / "formatvorlagen-paradebeispiele"

# Die 23 Paradebeispiele sind als ODT veröffentlicht. Ausschließlich passende
# Sachgebiete erhalten Kopien, kein fachfremdes Standardformular für den Rest.
ROUTING = {
    r"^(sozialrecht-|pflegerecht-|renten|schwerbehindert|longcovid-|unfallversicherung-|berufskrankheit-|krankenkassenrecht-)":
        ("widerspruch-sozialleistungsbescheid-paragraf-78-sgg",),
    r"^(arbeitsrecht-.*(kuendig|abmahnung)|kuendigungsschutz|arbeitsrecht-verdacht)":
        ("kuendigungsschutzklage-paragraf-4-kschg", "aufhebungsvertrag-arbeitsverhaeltnis"),
    r"^(familienrecht-.*zugewinn|zugewinnausgleich-|scheidungsdrama)": ("scheidungsantrag-paragraf-133-famfg",),
    r"^(erbrecht-|erbstreit-)": ("erbscheinantrag-paragraf-2353-bgb",),
    r"^miet.*(mangel|maengel|minderung|schimmel)": ("mietminderung-anzeige-paragraf-536-bgb",),
    r"^miet.*eigenbedarf": ("eigenbedarfskuendigung-paragraf-573-bgb",),
    r"^(medizinrecht-|arzthaftung-|behandlungsfehler-)": ("befundherausgabe-paragraf-630g-bgb",),
    r"^(steuerrecht-|steuerbescheid-)": ("einspruch-steuerbescheid-paragraf-347-ao",),
    r"^(strafrecht-|wirtschaftsstrafrecht-)": ("akteneinsichtsantrag-paragraf-147-stpo",),
    r"^(bussgeld-|verkehrsrecht-.*(geschwindigkeit|bussgeld))": ("einspruch-bussgeldbescheid-paragraf-67-owig",),
    r"^agb-": ("agb-pruefraster-klauselrisiko-paragraf-307-bgb",),
    r"^(insolvenz.*glaeubigerantrag|glaeubigerantrag-)": ("glaeubigerantrag-paragraf-14-inso",),
    r"^datenschutz.*(folgenabschaetzung|dsfa)": ("datenschutz-folgenabschaetzung-art-35-dsgvo",),
}


def pinned_paths() -> set[str]:
    quality = REPO / "quality"
    pinned = set(json.loads((SCRIPTS / "testakte-context-review.json").read_text()))
    for manifest in [quality / "seewerk-quellenauszuege.json", *quality.glob("testakten-*.json")]:
        pinned.update(json.loads(manifest.read_text())["documents"])
    for slug, mapping in ORIGINALKOPIEN.items():
        pinned.update(f"testakten/{slug}/{p}" for p in (*mapping, *mapping.values()))
    review = import_module("validate-testakten-dokumentqualitaet")
    pinned.update("testakten/" + p for p in review.REVIEWED_INTERNAL_TEST_CONTEXT)
    # Manche Fachregister binden einen gesamten Fall, andere nur einzelne
    # Originale (teils ohne vollständigen Pfad). Beide Bindungen erhalten.
    for slug in json.loads((quality / "insolvenz-testakten/bestand.json").read_bytes()):
        pinned.update(f.relative_to(REPO).as_posix() for f in (CASES / slug).rglob("*.docx"))
    hashes = set()
    for manifest in quality.rglob("*.json"):
        hashes.update(re.findall(rb"[a-f0-9]{64}", manifest.read_bytes()))
    # Auch ein außerhalb der E-Mail abgelegtes Original eines MIME-Anhangs
    # muss bytegleich mit dem beim Mandat eingegangenen Dokument bleiben.
    for mail in CASES.rglob("*.eml"):
        if mail.is_symlink():
            continue
        for part in BytesParser(policy=policy.default).parsebytes(mail.read_bytes()).walk():
            if part.is_multipart() or not (part.get_filename() or part.get_content_disposition() == "attachment"):
                continue
            hashes.add(hashlib.sha256(part.get_payload(decode=True) or b"").hexdigest().encode())
    for path in CASES.rglob("*.docx"):
        if not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest().encode() in hashes:
            pinned.add(path.relative_to(REPO).as_posix())
    return pinned


@lru_cache
def working_copy(stem: str) -> bytes:
    """Normalisiert nur die Arbeitskopie. Der geprüfte ODT-Bestand bleibt unverändert."""
    source, = PARADE.glob(f"*/{stem}.odt")
    output = io.BytesIO()
    with ZipFile(source) as src, ZipFile(output, "w") as dst:
        for info in src.infolist():
            data = src.read(info)
            if info.filename in ("styles.xml", "content.xml"):
                text = data.decode()
                text = text.replace("§§", "Paragrafen").replace("§", "Paragraf")
                text = text.replace('fo:font-size="12pt"', 'fo:font-size="11pt"')
                data = text.encode()
            dst.writestr(info, data)
    return output.getvalue()


DOCUMENT_TITLE = re.compile(
    r"^(?:\w*(?:antrag|vertrag|schreiben|vermerk|notiz|notizen|analyse|katalog|leitlinie|vollmacht|"
    r"bescheid|screening|handbuch|auftrag|bericht|briefing)|Angebot|Rechnung|Fragment|Außen-Screening|"
    r"KI-Governance|Compliance-|Wandeldarlehen|Korrespondenz|Pitchdeck|\w+ \w+ und)\b", re.I
)


def unambiguous(sender: Absender) -> bool:
    """Keine Dokumenttitel, bloßen Gattungsnamen oder unvollständigen Personenangaben übernehmen."""
    name = sender.name
    if DOCUMENT_TITLE.search(name) or re.search(r"§|\b(?:fuer|Luebeck|Nuernberg|Moenchengladbach)\b|Praezision|RECHTSANWAELTE", name, re.I):
        return False
    if sender.typ == "gericht":
        return bool(re.fullmatch(r"(?:\w*gericht(?:shof)?|Staatsanwaltschaft) [\w.-]+", name, re.I))
    if sender.typ == "kanzlei":
        return not re.fullmatch(r"Rechtsanw(?:alt|ältin) \w+", name, re.I)
    if sender.typ == "behoerde":
        return bool(re.match(r"^(?:Landkreis |Landesamt für |Luftfahrt-Bundesamt|Senatsverwaltung für |"
                             r"Finanzamt [A-ZÄÖÜ][\w-]+$|(?:Märkisches )?Versorgungsamt\b|"
                             r"Deutsche Rentenversicherung |Jobcenter )", name))
    if sender.typ == "arztpraxis":
        return bool(re.search(r"(?:Praxis|Gemeinschaftspraxis) Dr\. |Klinik(?:um|verbund)? ", name))
    if sender.typ == "kasse":
        return bool(re.search(r" (?:VVaG|AG|GmbH|Versicherung|Betriebskrankenkasse|Krankenkasse|Pflegekasse)$", name))
    if sender.typ == "pflegeeinrichtung":
        return bool(re.match(r"(?:Pflegedienst|Pflegeheim|Seniorenzentrum|Seniorenstift) ", name))
    return True


def upgrade(path: Path) -> bool:
    # Vorhandene individuelle Briefköpfe und bereits aktualisierte Dokumente schützen.
    with ZipFile(path) as src:
        if "word/header2.xml" in src.namelist():
            return False
        text = " ".join(ElementTree.fromstring(src.read("word/document.xml")).itertext())
    doc = Document(path)
    section = doc.sections[0]
    if len(doc.sections) != 1 or section.different_first_page_header_footer:
        return False
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    # Auch Tabellen, Textfelder und unterbrochene Textläufe prüfen.
    if not paras or len(text.strip()) < 600 or re.search(
            r"§|Paragraph|Testakte|Übungsakte|Übungsfall|Musterlösung|Lösungsskizze|Platzhalter|\[\.\.\.\]",
            text, re.I):
        return False
    # Ein Empfänger, der Gegner im Rubrum oder ein im Verlauf genanntes
    # Unternehmen ist kein Absender. Nur die eigentliche Absenderzeile lesen.
    line = re.split(r"[\n|·]|\s+[–—]\s+", paras[0])[0].strip()
    if not line or re.match(r"^(An |An:|Anschrift|Betreff|Von:|\d|Urteil|Beschluss|Vertrag|Stellungnahme|Vermerk|Protokoll|Schreiben|Antrag|Klage|Entwurf|Bericht|Akten|Anzeige|Vorschau)", line, re.I):
        return False
    sender = detect_absender([line])
    if not sender or not line.casefold().startswith(sender.name.casefold()):
        return False
    if not unambiguous(sender):
        return False
    if section.header.tables or section.footer.tables or len(section.footer.paragraphs) != 1:
        return False
    header = [p.text.strip() for p in section.header.paragraphs if p.text.strip()]
    if header and (len(header) != 2 or header[0].casefold() != sender.name.casefold()):
        return False
    if section.footer.paragraphs[0].text and not section.footer.paragraphs[0].text.startswith(sender.name + "\tSeite"):
        return False
    az = detect_aktenzeichen(paras)
    if header:
        # Kontaktdaten aus der bisherigen zweiten Kopfzeile erhalten.
        extra = header[1].removesuffix(" · " + az)
        sender = Absender(name=sender.name, typ=sender.typ, zusatz=extra)
    apply_briefkopf(doc, sender, az)
    doc.save(path)
    return True


def main() -> None:
    pinned = pinned_paths()
    central = selection()["central"]
    copied = updated = 0
    for slug in sorted(central):
        case = CASES / slug
        if not case.is_dir() or case.is_symlink():
            raise ValueError(f"Unbekannte Akte {slug}")
        folder = case / "Arbeitsvorlagen"
        for pattern, forms in ROUTING.items():
            if not re.search(pattern, slug):
                continue
            if folder.is_symlink():
                raise ValueError(folder)
            folder.mkdir(exist_ok=True)
            for stem in forms:
                path = folder / (stem.replace("agb-pruefraster-", "agb-") + ".odt")
                if path.relative_to(REPO).as_posix() in pinned or path.exists():
                    continue
                path.write_bytes(working_copy(stem))
                copied += 1
        for path in sorted(case.rglob("*.docx")):
            if path.is_symlink() or path.relative_to(REPO).as_posix() in pinned:
                continue
            if {"Arbeitsvorlagen", "Vorlagen", "pruefmaterial-insolvenz"} & set(path.parts):
                continue
            updated += upgrade(path)
    print(f"Bestandsaufwertung: {copied} Vorlagenkopien, {updated} DOCX-Briefköpfe.")


if __name__ == "__main__":
    main()
