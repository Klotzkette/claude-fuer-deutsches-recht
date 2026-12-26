#!/usr/bin/env python3
"""Vergleicht ausdrücklich datierte Aktenzeichen mit amtlichen Entscheidungsindizes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from prompt_profiles import enabled
from werkstatt_lesbarkeit import weitere_werkstaetten

ROOT = Path(__file__).resolve().parents[1]
FEDERAL = ('BVerfG', 'BVerwG', 'BGH', 'BAG', 'BFH', 'BSG', 'BPatG')
EU = ('EuGH', 'EuG')
COURTS = {name.lower(): name for name in (*FEDERAL, *EU)}
COURT_NAMES = '|'.join(COURTS)
MONTHS = 'januar februar märz april mai juni juli august september oktober november dezember'.split()
DOCKET = (
    r'(?:[IVX]+[a-z]?\s+(?:Z[RBS]|ARZ|[RBSK])|\d+\s+(?:AZ[RBN]|AB[RBN]|AS|St[RB]|Bv[RLEQBFC]|ARs)|'
    r'B\s+\d+\s+[A-ZÜ]{1,5})\s+\d+\s*/\s*\d{2}\b(?:\s+[BRK]\b)?'
    r'|\d+\s+(?:A|B|C|CN|F|V|VR|WB|WD|WDS-VR)\s+\d+[./]\d{2}\b'
    r'|(?:KZR|KVR|KVZ|EnVR|EnZR|Kart|AnwZ\s*\(Brfg\)|NotZ\s*\(Brfg\)|VGS|GSSt)\s+\d+/\d{2}\b'
    r'|[CT][‑−–-]\s*\d+/\d{2}\b'
)
DATED = re.compile(
    rf'(?<![\w/])(?P<court>{COURT_NAMES})(?![\w/])'
    rf'(?P<prefix>(?:(?!\b(?:{COURT_NAMES})\b)[^\n|;:]){{0,66}}?)'
    rf'(?P<day>\d{{1,2}})\.\s*(?P<month>\d{{1,2}}\s*\.|{"|".join(MONTHS)})\s*(?P<year>19\d{{2}}|20\d{{2}})'
    rf'[\s,.*–—\-:()]{{0,12}}(?:(?:Az\.?:?|Rs\.|Rechtssache)\s*)?[`* ]{{0,4}}(?P<docket>{DOCKET})',
    re.IGNORECASE,
)
TABLE = re.compile(
    rf'^\s*\|\s*(?P<court>{COURT_NAMES})\s*\|\s*(?P<docket>{DOCKET})\s*\|\s*'
    r'(?P<day>\d{1,2})\.\s*(?P<month>\d{1,2})\.\s*(?P<year>19\d{2}|20\d{2})\s*\|',
    re.IGNORECASE,
)
KIND = re.compile(r'\b(?:Urteil|Versäumnisurteil|Teilurteil|Beschluss|Urt\.|Beschl\.|Schlussanträge)(?!\w)', re.I)
SPARQL_ENDPOINT = 'https://publications.europa.eu/webapi/rdf/sparql'


def docket_key(value):
    # Das BVerwG verwendet z. B. „4 CN 3.22“, der Bundesindex auch „4 CN 3/22“.
    return re.sub(r'\s+', '', value.lower()).translate(str.maketrans('‑−–.', '---/'))


def references(lines):
    for lineno, line in enumerate(lines, 1):
        table = TABLE.match(line) if '|' in line else None
        for match in ([table, *DATED.finditer(line)] if table else DATED.finditer(line)):
            prefix = '' if match is table else match['prefix']
            if not KIND.search(prefix) and not re.fullmatch(r'[,\s*]*', prefix):
                continue
            month = match['month'].lower()
            month_number = int(month.strip(' .')) if month[0].isdigit() else MONTHS.index(month) + 1
            try:
                decision_date = date(int(match['year']), month_number, int(match['day']))
            except ValueError:
                continue
            key = (COURTS[match['court'].lower()], docket_key(match['docket']), decision_date.isoformat())
            yield key, lineno, match.group(0)


def federal_index(path):
    index = defaultdict(lambda: defaultdict(set))
    for _, item in ET.iterparse(path, events=('end',)):
        if item.tag != 'item':
            continue
        court = (item.findtext('gericht') or '').split()
        day = item.findtext('entsch-datum') or ''
        link = item.findtext('link') or ''
        if court and len(day) == 8 and link:
            decision_date = f'{day[:4]}-{day[4:6]}-{day[6:]}'
            for match in re.finditer(DOCKET, item.findtext('aktenzeichen') or '', re.I):
                index[court[0], docket_key(match[0])][decision_date].add(link.replace('http://', 'https://', 1))
        item.clear()
    return index


def eu_query(codes):
    values = ' '.join(f'<http://publications.europa.eu/resource/celex/{code}>' for code in codes)
    query = f"""
PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
SELECT DISTINCT ?uri ?day WHERE {{
    VALUES ?uri {{ {values} }}
    ?work owl:sameAs ?uri ;
          cdm:work_date_document ?day .
}}
"""
    url = SPARQL_ENDPOINT + '?' + urlencode({'query': query, 'format': 'application/sparql-results+json'})
    with urlopen(Request(url, headers={'User-Agent': 'Rechtsprechungsabgleich/1.0'}), timeout=45) as response:
        return json.load(response)['results']['bindings']


def include_eu(index, citations):
    lookups = {}
    for court, docket, _ in citations:
        if court not in EU:
            continue
        match = re.fullmatch(r'([ct])-(\d+)/(\d{2})', docket)
        if not match:
            continue
        prefix, number, year = match.groups()
        year = int(year) + (2000 if int(year) < 80 else 1900)
        for kind in ('J', 'O', 'C'):
            lookups[f'6{year}{prefix.upper()}{kind}{int(number):04}'] = (court, docket)
    codes = sorted(lookups)
    batches = [codes[i:i + 35] for i in range(0, len(codes), 35)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for rows in pool.map(eu_query, batches):
            for row in rows:
                celex = row['uri']['value'].rsplit('/', 1)[-1]
                index[lookups[celex]][row['day']['value'][:10]].add(
                    'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:' + celex
                )


def workshop_inventory(*, include_workflows=False):
    """Findet versionierte Promptquellen auch in verschachtelten Plugins."""
    market = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    active = {Path(entry['source']): entry['name'] for entry in market['plugins']}
    names = set(active.values())
    excluded = {'testakte', 'testakten', 'templates', 'beispiele', 'eval-fixtures'}
    tracked = subprocess.check_output(['git', 'ls-files', '-z', '--', '*.md'], cwd=ROOT)
    result = []
    for item in tracked.decode('utf-8').split('\0'):
        path = Path(item)
        workshop = (path.name == 'werkstatt.md' or path.name.endswith('-werkstatt.md')
                    or (path.parent.name == 'werkstattprompts' and path.name != 'README.md'))
        if include_workflows and path.parent == Path('testakten/megaprompts'):
            if path.stem in names and enabled(path.stem, 'megaprompt'):
                data = (ROOT / path).read_bytes()
                result.append({'path': item, 'plugin': path.stem,
                               'sha256': hashlib.sha256(data).hexdigest(), 'kind': 'Megaprompt'})
            continue
        if not workshop and not include_workflows:
            continue
        owner = next((parent for parent in path.parents if parent in active), None)
        if owner is None or excluded.intersection(path.relative_to(owner).parts[:-1]):
            continue
        kind = 'Prompt'
        if include_workflows and not workshop:
            parts = path.relative_to(owner).parts
            if len(parts) == 3 and parts[0] == 'skills' and path.name == 'SKILL.md':
                kind = 'Skill'
            elif (path.name not in ('schnellstart.md', 'hauptproblem.md')
                  and not path.stem.endswith(('-schnellstart', '-hauptproblem'))
                  and not (parts[0] in ('prompts', 'unified-mini-prompts') and path.name.lower() != 'readme.md')
                  and not re.search(r'-(?:arbeits|kurz)prompt-', path.stem)):
                continue
        data = (ROOT / path).read_bytes()
        row = {'path': item, 'plugin': active[owner], 'sha256': hashlib.sha256(data).hexdigest()}
        if include_workflows:
            row['kind'] = kind
        result.append(row)
    return len(active), result


def skills_and_workshops():
    """Alle versionierten Skills und ihre Fachtexte sowie eigenständige Werkstätten."""
    count, workshops = workshop_inventory()
    files = {row['path']: 'Werkstatt' for row in workshops}
    for path in weitere_werkstaetten():
        files[path.relative_to(ROOT).as_posix()] = 'Weitere Werkstatt'
    active = {Path(p['source']) for p in json.loads(
        (ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['plugins']}
    paths = subprocess.check_output(['git', 'ls-files', '-z', '--', '*/skills/*/*.md'], cwd=ROOT)
    for name in paths.decode('utf-8').split('\0'):
        if not name or name in files:
            continue
        path = Path(name)
        if path.name == 'SKILL.md':
            files[name] = 'Skill' if path.parents[2] in active else 'Weiterer Skill'
        else:
            files[name] = 'Fachtext'
    return count, [{'path': name, 'kind': kind} for name, kind in sorted(files.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--inventory', type=Path, help='Bestandsinventar mit --include-files')
    mode.add_argument('--workshops', action='store_true', help='Nur eigenständige Werkstatt-Prompts aktiver Plugins')
    mode.add_argument('--skills-and-workshops', action='store_true', help='Alle Skills, Fachtexte und Werkstätten einschließlich Vorgänger')
    mode.add_argument('--active-workflows', action='store_true', help='Aktive Prompts, Skills und Vollprüfungen abgleichen')
    parser.add_argument('--cutoff', type=date.fromisoformat, help='Entscheidungsstichtag (JJJJ-MM-TT)')
    parser.add_argument('--federal-index', type=Path, required=True, help='Amtliche rii-toc.xml')
    parser.add_argument('--eu', action='store_true', help='Zusätzlich das EU-Publikationsamt online abfragen')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()

    citations = defaultdict(set)
    if args.skills_and_workshops:
        plugin_count, files = skills_and_workshops()
    elif args.workshops or args.active_workflows:
        plugin_count, files = workshop_inventory(include_workflows=args.active_workflows)
        if args.active_workflows:
            for slug in sorted({row['plugin'] for row in files}):
                profile = f'quality/evals/{slug}.json'
                editorial = json.loads((ROOT / profile).read_text(encoding='utf-8')).get('prompt_editorial_review', {})
                for number, anchor in enumerate(editorial.get('decisions', []), 1):
                    for key, _, raw in references([anchor['citation']]):
                        citations[key].add((profile, number, raw))
    else:
        inventory = json.loads(args.inventory.read_text(encoding='utf-8'))
        plugin_count = inventory['plugin_count']
        files = [record for plugin in inventory['plugins'] for record in plugin['files']]
        for plugin in inventory['plugins']:
            profile = f'quality/evals/{plugin["plugin"]}.json'
            for number, anchor in enumerate(plugin['profile_anchors'], 1):
                for key, _, raw in references([anchor.get('citation', '')]):
                    citations[key].add((profile, number, raw))
    for record in files:
        path = record['path']
        found = list(references((ROOT / path).read_text(encoding='utf-8').splitlines()))
        if not args.inventory:
            record['dated_citation_occurrences'] = len(found)
        for key, lineno, raw in found:
            citations[key].add((path, lineno, raw))

    index = federal_index(args.federal_index)
    if args.eu:
        include_eu(index, citations)
    totals = {'Bund': Counter(), 'EU': Counter()}
    candidates = []
    after_cutoff = []
    for (court, docket, decision_date), contexts in sorted(citations.items()):
        entries = index.get((court, docket), {})
        scope = 'EU' if court in EU else 'Bund'
        if scope == 'EU' and not args.eu:
            status = 'not_checked'
        elif decision_date in entries:
            status = 'matched'
        else:
            status = 'different_dates' if entries else 'not_indexed'
        totals[scope][status] += 1
        if args.cutoff and date.fromisoformat(decision_date) > args.cutoff:
            after_cutoff.append(dict(court=court, docket=docket, date=decision_date, contexts=sorted(contexts)))
        if status in ('different_dates', 'not_indexed'):
            candidates.append(dict(
                court=court, docket=docket, date=decision_date, status=status,
                entries={day: sorted(urls) for day, urls in sorted(entries.items())},
                contexts=sorted(contexts),
            ))
    report = dict(
        method='Heuristischer Metadatenabgleich. Kein Nachweis des Inhalts, der Vollständigkeit oder der Übertragbarkeit.',
        plugins=plugin_count, files=len(files) if not args.inventory else inventory['file_count'],
        distinct=dict(totals), occurrences=sum(map(len, citations.values())), candidates=candidates,
    )
    if args.cutoff:
        report.update(cutoff=args.cutoff.isoformat(), after_cutoff=after_cutoff)
    if args.skills_and_workshops:
        # Gleichlautende Zitate in derselben Zeile teilen sich einen Fundort.
        report['citation_contexts'] = report['occurrences']
        report['occurrences'] = sum(row['dated_citation_occurrences'] for row in files)
    if args.workshops:
        report.update(workshops=files, federal_index_sha256=hashlib.sha256(args.federal_index.read_bytes()).hexdigest())
    if args.active_workflows or args.skills_and_workshops:
        report.update(workflows=files, file_types=dict(Counter(row['kind'] for row in files)),
                      federal_index_sha256=hashlib.sha256(args.federal_index.read_bytes()).hexdigest())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('method', 'candidates', 'workshops', 'workflows', 'after_cutoff')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
