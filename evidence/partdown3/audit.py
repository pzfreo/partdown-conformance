"""Offline observations on hash-pinned public documents. No compiler or judge."""

import argparse
from collections import Counter
import csv
import hashlib
from math import hypot, pi, sqrt
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def records(name):
    with (HERE / name).open(newline="") as stream:
        yield from csv.DictReader(stream)


def read(row, folders):
    name = row["link"].split("/")[-1]
    digest = row["sha256"]
    assert "/blob/" + row["commit"] + "/" in row["link"]
    assert row["date_utc"] and row["repository_licence"]
    for folder in folders:
        for path in (folder / digest, folder / name):
            if path.is_file():
                raw = path.read_bytes()
                if hashlib.sha256(raw).hexdigest() == digest:
                    return raw.decode("utf8")
    raise ValueError("Missing or changed file " + row["link"])


def syntax(texts, version):
    calls, keys, stats = Counter(), Counter(), Counter()
    for raw in texts:
        text = re.sub(r'//[^\n]*|"(?:[^"\\]|\\.)*"', '""', raw)
        assert re.search(r'(?m)^\s*partdown\s+' + str(version) + r'\b', text)
        calls.update(set(re.findall(r'\b(\w+)\s*\(', text)))
        keys.update(set(re.findall(r'\b(\w+)\s*:', text)))
        for op, label in [('=', 'untyped'), (':', 'typed')]:
            n = len(re.findall(r'\bparam\s+\w+\s*' + op, text))
            stats[label] += n
            stats[label + '_files'] += int(n > 0)
        for pattern, label in [(r'\bparam\s+\w+\s*=\s*-?[0-9.]+\s*mm\b', 'mm_defaults'),
                               (r'\bspread\([^\n]*stagger:', 'spread_stagger'),(r'\b\d+(?:\.\d+)?\s*mm\b','mm'), (r'\bGPa\b','GPa'),
                               (r'\bmaterial\b','material'), (r'\bmade by\b','made'),
                               (r'\bthread\s*:', 'thread'), (r'\bstagger\s*:\s*true','stagger'),
                               (r'\bkg/m3\b','kg/m3')]:
            matches = re.findall(pattern, text)
            stats[label] += len(matches) if label == 'mm_defaults' else bool(matches)
    print("Partdown", version, dict(stats))
    return calls, keys


def geometry(text):
    # Specific to the single-line STEP entities in these pinned publications.
    entities = {int(i): (t, s) for i,t,s in re.findall(
        r"^#(\d+)=(\w+)\((.*)\);$", text, re.M)}

    def refs(i):
        return [int(x) for x in re.findall(r'#(\d+)', entities[i][1])]

    def xyz(i):
        return tuple(round(float(x), 6) for x in entities[i][1].split('(')[-1].strip(')').split(','))

    vertices, surfaces = [], []
    for i,(kind,s) in entities.items():
        if kind == 'VERTEX_POINT':
            vertices.append(xyz(refs(i)[0]))
        if kind in ('CYLINDRICAL_SURFACE','TOROIDAL_SURFACE',
                    'DEGENERATE_TOROIDAL_SURFACE','CONICAL_SURFACE'):
            origin, normal, *_ = refs(refs(i)[0])
            radii = tuple(round(float(f), 6) for f in s.split(',')[2:] if f not in ('.T.', '.F.'))
            surfaces.append((kind, xyz(origin), xyz(normal), radii))
    return vertices, surfaces


