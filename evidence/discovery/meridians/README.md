# Elliptical meridians in Partdown 2

The [profile reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/profiles.md)
documents ellipse diameters, centred rectangles and sketch intersection.
It illustrates an elliptical band clipped by a rectangle and cautions
that some combinations have narrower support. The [solid feature guide](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md)
documents revolution about the local axis. Both references are dated
25 December 2026, Apache-2.0, reviewed 26 December 2026 UTC.

## Mapping

The [whole meridian](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L34-L48)
is two quarter ellipses with middle weight 1/√2 and a straight axis.
In local coordinates its region is x²/a² + z²/c² ≤ 1 with x ≥ 0.
Intersection with [0,a] × [−c,c] expresses precisely that boundary.
The [cap sketch](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L537-L566)
has the additional straight edge z = c/2. Its rectangle is
[0,a] × [c/2,c]. The curved edge runs from latitude π/6 to π/2.
Its weight is cos(π/6) and its tangent intersection is the point at
latitude π/3 divided by the weight. Check every control and endpoint
against the input generator's portable trigonometry before translating.
For equal axes the same curves are circles and the existing through-point
arc syntax preserves the original segments.

Only the input sketch uses region algebra. The single original revolution,
placements, second operands, selected edges and requested edits remain
unchanged. No derived fillet or chamfer geometry is supplied.

## Original analytic controls

A slice at z has area πa²(1 − z²/c²). Integration gives 4πa²c/3
for a whole spheroid. For the cap from c/2 to c the volume is
5πa²c/24 and the centroid height is 27c/40. The other centroid
coordinates vanish by symmetry. The entire spheroid is centred at zero.

PartUp 0.2.5 built each control. Quiddity 0.7.3 reported one valid,
geometrically valid solid and no unresolved faces in each export.
Face 0 had no mass, and neither volume nor centroid was available.
OCCT 7.8.1 read the same bytes. This is a reader discrepancy on three
analytic controls. No Springcraft verdict follows from these results.

| Input | Exact volume | Quiddity volume | OCCT volume | OCCT centroid z |
|---|---:|---|---:|---:|
| [Oblate](oblate.part) | 100π | unavailable | 314.15926535897859 | 0 |
| [Prolate](prolate.part) | 60π | unavailable | 188.49555921538717 | −3.02e−16 |
| [Cap](cap.part) | 125π/8 | unavailable | 49.087385212340422 | 2.025 |

Reproduce from the repository root with the supplied CLI and read-only
helpers. The [digests](controls.sha256) identify the measured exports.

~~~sh
bash build-occt.sh
mkdir -p target/meridians
for name in oblate prolate cap
do
  file="target/meridians/$name.step"
  "$PARTUP" build "evidence/discovery/meridians/$name.part" -o "$file"
  cargo run --locked --release --example inspect_export -- "$file"
  printf '%s\nmass\n' "$file" | target/release/occt-measure
done
(cd target/meridians && sha256sum -c ../../evidence/discovery/meridians/controls.sha256)
~~~
