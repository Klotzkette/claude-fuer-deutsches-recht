#!/usr/bin/env python3
"""Regressionsprüfung der Vorlagen, der Suchbegriffe und der Downloadwege."""
from collections import Counter
import json
from pathlib import Path
import re
import runpy
import unittest
from zipfile import ZipFile

BUILDER = runpy.run_path(str(Path(__file__).with_name("build-formularsuche.py")))
BASE = BUILDER["BASE"]


class Formularsuche(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = BUILDER["render"]()
        start, end = BUILDER["MARKER"].split("[]")
        cls.rows = json.loads(cls.page.split(start)[1].split(end)[0])
        cls.by_name = {r["file"]: r for r in cls.rows}

    def test_bestand_und_kategorien(self):
        main = {p.with_suffix(".md").relative_to(BASE).as_posix() for p in BASE.glob("*/*/*.odt")}
        court = {p.relative_to(BASE).as_posix() for p in BASE.glob("vorlagen-gerichtsleitend/*/*.md")
                 if p.name != "README.md"}
        self.assertEqual(main | court, set(self.by_name))
        self.assertEqual(len(self.rows), len(self.by_name))
        counts = Counter(r["group"] for r in self.rows)
        self.assertEqual(counts["Gericht und Staatsanwaltschaft"], len(court))
        self.assertEqual(sum(counts[t] for t in BUILDER["SECTIONS"].values()), len(main))
        self.assertIn("Prozessvorlagen und Formulare",
                      [r["group"] for r in self.rows if r["file"].endswith("/kuendigungsschutzklage.md")])

    def test_suchbegriffe_und_ausschluss(self):
        def keywords(name):
            item, = (r for r in self.rows if r["file"].endswith("/" + name + ".md"))
            return item["keywords"].split()

        self.assertIn("pfub", keywords("pfaendungs-und-ueberweisungsbeschluss-konto"))
        self.assertIn("unfallformular", keywords("unfallaufnahmebogen-kanzlei"))
        self.assertNotIn("beratungshilfe", keywords("antrag-prozesskostenhilfe"))
        self.assertIn("pkh", keywords("antrag-prozesskostenhilfe"))

    def test_gesamtarchiv_und_suche_fuehren_zu_gleichen_dateien(self):
        with ZipFile(BASE / "dist/vorlagensammlung-recht-gesamt.zip") as archive:
            links = set(re.findall(r'href="([^"]+)"', archive.read("index.html").decode()))
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual({e["datei"] for e in manifest["eintraege"]}, set(self.by_name))
            for path, row in self.by_name.items():
                with self.subTest(path=path):
                    self.assertIn(path, links)
                    self.assertIn(row["notes"], links)
                    odt = path.removesuffix(".md") + ".odt"
                    self.assertEqual(odt in links, (BASE / odt).exists())

    def test_ausgabe_ist_auf_pages_und_im_katalog_erreichbar(self):
        root = BUILDER["ROOT"]
        route = "https://klotzkette.github.io/claude-fuer-deutsches-recht/formulare.html"
        for name in ("README.md", "ASSET_INDEX.md", "testakten/README.md",
                     BASE / "README.md", BASE / "DOWNLOADS.md"):
            self.assertIn(route, (root / name).read_text(encoding="utf-8"))
        self.assertIn("build-formularsuche.py --output _site/formulare.html",
                      (root / ".github/workflows/pages.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
