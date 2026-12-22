#!/usr/bin/env python3
"""Beide Installationswege müssen den geprüften Fachinhalt erreichen."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from activate_quality_release import BUILDER, ROOT, SCHEME_TAG, archives, metadata_changes
from insolvenzpraxis_paket import PLUGIN


class SchemeRelease(unittest.TestCase):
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
