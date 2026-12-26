# One selected chain and one radius

26 December 2026 UTC. Four post-foot edits passed Springcraft 3.1.1
at 1e-7 using [PartUp 0.2.6 main 16b827ee](../main16b8/README.md#reproduce)
and Quiddity 0.7.3. The original group also includes four G2 blends
and four setbacks. The [four one-wall setbacks](../one-wall/README.md) later passed. The G2 requests remain open.

## Why one ordinary fillet is exact

[Springcraft's protocol](../../upstream/protocol/src/lib.rs#L406-L424)
defines fillet_radii as one fillet call with a radius per selected chain.
[The input generator](../../upstream/suite/src/generate/posts.rs#L878-L901)
supplies one point for each foot. [This branch](../../upstream/suite/src/generate/posts.rs#L1698-L1728)
selects just the low x wall. On a sphere of radius R, the midpoint
station at wall x and transverse coordinate y has height
√(R² − x² − y²). The worker passes that supplied point unchanged to
the [Partdown 2 point selector](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/finishes.md#multiple-point-selectors)
(Apache-2.0, accessed 26 December 2026 UTC). The one rolling ball
takes the only element of the radii list. There is no second chain
or corner interaction to resolve. The standalone [example](../../suite/cases/blend-post-foot-on-a-ball-by-kind-2b889b2133042dcf/step-01.part)
uses Springcraft's supplied revolve and extrusion for the sphere and
box, then a union and a single fillet. No geometry is computed by
the harness.

## Scope and evidence

The [input audit](arguments.csv) reads seed 1 cases and one-step
chains, including requests whose stock does not yet translate.
It compares supplied values exactly. The value list preserves order.

| Request | IDs | Finding |
|---|---:|---|
| fillet_radii | 45 | Four singletons passed. The other 41 specify distinct values within a simultaneous call. |
| chamfer_distances | 25 | All need multiple distances in one call. |
| chamfer_two | 102 | Every pair differs. 29 requests also lack a stock translation. |
| fillet_variable | 53 | 47 unequal pairs. [Six closed chains](../closed-rim/README.md) passed under Springcraft’s explicit equal-radius rule. |

Three families contributed their first, upper middle and last sorted
fillet_radii IDs. The [original nine-case report](record.json) includes
six multi-chain controls from fillet-post-feet-on-a-ball and
fillet-uneven-corners. All six stopped at the unsupported mapping and
keep their original ledger entries. The [three successful rows](../../results/round122/single/record.json)
retain the pilot run metadata. The [remaining singleton](../../results/round122/single/last/record.json)
passed in a separate run. All [four IDs](all.ids) have byte-matched
stock and edit programs and [recorded STEP hashes](hashes.csv).

## Reproduce

From the root with the pinned PARTUP executable set, run the offline
audit and the two targeted selections.

~~~bash
set -euo pipefail
d=pilots/one-radius
w=$(mktemp -d)
cargo build --locked --release --bins
cargo run --locked --release --example finish_arguments | cmp - "$d/arguments.csv"
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/nine" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/last" "${flags[@]}"
bash "$d/check.sh" "$w/nine" "$w/last" | cmp - "$d/hashes.csv"
~~~
