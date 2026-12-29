#!/usr/bin/env python3
"""Offline-Prüfung von Gliederung, rechtlichen Abgrenzungen und Ausgaben."""
import hashlib
import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from pypdf import PdfReader

from akten_erhaltungsfassungen import (FORMATVORLAGEN, FORMATVORLAGEN_SHA256,
                                       geprueft, vor_formatvorlagen)
from werkstatt_edition import FORMAT_PIN, proof, restore_reviewed

ROOT = Path(__file__).resolve().parents[1]
PARADE = ROOT / "testakten/formatvorlagen-paradebeispiele"
TAG = "qualitaetsrunde-v445.36.23"


def headings(text):
    """Eingebettete Markdown-Beispiele beginnen eine eigene Nummernfolge."""
    counts = []
    code = None
    lines = text.splitlines()
    for pos, line in enumerate(lines):
        if line.startswith("```"):
            if code is None:
                code, counts = counts, []
            else:
                counts, code = code, None
            continue
        if not line.startswith("#"):
            continue
        level, title = line.split(" ", 1)
        if "§" in title or re.match(r"(?:Paragraf\s+\d+|[A-Z]\d*[.)]|[IVXL]+[.)])\s", title):
            raise ValueError(f"Unzulässige Gliederung in {line}")
        if (pos and lines[pos - 1].strip()) or (pos + 1 < len(lines) and lines[pos + 1].strip()):
            raise ValueError(f"Fehlender Abstand bei {line}")
        depth = len(level) - 1
        if depth:
            if len(counts) + 1 < depth:
                raise ValueError(f"Übersprungene Ebene bei {line}")
            counts = counts[:depth]
            if len(counts) < depth:
                counts.append(0)
            counts[-1] += 1
            label = ".".join(map(str, counts)) + ". "
            if not title.startswith(label) or not title[len(label):].strip():
                raise ValueError(f"Erwartet {label}bei {line}")
        yield title


