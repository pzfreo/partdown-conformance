# Fillets and chamfers on two cubes touching along an edge

26 December 2026 UTC. All 16 requests passed Springcraft 3.1.1 seed 1
on [PartUp 0.2.7](../README.md#reproduce) and Quiddity 0.7.3.
Eight edits beside the contact passed at 1e-7. Eight edits at the
contact passed by required refusal. The [earlier path builds](../../../results/pilot82/README.md)
had stopped at the stock.

## One outline, two visits to one vertex

The [public Partdown 2 profile guide](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference/profiles.md)
(Apache-2.0, accessed 26 December 2026 UTC) documents polygon(points)
closing the boundary. Use the supplied starts of the ordered straight
segments and check that each end equals the next start. A repeated
vertex remains in the list both times. This is [form translation](../../../upstream/doc/contract.md#what-an-adapter-may-do).
There is no decomposition, Boolean construction, point displacement
or alternate attempt in the worker. The guide establishes the syntax.
Acceptance of the point contact here is a PartUp observation.

[Springcraft's generator](../../../upstream/suite/src/generate/limits.rs#L178-L269)
gives a length s and two squares with disjoint interiors. Both traverse
counterclockwise and meet only at (s,s). Extrusion through s gives
volume 2s³, area 12s² and centroid (s,s,s/2). The [stock audit](mass.csv)
checks two valid solids on every actual export, including the stock
before each refused edit.

At the far edge (0,0,z), the lost cross-sectional area L is
(1−π/4)r² for a fillet and r²/2 for a chamfer. Perimeter decreases by
D = (2−π/2)r or (2−√2)r respectively. The [independent check](check.mjs)
compares the original, moved and STEP round-trip volume 2s³−Ls and
area 12s²−2L−Ds. Its 1e-9 absolute diagnostic bound does not change
any Springcraft check.

At (s,s,z) four faces meet. [Springcraft explicitly requires refusal](../../../upstream/doc/api.md#L188-L194)
of a blend there. The stock compiles before the edit. The worker passes
the unchanged point to the Partdown edge selector. The located kernel
message must name the final binding and report the exact ambiguous
point. The worker reports failed lookup. Springcraft awards B18.
An unsupported operation or a refusal while building stock earns no credit.

## What was run

The [nine direct polygon stock checks](stock.tsv) used three inputs
from each contact family and three genuine bow-tie crossings. All six
contact stocks built. Each bow tie was rejected at the intersection.
The judge runs use the suite's ordinary path form for those three
non-repeating crossing controls. They keep their earlier marks.

The [first judge run](before.json) passed the far edges but the worker
did not yet recognise located ambiguous-edge failures. The [repeat](record.json)
resolved all three, followed by [ten more cases](remaining.json).
Only the six repeated contact records and ten confirmations contribute
to the ledger. The [CLI hashes](calls.csv) cover both primary programs
for each contact. A blank final STEP hash means the edit was refused.

## Reproduce

Use the pinned CLI above and run from the repository root.

~~~bash
set -euo pipefail
d=pilots/v027/point-contact
node "$d/programs.mjs"
node "$d/check.mjs"
cargo build --locked --release --bins
w=$(mktemp -d)
bash "$d/build.sh" "$w/stock" | cmp - "$d/stock.tsv"
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/repeat" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
cargo run --quiet --locked --release --example contact_mass -- "$w/repeat" "$w/remaining" | cmp - "$d/mass.csv"
node "$d/check.mjs" "$w" | cmp - "$d/calls.csv"
~~~
