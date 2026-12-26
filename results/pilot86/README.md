# Existing-solid transformations

[The audit](../../evidence/discovery/syntax-audit/paths-and-matrices.md)
checks the supplied matrix of every request. These include 40
similarities, 30 affine stretches and 32 joins requiring a reflected
operand. Every matrix mixes coordinate axes. Named planes or principal
mirror offsets alone cannot supply the requested existing-solid edit.
The original judge also requires the transform capability before its
mirror helper can run.

The first, middle and last sorted IDs in each family and then the
other 93 requests returned unsupported before any modelling operation.
No compiler failure is inferred. All 102 were originally B pending evidence of
the complete operation in Partdown 2 or 3.

Replay both selections on PartUp 0.2.5 with the same worker flags.

~~~sh
target/release/partdown-corpus run results/pilot86/selection.ids target/p86 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round86/selection.ids target/r86 --normals --closest --screw --sweep --sweep-path
~~~

## Mirror joins, 26 December 2026 UTC

The [nine mixed pilots](../../pilots/mirror-sections/README.md) included
three mirror joins. Repeating [those three](retest/record.json) together
and running the [remaining 29](../round86/retest/record.json) confirmed
all 32 pass B1 and B29 at 1e-7. The 70 other matrix requests remain open.
Original marks and selections stay in their original directories.

[Proper rigid imports](../../evidence/discovery/placements/README.md)
now let the worker offer transform. The [judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L4099-L4130)
requests reflection in an oblique plane. The import frame requires a
proper rotation. Reflection has determinant −1 so the worker declines
that call. [Springcraft itself](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L364-L376)
then supplies the mirrored primitive. PartUp builds the stock, reflected
operand and union from standalone Partdown. These tests exercise the
permitted fallback. They establish no native Partdown reflection command.

The [generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L7894-L7962)
places boxes, cylinders and L-prisms against the plane. For a touching
pair the volume doubles and the area loses two copies of the shared
base from the doubled area. For an overlapping box of height h extending
e across the plane the union has height 2(h − e). The original judge
checks validity, volume and area. All [96 source and STEP hashes](sources.csv)
are from the separate family runs, calls 1, 3 and 4. Call 2 was declined.

~~~sh
for group in pilot86 round86; do
  target/release/partdown-corpus run results/$group/retest/selection.ids target/mirror-$group --drawings --normals --closest --step-input --cylinder
done
~~~
