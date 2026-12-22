#!/usr/bin/env python3
"""Beide Installationswege müssen den geprüften Fachinhalt erreichen."""
from copy import deepcopy
import hashlib
import importlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from activate_quality_release import BUILDER, ROOT, SCHEME_TAG, archives, metadata_changes
from insolvenzpraxis_paket import PLUGIN, vor_scheme_ausgabe
from release_routing import RELEASE_BASE, catalog_plugin_asset_url, platform_plugin_asset_url


class SchemeRelease(unittest.TestCase):
    def test_katalog_verweist_auf_die_fachausgabe(self):
        url = catalog_plugin_asset_url(PLUGIN, "500.0.0")
        self.assertEqual(url, f"{RELEASE_BASE}/download/{SCHEME_TAG}/{PLUGIN}.zip")
        for path in ("SKILLS.md", "ASSET_INDEX.md", f"skills-index/{PLUGIN}.md"):
            with self.subTest(path=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertIn(url, text)
                self.assertNotIn(platform_plugin_asset_url(PLUGIN, "500.0.0"), text)

    def test_vorfassung_nur_fuer_belegte_pfade_und_inhalte(self):
        for suffix in ("README.md", ".claude-plugin/plugin.json"):
            name = f"{PLUGIN}/{suffix}"
            data = (ROOT / name).read_bytes()
            old = vor_scheme_ausgabe(name, data)
            self.assertNotEqual(data, old)
            self.assertEqual(vor_scheme_ausgabe(name, old), old)
            self.assertEqual(vor_scheme_ausgabe(f"anderes/{suffix}", data), data)
            self.assertEqual(vor_scheme_ausgabe(name, data + b"X"), data + b"X")

    def test_veroeffentlichte_fachbereichsausgabe_bleibt_reproduzierbar(self):
        history = importlib.import_module("build-insolvenz-fachpakete")
        for portable, digest in (
            (False, "038e2d622fab58d7edd2a4a52002ca049bc281743c9188d06638c6ebdd4d5c10"),
            (True, "8a78c814515c81c65ba0f1e978a46d54d62892eca787cfc4693f3212519ff45b"),
        ):
            with self.subTest(portable=portable):
                data = history.package(PLUGIN, ROOT, portable=portable)
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)

    def test_inhalt_und_aktivierung(self):
        scope = json.loads((ROOT / f"scripts/data/{SCHEME_TAG}-scope.json").read_bytes())
        plugin, = scope["plugins"]
        self.assertEqual(plugin["name"], PLUGIN)
        self.assertEqual(plugin["variants"], ["native", "portable"])
        self.assertEqual(plugin["prompts"], [])
        fachtext = "skills/scheme-of-arrangement/FACHINHALT.md"
        route = "skills/international-konzern-bearbeiten/SKILL.md"
        with tempfile.TemporaryDirectory() as temp:
            dist = Path(temp) / "pakete"
            report = BUILDER.build(dist, scope, ROOT)
            self.assertEqual(report, BUILDER.validate_assets(dist, scope, ROOT))
            for filename, prefix in archives(plugin).items():
                with self.subTest(filename=filename), ZipFile(dist / filename) as z:
                    self.assertIn(b"](../scheme-of-arrangement/FACHINHALT.md)", z.read(prefix + route))
                    self.assertEqual(z.read(prefix + fachtext), (ROOT / PLUGIN / fachtext).read_bytes())
                    manifest = json.loads(z.read(prefix + ".claude-plugin/plugin.json"))
                    self.assertEqual(manifest["version"], scope["version"])
                    readme = z.read(prefix + "README.md").decode()
                    self.assertIn(f"/download/{SCHEME_TAG}/{PLUGIN}.zip", readme)
                    self.assertNotIn(f"/download/{plugin['previous_release']['tag']}/{PLUGIN}.zip", readme)
            updates = metadata_changes(ROOT, scope, report)
            index = ROOT / "scripts/plugin-consolidations.json"
            expected = json.loads(index.read_bytes())
            row, = (r for r in expected["consolidations"] if r["canonical"] == PLUGIN)
            row["version"] = scope["version"]
            self.assertEqual(json.loads(updates[index]), expected)

            altered = deepcopy(report)
            portable = altered["plugins"][PLUGIN]["archives"][PLUGIN + "-portable.zip"]
            portable[PLUGIN + "/.claude-plugin/plugin.json"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "Manifest"):
                metadata_changes(ROOT, scope, altered)


if __name__ == "__main__":
    unittest.main()
