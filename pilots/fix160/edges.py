"""Measure the same stock edges as before #160, without rerunning cases."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).parent
with (root.parent / 'cubic/edges.csv').open() as stream:
    points = {row['id']: [float(row[k]) for k in 'xyz'] for row in csv.DictReader(stream)}
assert len(points) == 44
requests = []
for batch in ['pilot', 'remaining']:
    recording = Path(sys.argv[1]) / batch
    report = json.loads(gzip.decompress((root / (batch + '.json.gz')).read_bytes()))
    assert json.loads((recording / 'report.json').read_bytes()) == report
    sources = {}
    for path in recording.glob("session-*/*/*/*/input.part"):
        sources.setdefault(path.read_bytes(), []).append(path.parent)
    for case in report["cases"]:
        case_id = case['id']
        if case_id not in points:
            continue
        folder = Path('suite/cases') / case_id
        edit = (folder / 'step-01.part').read_bytes()
        base = (folder / 'base.part').read_bytes()
        call, = sources[edit]
        prev = call.parent / f'{int(call.name)-1:04}'
        assert (prev / 'input.part').read_bytes() == base
        step = prev / 'output.step'
        sha = hashlib.sha256(step.read_bytes()).hexdigest()
        requests.append((case_id, batch, sha, str(step), points.pop(case_id)))
assert not points
def query(program, lines):
    return subprocess.check_output(['target/release/' + program],
                                   input=''.join(line+'\n' for line in lines), text=True).splitlines()
q = query('examples/edge_gap', (json.dumps([p,pt]) for *_,p,pt in requests))
o = query('edge-gap-occt', (' '.join(map(str,[p,*pt])) for *_,p,pt in requests))
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['id','batch','stock_sha256','x','y','z','quiddity64_mm','quiddity256_mm','occt_mm'])
for (case_id,group,sha,path,pt), pair, gap in zip(requests,q,o,strict=True):
    writer.writerow([case_id,group,sha,*pt,*pair.split(),gap])
