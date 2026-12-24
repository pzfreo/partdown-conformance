# Joined boxes, stopped treatments and affine boxes

The [nine selected IDs](selection.csv) passed at 1e-7 in the original
Springcraft judge and again from [standalone files](cases) without the
translator. [Outcomes](outcomes.csv) cover 36 requests and 30 programs.
All nine were unsupported in the combined run. No other family members
were tested here. Use the [wheel and benchmark pins](../healing/compiler.json).

## Selection before execution

Using the frozen inventory and combined unsupported IDs, take the lowest ID
in each of the three most frequent direct box-union fillet generators.
The original judge archive contains 39 such cases under the fillets category
and two more direct box unions under chamfers. The historical count of 40
uses the first operation as its description. The selected generators account
for 12, eight and eight IDs. For partial and successive selections take the
first stopped chamfer, stopped fillet and fillet down the crease of two
earlier rounds. For affine boxes take the two lowest stretches and the only
transform-limit box. This deliberately probes planar stock. The other 40
affine cases have curved stock. These samples cannot estimate a family score.

## Independent constructions

The [translator](../contacts.py) uses the documented [placed sketches,
through arcs and full turns](../../../evidence/README.md) with finite
extrusions and cuts. It consumes modelling requests alone. The original
judge retains the measurements and classification checks. The relevant
contracts are in the pinned Springcraft suite under src/generate in
rolling.rs, curved.rs, eaves.rs and crease_run.rs, and in src/run.rs
for the affine checks.

| Sample | Construction |
| --- | --- |
| Low step | For radius r and step height g use reach t = min(g,r). A centre r below the top needs horizontal setback √(2rt−t²) by the circle equation. The cutter ends at the step foot when g < r. |
| Convex to concave | Split each line at the saddle where the supporting walls change. The four selected convex spans each lose a square less a quarter disk. Continuing across the saddle would cut the wrong quadrant. |
| Lone eave | Add a concave section across the wall width and remove a convex section across the wider cap. The gap 1.90149 exceeds the sum of radii 1.40663. Overlapping treatments remain unresolved. |
| Stopped chamfer and fillet | Restrict the tool to the 30-unit arm ending at the inner wall. Lost volume equals length times r²/2 for the bevel or (1−π/4)r² for the fillet. The other arm stays full height. |
| Successive crease | The first two cuts intersect along the crease. When the third radius equals both earlier radii the centre locus contracts to a point. Replace the corner cube with the matching ball octant. The rest of the ball is inside the stock. Unequal radii need another construction. |
| Two stretches and one transform limit | Map the origin and three box edge vectors. Each pair of opposite faces has normal given by the cross product of the other two mapped vectors. Orient it by its dot product with the remaining vector, including reflections. Intersect the six half spaces using finite cuts of an enclosing cube. Volume is the absolute scalar triple product of the mapped edges. |

## Reproduce

Use the [bridge setup](../healing/README.md) with the observed feature and
a supplied executable. The contacts mode enables the affine request only
for this pilot. No extra Partdown syntax is used.

```sh
python3 -B observed/families/rims.py target/new-contacts --pilot contacts
python3 -B observed/families/rims.py observed/families/contacts --pilot contacts --replay-only
```
