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

## Standalone rigid motions

On 26 December 2026 UTC, rechecking the [40 similarities](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L1049-L1063)
showed that our exporter still declined all standalone matrices even
after we enabled rigid placement in chains. That was a translator gap.
The [Partdown 2 import rule](../../evidence/discovery/placements/README.md)
also applies here. The stock is exported by PartUp and its exact STEP
bytes become input.step beside moved.part. For q = Rp + t, a source
frame with axes given by the rows of R and origin −Rᵀt gives
R(p + Rᵀt) = q for proper orthogonal R. The worker checks orthogonality
and handedness. The determinant alone is used only to stratify the
generator's known similarities for the [pilot](../../pilots/rigid/record.json).

| Matrix | Pilot | Complete family including pilots | B25 passes |
|---|---:|---:|---:|
| Proper rigid | 3 | 27 | 27 |
| Uniform scaling | 3 | 8 | 0 |
| Reflection | 3 | 5 | 0 |

The [pilot batch](rigid/record.json) and [remaining batch](../round86/rigid/record.json)
follow the original round 86 group boundaries. The nine exploratory IDs
are counted once. PartUp 0.2.5 and Quiddity 0.7.3 passed both
[B25 checks](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L2553-L2628)
at 1e-7 for every proper motion, including zero misplaced points out of
27 × 1,024. All [67 input and export digests](../../pilots/rigid/sources.csv)
were checked. The other 13 stocks build but require an existing-solid
operation beyond a rigid frame. No primitive replacement is permitted
for those edits. Keep those and all 30 stretches in B. The 16 separate
transform-limit cases still require their exact perturbed matrices.

Reproduce from the repository root with the tagged 0.2.5 executable.
Use the first, middle and last sorted IDs within each group for the pilot.

~~~sh
d=pilots/rigid
work=$(mktemp -d)
awk -f "$d/groups.awk" evidence/discovery/syntax-audit/path-and-matrix-inputs.csv | sort >"$work/groups"
for group in rigid reflected scaled; do
  awk -v g="$group" '$1==g{a[++n]=$2}END{print a[1];print a[int(n/2)+1];print a[n]}' "$work/groups"
done | cmp - "$d/selection.ids"
cargo build --locked --release --bins
flags=(--step-input --cylinder --normals --closest --screw --sweep --sweep-path)
target/release/partdown-corpus run "$d/selection.ids" "$work/nine" "${flags[@]}"
for batch in pilot86 round86; do
  target/release/partdown-corpus run "results/$batch/rigid/selection.ids" "$work/run-$batch" "${flags[@]}"
done
bash "$d/check.sh" "$work/run" | cmp - "$d/sources.csv"
~~~
