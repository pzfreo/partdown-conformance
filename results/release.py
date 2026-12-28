"""Select the fixed release sample and complete frozen misses, then merge judge records."""
import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

raw = gzip.decompress(Path('results/frozen/report.json.gz').read_bytes())
assert hashlib.sha256(raw).hexdigest() == '9ae6d3e645e62cab89e661136bd839d63104b439480dd3c33fe8260bcb298f24'
frozen = json.loads(raw)['cases']
del raw
follow = {r['id']: r for r in csv.DictReader(io.StringIO(subprocess.check_output(
    ['node','results/frozen/unsupported/progress.mjs','--csv'], text=True)))}
inventory = {r['id']: r for r in csv.DictReader(open('suite/inventory.csv'))}
assert len(frozen) == len(inventory) == 5217

def rank(row):
    return hashlib.sha256(row['id'].encode()).digest()

# Round robin over test categories, one fixed representative per family.
groups = defaultdict(list)
seen = set()
for row in sorted(frozen, key=rank):
    if row['outcome'] == 'pass' and row['family'] not in seen:
        seen.add(row['family'])
        groups[row['test'].split('/')[0]].append(row)
sample = [row['id'] for i in range(max(map(len, groups.values())))
          for name, group in sorted(groups.items()) for row in group[i:i+1]][:200]
assert len(set(sample)) == 200
required = set(sample) | {r['id'] for r in frozen if r['outcome'] in ('fail','refused')}
required.update(k for k,r in follow.items() if r['disposition'] in ('miss','changed source','pass'))
assert len(required) == 399
if __name__ == '__main__' and len(sys.argv) == 1:
    print(*sorted(required), sep='\n')


def changed(old, new):
    """Compare standalone program bytes, including added and removed files."""
    def files(root, key):
        return {p.name: p.read_bytes() for p in (root/'cases'/key).glob('*.part')}

    with (new/'inventory.csv').open() as source:
        for row in csv.DictReader(source):
            key = row['id']
            if files(old, key) != files(new, key):
                yield key


def read_run(folder, version='0.2.9'):
    report = json.loads((folder/'report.json').read_bytes())
    assert report['suite'] == report['contract'] == '3.1.1'
    reader = '0.7.5' if version == '0.2.20' else '0.7.3'
    assert report['kernel']['version'] == f'partup {version} / Quiddity {reader}'
    assert report['kernel']['name'].endswith(' / PartUp CLI / Quiddity')
    assert report['tolerance'] == 1e-7 and report['time_limit_ms'] == 60000
    assert 'difference_all' in report['unsupported']
    assert 'STEP input enabled: true' in report['kernel']['configuration']
    assert 'cylinder' not in report['unsupported']
    assert [r['id'] for r in report['cases']] == (folder/'order.ids').read_text().splitlines()
    return {r['id']:r for r in report['cases']}


def expansion(run):
    broken = {run[k]['family'] for k in sample if run[k]['outcome'] != 'pass'}
    return {r['id'] for r in frozen if r['family'] in broken} - set(run)


def issue_for(row, reason):
    key = row['id']
    if 'expected face group' in reason:
        return 99
    if 'draft expects a named start or end cap' in reason:
        return 109
    if row['family'] == 'lofts-equal-sections':
        return 149
    if row['family'] == 'lofts-smooth':
        return 114
    if 'retraced planar inner wire' in reason:
        return 113
    lead = follow.get(key, {})
    why = lead.get('blocker_or_diagnostic', '') + ' ' + lead.get('follow_up', '')
    match = re.search(r'PartUp #(113|169|170|171|173|174|178)\b', why)
    return match[1] if match else ''


def detail(row):
    errors = [op['error'] for op in row.get('ops', []) if op.get('error')]
    errors.extend(c['detail'] for c in row.get('checks', []) if c.get('ok') is False and 'detail' in c)
    if row['outcome'] == 'timeout':
        return row['why']
    return str(next(iter(errors), row.get('error') or row.get('why') or row.get('result', '')))


