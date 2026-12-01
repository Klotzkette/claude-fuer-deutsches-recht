#!/usr/bin/env python3
"""Baut die lokalen Arbeits- und Druckfassungen der sechs Insolvenzpraxisfälle.

Benötigt die Testakten-Renderumgebung einschließlich LibreOffice. Mit --check
werden alle drei Ausgaben und die Downloadlinks mit einem Neubau verglichen.
"""

import argparse
import importlib.util
import io
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter

from akteneingang.ausgabe import archive
from testakte_disclaimer import NOTICE_BYTES, NOTICE_FILENAME, NOTICE_MARKDOWN, pdf_content_errors
from testakte_einzelpdf_common import DOCUMENT_EXTS
from testakte_office_pdf import OFFICE_EXTS, render_office_batch


SCRIPTS = Path(__file__).resolve().parent
PLUGIN = SCRIPTS.parent / 'fachanwalt-insolvenz-sanierungsrecht'
THEMEN = {
    'Prüfung der Insolvenzreife': ('Isarhafen Antriebstechnik', 'Moewenkai-Kuehllogistik'),
    'Forderungsprüfung': ('Schleusenbogen-Pumpenservice', 'Nesselbogen-Messgeraete'),
    'Schlussbericht': ('Falkensteg-Buehnenwerk-Muenster', 'Silberbogen-Formenbau'),
}
BEGIN = '<!-- BEGIN insolvenzpraxis-arbeitsfassungen -->'
END = '<!-- END insolvenzpraxis-arbeitsfassungen -->'
STAGES = ('Grundakte', 'Nachlieferung')


def load_renderer():
    path = SCRIPTS / 'build-testakten-einzelpdf-zips.py'
    spec = importlib.util.spec_from_file_location('einzelpdfs', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sources(case):
    files = []
    for stage in STAGES:
        folder = case / stage
        if folder.is_symlink():
            raise ValueError(f'{folder}: unzulässiger Quellpfad')
        members = sorted(folder.rglob('*'))
        if not any(path.is_file() for path in members):
            raise ValueError(f'{folder}: Aktenstufe fehlt oder ist leer')
        for path in members:
            if path.is_symlink() or path.name.startswith('.'):
                raise ValueError(f'{path}: unzulässiger Eintrag')
            if path.is_file():
                if path.suffix.lower().lstrip('.') not in DOCUMENT_EXTS - {'md'}:
                    raise ValueError(f'{path}: Aktenformat ohne Druckfassung')
                files.append(path)
    return files


def download_section():
    return (f'{BEGIN}\n## Akte herunterladen\n\n'
            'Die Archive enthalten die Grundakte und die Nachlieferung in getrennten Ordnern. '
            'Im Gesamt-PDF führen Lesezeichen zu jedem Aktenstück.\n\n'
            f'{NOTICE_MARKDOWN}\n\n'
            '[Originaldateien (ZIP)](gesamt-pdf/Originaldateien.zip) · '
            '[Einzelne Druckfassungen (ZIP)](gesamt-pdf/Einzel-PDFs.zip) · '
            '[Gesamte Lesefassung (PDF)](gesamt-pdf/Gesamtakte.pdf)\n'
            f'{END}\n')


def with_downloads(readme):
    text = readme.read_text(encoding='utf-8')
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError(f'{readme}: mehrdeutiger Downloadblock')
        before, tail = text.split(BEGIN)
        _, after = tail.split(END)
        if after.strip():
            raise ValueError(f'{readme}: Inhalt nach dem abschließenden Downloadblock')
        text = before
    return (text.rstrip() + '\n\n' + download_section()).encode()


def build(case, renderer, check):
    files = sources(case)
    prints = {NOTICE_FILENAME: NOTICE_BYTES}
    originals = {NOTICE_FILENAME: NOTICE_BYTES}
    writer = PdfWriter()
    stages = {}
    office = render_office_batch(files)
    for source in files:
        path = source.relative_to(case)
        if source.suffix.lower().lstrip('.') in OFFICE_EXTS and source not in office:
            raise ValueError(f'{source}: native Office-Druckfassung fehlt; LibreOffice prüfen')
        data = renderer.render_document_pdf(source, case, office)
        member = path.with_suffix('.pdf').as_posix()
        if member in prints or not data:
            raise ValueError(f'{case}: fehlende oder doppelte Druckfassung für {path}')
        pdf = PdfReader(io.BytesIO(data))
        if not len(pdf.pages) or pdf_content_errors(data):
            raise ValueError(f'{source}: leeres PDF oder unzulässige Hinweisseite')
        if not any((page.extract_text() or '').strip() for page in pdf.pages):
            raise ValueError(f'{source}: durchsuchbare Fassung fehlt')
        start = len(writer.pages)
        writer.append(pdf, import_outline=False)
        stage = path.parts[0]
        if stage not in stages:
            stages[stage] = writer.add_outline_item(stage, start)
        writer.add_outline_item(source.name, start, parent=stages[stage])
        originals[path.as_posix()] = source.read_bytes()
        prints[member] = data
    writer.add_metadata({'/Title': case.name, '/Author': 'Insolvenzpraxis'})
    combined = io.BytesIO()
    writer.write(combined)
    target = case / 'gesamt-pdf'
    readme = case / 'README.md'
    output = {readme: with_downloads(readme), target / 'Originaldateien.zip': archive(originals),
              target / 'Einzel-PDFs.zip': archive(prints), target / 'Gesamtakte.pdf': combined.getvalue()}
    if check:
        for path, data in output.items():
            if path.read_bytes() != data:
                raise ValueError(f'{path}: Ausgabe weicht vom Neubau ab')
    else:
        target.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=target) as temp:
            for path, data in output.items():
                (Path(temp) / path.name).write_bytes(data)
            for path in output:
                (Path(temp) / path.name).replace(path)
    print(f'{case.name}: {len(files)} Aktenstücke, {len(writer.pages)} Seiten', flush=True)


def main():
    cases = {name: PLUGIN / f'KI in der Insolvenzpraxis – {topic}' / 'Testakten' / name
             for topic, names in THEMEN.items() for name in names}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Vorhandene Ausgaben bytegenau prüfen')
    parser.add_argument('--fall', action='append', choices=sorted(cases), help='Nur diesen Fall bearbeiten')
    args = parser.parse_args()
    renderer = load_renderer()
    for name in (args.fall or cases):
        build(cases[name], renderer, args.check)


if __name__ == '__main__':
    main()
