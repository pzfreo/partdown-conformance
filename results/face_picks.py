"""Inspect the generated face selector forms in recorded Springcraft programs.

This checks declarations and reports picks after edits for review. It cannot
establish geometric ownership, or whether a witness is intended to be invalid.
"""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from public_syntax import audit_file, evidence, recording

FEATURE = re.compile(r'\s*(\w+)\s*=\s*(\w+)\s*\(')
PICK = re.compile(r'\b(\w+)(\.side\(\w+\.seg\[\d+\]\))?\.near\(')


def picks(text):
    names = {}
    # Generated feature calls may wrap after a comma. Ignore quoted paths
    # and keep continuation lines with the assignment that owns the pick.
    lines = iter(re.sub(r'"[^"]*"', '""', text).splitlines())
    for line in lines:
        depth = line.count('(') - line.count(')')
        while depth > 0:
            extra = next(lines, None)
            if extra is None:
                raise ValueError(f'Unclosed call in {line}')
            depth += extra.count('(') - extra.count(')')
            line += ' ' + extra.strip()
        assignment = FEATURE.match(line)
        if assignment and assignment[2] == 'path':
            continue
        # The corpus emits whole-face offsets only. Bounded side patches
        # belong in separate controls, never in the scored face requests.
        if assignment and assignment[2] == 'offset' and re.search(r'\bwithin\s*:', line):
            raise ValueError(f'Masked whole-face offset in {line}')
        hits = list(PICK.finditer(line))
        if len(hits) != len(re.findall(r'\bnear\s*\(', line)):
            raise ValueError(f'Unrecognised face pick in {line}')
        for hit in hits:
            owner, side = hit.groups()
            if not assignment or owner not in names:
                raise ValueError(f'No preceding feature for {line}')
            operation = assignment[2]
            if operation == 'offset' and side:
                raise ValueError(f'Whole-face offset requires a direct face pick in {line}')
            if operation == 'shell' and names[owner] in {'fillet', 'chamfer'}:
                raise ValueError(f'Shell cap picked through finish {owner} in {line}')
            yield owner, names[owner], operation, len(names), bool(side)
        if assignment:
            if assignment[1] in names:
                raise ValueError(f'Duplicate feature in {line}')
            names[assignment[1]] = assignment[2]


def check_marks(cases, expected):
    actual = {c['id']: (c['outcome'], c['result']) for c in cases}
    if not expected or len(actual) != len(cases) or actual != expected:
        changed = sorted(k for k in expected.keys() | actual.keys()
                         if expected.get(k) != actual.get(k))
        raise ValueError(f'Empty selection, duplicate IDs or changed marks: {changed}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batches', nargs='+', type=Path)
    parser.add_argument('--suite', action='store_true', help='inspect checked-in program trees')
    args = parser.parse_args()
    if args.suite:
        count = 0
        for root in args.batches:
            for path in root.rglob('*.part'):
                try:
                    count += len(list(picks(path.read_text())))
                except ValueError as error:
                    raise ValueError(f'{path}: {error}') from error
        if not count:
            raise ValueError('No face picks found')
        print(count, 'checked-in face picks')
        return
    with open('results/provisional.csv') as f:
        rows = {r['id']: r for r in csv.DictReader(f)}
    allowed = evidence()
    programs = selected = 0
    forms = Counter()
    cases = defaultdict(set)
    seen = set()
    for batch in args.batches:
        expected = {k: (r['outcome'], r['result']) for k, r in rows.items()
                    if r['run'] == batch.name}
        check_marks(json.loads((batch/'report.json').read_text())['cases'], expected)
        for key, path in recording(batch):
            if rows[key]['run'] != batch.name or path in seen:
                raise ValueError(f'Unexpected recording {path}')
            seen.add(path)
            text = audit_file(path, allowed)
            programs += 1
            calls = list(picks(text))
            if not calls:
                continue
            selected += 1
            cases['all'].add(key)
            for _, source, op, count, _ in calls:
                forms[source, op] += 1
                if count > 1:
                    cases['after edit'].add(key)
                if op == 'offset':
                    cases['single' if len(calls) == 1 else 'multiple'].add(key)
    if not selected:
        raise ValueError('No recorded face selections')
    print(programs, 'programs,', selected, 'with face picks,', sum(forms.values()), 'picks')
    print(forms)
    for group, ids in cases.items():
        print(group, len(ids), Counter(rows[k]['result'] for k in ids))
    for key in sorted(cases['all']):
        if rows[key]['outcome'] != 'pass' or key in cases['after edit']:
            print(key, rows[key]['result'])


if __name__ == '__main__':
    main()
