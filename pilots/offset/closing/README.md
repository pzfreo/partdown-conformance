# Lowering a raised face to the adjoining shelf

26 December 2026 UTC. Five inward edits in `closing-offsets` passed the
unchanged Springcraft 3.1.1 judge at 1e-7 with
[PartUp 0.2.6 main 16b827ee](../../main16b8/README.md#reproduce)
and Quiddity 0.7.3. The other 19 expand into a recess outside the
original sketch. They remain in B.

## Direct operation

[Springcraft](../../../upstream/suite/src/generate.rs#L8948-L9018)
supplies a six-segment stair outline in the XZ plane extruded along
negative Y. Let the width be w, depth D, lower level t and raised
level h. The high shelf ends at x = s. The supplied point
(s/2, −D/2, h) lies inside the face swept by segment 4, indexed
from zero. Its requested signed offset t − h removes a strip of
volume s(h−t)D. The profile itself covers that entire strip in the
positive local extrusion direction. Use it as the unchanged mask.

The [Partdown 2 side offset guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/drilling.md#raise-or-recess-part-of-a-side)
(Apache-2.0, accessed 26 December 2026 UTC) documents selection by
segment and point, a signed distance and a sketch mask. The same
[local placement method](../README.md) also works for this nonidentity
input frame. For example, the first case has three standalone files.

1. [base.part](../../../suite/cases/closing-offsets-08c151b25c1b4c0b/base.part)
   builds the original stock in the supplied frame.
2. [edit-local.part](../../../suite/cases/closing-offsets-08c151b25c1b4c0b/edit-local.part)
   builds the same stock locally and performs one offset. Coordinates
   in the XZ sketch frame are (x,z,−y). The point still goes to PartUp.
3. [edit.part](../../../suite/cases/closing-offsets-08c151b25c1b4c0b/edit.part)
   imports that edit's STEP as input.step in the requested placement.
   The [index](../../../suite/cases/closing-offsets-08c151b25c1b4c0b/index.json)
   identifies the handoff. The placement follows
   [Springcraft's form translation rule](../../../upstream/doc/contract.md#what-an-adapter-may-do).

No second mask, cutting solid or replacement box is constructed.
The expected area 2(wt + wD + tD) and volume wtD follow from the
level surface after closure. Across all five original, moved and
STEP round-trip measurements, the maximum absolute discrepancies
were below 2.1e−13 mm² and 2.1e−13 mm³ respectively.

## Records and replay

The [initial pilot](pilot.json) covered the first, middle and last
inward closure, three invalid selectors and three established inward
side offsets. Both inward groups passed. The invalid selectors stayed
unsupported. After shortening the signed permutation in the original
selector expression, we compiled [all five](record.json) including
the pilots again. Only those five rows from that second report enter
the ledger, grouped under [pilot47](../../../results/pilot47/closing/record.json)
and [round47](../../../results/round47/closing/record.json). The
[hashes](sources.csv) cover 70 CLI calls. The check also compares each
primary file with its actual input and both placement handoffs byte
for byte. The pilot command now uses the shorter expression too.

Set PARTUP to the linked executable. Run from the repository root.

~~~bash
set -euo pipefail
d=pilots/offset/closing
w=$(mktemp -d)
cargo build --locked --release --bins
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/nine" "${flags[@]}"
target/release/partdown-corpus run "$d/all.ids" "$w/all" "${flags[@]}"
bash "$d/check.sh" "$w/all" | cmp - "$d/sources.csv"
cargo test --locked --release --test results closing_shelves
~~~
