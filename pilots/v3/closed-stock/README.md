# Closed shells on the original stock in Partdown 3

26 December 2026 UTC. Separate diagnostic results for PartUp 1ce74656
and Quiddity 0.7.3. The [nine pilots](pilot.csv) and [14 follow-ups](remaining.csv)
complete the initial stock checks for the remaining 23 closed shells.
The [other 14](../shells-2e65.csv) used 2e65acf4. No Springcraft passes
are claimed. The moved-stock edit remains on hold for all 37.

## Inputs and evidence

The [Partdown 2 guide and public Partdown 3 egg](../README.md#closed-shells)
distinguish an opening selector from wall alone. The [inward wall
argument](../README.md#closed-shell-dimensions-on-26-december-2026-utc)
supports the sign. The [PartUp preview](https://github.com/pzfreo/partup/blob/bfe0248924254670d5db97116923dfdf4de5c529/docs/guide/partdown-3/index.md#scope-of-the-preview)
documents shared operations across versions and a closed shell
(Apache-2.0, committed and checked 26 December 2026 UTC). The shared
[two-station tube](../../../evidence/discovery/syntax-audit/cylinders.md)
on four cylinders tests that documented PartUp interpretation in v3.
The shared forms alone do not establish universal language semantics.

The first, middle and last box, thin-wall puck and thick-wall puck
in frozen order made up the nine pilots. The other six boxes, four
pucks and four cylinders followed after successful checks.
Each box uses Springcraft's own extrusion from base.part. Each puck
uses its input profile on XZ and a full revolution. Each cylinder uses
its native tube with diameter and endpoints. Lengths carry mm.
The only edit is shell with the original positive wall and no openings.

## Independent measurements

For wall thickness t, subtract inner volume and add inner surface area.
The inner box dimensions decrease by 2t. For puck radius R, height H,
round radius r, the inside values are R−t, H−2t and max(0,r−t).
See [Springcraft's round transition](../../../upstream/suite/src/generate/edits.rs#L431-L457).
Let a = R−r. Between the rounds the radius is R for height H−2r.
At either end the radius is a + √(r²−z²) over 0 ≤ z ≤ r, measured
from the start of the round towards the cap. Integrating the disk area
and the circumference along the meridian gives

* V = π[R²(H−2r) + 2(a²r + πar²/2 + 2r³/3)]
* A = 2π[a² + R(H−2r) + 2r(πa/2 + r)]

Setting r to zero covers a sharp cylinder. The [reader](../../../examples/closed_stock.rs)
also requires one valid solid with resolved faces. It checks material,
boundary and void along normals on both skins, including surviving rounds.
All 666 point classifications agreed. Maximum absolute discrepancies
were below 5.7e−13 mm³ and 4.6e−13 mm². No judge tolerance was used
to change a verdict. There were no misses requiring secondary measurement.

## Reproduction

From the repository root with the pinned CLI in PARTUP, regenerate the
inputs offline. To reproduce the diagnostics explicitly, use a fresh
output directory and the CLI and reader commands shown below.

~~~bash
set -eu
d=pilots/v3/closed-stock
out=$(mktemp -d)
cargo build --release --locked --example closed_stock
for batch in pilot remaining
do
  node "$d/inputs.mjs" "$batch" "$out" > "$out/$batch.json"
  cmp "$d/$batch.ids" "$out/$batch.ids"
  while read -r id
  do
    cmp "$d/$id.part" "$out/$id.part"
    "$PARTUP" build "$out/$id.part" -o "$out/$id.step"
  done < "$d/$batch.ids"
  target/release/examples/closed_stock "$out/$batch.json" > "$out/$batch.csv"
done
~~~

## Prompt for the independent reviewer

> In a fresh session with no inherited history, use a clean checkout of
> pzfreo/partdown-conformance. Read AGENTS.md, CLEAN_ROOM.md, HANDOVER.md,
> README.md and evidence/README.md first. Independently verify public
> Partdown 3 syntax for applying a closed shell to Springcraft's moved
> stock. Start from the original requests behind pilots/v3/shells.
> Do not consult previous placement prototypes, prior caches, restricted
> sources, private comparisons, compiler code or ShapeKit runs. Respect
> the evidence holds. Record public links, commits, dates and licences.
> Derive original tests preserving every input frame, wall, selector,
> check and tolerance. Use standalone Partdown, PartUp build and Quiddity.
> Keep v3 separate. Report whether a fresh edit on the moved stock can
> be expressed and reproduced. Do not move an already edited result.
> Leave the hold in force for Paul. No full run, CI, publication or push.
