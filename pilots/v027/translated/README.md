# A single union of translated extrusions

26 December 2026 UTC. All six Springcraft 3.1.1 seed 1 box patterns
passed B1 and both B28 checks at 1e-7 using [PartUp 0.2.7](../README.md)
and Quiddity 0.7.3. The [15 cylinder patterns](../tube-repeat/README.md) passed in a later round.
All 33 multi-tool differences remain B.

## Why this is the requested operation

[Springcraft's union_all definition](../../../upstream/doc/api.md#union_all)
explicitly identifies a pattern of transformed copies as a union of
the copies in one call. The [adapter rule](../../../upstream/doc/contract.md#what-an-adapter-may-do)
permits translating form. The worker receives every original tool.
For a box [Springcraft supplies](../../../upstream/suite/src/run.rs#L396-L404)
its own rectangular extrusion. The [Partdown 2 feature reference](https://github.com/pzfreo/partup/blob/0a1f052f945d418617dedd8c8f710c7f2c1bbae5/docs/guide/partdown-2/reference/features.md#unequal-spacing)
(PartUp 0a1f052f945d418617dedd8c8f710c7f2c1bbae5, Apache-2.0,
26 December 2026, accessed that day) documents a single additive
repeat with an explicit ordered list of world offsets, including zero.
It matches the [0.2.7 reference](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference/features.md#unequal-spacing).

The [translator](../../../src/partdown.rs) requires at least two extrusions,
exact profile, height and basis equality, distinct origins and the first
origin at zero. Every supplied origin therefore directly gives a list
entry. No pitch inference, regularisation, rearrangement or geometric
calculation is required. Different operands remain unsupported.
This is partial support for a native pattern union. It makes no claim
about arbitrary solids or how PartUp executes a repeat internally.

Compare the [single pattern](../../../suite/cases/patterns-91dc72ec578958ca/all.part)
with the [ordered binary calls](../../../suite/cases/patterns-91dc72ec578958ca/each.part).
Only [Springcraft](../../../upstream/suite/src/run.rs#L4056-L4089)
asks for the latter route. Both are complete documents. No model
is built outside the CLI. Preserve this narrow interpretation for
Springcraft review before publication.

## Independent checks

Nine local controls repeat a 4 × 3 × 2 mm extrusion two, three or four
times. At 6 mm spacing each solid has volume 24 mm³ and area 52 mm².
At 3 or 4 mm spacing the union has length L = 4 + (n−1) × spacing,
volume 6L and surface area 10L + 12. Quiddity found the expected number
of valid solids and masses in [all nine](controls.csv). These establish
the tested build's behaviour only.

The [pilot](pilot.json) takes the first sorted box ID for each size,
3, 20 or 120 boxes. The [expansion](remaining.json) covers three more.
For width w, depth d, height h and nx × ny boxes the [generator](../../../upstream/suite/src/generate.rs#L7836-L7856)
gives side lengths nx w, ny d and h. The [checker](check.mjs) verifies
every offset and both measured volumes and areas against this prism.
The 120-box case gave 300 mm³ and 370 mm² to rounding on both routes.
[Hashes](calls.csv) bind the two stored programs and outputs per ID
to calls n+1 and 2n after the n stock calls. The extra arithmetic checks
are independent of the judge. No score or tolerance was adjusted.

## Reproduction

First run the offline checks. For a fresh run use the pinned PARTUP,
built release binaries and inspect_export example. STEP timestamps may
differ across runs. Compare file hashes within a recording.

~~~bash
set -euo pipefail
d=pilots/v027/translated
node "$d/controls.mjs"
node "$d/check.mjs"
w=$(mktemp -d)
cargo build --locked --release --bins --example inspect_export
for f in "$d"/*.part; do
    "$PARTUP" build "$f" -o "$w/$(basename "$f" .part).step"
done
target/release/examples/inspect_export "$w"/*.step > "$w/measurements.txt"
node "$d/controls.mjs" "$w"
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/pilot" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
node "$d/check.mjs" "$w"
~~~