def operation(key):
    """First missing operation in the standalone inventory, independent of the judge."""
    gap = inventory[key]['unsupported']
    if gap in ('no direct transform mapping', 'STEP placement requires a proper rigid motion'):
        return 'mirror' if follow[key]['blocker_or_diagnostic'].startswith('Reflect') else 'scale'
    if gap.startswith('no direct '):
        return gap.split()[2]
    return {
        'rational conic': 'rational_conic', 'Gn curve': 'gn_curve',
        'periodic control spline': 'quintic', 'raw multi-loop constructor input': 'raw_loops',
        'arc sweep cannot be preserved': 'arc', 'sweep needs separate bend radii': 'sweep',
    }.get(gap, '')


def merge(folders, inferred, secondary):
    # Supply original reports in chronological order. Only a later judge
    # mark for the same ID supersedes an earlier mark, including losses.
    runs = {}
    full = {}
    for folder in folders:
        report = read_run(folder)
        if report.keys() == inventory.keys():
            assert not full, 'only one full run per ledger'
            full = report
        for key, row in report.items():
            runs[key] = (folder.name, row)
    assert required <= runs.keys() and inferred <= runs.keys()
    assert not expansion({key: row for key, (_, row) in runs.items()})
    rows = []
    for old in frozen:
        key = old['id']
        source, row = runs.get(key, ('frozen', old))
        verdict = row['outcome']
        group = 'inferred' if key in inferred else 'v2'
        reason = ''
        issue = ''
        if verdict != 'pass':
            if key in runs:
                reason = detail(row)
                issue = issue_for(row, reason)
            else:
                info = follow[key]
                reason = info['blocker_or_diagnostic']
                if inventory[key]['unsupported'] == 'no direct offset mapping':
                    reason = 'No direct whole-solid offset mapping'
                if info['disposition'] == 'provisional':
                    reason = 'Separate drill cuts excluded'
        rows.append(dict(id=key, family=old['family'], request=inventory[key]['request'],
                         sample=int(key in sample), frozen=old['outcome'], run=source,
                         build='0.2.9' if key in runs else '0.2.7',
                         language='v3' if key in inferred else 'v2', category=group,
                         full_outcome=full.get(key, {}).get('outcome', ''),
                         full_result=full.get(key, {}).get('result', ''),
                         outcome=verdict, result=row.get('result', ''),
                         issue=issue, detail=reason,
                         blocked=operation(key) if verdict == 'unsupported' and not issue else '',
                         **secondary.get(key, dict(replay_of='', occt='', occt_detail='', step_sha256=''))))
    write_results(rows)


def adapter(ids, folders):
    # This pass specifically records unsupported v2 syntax on 0.2.9.
    # Keep the judged v3 fallback where one exists, including its failures.
    with open('results/provisional.csv') as src:
        rows = {r['id']: r for r in csv.DictReader(src)}
    assert rows.keys() == inventory.keys()
    seen = set()
    for folder in folders:
        records = read_run(folder)
        assert not seen.intersection(records)
        seen.update(records)
        for key, probe in records.items():
            row = rows[key]
            reason = detail(probe)
            assert row['build'] == '0.2.9'
            assert probe['outcome'] == 'unsupported' and 'PartUp declined source' in reason
            row.update(adapter_run=folder.name, adapter_outcome=probe['outcome'], adapter_detail=reason)
            if row['language'] == 'v2':
                assert row['outcome'] == 'unsupported' and (row['blocked'] or row['category'] == 'inferred')
                row.update(run=folder.name, category='inferred', detail=reason, blocked='',
                           result=probe.get('result', ''), issue='')
    assert seen == set(ids.read_text().splitlines())
    for row in rows.values():
        for name in ('adapter_run', 'adapter_outcome', 'adapter_detail'):
            row.setdefault(name, '')
    write_results(list(rows.values()))


