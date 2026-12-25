#!/usr/bin/env python3
"""Prüft die vier Fachpakete vor und nach der Umschaltung ihrer öffentlichen Routen."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from activate_quality_release import BUILDER, FACHSTAND_TAG, ROOT, metadata_changes
from package_edition import EDITION
from release_routing import RELEASE_BASE, catalog_plugin_asset_url


MEMBERS = {
    "arbeitsrecht": ("mindestlohn-arbeitszeit-erfassung/FACHINHALT.md",),
    "fachanwalt-arbeitsrecht": ("ar-leiharbeit-equal-pay-spezial/FACHINHALT.md",),
    "steuerrecht-anwalt-und-berater": (
        "drv-sozialversicherungspruefung/FACHINHALT.md",
        "lohnabrechnung-und-arbeitgeberpflichten/references/meldung-02.md",
    ),
    "fachanwalt-vergaberecht": (
        "losbildung-mittelstandsfoerderung/FACHINHALT.md",
        "fachanwalt-vergaberecht-losbildung-mittelstandsfoerderung/FACHINHALT.md",
        "ruegeschriftsatz-erstellen/FACHINHALT.md",
        "vergabekammer-sachverhalt-abstellungsantraege/FACHINHALT.md",
        "vergaberechtliche-pruefung-anwaltlich-vollpruefung/FACHINHALT.md",
    ),
}


class FachstandRelease(unittest.TestCase):
    def test_paketinhalte_und_aktivierung(self):
        scope = json.loads((ROOT / f"scripts/data/{FACHSTAND_TAG}-scope.json").read_bytes())
        manifests = ".claude-plugin/plugin.json"
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp) / "pakete"
            report = BUILDER.build(dist, scope, ROOT)
            self.assertEqual(report, BUILDER.validate_assets(dist, scope, ROOT))
            self.assertEqual({p.name for p in dist.iterdir()},
                             {name + ".zip" for name in MEMBERS} | {BUILDER.CHECKSUMS, BUILDER.REPORT})
            updates = metadata_changes(ROOT, scope, report)
            market_file = ROOT / ".claude-plugin/marketplace.json"
            original = json.loads(market_file.read_bytes())
            market = json.loads(updates[market_file])
            successors = json.loads(updates[ROOT / f"scripts/data/{EDITION}.json"])["nachfolger"]
            entries = {item["name"]: item for item in original["plugins"]}
            for name, members in MEMBERS.items():
                asset = name + ".zip"
                url = f"{RELEASE_BASE}/download/{FACHSTAND_TAG}/{asset}"
                with self.subTest(plugin=name), ZipFile(dist / asset) as package:
                    self.assertIn(url, package.read("README.md").decode())
                    self.assertEqual(package.read(manifests), updates[ROOT / name / manifests])
                    self.assertEqual(json.loads(package.read(manifests))["version"], scope["version"])
                    for member in members:
                        key = "skills/" + member
                        self.assertEqual(package.read(key), (ROOT / name / key).read_bytes())
                    self.assertEqual(successors[asset]["tag"], FACHSTAND_TAG)
                    if entries[name]["version"] == scope["version"]:
                        self.assertEqual(catalog_plugin_asset_url(name, market["version"]), url)
                        for path in ("SKILLS.md", "ASSET_INDEX.md", f"skills-index/{name}.md"):
                            self.assertIn(url, (ROOT / path).read_text(encoding="utf-8"))
                    entries[name]["version"] = scope["version"]
            self.assertEqual(market, original)
            broken = deepcopy(report)
            broken["plugins"]["arbeitsrecht"]["archives"]["arbeitsrecht.zip"][manifests] = "0" * 64
            with self.assertRaisesRegex(ValueError, "Manifest"):
                metadata_changes(ROOT, scope, broken)


if __name__ == "__main__":
    unittest.main()
