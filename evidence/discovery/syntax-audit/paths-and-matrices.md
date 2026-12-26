# Path and matrix requests, 26 December 2026 UTC

[Input audit](path-and-matrix-inputs.csv) covers 153 individual requests.
Regenerate from the pinned Springcraft catalogue without running a compiler.

~~~sh
cargo run --locked --release --example input_audit >target/inputs.csv
cmp target/inputs.csv evidence/discovery/syntax-audit/path-and-matrix-inputs.csv
~~~

## Sweep path parameters

[Springcraft's sweep contract](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L197-L223)
specifies either circular and linear pieces or a transported sketch with
twist proportional to arc length. Three distinct cases occur.

* The remaining 19 general sweeps each specify two unequal radii.
  On a bend the centreline curvature has magnitude 1/R. A single bend
  value cannot supply both required curvatures, even if all station
  coordinates and tangent directions are known. No change to the path
  or substitution by a chain of Boolean joins is permitted.
* All 24 spline sweeps leave the original Z axis. They use clamped
  cubic B-splines with interior knots. Substituting the control vertices
  as interpolation points generally changes the curve. The first
  derivative at the clamped start follows the first control edge,
  while the curve at interior knots blends adjacent controls. The
  [public spatial spline](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/sweeps.md#spatial-spline)
  describes interpolation. The [published hose measurements](../hoses/issue.md)
  also concern interpolation. Neither establishes control knots and a
  transported sketch with the requested twist.
* The eight axial twists have a strictly increasing collinear control
  polygon. The derivative of a cubic Bézier is a convex combination
  of the three successive differences times three, hence it stays
  parallel to +Z with positive speed. The frame has no transport
  rotation and arc length equals axial travel z. At z, Springcraft
  rotates the transverse sketch by θ z / L. The [helical section](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/sweeps.md#helical-section-sweep)
  rotates and translates together. Set turns to θ/(2π), pitch to
  L/turns and use the original spindle and transverse sketch. The
  centre of the disc traces a helix. Its plane stays perpendicular
  to the spindle. A tube swept normal to the helical centreline would
  change that plane. The source mapping requires no sampled stations.

## Matrices on existing solids

The [transformation contract](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L630-L640)
requires an existing solid as the operand. Each matrix in the table
has a nonzero off-diagonal linear entry. This excludes every pure
translation and every single mirror across a principal plane, even
with a plane offset. The 40 similarities include a rotation. The 30
stretches have unequal scale factors and may include shear or reflection.
A frame used to construct the original stock would bypass this edit.

The 32 joins reflect in oblique planes. For unit normal n and plane
point p, the linear map is I − 2nnᵀ and the translation is 2(n·p)n.
The [nightstand](https://github.com/MoSattler/nightstand/blob/8421ba8815c729bfd8df6a7fc68968b170dfb566/hardware/source/case.part.txt#L102-L103)
uses yz and xy(mid_z). This supports an offset on a principal plane.
[PartUp's feature reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md)
shows feature mirroring. A feature copy already joined to the stock
cannot supply the independent reflected operand required by the protocol.
The [judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L4099-L4111)
checks for transform support before invoking its mirror helper. A worker
without a transform operation cannot activate the later primitive
fallback by advertising an unimplemented operation.

## Sources

The same [survey](README.md#argument-review-and-version-separation-25-december-2026-utc)
was screened again for call names and top-level arguments. Among
5,826 distinct version 2 texts and 873 version 3 texts, the survey
found 91 and six sweep calls respectively. 86 and two supplied bend.
None supplied a separate twist or second bend argument. The 207 and
11 mirror calls used sketch axes or principal planes including the
nightstand offset. The 154 and 19 move calls used by. These are source
observations and leave the unsolved semantics open to further evidence.

The linked reference revision is dated 25 December 2026, Apache-2.0.
The nightstand revision is dated 22 December 2026 with no root licence
identified. Rechecked 26 December 2026 UTC from pinned public sources.

## Update, 26 December 2026 UTC

[Import placement](../placements/README.md) enables genuine rigid transforms.
This activates Springcraft's fallback after a refused reflection. Both
[chain families](../../../results/pilot118/README.md) passed. The 32 separate
mirror joins [passed via the fallback](../../../results/pilot86/README.md). Scaling and general matrices remain open.

## Remaining sweep requests, 26 December 2026 UTC

The [54-case audit](../dec26/sweeps/README.md) proves the second
control is off the requested curve in all 35 cubic paths, including
11 cap edits. Of eleven nonzero twists, eight preserve a centred disc
and three change the cross section. The other 19 sweeps require two
independent bend radii. All remain B.
