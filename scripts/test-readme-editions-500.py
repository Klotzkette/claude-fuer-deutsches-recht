"""Prüft die Pfadbindung und die Rückführung der dokumentierten README-Änderungen."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from akten_erhaltungsfassungen import vor_formularsuche
from insolvenzpraxis_paket import vor_scheme_ausgabe
from werkstatt_edition import followup_rows, restore_reviewed
from readme_editions_500 import FACHSTAND_22, REGISTER, before_fachstand_22, before_platform500, rows

ROOT = Path(__file__).resolve().parents[1]


class ReadmeEditionTests(unittest.TestCase):
    def test_every_registered_current_file_restores_exact_predecessor(self):
        for name, row in rows(ROOT).items():
            with self.subTest(name=name):
                current = vor_formularsuche(ROOT, name, (ROOT / name).read_bytes())
                current = vor_scheme_ausgabe(name, current)
                current = before_fachstand_22(ROOT, name, current)
                later = followup_rows(ROOT).get(name)
                if later:
                    current = restore_reviewed(name, current, later, later["plugin"])
                self.assertEqual(hashlib.sha256(current).hexdigest(), row["after_sha256"])
                prior = before_platform500(ROOT, name, current)
                self.assertNotEqual(prior, current)
                self.assertEqual(hashlib.sha256(prior).hexdigest(), row["before_sha256"])
                self.assertEqual(before_platform500(ROOT, name, prior), prior)

    def test_fachstand_22_nur_fuer_belegte_downloadwechsel(self):
        for name, digest in FACHSTAND_22.items():
            current = (ROOT / name).read_bytes()
            self.assertEqual(hashlib.sha256(current).hexdigest(), digest)
            self.assertEqual(before_platform500(ROOT, name, current),
                             before_platform500(ROOT, name, before_fachstand_22(ROOT, name, current)))
            for path, data in ((name, current + b"x"), ("anderes/README.md", current)):
                self.assertEqual(before_fachstand_22(ROOT, path, data), data)

    def test_substitute_content_and_unrelated_paths_are_never_restored(self):
        name = "testakten/bau-rundum-abschlagsrechnung-lemgo/README.md"
        data = (ROOT / name).read_bytes()
        substituted = data.replace(b"--new-only", b"--dry-test")
        self.assertNotEqual(data, substituted)
        self.assertEqual(before_platform500(ROOT, name, substituted), substituted)
        another = "testakten/bau-rundum-angebotspruefung-goslar/README.md"
        self.assertEqual(before_platform500(ROOT, another, data), data)
        self.assertEqual(before_platform500(ROOT, "anderes/README.md", data), data)

    def test_corrupted_register_fails_validation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            name = "testakten/bau-rundum-abschlagsrechnung-lemgo/README.md"
            data = (ROOT / name).read_bytes()
            self.assertEqual(before_platform500(root, name, data), data)
            path = root / REGISTER
            path.parent.mkdir(parents=True)
            path.write_bytes((ROOT / REGISTER).read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "Prüfsumme"):
                before_platform500(root, name, data)


if __name__ == "__main__":
    unittest.main()
