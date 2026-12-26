# Preserving invalid profile inputs

26 December 2026 UTC. [Thirteen inputs](inputs.csv) in round 104
remain B. The [original records](../../../../results/pilot104/README.md)
carry no refusal credit for these cases. No compiler call is justified
until the requested path or boundary list can reach the constructor.

## Why 450° matters

[Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L506-L514)
requests one arc starting at zero and advancing 5π/2, then the chord
back to its start. Two cases extrude it and one revolves it. The latter's
full solid revolution is independent of the profile arc angle.

The first quadrant is traversed twice. For comparison, a 90° arc joins
the same endpoints counterclockwise once. Selecting the circular arc
through the halfway point of the request (225°) instead gives a clockwise
270° arc. Both substitutes have a simple boundary with the closing chord.
Neither retains the overlap the [refusal rule](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#L1328)
requires the compiler to detect. Splitting the arc would also replace
a single input segment with a different segment list. The translator
test arc_must_preserve_the_number_of_turns guards the distinction.

## Ten ordered boundary lists

| Profiles | Extrude | Revolve | Why region subtraction loses the input |
|---|---:|---:|---|
| Outside circular hole | 4 | 0 | The hole lies beyond the square in both coordinates. Removing it changes nothing. |
| Circle at a square corner | 2 | 1 | Centred at the corner with radius smaller than either side, the circle crosses both incident sides. Subtraction would make a notch. |
| Ellipse across a circle | 2 | 1 | The right vertex lies outside and both neighbours lie strictly inside. Each connecting conic crosses the circle. Subtraction would clip the boundary. |

The [input check](check.mjs) verifies the signs in each profile's
local coordinates, including shifted revolution profiles. Positive
conic weights keep the rational curves continuous. The scale column
records the arc radius, outside-hole square width, corner circle
radius or outer circle radius divided by five, respectively.
Use the original raw profile mode for these requests. The harness
cannot turn a locally detected invalidity into a B18 pass.

## Public syntax reviewed

Accessed 26 December 2026 UTC. The [Partdown 2 path guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/paths.md)
and [region guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/profiles.md)
at PartUp 16b827ee (Apache-2.0) document a through point, centre with
direction, or radius with direction, and operations on sketch regions.
They leave winding count and unprocessed multi-loop input unresolved.

The [file register](designs.csv) pins each public source link and Git
blob. For these two projects the dates below are commit dates in UTC.
This was a syntax check only. No STEP was used or compiler behaviour
inferred. Blank argument fields mean no arc calls found.

* Partdown 2, [zertechleba](https://github.com/zertechleba/drzak-toaletniho-papiru-1541),
  [CC BY 4.0](https://github.com/zertechleba/drzak-toaletniho-papiru-1541/blob/a4529f6eba1307870f7419d2eb82f68f02ef068d/LICENSE),
  a4529f6e, 26 December 2026. No arc calls in nine source files.
* Partdown 3, [dl9msr](https://github.com/dl9msr/dl9msr-shack-schild),
  [CC BY-SA 4.0](https://github.com/dl9msr/dl9msr-shack-schild/blob/62d53c778ec07d674e30785f9609b5d7ac011060/LICENSE),
  62d53c77, 26 December 2026. Three files. The foot path uses radius
  with direction and three lettering strokes use through points.
  These observations are separate from Partdown 2.

Reproduce the input audit and translator checks from the repository root.

~~~sh
d=evidence/discovery/dec26/arcs
node "$d/check.mjs" | cmp - "$d/inputs.csv"
cargo test --release --locked --lib partdown::tests
~~~
