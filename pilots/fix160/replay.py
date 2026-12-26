"""Index the two B15 misses as a single ordered stream for the OCCT reader."""
import gzip
import json
from pathlib import Path
import shutil
import sys

source, replay = map(Path, sys.argv[1:])
report = json.loads((source / 'report.json').read_bytes())
assert report == json.loads(gzip.decompress(Path(__file__).with_name('remaining.json.gz').read_bytes()))
assert report['environment']['threads'] == 4
misses = [c for c in report['cases'] if c['outcome'] in ('fail', 'timeout')]
assert len(misses) == 2
worker = replay / 'session-1' / 'indexed'
worker.mkdir(parents=True)
shutil.copytree(source / 'calibration', replay / 'calibration')
for index, case in enumerate(misses):
    assert case['family'] == 'fillet-turned-spline-rim'
    folder = Path('suite/cases') / case['id']
    edit = (folder / 'step-01.part').read_bytes()
    match, = [p.parent.parent for p in source.glob('session-*/*/*/*/input.part')
              if p.read_bytes() == edit]
    assert any(p.read_bytes() == (folder / 'base.part').read_bytes() for p in match.glob('*/input.part'))
    metadata = match.parent / 'version.txt'
    if not index:
        shutil.copyfile(metadata, worker / 'version.txt')
    assert metadata.read_bytes() == (worker / 'version.txt').read_bytes()
    shutil.copytree(match, worker / f'{index:05}')
    print(case['id'], match.relative_to(source))

# This is a replay index, never a replacement for the four-worker primary.
index = {k: report[k] for k in ['kernel', 'suite', 'contract', 'tolerance']}
index['cases'] = misses
index['environment'] = {'threads': 1, 'source_threads': 4}
(replay / 'report.json').write_text(json.dumps(index))
(replay / 'order.ids').write_text(''.join(c['id'] + '\n' for c in misses))
