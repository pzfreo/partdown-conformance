# Unequal chamfer selectors, 26 December 2026 UTC

Separate Partdown 3 diagnostics on [PartUp 0.2.7](../../v027/README.md)
with Quiddity 0.7.3. No Springcraft inputs were edited or scored.
[Source hashes and measurements](measurements.csv) cover two rounds of
nine original controls.

## Why the 127 requests remain open

The [seed 1 input audit](arguments.csv) includes the supplied points and
amounts in order. It confirms the [earlier distance audit](../../one-radius/README.md)
and checks for repeated selectors. Equal numbers of coordinates and amounts
do not imply the same operation.

* [chamfer_distances](../../../upstream/doc/api.md#chamfer_distances)
  has 25 requests. Each selects three different edges incident at a box
  corner, one per axis. The [20 ordinary requests](../../../upstream/suite/src/generate.rs#L7103-L7124)
  assign three distinct values. The [five invalid requests](../../../upstream/suite/src/generate.rs#L9671-L9684)
  assign two equal values and one excessive distance. A single-distance
  edit loses the assignment. A sequence loses the simultaneous corner.
* [chamfer_two](../../../upstream/doc/api.md#chamfer_two) has 102 unequal
  pairs, with one edge point and one reference face point. The first
  setback runs on that face. 29 had a stock gap at the time. [23 later stock checks](../../fix160/references/README.md) leave six. Of the original
  73, four have an XY extrusion with both points exactly at the top height.
  The plane check is deliberately narrow and does not identify faces on
  arbitrary solids. The four are [elliptical drums](../../../upstream/suite/src/generate/rims.rs#L435-L481)
  with ID suffixes 6591b873e12f5667, 8935a74d20294572, aad87f16f17f5c2a
  and b3fd3cf4ae4230be. Their reference is (0,0,8). At the time two other top-plane
  candidates lack a periodic spline translation.

The [Partdown 2 guide](https://github.com/pzfreo/partup/blob/cc5c22ea7521b9539d808fca3e27b3fb13b7aa52/docs/guide/partdown-2/reference/finishes.md)
describes one distance. The [Partdown 3 guide](https://github.com/pzfreo/partup/blob/bfe0248924254670d5db97116923dfdf4de5c529/docs/guide/partdown-3/index.md#two-distance-chamfers)
describes a pair and named cap. Both revisions are Apache-2.0, dated
and accessed 2026-12-26 UTC. The latter calls this unavailable in v2
and identifies the order as a PartUp interpretation. These are
implementation documents. The [independent public sources](../README.md)
establish syntax, with distance ordering still open. No matching STEP
was located for the plate. We keep the primary evidence labels unchanged.
A named cap in these controls cannot by itself justify discarding a
Springcraft reference point or the moved-stock check.

## Two pilot rounds

For each row use ordered pairs (1,2), (2,1), (1,3) mm on 8 mm extrusions.
All successful exports were single valid, geometrically valid solids.
The [checker](check.mjs) tests volume, area and all centroid components
within 1e-7 scaled by max(1, absolute expectation). Each matched the
first setback on the cap and failed the reversed hypothesis.

| Round | Stock and selector | Result for all three |
|---|---|---|
| 1 | Rectangular plate, right top edge by midpoint, named top | Matched |
| 1 | Circular drum, top rim by point, named top | Matched |
| 1 | Elliptical drum, (0,6,8), named top | Ambiguous edge |
| 2 | Elliptical drum, (6,4.8,8), named top | Matched |
| 2 | Elliptical drum, entire named top rim, named top | Matched |
| 2 | Elliptical drum, (6,4.8,8), face by (0,0,8) | Expected face group |

The second ellipse point satisfies (6/10)² + (4.8/6)² = 1 and lies
inside a quadrant. The first is at an axis extremum where adjacent
edge pieces may meet. The observation does not establish a compiler
defect. The point-face syntax was previously observed for colour.
Its use as an along argument is an unconfirmed combination isolated
in the three point controls. No program retries another selector.

## Independent calculations

Let a denote the cap setback and b the vertical setback. The 20 × 12
block loses a triangular prism of volume 6ab centred at
(10−a/3,0,8−b/3). Subtract its first moment from that of the block.
Volume alone cannot identify order. Area changes by
12(√(a²+b²)−a−b)−ab including the two end triangles.

For the drums, S and P denote section area and perimeter. Integrate the
ellipse speed over a turn and check convergence on doubling the samples.
All tested insets are below the minimum radius of curvature 6²/10.
At fraction t of the bevel height the inner parallel section has area
S−Pat+πa²t² and perimeter P−2πat. Integrate the lost section over
z=8−b+bt for volume and weight by z for the first moment. The sloped
area is (P−πa)√(a²+b²). Add both caps and the remaining vertical area.

## Reproduce

Run from the repository root with the pinned PARTUP and Node 24.
The argument audit reads the generator only. The offline checker
accepts the archived measurements. For new exports compare the numerical
checks independently of STEP timestamps.

~~~bash
set -euo pipefail
d=pilots/v3/cap-controls
cargo run --locked --release --example chamfer_arguments | cmp - "$d/arguments.csv"
node "$d/check.mjs"
cargo build --locked --release --example inspect_export
w=$(mktemp -d)
for f in "$d"/*.part "$d"/selectors/*.part; do
    name=$(basename "$f" .part)
    if "$PARTUP" build "$f" -o "$w/$name.step" >"$w/$name.log" 2>&1; then
        target/release/examples/inspect_export "$w/$name.step" >"$w/$name.txt"
    fi
done
node "$d/check.mjs" "$w"
~~~
