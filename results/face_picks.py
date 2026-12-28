"""Inspect the generated face selector forms in recorded Springcraft programs.

This checks declarations and reports picks after edits for review. It cannot
establish geometric ownership, or whether a witness is intended to be invalid.
"""
import argparse
import csv
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from public_syntax import audit_file, evidence, recording

FEATURE = re.compile(r'  (solid\d+) = (\w+)\(')
PICK = re.compile(r'\b(solid\d+)(\.side\(\w+\.seg\[\d+\]\))?\.near\(')


def picks(text):
    names = {}
    for line in text.splitlines():
        code = re.sub(r'"[^"]*"', '""', line)
        assignment = FEATURE.match(code)
        hits = list(PICK.finditer(code))
        if len(hits) != len(re.findall(r'\bnear\s*\(', code)):
            raise ValueError(f'Unrecognised face pick in {line}')
        for hit in hits:
            owner, side = hit.groups()
            if not assignment or owner not in names:
                raise ValueError(f'No preceding feature for {line}')
            operation = assignment[2]
            if operation == 'offset' and bool(side) != ('within:' in code):
                raise ValueError(f'Unexpected offset mask in {line}')
            yield owner, names[owner], operation, len(names), bool(side)
        if assignment:
            if assignment[1] in names:
                raise ValueError(f'Duplicate feature in {line}')
            names[assignment[1]] = assignment[2]


def compare_shell(cli, path, text, temp):
    # Hold both the world witness and the wall thickness fixed.
    if not ('solid0 = extrude(' in text and 'solid1 = fillet(' in text
            and text.count('shell(open: solid1.near(') == 1):
        raise ValueError(f'Unreviewed shell sequence in {path}')
    src = temp / 'cap.part'
    out = temp / 'cap.step'
    src.write_text(text.replace('shell(open: solid1.near(', 'shell(open: solid0.near('))
    subprocess.run([cli, 'build', src, '-o', out], check=True, stdout=subprocess.DEVNULL)
    if out.read_bytes() != path.with_name('output.step').read_bytes():
        raise ValueError(f'Changing the cap owner affected {path}')
    out.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batches', nargs='+', type=Path)
    parser.add_argument('--compare-shell', metavar='PARTUP')
    args = parser.parse_args()
    with open('results/provisional.csv') as f:
        rows = {r['id']: r for r in csv.DictReader(f)}
    allowed = evidence()
    programs = selected = 0
    forms = Counter()
    cases = defaultdict(set)
    seen = set()
    with TemporaryDirectory() as tmp:
        for batch in args.batches:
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
                for _, source, op, count, side in calls:
                    forms[source, op] += 1
                    if count > 1:
                        cases['after edit'].add(key)
                        if args.compare_shell and source == 'fillet' and op == 'shell':
                            compare_shell(args.compare_shell, path, text, Path(tmp))
                    if op == 'offset':
                        cases['masked' if side else 'single' if len(calls) == 1 else 'multiple'].add(key)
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
