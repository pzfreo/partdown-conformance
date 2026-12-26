# Translated cylinder unions

26 December 2026 UTC. All 15 ring-of-pins requests passed B1 and both
B28 checks at 1e-7 on [PartUp 0.2.7](../README.md) and Quiddity 0.7.3.
Together with the [six translated boxes](../translated/README.md) this
covers every union_all in the pinned Springcraft selection. Coverage
of these patterns does not imply support for arbitrary collections.

## Why the translation applies

[Springcraft](../../../upstream/doc/api.md#union_all) explicitly describes
a pattern of translated copies as a union_all. The [Partdown 2 feature
guide](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference/features.md#unequal-spacing)
(PartUp bfd49f5ea9fd4b231e33618274abbf58b44f2207, Apache-2.0, accessed
2026-12-26 UTC) gives a single additive repeat over explicit world offsets.
The [serializer](../../../src/partdown.rs) checks exact equality apart from
origin and rejects duplicate offsets. Each cylinder uses the native
[two-station tube](../../../evidence/discovery/syntax-audit/cylinders.md).
The first origin lies away from zero. Offset subtraction is written into
the Partdown expression using the original coordinates. All supplied
origins remain in order, including tiny nonzero components. No circular
pattern or angular pitch is inferred by the adapter.

The judge controls the separate binary union sequence. Confirm the
[one-call interpretation](../../../upstream/doc/contract.md#what-an-adapter-may-do)
with Springcraft before publication. A union followed by subtraction
would be two operations. This review leaves the 33 difference_all
requests unresolved.

## Independent checks

The [nine controls](controls.csv) use unit-radius tubes 3 mm tall with
centres on a line or successive corners of a square. Spacing 3 separates
the solids. Spacing 1.5 makes adjacent discs overlap while opposite
corners remain disjoint. The two-pin chain and square prefix deliberately
share the same geometry. The square closes at four and has a central hole.

For two discs of radius r at distance d below 2r, put θ = acos(d/(2r)).
The common lens has area r²(2θ − sin(2θ)) from two sectors less the
triangles. Each pair removes 4rθ from the exposed perimeter. The
[ring generator](../../../upstream/suite/src/generate.rs#L7855-L7886)
has n pins on radius n/2. Only neighbours intersect, as verified from
the first and second chord lengths. Subtract n lenses from n discs
and n lost arc lengths from n circumferences. With section S, perimeter P
and height h the expected volume and area are Sh and 2S + Ph.

The [pilot](pilot.json) takes the first sorted ID at each size (8, 24
and 60). The [expansion](remaining.json) covers the other 12. The
[checker](check.mjs) compares every offset with the binary program,
checks the positions against the ring, verifies both masses to 1e-10
absolute and checks all three judge marks. [Hashes](calls.csv) bind
each stored program to the recorded CLI input and STEP output at calls
n+1 and 2n. The original reports are also indexed by their earlier
pilot88 and round88 groups. Timing fields refer to the complete runs.

## Reproduction

From the repository root with the pinned PARTUP executable and Node 24,
run the first two commands for offline verification. The remaining
commands run only the controls and selected IDs. Use fresh storage
for the CLI recordings. STEP timestamps may differ between builds.

~~~bash
set -euo pipefail
d=pilots/v027/tube-repeat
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
