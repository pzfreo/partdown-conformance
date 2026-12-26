# Starting geometry for 286 unfinished edge and face treatments

26 December 2026 UTC. [PartUp 1ce74656](../main1ce7/README.md)
built the existing standalone Partdown 2 base programs for 286 of the
325 cases whose first gap is a fillet or chamfer operation. All exported
one valid solid. The remaining 39 cases use Boolean stock or
closed cylinder chains. The 286 remain open at the requested
edit. These checks give no Springcraft pass or refusal.

## Selection

The [selector](select.mjs) excludes the hold register, selects only
the listed families with the relevant missing operation, and takes the
first, middle and last sorted IDs from each family. Each round used
the same checks for the pilot and remaining stock. The 20 invalid
edits in round 4 have valid starting geometry and witnesses. Whether
the requested finish is correctly refused remains untested.

| Pilot | Families | IDs with expansion |
|---|---|---:|
| [1](pilot1.csv) | Unequal chamfer, variable fillet, full round | [70](remaining1.csv) |
| [2](pilot2.csv) | Face-to-face, conic and G2 fillets | [72](remaining2.csv) |
| [3](pilot3.csv) | Uneven chamfer corners, uneven fillet corners and short edges | [52](remaining3.csv) |
| [4](pilot4.csv) | Ordinary and G2 setbacks, invalid finish requests | [60](remaining4.csv) |
| [5](pilot5.csv) | Half-cylinder chamfers, elliptic drum chamfers and variable arc fillets | [21](remaining5.csv) |
| [6](pilot6.csv) | Bored balls, spheroid caps and turned rims | [11](remaining6.csv) |

## Planar stock in rounds 1–4

Quiddity 0.7.3 reported all 725 original points on the boundary.
Each row links an input and STEP SHA-256 to the corresponding archived
request, with paths relative to results. The role follows the
[Springcraft feature arguments](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1239-L1292).
Entity indices are local to the recorded read. The [reader](../../examples/face_stock.rs)
checks the following properties of these specific inputs.

* 557 edge points. Clamp the projection parameter to each line segment
  and require one matching segment within 10⁻⁶ mm. Distinct selections
  must hit distinct edges. For 90 three-edge box corners all three
  selected edges have a common vertex.
* 143 face points. Project onto the supporting surfaces and check the
  trimmed domains. For all 35 unequal chamfers the reference face uses
  the named edge. In all 20 full rounds the middle face meets both
  sides and the sides do not meet. For the 24 face-to-face fillets
  the selected walls have no shared edge.
* 25 starting vertices. Check both endpoints of the same selected
  segment. Index 0 means start in the reader's representation and 1
  means end. Preserve the supplied point regardless of edge orientation.

The maximum recorded point residual was below 3.69 × 10⁻¹⁵ mm.
The [offline checker](check.mjs) independently computes mass properties
from input dimensions. For a box use the product of the dimensions and
twice the sum of pairwise products. For a straight polygonal prism,
compute signed area A by the shoelace formula and perimeter P by summing
edge lengths. Height h gives volume Ah and surface area 2A + Ph. The
largest absolute errors were below 1.82 × 10⁻¹² mm³ and 9.10 × 10⁻¹³ mm².
The diagnostic fails at 10⁻⁷ absolute. The judge remains unchanged.

## Curved stock in rounds 5–6

Quiddity located all 32 edge points, 24 face points and eight starting
vertices uniquely. For circles the reader follows the trimmed angular
interval through the seam using the STEP orientation. For quadratic
spline quarters it checks that the endpoints span the whole parameter
domain before testing the projected point. No original point moved.

Of 24 reference faces, 18 directly share the selected edge. In the six
[elliptical drums](../../upstream/suite/src/generate/rims.rs#L435-L464)
with a wall reference, the second point is two radians farther around
the same ellipse. This exceeds a quadrant. PartUp exported four wall
faces. Each reference touches one other quarter of the same four-edge
top cap, recorded as `other_quarter`. A future translation must respect
the named side across this split. We have no evidence here that a
single edge selector propagates a two-distance finish.

The independent checks use half-disc area and perimeter for the
semicircular prisms and integrate ellipse speed over one turn for the
drums. For a bored ball with sphere radius R, bore radius b and half
height h = √(R²−b²), integrate annular slices for V = 4πh³/3. The
spherical zone and bore give A = 4πh(R+b). For a quarter disc of
radius r turned about an axis at radial offset R, integrate 2π times
radius over the section for volume and along its boundary for area.
R = 0 gives a hemisphere.

### Missing mass on one oblate cap

[First cap](../../suite/cases/chamfer-spheroid-cap-rim-1fcb12b18346089c/base.part)
has equatorial radius a = 3 and polar radius c = 2. From z = c/2 to c
the squared slice radius is a²(1−z²/c²). Thus V = 5πa²c/24 = 15π/4.
For area add the closing disc to the integral of
2πa√(c²(1−u²)+a²u²) over u = z/c from 1/2 to 1.
Quiddity 0.7.3 returned no mass despite valid topology and point hits.
[OCCT 7.8.1](cap.json) read the same STEP and agreed with both formulas
within 10⁻⁷. The saved primary fields remain missing. The other 31
curved exports agreed with the formulas within 2.73 × 10⁻¹² mm³ and
1.03 × 10⁻¹² mm². These are stock diagnostics only.

## Reproduction

The first command checks saved measurements, original point order,
file hashes and selection offline. Replaying the topology checks requires
the STEP exports. To build fresh exports, set PARTUP to the linked CLI
and use the remaining commands from the repository root. The new
recording stays separate because STEP timestamps may vary.

~~~bash
set -eo pipefail
d=pilots/finish-stock
node "$d/check.mjs"
cargo build --quiet --locked --release --example face_stock
w=$(mktemp -d)
cp "$d"/*.mjs "$d"/*.ids "$w/"
for group in pilot1 remaining1 pilot2 remaining2 pilot3 remaining3 pilot4 remaining4; do
  bash pilots/face-stock/build.sh "$d/$group.ids" "$w/$group" --finishes
  target/release/examples/face_stock "$w/$group" --finishes > "$w/$group.csv"
  node "$w/check.mjs" "$group"
done
bash build-occt.sh
for group in pilot5 remaining5 pilot6 remaining6; do
  bash pilots/face-stock/build.sh "$d/$group.ids" "$w/$group" --finishes
  target/release/examples/face_stock "$w/$group" --finishes --rim > "$w/$group.csv"
  if [[ $group == pilot6 ]]; then bash "$d/cap.sh" "$w/$group" > "$w/cap.json"; fi
  node "$w/check.mjs" "$group"
done
node "$w/check.mjs"
~~~
