"""Audit emitted programs and reconcile targeted reruns with previous Springcraft records."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

EXTENSIONS = {'union', 'difference', 'intersection'}
FORBIDDEN = EXTENSIONS | {'directEdit', 'precisionSweep', 'readStep'}
CALL = re.compile(r'\b([A-Za-z_]\w*)\s*\(')
DECL = re.compile(r'^\s*(part|frame|sketch)\s+', re.M)
SIBLING = re.compile(r'"([^"]+\.part)"')
SOURCE = re.compile(r'https://github\.com/(?!pzfreo/)[^/]+/[^/]+/blob/[0-9a-f]{40}/.+\.part(?:\.txt)?(?:#L[0-9]+(?:-L[0-9]+)?)?')
ADAPTER = 'https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py'


def evidence():
    allowed = set()
    with open('evidence/operations.csv') as f:
        for row in csv.DictReader(f):
            name, url = row['command'], row['public_source']
            if not name:
                continue
            if (row['operation'] != 'command.' + name or row['status'] != 'public'
                    or name in FORBIDDEN or name in allowed
                    or not (SOURCE.fullmatch(url) or url.split('#')[0] == ADAPTER)):
                raise ValueError(f'Invalid or duplicate syntax evidence for {name}')
            allowed.add(name)
    return allowed


def shape_product(code):
    # Numeric products in generated coordinates are inside argument lists.
    depth = 0
    for token in re.finditer(r'[()*]', code):
        if token[0] == '(':
            depth += 1
        elif token[0] == ')':
            depth -= 1
        elif depth == 0 or re.match(r'\s*(ellipse|rect|circle|path|polygon)\s*\(', code[token.end():]):
            return True
    return False


def audit_file(path, allowed):
    text = path.read_text()
    for name in SIBLING.findall(text):
        if Path(name).name != name or not path.with_name(name).is_file():
            raise ValueError(f'{path} missing local sibling {name}')
    # Generated identifiers and literal paths have no string escapes.
    code = re.sub(r'"[^"]*"', '""', text)
    names = set(CALL.findall(code)) | set(DECL.findall(code))
    if '&' in code:
        names.add('&')
    if '*' in code and shape_product(code):
        raise ValueError(f'{path} uses * for sketch intersection')
    missing = (names - allowed) | (names & FORBIDDEN)
    if missing:
        raise ValueError(f'{path} lacks public syntax evidence for {sorted(missing)}')
    return text


def audit_tree(root):
    allowed = evidence()
    count = 0
    for path in root.rglob('*.part'):
        audit_file(path, allowed)
        count += 1
    if not count:
        raise ValueError(f'No programs under {root}')
    print(f'Checked {count} files in {root}')


def recording(folder):
    ids = (folder/'order.ids').read_text().splitlines()
    for path in (folder/'session-1').glob('*/*/*/*.part'):
        yield ids[int(path.parents[1].name)], path


def diagnostic(message):
    # Moving stock to a sibling can change the line and column alone.
    return re.sub(r'(PartUp declined source: )\d+:\d+: ', r'\1', message)


def reconcile(previous, before, after, original, runs):
    from release import changed, read_run, detail, write_results
    with previous.open() as f:
        rows = {r['id']: r for r in csv.DictReader(f)}
    assert len(rows) == 5217 and all(r['build'] == '0.2.12' for r in rows.values())
    allowed = evidence()
    audit_tree(after/'cases')
    selected = set(changed(before, after))
    old_calls = defaultdict(set)
    seen = set()
    for name in sorted({r['run'] for r in rows.values()}):
        folder = original/name
        ids = set((folder/'order.ids').read_text().splitlines())
        assert ids == {k for k,r in rows.items() if r['run'] == name}
        for key, path in recording(folder):
            seen.add(key)
            text = path.read_text()
            calls = set(CALL.findall(text))
            if '*' in text and shape_product(text):
                old_calls[key].add('*')
            old_calls[key].update(calls & EXTENSIONS)
            # The static export does not contain every later judge request.
            if old_calls[key] or 'abs' in calls:
                selected.add(key)
            if key not in selected:
                audit_file(path, allowed)
    assert all(k in seen for k,r in rows.items() if r['outcome'] == 'pass')
    before_pass = {k for k,r in rows.items() if r['outcome'] == 'pass'}
    dependent = {k for k in before_pass if old_calls[k]}
    print('Previous passes using extensions', len(dependent), Counter(n for k in dependent for n in old_calls[k]))
    for key, row in rows.items():
        # These columns describe the historical compiler run only.
        assert row.pop('full_outcome') == row['outcome']
        assert row.pop('full_result') == row['result']
        row.update(previous_build=row['build'], previous_language=row['language'],
                   previous_outcome=row['outcome'], previous_result=row['result'],
                   previous_extensions=' '.join(sorted(old_calls[key])))
    boolean = {k for k in dependent if old_calls[k] & EXTENSIONS}
    print('Previous passes using solid extensions', len(boolean), 'shape product only', len(dependent - boolean))
    # The final sketch run supersedes intermediate Boolean-only programs.
    sketch_ids = {k for k,v in old_calls.items() if '*' in v}
    assert runs[-1].name == 'sketch'
    assert set((runs[-1]/'order.ids').read_text().splitlines()) == sketch_ids
    rerun = set()
    attempted = set()
    for folder in runs:
        report = read_run(folder, '0.2.12')
        assert len(report) == len((folder/'order.ids').read_text().splitlines())
        if folder.name != 'sketch':
            assert not attempted.intersection(report)
            attempted.update(report)
        keep = set(report) if folder.name == 'sketch' else set(report) - sketch_ids
        assert not rerun.intersection(keep)
        rerun.update(keep)
        used = set()
        inferred = set()
        # Preserve secondary diagnostics even if the judge reports only
        # the first refusal. Several cases exercise both forms.
        findings = defaultdict(set)
        for key, path in recording(folder):
            if key not in keep:
                continue
            text = audit_file(path, allowed)
            used.add(key)
            if '&' in text or 'outside: true' in text or 'import("stock.part")' in text or 'plot(' in text:
                inferred.add(key)
            log = path.with_name('stderr.txt')
            if path.name == 'input.part' and log.is_file():
                errors = log.read_text()
                if 'import requires empty stock' in errors:
                    findings[key].add('193')
                if 'tool misses stock' in errors:
                    findings[key].add('194')
                if 'part dependency limit' in errors:
                    findings[key].add('195')
                if 'retraced planar inner wire' in errors:
                    findings[key].add('113')
        replay = folder.with_name(folder.name + '-occt')/'comparison.json'
        secondary = {x['id']:x for x in json.loads(replay.read_bytes())['cases']} if replay.exists() else {}
        no_export = set()
        for i, (key, mark) in enumerate(report.items()):
            if mark['outcome'] != 'timeout':
                continue
            first = list(folder.glob(f'session-1/*/{i:05d}/0001/input.part'))
            assert len(first) == 1
            if not first[0].with_name('output.step').exists() and not first[0].with_name('stderr.txt').exists():
                no_export.add(key)
        assert set(secondary) == {k for k,r in report.items() if r['outcome'] in ('fail','timeout')} - no_export
        for key in keep:
            mark = report[key]
            row = rows[key]
            outcome = mark['outcome']
            if outcome == 'pass' and key not in used:
                raise ValueError(f'No recorded program for {key}')
            reason = '' if outcome == 'pass' else detail(mark)
            issue = row['issue'] if reason and diagnostic(reason) == diagnostic(row['detail']) else ''
            if findings[key]:
                issue = ' '.join(sorted(findings[key] | set(issue.split())))
            if key in inferred or 'union' in old_calls[key]:
                row['category'] = 'inferred'
            if outcome != 'unsupported':
                row['blocked'] = ''
            row.update(run=folder.name, outcome=outcome, result=mark.get('result',''),
                       detail=reason, issue=issue, replay_of='', occt='', occt_detail='', step_sha256='')
            if key in no_export:
                row['occt_detail'] = 'First build timed out without a STEP export. No replay possible.'
            if key in secondary:
                review = secondary[key]
                assert review['quiddity']['outcome'] == outcome
                other = review['occt']
                row.update(replay_of=folder.name, occt=other['outcome'] + '/' + str(other['result']),
                           occt_detail=other['why'], step_sha256=' '.join(
                               k + '=' + v['sha256'] for k,v in review['exports'].items()))
    if rerun != selected:
        raise ValueError(f'Rerun mismatch {sorted(rerun ^ selected)[:10]}')
    passed = {k for k,r in rows.items() if r['outcome'] == 'pass'}
    assert not (dependent - rerun)
    flagged = sorted(k for k in passed if rows[k]['issue'])
    if flagged:
        raise ValueError(f'Passes with unresolved compiler diagnostics ({len(flagged)}) {flagged[:10]}')
    print('Rerun', len(rerun), 'recovered', len(passed & dependent),
          'lost', len(before_pass - passed), 'gained', len(passed - before_pass))
    print(Counter(r['outcome'] for r in rows.values()))
    write_results(list(rows.values()))


def pending_crossed_fillet(row):
    # The previous ledger predates the endpoint translation. Unequal closed
    # rims share the request name but still lack a faithful mapping.
    return (row['blocked'] == row['request'] == 'fillet_variable'
            and row['family'] == 'fillet-variable-dies-out-where-its-faces-touch'
            and row['outcome'] == 'unsupported')


def has_endpoint_fillet(src):
    """Require the actual final edit, since the stock alone uses inferred syntax."""
    number = r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?'
    point = rf'\[{number}, {number}, {number}\]'
    return bool(re.search(
        rf'\n  solid\d+ = fillet\(edges\(near: {point}\), '
        rf'\[{number}, {number}\], at: \[{point}, {point}\]\)\s*}}\s*\Z', src))


def release_selection(rows):
    """Keep passing controls, replacing lost ones from unrepresented families."""
    controls = {r['family']: k for k, r in rows.items()
                if r['sample'] == '1' and r['outcome'] == 'pass'}
    for k in sorted(rows, key=lambda key: hashlib.sha256(key.encode()).digest()):
        if len(controls) == 200:
            break
        if rows[k]['outcome'] == 'pass':
            controls.setdefault(rows[k]['family'], k)
    assert len(controls) == 200
    sample = set(controls.values())
    misses = {k for k, r in rows.items() if r['outcome'] != 'pass'
              and (not r['blocked'] or pending_crossed_fillet(r))}
    return sample, misses | sample


def release_issue(row, reason):
    """Match only confirmed diagnostics, even if the previous release stopped earlier."""
    if not reason:
        return ''
    if diagnostic(reason) == diagnostic(row['detail']) and row['issue']:
        return row['issue']
    for family, message, number in (
        ('fillet-over-limit', 'B18: accepted an act the input does not allow', '253'),
        ('fillet-spline-walls-at-a-sharp-corner', 'a rolling-ball fillet along a chain', '171'),
        ('fillet-spline-walls-chamfer-two', 'a chamfer along a curved edge', '173'),
        ('chamfer-spline-against-spline', 'first face must lie beside', '99'),
    ):
        if row['family'] == family and message in reason:
            return number
    if (row['id'] in {'spheroids-bd46f6929f7eb475', 'spheroids-7f3ba94be87361ea'}
            and 'STEP mass unavailable' in reason):
        return '200'
    if row['id'] == 'sweeps-twisted-45d01cd83ce270d5' and 'b ∖ a: "difference" took longer' in reason:
        return '206'
    if row['family'] == 'lofts-equal-sections' and 'loft ∪ box through STEP' in reason:
        return '149'
    if row['family'] == 'fillet-elliptic-foot-and-hole' and 'sections do not fit within' in reason:
        return '198'
    if row['family'] == 'random-chains' and re.search(
            r'/b[0-9-]*\.part:\d+:\d+: solid\d+: boolean removed all material', reason):
        return '199'
    return ''


def release_check(previous, version, runs, *, full=False, preflight=None):
    with previous.open() as source:
        rows = {r['id']: r for r in csv.DictReader(source)}
    assert len(rows) == 5217
    if preflight is not None:
        if full or version != '0.2.20':
            raise ValueError('The diagnostic preflight applies only to 0.2.20')
        required, sample = preflight
    else:
        sample, required = (set(), set(rows)) if full else release_selection(rows)
    if not runs:
        print(*sorted(required), sep='\n')
        return
    from release import read_run, detail, inventory
    if (full or preflight) and set(rows) != set(inventory):
        raise ValueError("Ledger must match the Springcraft inventory")
    allowed = evidence()
    seen = set()
    programs = 0
    configuration = None
    for folder in runs:
        marks = read_run(folder, version)
        if full or preflight:
            report = json.loads((folder/'report.json').read_bytes())
            settings = report['kernel'], report['unsupported']
            if configuration is not None and settings != configuration:
                raise ValueError(f'Configuration changed in {folder}')
            configuration = settings
        if len(marks) != len((folder/'order.ids').read_text().splitlines()) or seen.intersection(marks):
            raise ValueError(f'Duplicate case IDs in {folder}')
        seen.update(marks)
        used = set()
        edited = set()
        inferred = set()
        for key, path in recording(folder):
            src = audit_file(path, allowed)
            programs += 1
            if path.name == 'input.part':
                used.add(key)
                if pending_crossed_fillet(rows[key]) and has_endpoint_fillet(src):
                    edited.add(key)
            if ('outside: true' in src or '&' in src or 'plot(' in src
                    or re.search(r'import\("[^"]+\.part"\)', src)):
                inferred.add(key)
        replay = folder.with_name(folder.name + '-occt')/'comparison.json'
        reviews = {r['id']:r for r in json.loads(replay.read_bytes())['cases']} if replay.exists() else {}
        for i, (key, mark) in enumerate(marks.items()):
            row = rows[key]
            outcome = mark['outcome']
            if outcome == 'pass' and key not in used:
                raise ValueError(f'No program for {key}')
            reason = '' if outcome == 'pass' else detail(mark)
            if outcome == 'fail' and mark.get('why'):
                reason = mark['why']
            if key in edited:
                row['blocked'] = ''
                inferred.add(key)
            if outcome == 'pass' and row['blocked']:
                raise ValueError(f'Review unexpected pass for blocked ID {key}')
            issue = release_issue(row, reason)
            row.update(previous_outcome=row['outcome'], previous_result=row['result'],
                       previous_build=row['build'], previous_language=row['language'],
                       build=version, run=folder.name, outcome=outcome, result=mark.get('result',''),
                       issue=issue, detail=reason, replay_of='', occt='', occt_detail='', step_sha256='')
            if key in inferred:
                row['category'] = 'inferred'
            if outcome not in ('fail', 'timeout'):
                continue
            if key not in reviews:
                first, = folder.glob(f'session-1/*/{i:05d}/0001/input.part')
                assert outcome == 'timeout' and not first.with_name('output.step').exists()
                assert not first.with_name('stderr.txt').exists()
                row['occt_detail'] = 'First build timed out without a STEP export. No replay possible.'
                continue
            review = reviews.pop(key)
            assert review['quiddity']['outcome'] == outcome
            other = review['occt']
            row.update(replay_of=folder.name, occt=other['outcome'] + '/' + str(other['result']),
                       occt_detail=other['why'], step_sha256=' '.join(
                           k + '=' + v['sha256'] for k,v in review['exports'].items()))
        assert not reviews
    broken = {rows[k]['family'] for k in sample if rows[k]['outcome'] != 'pass'}
    # This preflight stops on regression without expanding the sample.
    expected = required if preflight else required | {k for k,r in rows.items() if r['family'] in broken}
    if seen != expected:
        raise ValueError(f'Expected {len(expected)} cases, missing {len(expected - seen)}, extra {len(seen - expected)}')
    for key,row in rows.items():
        if preflight and key not in seen:
            continue
        row['sample'] = int(key in sample)
        if 'previous_extensions' in row:
            row['extensions_before_audit'] = row.pop('previous_extensions')
        if key not in seen:
            row.update(previous_outcome=row['outcome'], previous_result=row['result'],
                       previous_build=row['build'], previous_language=row['language'])
    if full:
        print('Audited', programs, 'programs across', len(seen), 'cases')
        print('Regressions', sorted(k for k,r in rows.items()
                                    if r['previous_outcome'] == 'pass' and r['outcome'] != 'pass'))
    else:
        print('Retested', len(seen), 'broken families', sorted(broken))
    print('Changes', Counter((rows[k]['previous_outcome'], rows[k]['outcome']) for k in seen))
    print('Passes by build and category' if full else 'Provisional passes by build and category',
          Counter((r['build'],r['category']) for r in rows.values() if r['outcome']=='pass'))
    with open('results/provisional.csv', 'w') as out:
        writer = csv.DictWriter(out, fieldnames=list(next(iter(rows.values()))), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows.values())


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest='mode', required=True)
    modes.add_parser('check').add_argument('root', type=Path)
    merge = modes.add_parser('merge')
    for arg in ['previous','before','after','original']:
        merge.add_argument(arg, type=Path)
    merge.add_argument('runs', nargs='+', type=Path)
    for name in ('release', 'full'):
        check = modes.add_parser(name)
        check.add_argument('previous', type=Path)
        check.add_argument('version')
        check.add_argument('runs', nargs='*', type=Path)
    args = cli.parse_args()
    if args.mode in ('release', 'full'):
        release_check(args.previous, args.version, args.runs, full=args.mode == 'full')
    elif args.mode == 'check':
        audit_tree(args.root)
    else:
        reconcile(args.previous, args.before, args.after, args.original, args.runs)
