"""Check boundary classifications on the identical, unedited STEP bytes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

folder = Path(sys.argv[1])
for line in sorted(Path(sys.argv[2]).read_text().splitlines()):
    name, digest, valid, mass, points = json.loads(line)
    if not points:
        continue
    path = folder / (name + '.step')
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    coords = [' '.join(map(str, p)) for p, _, _ in points]
    question = f'{path}\nclassify 1e-7 {len(coords)} {" ".join(coords)}\n'
    version, response = subprocess.check_output(
        ['target/release/occt-measure'], input=question, text=True).splitlines()
    assert version == "OCCT 7.8.1"
    states = json.loads(response)
    assert len(states) == len(points)
    print(json.dumps([name, digest, states], separators=(',', ':')))
