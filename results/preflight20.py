"""Select or verify the targeted PartUp 0.2.20 retest before a full run."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

from public_syntax import audit_file, evidence, has_endpoint_fillet, recording, release_check


def selection(rows):
    controls = {}
    for key in sorted(rows, key=lambda k: hashlib.sha256(k.encode()).digest()):
        row = rows[key]
        if row['outcome'] == 'pass' and row['result'] == '1e-7':
            controls.setdefault(row['family'], key)
        if len(controls) == 200:
            break
    refusals = {k for k, r in rows.items() if r['result'] in ('refused-as-required', 'refused-as-allowed')}
    failed = {k for k, r in rows.items() if r['outcome'] in ('fail', 'timeout')}
    over = {k for k, r in rows.items() if r['family'] == 'fillet-over-limit'}
    crossed = {k for k, r in rows.items() if r['family'] == 'fillet-variable-dies-out-where-its-faces-touch'}
    required = refusals | failed | over | crossed | set(controls.values())
    if (len(rows), len(refusals), len(failed), len(over), len(crossed), len(required)) != (5217, 181, 41, 16, 8, 430):
        raise ValueError('Expected the post-replay 0.2.19 ledger')
    return required, set(controls.values()), crossed


def check(previous, runs, record=False):
    with previous.open() as source:
        rows = {r['id']: r for r in csv.DictReader(source)}
    required, controls, crossed = selection(rows)
    if not runs:
        print(*sorted(required), sep='\n')
        return
    from release import read_run
    allowed = evidence()
    marks = {}
    edited, used, empty = set(), set(), set()
    programs = 0
    for folder in runs:
        batch = read_run(folder, '0.2.20')
        if marks.keys() & batch.keys() or len(batch) != len((folder/'order.ids').read_text().splitlines()):
            raise ValueError(f'Duplicate IDs in {folder}')
        marks.update(batch)
        for key, path in recording(folder):
            src = audit_file(path, allowed)
            programs += 1
            if path.name != 'input.part':
                continue
            used.add(key)
            if key in crossed and has_endpoint_fillet(src):
                edited.add(key)
            stderr = path.with_name('stderr.txt')
            if key in controls and stderr.exists():
                first = stderr.read_text().partition('\n')[0].rstrip()
                if first.endswith(': boolean removed all material'):
                    empty.add(key)
    if marks.keys() != required or edited != crossed or not empty or not required <= used:
        raise ValueError('Check coverage, generated programs, crossed fillets and empty controls')
    print('Programs', programs, 'empty Boolean controls', len(empty))
    print(Counter((rows[k]['result'], m['result']) for k, m in marks.items()))
    lost = sorted(k for k, m in marks.items() if rows[k]['outcome'] == 'pass' and
                  (m['outcome'] != 'pass' or m['result'] != rows[k]['result']))
    if record:
        release_check(previous, '0.2.20', runs, preflight=(required, controls))
    if lost:
        raise SystemExit(f'Review changed passes before proceeding: {lost}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true', help='Merge results after secondary reviews, even on regression')
    parser.add_argument('previous', type=Path)
    parser.add_argument('runs', nargs='*', type=Path)
    args = parser.parse_args()
    check(args.previous, args.runs, args.record)
