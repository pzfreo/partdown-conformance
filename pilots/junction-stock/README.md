# Boolean junctions and unequal closed fillets

On 26 December 2026 UTC [PartUp 1ce74656](../main1ce7/README.md)
built the standalone Partdown 2 stock for the remaining 39 finish
requests and one passing control. Quiddity 0.7.3 found a single valid
solid with positive mass properties on each export. The original
requests remain open at the edit. No Springcraft score changes.

[Selection](select.mjs) subtracts the [previous 286](../finish-stock/README.md)
from all 325 open first-operation finish gaps outside the hold.
Each pilot takes the first, middle and last sorted IDs per family.
Only two ring-on-ring requests need two distances. The third slot
uses the stock of the already passing single-distance ring-on-ring
case ending 24458ab88e59df7e. It contributes one extra edge point.
The original judge was never invoked for these diagnostics.

| Round | Families | Open requests | Records |
|---|---|---:|---|
| 1 | G2 post foot, unequal post feet, conic square hole | 4 + 4 + 3 | [Pilot](pilot1.jsonl), [expansion](remaining1.jsonl) |
| 2 | Off-axis pairs, pipe tees, surface pairs | 4 + 3 + 5 | [Pilot](pilot2.jsonl), [expansion](remaining2.jsonl) |
| 3 | Ring pairs, closed chains, dying rounds | 2 + 6 + 8 | [Pilot with control](pilot3.jsonl), [expansion](remaining3.jsonl) |

## Findings

The [reader](../../examples/junction_stock.rs) recovers the supplied
points and dimensions from the original generator, including single-act
chains absent from the archived feature field. It restricts curve
projections to the STEP edge interval and considers endpoints. It also
checks face domains and, on a missed trim, the faces incident to bounded
edges through the point. Indices are local to each STEP read. The largest
location residual was 2.08 × 10⁻⁸ mm or less, within Springcraft's
[10ε rule](../../upstream/doc/api.md#fillet). Quiddity classified all
75 open-case points and the control point on the boundary.

* All 47 open edge selections matched unique edges. The four multi-foot
  requests each need two or four distinct radii in one operation.
  A series of separate edits would change what is tested. G2 and conic
  requests supply independent centre or shoulder parameters.
* All 14 unequal chamfers have a reference face incident to the chosen
  edge. On the three [pipe tees](../../upstream/suite/src/generate/curved.rs#L1616-L1653)
  the reference [10, 0, 6] is on a seam of the radius-six horizontal
  cylinder. The vertical tool is centred on the z axis with radius at
  most 4.8, so it cannot reach that point. The bounded seam gives one
  distinct incident face. The records retain its boundary edge index.
  The two setbacks still need assignment to opposite sides.
* The eight [dying rounds](../../upstream/suite/src/generate/crossed.rs#L368-L409)
  start at an endpoint shared by three edges. The edge point selects
  the chain uniquely. The second point supplies direction. Both radius
  orders occur, so replacing the law by a constant loses information.
* The six [closed cylinder requests](../../upstream/suite/src/generate/limits.rs#L297-L318)
  put both points on the same top circle and supply unequal radii.
  The offline check also compares each cylinder's volume and surface
  area with πR²h and 2πR(R+h). [Springcraft](../../upstream/doc/api.md#fillet_variable)
  requires equal radii for a closed chain. A successful refusal requires
  a faithful request reaching PartUp. These six cannot be credited from
  a harness check. The [six equal cases](../closed-rim/README.md) already pass.

The [language review](../../evidence/blend-gaps.md) does not establish
the needed arguments. All 39 stay B pending public evidence. The Boolean
checks establish validity and witness placement only. They do not give
an independent integral for every Boolean volume.

## Reproduction

From the repository root with PARTUP set to the pinned CLI, the first
command checks the archived results offline. The remaining commands
create fresh exports in a new directory. STEP hashes can vary with time.

~~~bash
set -euo pipefail
d=pilots/junction-stock
node "$d/check.mjs"
cargo build --locked --release --example junction_stock
w=$(mktemp -d)
cp "$d"/*.mjs "$d"/*.ids "$w/"
for group in pilot1 remaining1 pilot2 remaining2 pilot3 remaining3; do
  bash pilots/face-stock/build.sh "$d/$group.ids" "$w/$group" --finishes
  target/release/examples/junction_stock "$w/$group" > "$w/$group.jsonl"
done
node "$w/check.mjs"
~~~