def check(files):
    part_names = {k[:-5]: re.search(r'part "([^"]+)"', v)[1]
                  for k,v in files.items() if k.endswith('.part')}
    assembly = files['RAVEN-AMPS-head-assembly.step']
    used = re.findall(r'part\("([^"]+)\.part"\)', files['main.asm'])
    actual = re.findall(r"=NEXT_ASSEMBLY_USAGE_OCCURRENCE\('[^']*','([^']+)'", assembly)
    assert Counter(actual) == Counter(part_names[k] for k in used)
    assert len(used) == 30 and len(set(used)) == assembly.count('=MANIFOLD_SOLID_BREP(') == 16
    print("design,schema,solids,faces,M3_notes")
    geo = {}
    for key,text in sorted(files.items()):
        if not key.endswith('.step'):
            continue
        name = key[:-5]
        n = text.count('=MANIFOLD_SOLID_BREP(')
        assert n == text.count('=CLOSED_SHELL(')
        if text != assembly:
            assert n == 1 and "=PRODUCT('" + part_names[name] + "'," in text
            geo[name] = geometry(text)
        schema = 'AP242' if 'AP242_MANAGED' in text else 'AP214'
        assert schema == 'AP242' or 'AUTOMOTIVE_DESIGN' in text
        print(name, schema, n, text.count('=ADVANCED_FACE('), text.count("'M3 THREAD'"), sep=',')
    assert len(geo) == 12
    radii = {k: Counter(r for _,_,_,r in surfaces) for k,(_,surfaces) in geo.items()}
    assert radii['tray'][1.5,] == radii['tray'][3.,] == 4
    tray = geo['tray'][0]
    assert {(-175.2,-97.,25.),(-176.7,-97.,25.)} <= set(tray)
    assert [(min(a),max(a)) for a in zip(*tray)] == [(-176.7,176.7),(-111,111),(0,116)]

    # Predict every hex vertex from the source, then match both skins of both walls.
    verts = set(geo['cover'][0])
    pitch = 7.6
    for j in range(-4,5):
        count = 19 - j%2
        for i in range(count):
            y = (i-(count-1)/2)*pitch
            z = 64 + j*pitch*sqrt(3)/2
            for sign in (-1,1):
                for dy,dz in [(sqrt(3),3),(sqrt(3),-3),(2*sqrt(3),0)]:
                    for x in (-178,-176.8,176.8,178):
                        assert (x,round(y+sign*dy,6),round(z+dz,6)) in verts
    for k,n in [('front_panel',4), ('rear_panel',4), ('knob',1)]:
        assert radii[k][1.25,] == files[k+'.step'].count("'M3 THREAD'") == n
    for k,side in [('front_panel',-1), ('rear_panel',1)]:
        assert radii[k][3.2,round(pi/4,6)] == radii[k][1.7,round(pi/4,6)] == 4
        assert sum(c[1] == side*115 for t,c,n,r in geo[k][1] if r[0] == 3.2) == 4
    rear = geo['rear_panel'][1]
    assert {c[0] for t,c,n,r in rear if r == (4.85,)} == {-20,-50,-80,-110}
    assert any(c == (-148,115,42) and r == (3.25,) for t,c,n,r in rear)
    assert radii['key_cap'][2.,.8] == radii['bumper'][1.,5.] == 4
    assert radii['power_key'][8.,1.] == 1
    assert radii['knob'][1.6,] == 30
    # Minor CCW chord from (0,19.8) to (14,21) with radius 60.
    length = hypot(14,1.2)
    scale = sqrt(60**2-length**2/4)/length
    center = (0,0,round(20.4+14*scale,6))
    assert any(c == center and r == (round(7-1.2*scale,6),60)
               for t,c,n,r in geo['knob'][1] if t == 'DEGENERATE_TOROIDAL_SURFACE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raven', type=Path)
    parser.add_argument('--baseline', type=Path, nargs='+')
    args = parser.parse_args()
    if not __debug__:
        raise ValueError('Assertions required')
    files = {r['link'].split('/')[-1]:read(r,[args.raven]) for r in records('raven.csv')}
    assert len(files) == 30
    calls, keys = syntax((v for k,v in files.items() if not k.endswith('.step')),3)
    check(files)
    if args.baseline:
        old, labels = syntax((read(r,args.baseline) for r in records('baseline.csv')),2)
        print('Unseen call names',sorted(calls.keys()-old.keys()))
        print('Unseen labels',sorted(keys.keys()-labels.keys()))
        print('Calls by distinct file (v2, v3)', {k:(old[k],calls[k]) for k in sorted(calls)})
