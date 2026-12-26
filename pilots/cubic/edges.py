"""Match archived PartUp calls by their exact sources and ask both STEP readers."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

root = Path(__file__).parent
work = Path(sys.argv[1])
work.mkdir(exist_ok=True)
requests = []
for group in ['0', '1', '2', '3', 'selection']:
    name = group if group == 'selection' else 'expand-' + group
    report = json.loads(gzip.decompress((root / (name + '.json.gz')).read_bytes()))
    with tarfile.open(Path(sys.argv[2]) / f'cubic-expansion-{group}.tgz') as archive:
        def data(key):
            return archive.extractfile(key).read()
        assert json.loads(data('primary/report.json')) == report
        stocks = {}
        for f in archive.getnames():
            if f.startswith('primary/session-') and f.endswith('/input.part'):
                stocks.setdefault(data(f), []).append(Path(f).parent)
        for case in report['cases']:
            if case['outcome'] != 'refused':
                continue
            case_id = case['id']
            folder = Path('suite/cases') / case_id
            edit = (folder / 'step-01.part').read_bytes()
            base = (folder / 'base.part').read_bytes()
            point = json.loads(case['why'].split('no edge at ')[1])
            assert point in [json.loads(p) for p in re.findall(r'edges\(near: (\[.*?\])', edit.decode())]
            hits = stocks[edit]
            assert len(hits) == 1, (case_id, hits)
            call = hits[0]
            assert case['why'].split('failed: ')[1] in data(str(call / 'stderr.txt')).decode()
            prev = call.parent / f'{int(call.name)-1:04}'
            assert prev in stocks[base], (case_id,prev)
            step = data(str(prev / 'output.step'))
            path = work / (case_id + '.step')
            path.write_bytes(step)
            requests.append((case_id, group, hashlib.sha256(step).hexdigest(), str(path), point))

assert len(requests) == len(set(r[0] for r in requests)) == 44
def query(program, lines):
    return subprocess.check_output(['target/release/' + program],
                                   input=''.join(line+'\n' for line in lines), text=True).splitlines()
q = query('examples/edge_gap', (json.dumps([p,pt]) for *_,p,pt in requests))
o = query('edge-gap-occt', (' '.join(map(str,[p,*pt])) for *_,p,pt in requests))
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['id','batch','stock_sha256','x','y','z','quiddity64_mm','quiddity256_mm','occt_mm'])
for (case_id,group,sha,path,pt), pair, gap in zip(requests,q,o,strict=True):
    writer.writerow([case_id,group,sha,*pt,*pair.split(),gap])
