"""Match both standalone programs byte-for-byte to complete primary recordings."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile

root = Path(__file__).parent
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['id', 'session', 'batch_input', 'batch_step', 'ordered_input', 'ordered_step'])
digest = lambda value: hashlib.sha256(value).hexdigest()
for name in sys.argv[2:]:
    report = gzip.decompress((root / (name + '-report.json.gz')).read_bytes())
    matches = {}
    for row in json.loads(report)['cases']:
        if row['outcome'] != 'pass':
            continue
        n = int(row['ops'][0]['op'].split('×')[1])
        texts = [(root / path / (row['id'] + '.part')).read_bytes() for path in ['', 'each']]
        assert texts[0].count(b'    [') == n
        assert texts[1].count(b'difference(') == n
        assert texts[0] not in matches
        matches[texts[0]] = (row['id'], n, texts[1])
    archives = {}
    with tarfile.open(Path(sys.argv[1]) / (name + '-recording.tgz'), 'r|gz') as archive:
        for member in archive:
            if member.name == 'primary/report.json':
                assert archive.extractfile(member).read() == report
            m = re.fullmatch(r'primary/(session-\d+/\d+-\d+/\d+)/(\d+)/(input.part|output.step)', member.name)
            if not m:
                continue
            session, number, f = m.groups()
            calls = archives.setdefault(session, {})
            payload = archive.extractfile(member).read()
            key = (int(number), f)
            assert key not in calls
            calls[key] = payload if f == 'input.part' else digest(payload)
    results = []
    for session,calls in archives.items():
        for (number,f),src in calls.items():
            if f != 'input.part' or src not in matches:
                continue
            case_id,n,ordered = matches.pop(src)
            assert number == n+2
            assert calls[number+n, f] == ordered
            assert len(calls) == 2*(number+n)
            # Each intermediate call should match the prefix ending on its own difference.
            for i,match in enumerate(re.finditer(rb'  solid\d+ = difference\(.*?\)\n', ordered),1):
                assert calls[number+i, f] == ordered[:match.end()] + b'}\n'
            results.append([case_id,session,digest(src),calls[number,'output.step'],
                            digest(ordered),calls[number+n,'output.step']])
    assert not matches
    writer.writerows(sorted(results))
