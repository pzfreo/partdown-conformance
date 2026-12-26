# Equal-radius fillets on closed chains

26 December 2026 UTC. All six requests in this family passed the original
Springcraft judge at 1e-7 with [PartUp 0.2.6 main 16b827ee](../main16b8/README.md#reproduce)
and Quiddity 0.7.3. This resolves the equal-radius portion of
[pilot 122](../../results/pilot122/README.md).

## Why a single fillet is faithful

[Springcraft's API](../../upstream/doc/api.md#fillet_variable) specifies
that a closed chain has no end, requires equal radii and gives the
ordinary fillet at that radius. For the linear law, the radius at
fraction t is (1−t)r + tr = r independently of the chosen start.
The [generator](../../upstream/suite/src/generate/limits.rs#L271-L344)
supplies the edge and start as two points on the top rim of a cylinder.
The original review overlooked this explicit closed-chain rule.

The worker accepts this form only on an unedited cylinder with two
supplied points and exactly equal finite positive radii. Its two
boundary chains are closed circles. It retains the complete request,
including the start, and passes the original edge point to PartUp.
The [standalone file](../../suite/cases/equal-variable-fillet-on-a-closed-chain-0799c9ba599eacda/edit.part)
uses one native tube and one
[Partdown 2 point-selected fillet](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/finishes.md#multiple-point-selectors)
(Apache-2.0, accessed 26 December 2026 UTC). Neither the choice of
chain nor the fit of the ball is decided by a reader. The [offline
test](../../tests/results.rs) independently verifies both input points
on each rim, checks the emitted selector and radius, and verifies
the archived source hashes.

## Pilot and expansion

The [pilot report](record.json) contains the first, upper middle and
last sorted IDs in each of three families. Three equal-radius rim
requests passed. Three unequal-radius rims and three open-chain
variable fillets stopped as unsupported. The unsupported status earns
no credit even when a geometric refusal would be required. The ledger
uses the [three passing rows](../../results/pilot122/closed-rim/record.json)
with pilot metadata, followed by the [three additional passes](../../results/round122/closed-rim/record.json).
The 47 other variable fillets in the [input audit](../one-radius/arguments.csv)
all have unequal radii and remain unresolved.

## Independent mass checks

For cylinder radius R, height h and round radius r let b = R − r.
The removed meridian is an r by r square less a quarter disk. Its area
is r²(1 − π/4). Its first moment relative to the inner side is
r³/2 − r³/3 = r³/6. Rotating about the cylinder axis gives

    V = πR²h − 2π[b r²(1 − π/4) + r³/6].

The two disks, shortened cylindrical wall and quarter torus give

    A = π(R² + b²) + 2π[R(h − r) + r(bπ/2 + r)].

The [six measurements](measures.csv) differ by less than 5e-13 mm³
and 2e-13 mm² respectively. These calculations check the first edit
export independently. All Springcraft tests, including moved inputs,
retain their own judge results and tolerances.

## Reproduce at repository root

Set PARTUP to the pinned executable. The last two commands check the
saved measurements and the offline input audit.

~~~bash
set -euo pipefail
d=pilots/closed-rim
w=$(mktemp -d)
cargo build --locked --release --bins
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/nine" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/last" "${flags[@]}"
node "$d/check.mjs" "$w/nine" "$w/last" | cmp - "$d/measures.csv"
cargo test --locked --release --test results equal_rim_radius
~~~
