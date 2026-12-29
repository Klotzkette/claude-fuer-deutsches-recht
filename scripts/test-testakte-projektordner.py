#!/usr/bin/env python3
"""Integration und Pfadsicherheit bestellter Projektordner-ZIPs. Autor: Klotzkette."""
from contextlib import redirect_stderr, redirect_stdout
from email.message import EmailMessage
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from docx import Document
from openpyxl import Workbook
from reportlab.pdfgen.canvas import Canvas
from testakte_file_filter import include_in_working_dump, is_export_meta_file
from testakte_zip_common import safe_archive_name, structured_archive_pairs, working_dump_archive_pairs
from testakte_disclaimer import NOTICE_BYTES

SCRIPTS = Path(__file__).resolve().parent


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS/filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


W = module('projektordner_working', 'build-testakten-release-zips.py')
E = module('projektordner_pdf', 'build-testakten-einzelpdf-zips.py')
V = module('projektordner_validate', 'validate-testakten-release-zips.py')
P = module('projektordner_pdf_validate', 'validate-testakten-einzelpdf-zips.py')
G = module('projektordner_gesamt_validate', 'validate-testakten-gesamt-pdf.py')


class ProjectDirectories(unittest.TestCase):
    def test_only_named_diary_volume_is_allowed_and_required(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cases = root/'testakten'
            case = cases/'bauwirtschaft-hildesheim-lebensakte'
            folder = case/'gesamt-pdf'
            folder.mkdir(parents=True)
            main = folder/(case.name+'_gesamt.pdf')
            diary = folder/(case.name+'_bautagebuch.pdf')
            for path in (main, diary):
                canvas = Canvas(str(path))
                canvas.drawString(50, 700, 'Baustellenbericht vom 1. Dezember 2027')
                canvas.save()
            (case/'README.md').write_text('\n'.join('gesamt-pdf/'+p.name for p in (main, diary)))
            with patch.object(G, 'ROOT', root), patch.object(G, 'TESTAKTEN', cases), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(G.main(), 0)
                extra = folder/'nicht-bestellter-teilband.pdf'
                extra.write_bytes(main.read_bytes())
                self.assertEqual(G.main(), 1)
                extra.unlink()
                diary.unlink()
                self.assertEqual(G.main(), 1)

    def test_original_and_pdf_builders_keep_distinct_subfolders_and_exact_content(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root/'bauwirtschaft-hildesheim-lebensakte'
            sources = {'08_Bauausfuehrung/Januar/bericht.txt': 'Am 7. Januar wurde die Schalung kontrolliert.',
                       '08_Bauausfuehrung/Februar/bericht.txt': 'Am 7. Februar wurde die Bewehrung kontrolliert.'}
            for relative, text in sources.items():
                path = case/relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
            dist = root/'dist'
            dist.mkdir()
            with patch('testakte_zip_common.selection', return_value={'central': {}}):
                original, count = W.build_single(case, dist)
            self.assertEqual(count, 3)
            with zipfile.ZipFile(original) as archive:
                self.assertEqual(archive.namelist()[0], 'README.txt')
                self.assertEqual(set(archive.namelist()), {'README.txt', *sources})
                self.assertEqual(archive.read('README.txt'), NOTICE_BYTES)
                for path, text in sources.items():
                    self.assertEqual(archive.read(path), text.encode())
            self.assertEqual(len(V.zip_entries(original, require_notice=True, allow_directories=True)), 3)
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                V.zip_entries(original, require_notice=True)
            with patch('testakte_zip_common.selection', return_value={'central': {}}):
                pdf, count = E.build_single(case, dist)
            self.assertEqual(count, 2)
            with zipfile.ZipFile(pdf) as archive:
                self.assertEqual(set(archive.namelist()), {'README.txt', *(str(Path(p).with_suffix('.pdf')) for p in sources)})
            self.assertEqual(len(P.zip_entries(pdf, expected_suffix='.pdf', allow_directories=True)), 3)

    def test_kursstart_is_course_navigation_only_at_its_registered_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root / "scheidungsdrama"
            other = root / "andere-akte"
            for folder, name, expected in (
                (case, "Grundakte/Kursstart.md", True),
                (case, "Grundakte/Vertrag.md", False),
                (case, "Nachlieferung/Kursstart.md", False),
                (other, "Grundakte/Kursstart.md", False),
            ):
                with self.subTest(folder=folder.name, path=name):
                    path = folder / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("Vergleichen Sie beide Vertragsfassungen.", encoding="utf-8")
                    self.assertEqual(is_export_meta_file(path, folder), expected)
                    self.assertFalse(include_in_working_dump(path, folder))

    def test_scheidungsdrama_keeps_later_documents_in_all_formats(self):
        from testakte_gestufte_lesefassung import merge_release_pdf

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root / "scheidungsdrama"
            sources = {
                "Grundakte/eingang.txt": "Erste Nachricht",
                "Nachlieferung/bank.txt": "Antwort der Bank",
                "bestandsbrief.txt": "Brief aus dem Bestand",
                "Mandatsnachreichung/Familiengericht/gericht.txt": "Mitteilung des Familiengerichts",
            }
            for relative, content in sources.items():
                target = case / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            with patch("testakte_zip_common.selection", return_value={"central": {}}):
                native, _ = W.build_single(case, root)
                pdfs, _ = E.build_single(case, root)
            with zipfile.ZipFile(native) as n, zipfile.ZipFile(pdfs) as p:
                self.assertEqual(set(n.namelist()), {"README.txt", *sources})
                self.assertEqual(set(p.namelist()), {"README.txt", *(str(Path(name).with_suffix(".pdf")) for name in sources)})
            with patch("testakte_zip_common.selection", return_value={"central": {}}):
                combined = E.G.PdfReader(merge_release_pdf(case, pdfs))
            self.assertEqual(len(combined.pages), len(sources))
            for page, content in zip(combined.pages, sources.values()):
                self.assertIn(content, page.extract_text())

    def test_other_cases_remain_flat(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root/'andere-akte'
            source = case/'eingang/brief.txt'
            source.parent.mkdir(parents=True)
            source.write_text('Bitte beachten Sie unseren Brief vom 7. Januar.', encoding='utf-8')
            dist = root/'dist'
            dist.mkdir()
            archive, _ = W.build_single(case, dist)
            with zipfile.ZipFile(archive) as result:
                self.assertEqual(result.namelist(), ['README.txt', 'eingang__brief.txt'])

    def test_intake_is_in_both_archives_and_contains_each_source_once(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root / 'probe'
            case.mkdir()
            (case / 'Eingang.txt').write_text('Bitte prüfen Sie den Vertrag und den Zahlungseingang.')
            (case / 'Klageentwurf.txt').write_text('Entwurf eines Schriftsatzes aus der späteren Bearbeitung.')
            combined = case / 'gesamt-pdf' / 'probe_gesamt.pdf'
            combined.parent.mkdir()
            canvas = Canvas(str(combined))
            canvas.drawString(50, 700, 'Lesefassung')
            canvas.save()
            with patch('testakte_zip_common.selection', return_value={'central': {'probe': ['Eingang.txt']}}):
                original, _ = W.build_single(case, root)
                with zipfile.ZipFile(original) as archive:
                    self.assertEqual(archive.namelist(), ['README.txt', 'Grundakte/Eingang.txt', 'Klageentwurf.txt'])
                    self.assertEqual(archive.read('Grundakte/Eingang.txt'), (case / 'Eingang.txt').read_bytes())
                singles, _ = E.build_single(case, root)
                with zipfile.ZipFile(singles) as archive:
                    self.assertEqual(set(archive.namelist()), {'README.txt', 'Grundakte/Eingang.pdf', 'Klageentwurf.pdf'})

    def test_editable_forms_only_in_current_native_zip(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root / 'testakten' / 'probe'
            forms = case / 'Arbeitsvorlagen'
            forms.mkdir(parents=True)
            evidence = case / 'Eingang.txt'
            evidence.write_text('Die Zahlung ist auf dem Konto eingegangen.', encoding='utf-8')
            word = forms / 'Pruefvermerk.docx'
            doc = Document()
            doc.add_paragraph('Die Forderung wurde am [Datum] angemeldet.')
            doc.save(word)
            doc.add_paragraph('Musterlösung und Erwartungshorizont')
            doc.save(forms / 'Hinweise.docx')
            sheet = forms / 'Buchungen.xlsx'
            book = Workbook()
            book.active.append(['Buchung vom [Datum]', 'Betrag'])
            book.save(sheet)
            book.active.append(['Prüferhinweis'])
            book.save(forms / 'Auswertung.xlsx')
            (forms / '~$Pruefvermerk.docx').write_bytes(b'Office-Sperrdatei')
            (forms / 'Interne-Notiz.txt').write_text('Bearbeitungsnotiz', encoding='utf-8')

            dist = root / 'dist'
            native_names = {'README.txt', 'Grundakte/Eingang.txt'}
            with patch('testakte_zip_common.selection', return_value={'central': {'probe': ['Eingang.txt']}}):
                # Den aktuellen CLI-Pfad prüfen, einschließlich der Wahl von include_forms.
                with patch.object(W, 'TESTAKTEN', case.parent), patch.object(V, 'TESTAKTEN', case.parent), \
                        patch('sys.argv', ['akten-zips', str(dist), case.name]), redirect_stdout(io.StringIO()):
                    W.main()
                    V.main()
                with zipfile.ZipFile(dist / 'testakte-probe.zip') as archive:
                    self.assertCountEqual(archive.namelist(), native_names | {
                        'Arbeitsvorlagen/Pruefvermerk.docx', 'Arbeitsvorlagen/Buchungen.xlsx',
                    })
                    for form in (word, sheet):
                        self.assertEqual(archive.read(form.relative_to(case).as_posix()), form.read_bytes())

                self.assertEqual(working_dump_archive_pairs(case, include_gesamt_pdf=False),
                                 [(evidence, 'Grundakte/Eingang.txt')])
                historical, _ = W.build_single(case, root)
                with zipfile.ZipFile(historical) as archive:
                    self.assertCountEqual(archive.namelist(), native_names)
                individual, _ = E.build_single(case, root)
                with zipfile.ZipFile(individual) as archive:
                    self.assertCountEqual(archive.namelist(), ['README.txt', 'Grundakte/Eingang.pdf'])

    def test_intake_rejects_procedural_attachment_in_selected_email(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = root / 'probe'
            case.mkdir()
            message = EmailMessage()
            message.set_content('Hier ist das vom Gericht zugestellte Schreiben.')
            message.add_attachment(b'PDF-Inhalt', maintype='application', subtype='pdf',
                                   filename='Widerspruchsbescheid.pdf')
            (case / 'Eingang.eml').write_bytes(message.as_bytes())
            with patch('testakte_zip_common.selection', return_value={'central': {'probe': ['Eingang.eml']}}):
                with self.assertRaisesRegex(ValueError, 'Widerspruchsbescheid'):
                    W.build_single(case, root)
                self.assertFalse((root / 'testakte-probe.zip').exists())

    def test_path_traversal_absolute_windows_and_control_paths_are_rejected(self):
        for path in ('../brief.txt', '/brief.txt', '01/../../brief.txt', '01\\brief.txt', 'C:/brief.txt',
                     '01//brief.txt', './brief.txt', '01/brief.txt ', '01/CON.txt', '01/brief\n.txt',
                     '01/Datei*.txt', '01/Datei?.txt', '01/Datei<.txt', '01/Datei>.txt',
                     '01/Datei|.txt', '01/Datei".txt'):
            with self.subTest(path=path):
                self.assertFalse(safe_archive_name(path, allow_directories=True))
                with tempfile.TemporaryDirectory() as temporary:
                    archive = Path(temporary)/'unzulassig.zip'
                    with zipfile.ZipFile(archive, 'w') as output:
                        output.writestr('README.txt', NOTICE_BYTES)
                        output.writestr(path, b'Dokument')
                    with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        V.zip_entries(archive, require_notice=True, allow_directories=True)

    def test_case_insensitive_collision_fails_instead_of_losing_an_original(self):
        with self.assertRaises(ValueError):
            structured_archive_pairs([(Path('a'), Path('Ordner/Brief.txt')), (Path('b'), Path('ordner/brief.txt'))])

    def test_requested_word_fields_are_allowed_but_answers_still_excluded(self):
        with tempfile.TemporaryDirectory() as temporary:
            case = Path(temporary)/'bauwirtschaft-hildesheim-lebensakte'
            folder = case/'12_Wordvorlagen/Bau'
            folder.mkdir(parents=True)
            form = folder/'Begehung.docx'
            document = Document()
            document.add_paragraph('Die Begehung findet am [Datum einsetzen] mit den benannten Beteiligten statt.')
            document.save(form)
            self.assertTrue(include_in_working_dump(form, case))
            wrong_place = case/'08_Bauausfuehrung'
            wrong_place.mkdir()
            actual = wrong_place/form.name
            actual.write_bytes(form.read_bytes())
            self.assertFalse(include_in_working_dump(actual, case))
            answer = folder/'Auswertung.docx'
            document.add_paragraph('Musterlösung und Erwartungshorizont')
            document.save(answer)
            self.assertFalse(include_in_working_dump(answer, case))


class Lebensakten(unittest.TestCase):
    PAGES = {
        "sozialrecht-pflegeheim-zuschlag-ersatzpflege-muenster": 21,
        "sozialrecht-begutachtung-verzoegerung-wohnumfeld-kassel": 20,
        "anwaltschaft-cowork-pflegedienst-sonnenschein-hannover": 18,
    }

    def test_native_and_print_versions(self):
        from email import policy
        from email.parser import BytesParser
        from pypdf import PdfReader
        from testakte_einzelpdf_common import document_arcname_pairs
        from testakte_zip_common import LEBENSAKTEN

        self.assertEqual(set(self.PAGES), LEBENSAKTEN)
        for slug, count in self.PAGES.items():
            case = SCRIPTS.parent / "testakten" / slug
            with self.subTest(slug=slug), tempfile.TemporaryDirectory() as dist:
                native, _ = W.build_single(case, Path(dist), include_forms=True)
                prints, _ = E.build_single(case, Path(dist))
                combined = PdfReader(case / "gesamt-pdf" / f"{slug}_gesamt.pdf")
                self.assertEqual(len(combined.pages), count)
                with zipfile.ZipFile(native) as sources, zipfile.ZipFile(prints) as pdfs:
                    pairs = document_arcname_pairs(case)
                    self.assertEqual(len(pairs), 17)
                    for bundle in sources, pdfs:
                        names = bundle.namelist()
                        self.assertEqual(names[0], "README.txt")
                        self.assertEqual(bundle.read("README.txt"), NOTICE_BYTES)
                        self.assertEqual(len(names), 18)
                        self.assertEqual({Path(n).parent.name for n in names[1:]},
                                         {"Grundakte", "Nachreichungen", "Vorlagen"})
                    self.assertEqual({p.suffix for p, _ in pairs},
                                     {".pdf", ".docx", ".odt", ".xlsx", ".csv", ".txt", ".eml", ".ics", ".png"})
                    pages = []
                    for original, printed in pairs:
                        rel = original.relative_to(case)
                        self.assertEqual(Path(printed).parent, rel.parent)
                        self.assertEqual(sources.read(str(rel)), original.read_bytes())
                        reader = PdfReader(io.BytesIO(pdfs.read(printed)))
                        texts = [p.extract_text() for p in reader.pages]
                        pages.extend(texts)
                        if original.suffix in {".docx", ".odt", ".pdf"}:
                            self.assertGreaterEqual(len("".join(texts).strip()), 600, original)
                        if original.suffix == ".eml":
                            mail = BytesParser(policy=policy.default).parsebytes(original.read_bytes())
                            attachment, = mail.iter_attachments()
                            self.assertEqual(attachment.get_payload(decode=True),
                                             sources.read(str(rel.parent / attachment.get_filename())))
                        if original.suffix == ".ics":
                            self.assertTrue(all(len(line) <= 75 for line in original.read_bytes().splitlines()))
                        if original.suffix == ".docx":
                            doc = Document(original)
                            self.assertEqual(doc.styles["Normal"].font.name, "Times New Roman")
                            self.assertEqual(doc.styles["Normal"].font.size.pt, 11)
                            self.assertEqual(len(doc.sections[0].first_page_header.tables[0].columns), 2)
                    self.assertEqual(pages, [p.extract_text() for p in combined.pages])
                    self.assertNotRegex("\n".join(pages),
                                        r"(?i)§|Paragraph|Testakte|Übungsakte|Übungsfall|Musterlösung|"
                                        r"Lösungsskizze|Platzhalter|\[\.\.\.\]|generated with AI")

    def test_outdated_prints_cannot_be_released(self):
        from lebenswelt_engine import case_prints
        from testakte_einzelpdf_common import document_arcname_pairs

        case = SCRIPTS.parent / "testakten" / next(iter(self.PAGES))
        with self.assertRaisesRegex(ValueError, "Lesefassung und Originale"):
            list(case_prints(case, document_arcname_pairs(case)[1:]))

    def test_no_recipient_as_sender_or_duplicate_role(self):
        from testakte_briefkopf import Absender, apply_briefkopf, detect_absender

        self.assertIsNone(detect_absender(["An das Amtsgericht Kassel", "Pflegedienst Nord GmbH"]))
        doc = Document()
        apply_briefkopf(doc, Absender("Pflegedienst Nord GmbH", "pflegeeinrichtung"))
        cells = doc.sections[0].first_page_header.tables[0].rows[0].cells
        self.assertEqual(" ".join(c.text for c in cells).count("Pflegeeinrichtung"), 1)
        for footer in doc.sections[0].footer, doc.sections[0].first_page_footer:
            self.assertIn(" PAGE ", footer._element.xml)


if __name__ == '__main__':
    unittest.main()
