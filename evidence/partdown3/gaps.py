"""Select outstanding IDs from published outcomes and isolated replay, without a run."""

from collections import Counter
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
FAMILIES = ROOT / 'observed/families'
# Freeze this review at the ten-family expansion.
STAGES = ['sections', 'healing', 'deletions', 'contacts']
STAGES += ['coverage/round' + str(i) for i in range(1, 6)]
STAGES += ['coverage/extend' + str(i) for i in (1, 2, 4, 5)]


def read(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


base = read(ROOT / 'results/combined/outcomes.csv')
unsupported = {r['id'] for r in base if r['outcome'] == 'unsupported'}
wins = {r['id'] for stage in STAGES for r in read(FAMILIES / stage / 'outcomes.csv')
        if r['outcome'] == 'pass' and r['result'] == '1e-7'}
remaining = unsupported - wins
assert len(base) == 5217 and len(wins) == 343 and wins <= unsupported
assert len(remaining) == 1386
groups = {r['id']: r['family'] for r in read(FAMILIES / 'inventory.csv')}
assert Counter(groups[k] for k in remaining) == Counter({
    r['family']: int(r['remaining_unsupported_without_isolated_pass'])
    for r in read(Path(__file__).with_name('coverage-at-review.csv'))
})
leads = {
    'fillet-top-loop-with-tight-corners': 4,
    'fillet-pocket-floor-loop-tight': 4,
    'shell-round-an-inside-corner': 3,
    'chamfer-top-loop-rounded': 4,
    'offset-tori-past-the-hole': 6,
}
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['family', 'generator', 'id', 'proposed_nine'])
for generator, n in leads.items():
    ids = sorted(i for i in remaining if i.rsplit('-',1)[0] == generator)
    assert len(ids) == n
    for rank, case in enumerate(ids):
        proposed = generator.startswith(('fillet-', 'shell-')) and rank < 3
        writer.writerow([groups[case], generator, case, int(proposed)])