class Formatvorlagen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_bytes())
        cls.sources = {p["name"]: ROOT / p["source"] for p in market["plugins"]}
        cls.templates = {f: name for name, directory in cls.sources.items()
                         for f in (directory / "assets/templates").rglob("*.md")}
        cls.examples = sorted(PARADE.glob("*/*.md"))

    def test_dezimal(self):
        for path in [*self.templates, *self.examples]:
            with self.subTest(path=path):
                text = path.read_text()
                self.assertGreaterEqual(len(list(headings(text))), 2)
                self.assertEqual(len(re.findall(r"^# ", text, re.M)), 1)
                self.assertNotRegex(text, r"(?m)^\s*(?:\([a-zA-Z]\)|[A-Z]\d*[.)]|[IVXL]+[.)])\s")
                self.assertNotRegex(text, r"\b(?:Bussgeld|Rechtstraeger|geprueft|Taetigkeit|Veroeffentlichung)\w*")

    def test_fehlerhafte_gliederungen(self):
        for bad in ("A. Antrag", "III. Antrag", "§ 1 Antrag", "1.1. Antrag", "2. Antrag"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                list(headings("# Titel\n\n## " + bad + "\n\nText."))

    def test_pakete_und_vorfassungen(self):
        scope = json.loads((ROOT / "scripts/data" / (TAG + "-scope.json")).read_bytes())
        files = proof(ROOT, FORMAT_PIN)["files"]
        self.assertEqual({p["name"] for p in scope["plugins"]}, {row["plugin"] for row in files.values()})
        for name, row in files.items():
            path = ROOT / name
            if "/assets/templates/" in name:
                self.assertEqual(self.templates[path], row["plugin"])
            current = path.read_bytes()
            self.assertNotEqual(restore_reviewed(name, current, row, row["plugin"]), current)
            with self.assertRaises(ValueError):
                restore_reviewed(name, current + b" ", row, row["plugin"])

    def test_kompasse(self):
        for name in ("common-law-kompass", "europarecht-kompass"):
            texts = [f.read_text() for f, owner in self.templates.items() if owner == name]
            self.assertGreaterEqual(len(texts), 14)
            for text in texts:
                self.assertIn("Fallprobe", text)
                self.assertGreaterEqual(len(re.findall(r"^\| ", text, re.M)), 5)
            corpus = "\n".join(texts)
            for term in (("Cavendish", "[2015] UKSC 67", "Sekundärpflicht", "legitimen")
                         if name == "common-law-kompass" else
                         ("CILFIT", "C-561/19", "Art. 51 Abs. 1 GRCh", "Åkerberg Fransson", "C-617/10")):
                self.assertIn(term, corpus)

    def test_rechtsfragen(self):
        rules = {
            "kuendigungsschutzklage-": ("§ 445 Abs. 1 ZPO", "befindet sich die Beklagte", "Annahmeverzug"),
            "aufhebungsvertrag-": ("§ 305b BGB", "§ 623 BGB", "Einkommensteuerveranlagung", "§ 34 EStG"),
            "glaeubigerantrag-": ("§ 14 Abs. 1 InsO", "glaubhaft", "§ 18 InsO", "nur einen Eigenantrag"),
            "befundherausgabe-": ("unentgeltlich", "§ 630g Abs. 1 Satz 4", "Art. 12 Abs. 5", "Art. 15 Abs. 3", "C-307/22"),
            "mietminderung-": ("Bruttowarmmiete", "VIII ZR 347/04", "XII ZR 225/03"),
            "eigenbedarfskuendigung-": ("§ 573 Abs. 2 Nr. 2", "Textform", "zwei Monate", "§ 574b", "§ 568 Abs. 2"),
            "grundstueckskaufvertrag-": ("§ 57 Abs. 2 BeurkG", "§ 22 GrEStG", "keine Fälligkeitsvoraussetzung", "fünf Prozentpunkte"),
            "einspruch-bussgeldbescheid-": ("Verwaltungsbehörde", "zwei Wochen nach Zustellung", "Niederschrift"),
        }
        for stem, terms in rules.items():
            path, = [f for f in self.examples if f.stem.startswith(stem)]
            text = path.read_text()
            for term in terms:
                self.assertIn(term, text, path)
            for excluded in ("Bruttokaltmiete", "VIII ZR 225/03", "§ 448 ZPO", "Änderung dieser Schriftformklausel"):
                self.assertNotIn(excluded, text, path)

    def test_ausgaben(self):
        self.assertEqual(len(self.examples), 23)
        self.assertEqual({f.with_suffix(".odt") for f in self.examples}, set(PARADE.glob("*/*.odt")))
        pdf = PdfReader(PARADE / "gesamt-pdf" / (PARADE.name + "_gesamt.pdf"))
        titles = [p.extract_text() for p in pdf.pages]
        entries = [i for i, t in enumerate(titles) if "OPENDOCUMENT-TEXTDATEI" in t]
        self.assertEqual(len(entries), len(self.examples))
        for md, start, end in zip(self.examples, entries, entries[1:] + [len(titles)], strict=True):
            with self.subTest(md=md.name):
                odt = md.with_suffix(".odt")
                self.assertIn(odt.name, "".join(titles[start].split()))
                with ZipFile(odt) as package:
                    self.assertIsNone(package.testzip())
                    xml = ElementTree.fromstring(package.read("content.xml"))
                actual = ["".join(el.itertext()).strip() for el in xml.iter() if el.tag.endswith("}h")]
                self.assertEqual(actual, list(headings(md.read_text())))
                content = "".join("".join(titles[start + 1:end]).split())
                for heading in actual:
                    self.assertIn("".join(heading.split()), content)

    def test_erhaltungsbestand(self):
        rows = geprueft(ROOT / FORMATVORLAGEN / "bestand.json", FORMATVORLAGEN_SHA256)["dateien"]
        self.assertEqual(len(rows), 59)
        for name, row in rows.items():
            current = (ROOT / name).read_bytes()
            old = vor_formatvorlagen(ROOT, name, current)
            self.assertEqual(hashlib.sha256(old).hexdigest(), row["vorher"])
            with self.assertRaises(ValueError):
                vor_formatvorlagen(ROOT, name, current + b"x")


if __name__ == "__main__":
    unittest.main()
