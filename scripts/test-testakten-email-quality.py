#!/usr/bin/env python3
"""Regressionstests für portable EML-Aktenstücke."""

from __future__ import annotations

import importlib.util
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, A4, A5


SCRIPT = Path(__file__).resolve().parent / "validate-testakten-dokumentqualitaet.py"
SPEC = importlib.util.spec_from_file_location("testakten_dokumentqualitaet", SCRIPT)
assert SPEC and SPEC.loader
V = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = V
SPEC.loader.exec_module(V)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="eml-qualitaet-") as tmp:
        root = Path(tmp)
        kurs = root / "akten" / "unterhalt"
        quelle, kopie, fremd = (kurs / name for name in ("brief.csv", "Grundakte/brief.csv", "ungeplant.csv"))
        with patch.object(V, "ORIGINALKOPIEN", {kurs.name: {"Grundakte/brief.csv": "brief.csv"}}):
            require(not V.duplicate_errors(kurs, {"gleich": [quelle, kopie]}), "Belegte Kurskopie")
            require(bool(V.duplicate_errors(kurs, {"a": [quelle], "b": [kopie]})), "Abweichende Kopie")
            require(bool(V.duplicate_errors(kurs, {"a": [quelle]})), "Fehlende Kurskopie")
            require(bool(V.duplicate_errors(kurs, {"a": [kopie]})), "Fehlende Originalquelle")
            require(bool(V.duplicate_errors(kurs, {"a": [quelle, kopie, fremd]})), "Drittes Duplikat")
        for relative, (digest, phrases) in V.REVIEWED_INTERNAL_TEST_CONTEXT.items():
            source = V.TESTAKTEN / relative
            require(hashlib.sha256(source.read_bytes()).hexdigest() == digest,
                    "gelesener interner Testkontext muss unverändert sein")
            source_text = V.export_text(source)
            require(not V.export_meta_errors(source_text, source),
                    "konkreter Softwaretest ist keine Warnseite der juristischen Testakte")
            require(bool(V.export_meta_errors(source_text + " TODO", source)),
                    "interner Testkontext darf andere Metamarker nicht ausnehmen")
            clone = root / relative
            clone.parent.mkdir(parents=True, exist_ok=True)
            clone.write_bytes(source.read_bytes() + b"changed")
            with patch.object(V, "TESTAKTEN", root):
                require(bool(V.export_meta_errors(source_text, clone)),
                        "geändertes Dokument benötigt neue Prüfung")
            require(bool(V.export_meta_errors(source_text, root / "fremde-akte.pdf")),
                    "derselbe Marker in einer anderen Akte bleibt ein Befund")
        for name, row in V.reviewed_passages().items():
            source = V.REPO / name
            require(hashlib.sha256(source.read_bytes()).hexdigest() == row["sha256"],
                    f"Der geprüfte Fundort hat sich geändert: {name}")
            text = V.export_text(source)
            for check, phrases in row["checks"].items():
                require(all(text.count(phrase) == 1 for phrase in phrases),
                        f"Jeder geprüfte Wortlaut muss genau einmal vorkommen: {name}")
                doubled = text + "\n" + phrases[0]
                cleaned = V.without_reviewed_passages(source, doubled, check)
                require(cleaned.count(phrases[0]) == 1 and not any(p in cleaned for p in phrases[1:]),
                        "Nur die einzeln erfasste Fundstelle darf ausgeblendet werden")
                require(V.without_reviewed_passages(source, text, "anderes") == text,
                        "Fachlich belegter Wortlaut berührt andere Prüfungen nicht")
        probe = next(iter(V.reviewed_passages()))
        source = V.REPO / probe
        check = next(iter(V.reviewed_passages()[probe]["checks"]))
        clone = root / probe
        clone.parent.mkdir(parents=True, exist_ok=True)
        clone.write_bytes(source.read_bytes() + b"changed")
        sample = V.export_text(source)
        with patch.object(V, "REPO", root):
            require(V.without_reviewed_passages(clone, sample, check) == sample,
                    "Ein anderes Dokument am gleichen Pfad verlangt eine neue Belegprüfung")

        short_sources = json.loads((V.REPO / "quality/testakten-einzelbelege.json").read_text())["documents"]
        for name, row in short_sources.items():
            source = V.REPO / name
            require(V.reviewed_source_rule(source) == row,
                    f"Der Umfangsnachweis passt nicht zu den Originalbytes: {name}")
            require(len(V.export_text(source).strip()) >= row["min_chars"],
                    f"Bestätigte Mindestlänge unterschritten: {name}")
            if row["allow_without_umlaut"]:
                require(not V.language_prose_errors(V.export_text(source), source),
                        f"Englischer Rechnungsbeleg hat unerwartete Sprachfehler: {name}")
        sample_name = "testakten/insolvenzreife-keramikfabrik-cottbus/03_Korrespondenz/CB-DEB-06.eml"
        sample_source = V.REPO / sample_name
        require(not V.eml_quality_errors(sample_source), "Die vollständige kurze Abnahmeverweigerung ist lesbar")
        sample_clone = root / sample_name
        sample_clone.parent.mkdir(parents=True, exist_ok=True)
        sample_clone.write_bytes(sample_source.read_bytes() + b" ")
        with patch.object(V, "REPO", root):
            require(V.minimum_document_text(sample_clone, 200) == 200,
                    "Veränderte Quellen erhalten die reguläre Mindestlänge")

        isolated = root / "isoliert"
        isolated.mkdir()
        isolated_file = isolated / sample_name
        isolated_file.parent.mkdir(parents=True)
        isolated_file.write_bytes(sample_source.read_bytes())
        with patch.object(V, "REPO", isolated):
            require(not V.reviewed_source_documents() and not V.reviewed_passages(),
                    "Der fallisolierte Prüfstand erbt keine Ausnahmen aus dem Vollbestand")
            require(any("zu knapp" in err for err in V.eml_quality_errors(isolated_file)),
                    "Ohne Fachregister bleibt selbst der bekannte Kurzbeleg regulär zu kurz")
            require(bool(V.export_meta_errors("Testakte", isolated_file)),
                    "Ein fehlendes Register darf keine zusätzlichen Metahinweise freigeben")

        checkout = root / "checkout"
        checkout.mkdir()
        def git(*args):
            subprocess.run(["git", "-C", str(checkout), *args], check=True, capture_output=True)
        git("init", "--quiet")
        registry = checkout / "quality/testakten-gepruefte-fundstellen.json"
        registry.parent.mkdir()
        registry.write_text('{"schema_version":1,"documents":{}}')
        marketplace = checkout / ".claude-plugin/marketplace.json"
        marketplace.parent.mkdir()
        marketplace.write_text("{}")
        git("add", ".")
        git("-c", "user.name=Prüfung", "-c", "user.email=pruefung@repo.invalid", "commit", "-qm", "Bestand")
        git("sparse-checkout", "set", ".claude-plugin")
        require(not registry.exists() and not V.read_review_registry(checkout, registry.name)["documents"],
                "Ein von Git ausgelassenes Register erteilt keine Ausnahmen")
        git("sparse-checkout", "disable")
        registry.unlink()
        try:
            V.read_review_registry(checkout, registry.name)
        except FileNotFoundError:
            pass
        else:
            raise AssertionError("Ein verlorenes Register im Vollcheckout muss die Prüfung sperren")

        valid = root / "valid.eml"
        valid.write_text(
            "From: kanzlei@falkenried-recht.de\n"
            "To: mandant@postfach.de\n"
            "Date: Fri, 24 Jul 2026 10:15:00 +0200\n"
            "Subject: Rückfrage zur Übergabe\n"
            "Message-ID: <20260724101500@falkenried-recht.de>\n"
            "MIME-Version: 1.0\n"
            'Content-Type: text/plain; charset="utf-8"\n'
            "Content-Transfer-Encoding: 8bit\n\n"
            "Sehr geehrter Herr Müller,\n\n"
            "zum Vorgang FR-184/26 benötige ich noch die vollständige "
            "Übergabebestätigung vom 22. Juli 2026. Bitte übersenden Sie außerdem "
            "die zwei bei der Übergabe aufgenommenen Fotografien und teilen Sie "
            "mir mit, ob Frau Klein als Zeugin anwesend war. Die Unterlagen werden "
            "für den Schriftsatz benötigt, dessen Frist am 3. August 2026 endet.\n\n"
            "Mit freundlichen Grüßen\n"
            "Rechtsanwältin Anna Falkenried\n",
            encoding="utf-8",
        )
        require(not V.eml_quality_errors(valid), "valide UTF-8-E-Mail muss bestehen")

        too_short = root / "too-short.eml"
        too_short.write_text(
            valid.read_text(encoding="utf-8").replace(
                "zum Vorgang FR-184/26 benötige ich noch die vollständige "
                "Übergabebestätigung vom 22. Juli 2026. Bitte übersenden Sie außerdem "
                "die zwei bei der Übergabe aufgenommenen Fotografien und teilen Sie "
                "mir mit, ob Frau Klein als Zeugin anwesend war. Die Unterlagen werden "
                "für den Schriftsatz benötigt, dessen Frist am 3. August 2026 endet.\n\n"
                "Mit freundlichen Grüßen\n"
                "Rechtsanwältin Anna Falkenried\n",
                "Bitte senden Sie die Übergabebestätigung.\n",
            ),
            encoding="utf-8",
        )
        require(
            any("zu knapp" in error for error in V.eml_quality_errors(too_short)),
            "zu kurze E-Mail muss auffallen",
        )

        missing_charset = root / "missing-charset.eml"
        missing_charset.write_text(
            "From: kanzlei@falkenried-recht.de\n"
            "To: mandant@postfach.de\n"
            "Date: Fri, 24 Jul 2026 10:15:00 +0200\n"
            "Subject: Rückfrage\n"
            "Message-ID: <20260724101501@falkenried-recht.de>\n\n"
            "Grüße aus Köln\n",
            encoding="utf-8",
        )
        errors = V.eml_quality_errors(missing_charset)
        require(
            any("MIME-Version" in error for error in errors)
            and any("UTF-8-Zeichensatz" in error for error in errors),
            "fehlende MIME- und Zeichensatzangaben müssen auffallen",
        )

        for domain in ("beispielkanzlei.local", "aktenpost.example"):
            synthetic = root / f"synthetic-{domain.rsplit('.', 1)[-1]}.eml"
            synthetic.write_text(
                valid.read_text(encoding="utf-8").replace(
                    "falkenried-recht.de", domain
                ),
                encoding="utf-8",
            )
            require(
                any(
                    "künstliche E-Mail-Domain" in error
                    for error in V.eml_quality_errors(synthetic)
                ),
                f"künstliche Domain {domain} muss auffallen",
            )

        synthetic_url = root / "synthetic-url.eml"
        synthetic_url.write_text(
            valid.read_text(encoding="utf-8")
            + "\nUnterlagen: https://aktenraum.example/download\n",
            encoding="utf-8",
        )
        require(
            any(
                "künstliche E-Mail-Domain" in error
                for error in V.eml_quality_errors(synthetic_url)
            ),
            "künstliche URL-Domain muss auffallen",
        )

        bare_domain = root / "bare-domain.eml"
        bare_domain.write_text(
            valid.read_text(encoding="utf-8")
            + "\nMandantenportal: aktenraum.example/download\n",
            encoding="utf-8",
        )
        require(
            any(
                "künstliche E-Mail-Domain" in error
                for error in V.eml_quality_errors(bare_domain)
            ),
            "bloße Example-Domain muss auffallen",
        )

        reserved_label = root / "reserved-label.eml"
        reserved_label.write_text(
            valid.read_text(encoding="utf-8").replace(
                "kanzlei@falkenried-recht.de", "kanzlei@example.de"
            ),
            encoding="utf-8",
        )
        require(
            any(
                "künstliche E-Mail-Domain" in error
                for error in V.eml_quality_errors(reserved_label)
            ),
            "offensichtliche Example-Adresse muss auffallen",
        )

        case = root / "akten" / "bauvorhaben"
        case.mkdir(parents=True)
        contact = case / "rueckfrage.eml"
        contact.write_text(valid.read_text(encoding="utf-8").replace(
            "falkenried-recht.de", "planungsbuero.example"), encoding="utf-8")
        readme = case / "README.md"
        with patch.object(V, "TESTAKTEN", case.parent):
            require(bool(V.eml_quality_errors(contact)), "ohne Herkunftsnachweis bleibt die Domain gesperrt")
            readme.write_text(V.RESERVED_CONTACT_MARKER, encoding="utf-8")
            require(bool(V.eml_quality_errors(contact)), "Marker allein genügt nicht")
            readme.write_text("\n".join((V.RESERVED_CONTACT_MARKER, V.NOTICE_DE, V.NOTICE_EN)), encoding="utf-8")
            require(not V.eml_quality_errors(contact), "deklarierte reservierte Kontakte müssen bestehen")
            for domain in ("example.de", "planungsbuero.local", "buero.example.de"):
                require(V.has_unexplained_synthetic_contact("an info@" + domain, contact), "keine pauschale Domain-Freigabe")
            require(not V.has_unexplained_synthetic_contact("https://portal.planung.example/akten", contact), "echte reservierte Subdomain")
            nested = case / "unterlagen" / "vertrag.pdf"
            for text in ("Kontakt: bank@planung.example.", "Portal: https://portal.planung.example.\nWeitere Angaben"):
                require(not V.has_unexplained_synthetic_contact(text, nested), "Satzpunkt und Unterordner dürfen reservierte Kontakte nicht sperren")
            for domain in ("ashcombe.example.invalid", "klangbogen.test.invalid", "example.org"):
                require(not V.has_unexplained_synthetic_contact("info@" + domain, nested), "deklarierter reservierter Kontakt")
            for domain in ("planung.example.de", "planung.example-firma.de", "example.org.betrieb.de",
                           "ashcombe.example.invalid.de", "klangbogen.test.invalid.de"):
                require(V.has_unexplained_synthetic_contact("info@" + domain + ".", nested), "Satzpunkt darf reale Domains nicht freigeben")
            sibling = case.parent / "andere-akte" / "vertrag.pdf"
            require(V.has_unexplained_synthetic_contact("info@planung.example.", sibling), "Herkunftshinweis gilt nur für die eigene Akte")
            contact.write_text(contact.read_text(encoding="utf-8").replace("MIME-Version: 1.0\n", ""), encoding="utf-8")
            require(any("MIME-Version" in error for error in V.eml_quality_errors(contact)), "Herkunftsmarker darf MIME-Prüfung nicht abschalten")

        for name, size, subject, draw, text_count, expected in (
            ("plan", A3, "Technische Bauzeichnung", True, 12, True),
            ("plan-a4", A4, "Technische Bauzeichnung", True, 12, True),
            ("brief", A3, "Brief", True, 12, False),
            ("falsch-deklariert", A3, "Technische Bauzeichnung", False, 12, False),
            ("unbeschriftet", A3, "Technische Bauzeichnung", True, 0, False),
            ("falsches-format", A5, "Technische Bauzeichnung", True, 12, False),
        ):
            pdf = root / (name + ".pdf")
            document = canvas.Canvas(str(pdf), pagesize=size)
            document.setSubject(subject)
            if draw:
                for index in range(25):
                    document.rect(25 + index * 5, 40 + index * 5, 100, 100)
            for index in range(text_count):
                document.drawString(25, 200 + index * 12, f"Achse {index}: lichte Breite 2400 mm, Planstand 12.09.2026")
            document.showPage()
            document.save()
            require(V.is_technical_drawing(pdf) == expected, f"Zeichnungsprüfung: {name}")

    english = "The gross salary includes no compensation for gross negligence."
    path = Path("employment.docx")
    require(not V.language_prose_errors(english, path, "en-GB"), "englische Fachbegriffe sind keine deutschen Umlautfehler")
    require(bool(V.language_prose_errors(english, path)), "ohne Sprachangabe bleibt die deutsche Prüfung aktiv")
    require(bool(V.language_prose_errors("Die Fläche ist gross.", path, "de-DE")), "deutsches gross bleibt ein Fehler")
    require(bool(V.language_prose_errors("Die Fläche ist gross.", path, "en,de")), "mehrdeutige Sprachangabe darf die Prüfung nicht abschalten")
    require(bool(V.language_prose_errors("Die Fläche ist gross.", path, "en-GB,de")), "auch eine regionale Sprachliste ist keine eindeutige englische Deklaration")
    require(bool(V.language_prose_errors("Please confirm die Verguetung.", path, "en")), "englische Metadaten dürfen andere deutsche Umlautfehler nicht verbergen")
    require(not V.language_prose_errors("Die Vergütung ist vollständig.", path, "de"), "korrekte deutsche Umlaute bleiben zulässig")
    for reference in ("kontoauszuege/Haushalt_2025-04.pdf", r"kontoauszuege\Haushalt_2025-04.pdf", "12_Hoehen_Notiz.txt"):
        require(not V.language_prose_errors("Beleg für die Zahlung: " + reference, path), "technische Belegpfade sind keine Prosa")
        require(bool(V.language_prose_errors("Die auszuege fehlen;" + reference, path)), "Dateipfade dürfen fehlerhafte CSV-Prosa nicht verdecken")
    require(bool(V.language_prose_errors("Die Hoehe ist unverändert. Siehe 12_Hoehen_Notiz.txt.", path)), "TXT-Dateinamen dürfen unechte Umlaute im benachbarten Text nicht verdecken")
    print("test-testakten-email-quality OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