def release12(previous, folders):
    """One primary mark per ID. All shards use the same adapter-v2 binary."""
    with previous.open() as src:
        rows = {r['id']: r for r in csv.DictReader(src)}
    assert rows.keys() == inventory.keys()
    seen = set()
    summary = Counter()
    # Direct CLI reproductions on 0.2.12. Only link the diagnostic actually reviewed.
    findings = {
        'delete-closing': ('closing a gap against an extrusion of an open curve', 190),
        'lofts-equal-sections': ('loft ∪ box through STEP', 149),
        'fillet-spline-walls-at-a-sharp-corner': ('a rolling-ball fillet along a chain', 171),
        'fillet-spline-walls-chamfer-two': ('a chamfer along a curved edge', 173),
        'chamfer-spline-against-spline': ('first face must lie beside', 99),
    }
    for folder in folders:
        run = read_run(folder, '0.2.12')
        assert not seen.intersection(run), 'duplicate primary marks'
        seen.update(run)
        replay = folder.with_name(folder.name + '-occt')/'comparison.json'
        secondary = {r['id']:r for r in json.loads(replay.read_bytes())['cases']} if replay.exists() else {}
        assert set(secondary) == {key for key, r in run.items() if r['outcome'] in ('fail', 'timeout')}
        for key, mark in run.items():
            row = rows[key]
            assert row['build'] == '0.2.9'
            outcome = mark['outcome']
            result = mark.get('result', '')
            detail_now = '' if outcome == 'pass' else detail(mark)
            probe = bool(row.pop('adapter_run'))
            row.pop('adapter_outcome')
            row.pop('adapter_detail')
            assert probe == (row['category'] == 'inferred')
            summary[(row['outcome'], outcome)] += 1
            message, number = findings.get(row['family'], ('', ''))
            issue = number if message in detail_now else ''
            row.update(previous_outcome=row['outcome'], previous_build=row['build'],
                       previous_language=row['language'], run=folder.name, build='0.2.12',
                       language='v2', full_outcome=outcome, full_result=result,
                       outcome=outcome, result=result, issue=issue, detail=detail_now,
                       blocked=row['blocked'] if outcome == 'unsupported' else '',
                       replay_of='', occt='', occt_detail='', step_sha256='')
            if key in secondary:
                review = secondary[key]
                assert review['quiddity']['outcome'] == outcome
                other = review['occt']
                hashes = ' '.join(k + '=' + v['sha256'] for k, v in review['exports'].items())
                row.update(replay_of=folder.name, occt=other['outcome'] + '/' + str(other['result']),
                           occt_detail=other['why'], step_sha256=hashes)
    assert seen == inventory.keys()
    assert sum(r['category'] == 'inferred' for r in rows.values()) == 470
    assert sum(r['sample'] == '1' for r in rows.values()) == 200
    print('Changes from 0.2.9', summary)
    write_results(list(rows.values()))


def write_results(rows):
    with open('results/provisional.csv', 'w') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('Provisional', Counter(r['category'] for r in rows if r['outcome']=='pass'))
    print('Gained', sum(r['frozen']!='pass' and r['outcome']=='pass' for r in rows))
    print('Lost', [r['id'] for r in rows if r['frozen']=='pass' and r['outcome']!='pass'])
    print('Issues', Counter(r['issue'] for r in rows if r['issue']))


if __name__ == '__main__' and len(sys.argv) > 1:
    mode, *args = sys.argv[1:]
    if mode == 'changed':
        for key in changed(*map(Path, args)):
            print(key)
    elif mode == 'expand':
        for key in sorted(expansion(read_run(Path(args[0])))):
            print(key)
    elif mode == 'release12':
        previous, *folders = map(Path, args)
        release12(previous, folders)
    elif mode == 'adapter':
        ids, *folders = map(Path, args)
        adapter(ids, folders)
    elif mode == 'merge':
        ids, *folders = map(Path, args)
        secondary = {}
        for folder in folders:
            path = folder.with_name(folder.name + '-occt')/'comparison.json'
            if path.exists():
                for row in json.loads(path.read_bytes())['cases']:
                    assert row['quiddity']['outcome'] in ('fail', 'timeout')
                    hashes = ' '.join(k + '=' + v['sha256'] for k, v in row['exports'].items())
                    mark = row['occt']
                    secondary[row['id']] = dict(replay_of=folder.name,
                        occt=mark['outcome'] + '/' + str(mark['result']),
                        occt_detail=mark['why'], step_sha256=hashes)
            # Standalone mass checks on timed-out exports from parallel runs.
            checks = folder / 'mass-checks.json'
            if checks.exists():
                for key, check in json.loads(checks.read_bytes()).items():
                    assert key not in secondary
                    secondary[key] = dict(replay_of=folder.name, occt=check['outcome'],
                        occt_detail=check['detail'], step_sha256=check['sha256'])
        merge(folders, set(ids.read_text().splitlines()), secondary)
    else:
        raise SystemExit('expected release12 PREVIOUS_CSV RUN..., changed OLD NEW, expand RUN, adapter CHANGED_IDS RUN... or merge INFERRED_IDS RUN...')
