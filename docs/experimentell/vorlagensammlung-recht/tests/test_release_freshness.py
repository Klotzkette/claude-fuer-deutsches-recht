from __future__ import annotations

import hashlib
import importlib
import io
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
release = importlib.import_module("build-release-assets")


class ReleaseFreshnessTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.ausgabe = self.repo / "pakete"
        self.paket = self.ausgabe / "vorlagensammlung-recht-odt.zip"
        self.summen = self.ausgabe / "SHA256SUMS.txt"
        self.vorlage = self.repo / "arbeitsrecht" / "antrag"
        self.vorlage.mkdir(parents=True)
        for name in release.WURZELDOKUMENTE:
            (self.repo / name).write_bytes(b"## v1.0.0\n")
        for name in ("README.md", "antrag.md", "antrag.odt"):
            (self.vorlage / name).write_bytes(b"# Antrag\n")
        sonder = self.repo / "vorlagen-gerichtsleitend"
        sonder.mkdir()
        (sonder / "INDEX.md").write_bytes(b"# Verzeichnis\n")
        self.ausfuehren()

    def ausfuehren(self, *argumente: str, fehler: str | None = None) -> None:
        ausgabe = io.StringIO()
        with (
            patch.object(release, "REPO", self.repo),
            patch.object(release, "hauptvorlagen", return_value=[self.vorlage]),
            patch.object(sys, "argv", ["build-release-assets.py", "--output-dir", "pakete", *argumente]),
            redirect_stdout(ausgabe),
            redirect_stderr(ausgabe),
        ):
            status = release.main()
        self.assertEqual(0 if fehler is None else 1, status, ausgabe.getvalue())
        if fehler is not None:
            self.assertIn(fehler, ausgabe.getvalue())

    def neu_packen(self, aenderung: str | None = None) -> None:
        alt = hashlib.sha256(self.paket.read_bytes()).hexdigest()
        with zipfile.ZipFile(self.paket) as archiv:
            inhalte = {name: archiv.read(name) for name in archiv.namelist()}
        if aenderung:
            inhalte[aenderung] = b"alt"
        with zipfile.ZipFile(self.paket, "w", compression=zipfile.ZIP_STORED) as archiv:
            for name, inhalt in inhalte.items():
                archiv.writestr(name, inhalt)
        neu = hashlib.sha256(self.paket.read_bytes()).hexdigest()
        self.summen.write_bytes(self.summen.read_bytes().replace(alt.encode(), neu.encode()))

    def test_check_akzeptiert_andere_kompression_und_ignoriert_ci_lauf(self) -> None:
        (self.repo / "runs").mkdir()
        (self.repo / "runs/ci.json").write_bytes(b"{}")
        self.neu_packen()
        vorher = self.paket.read_bytes()
        self.ausfuehren("--check")
        self.assertEqual(vorher, self.paket.read_bytes())

    def test_check_erkennt_geaenderte_quellen_ohne_neubau(self) -> None:
        for name in ("README.md", "antrag.odt", "antrag.md"):
            with self.subTest(name=name):
                quelle = self.vorlage / name
                quelle.write_bytes(b"# Antrag!\n")
                self.ausfuehren("--check", fehler=name)
                quelle.write_bytes(b"# Antrag\n")
        self.ausfuehren("--check")

    def test_check_erkennt_falsche_inhalte_trotz_passender_pruefsumme(self) -> None:
        for name in ("manifest.json", "index.html", "fremd.md"):
            with self.subTest(name=name):
                self.neu_packen(name)
                self.ausfuehren("--check", fehler=name)
                self.ausfuehren()

    def test_check_verwirft_falsche_pruefsummen_und_fehlende_pakete(self) -> None:
        self.summen.write_bytes(b"falsch\n")
        self.ausfuehren("--check", fehler="SHA256SUMS.txt")
        self.paket.unlink()
        self.ausfuehren("--check", fehler=self.paket.name)
        self.assertFalse(self.paket.exists())
