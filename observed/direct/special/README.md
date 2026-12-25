# Specialized Springcraft requests using ordinary operations

[Fillet manifest](reductions.csv) · [Pilots](reductions/pilot/outcomes.csv) ·
[Expansion](reductions/expand/outcomes.csv) · [Construction](../reductions.py)

UpPart 0.2.2 passed all nine pilots and all 33 further cases at 1e-7
in both modes. These versions exercise ordinary edge fillets. They
establish no new syntax for specialized requests.

* For 24 face pairs, intersect the two supporting lines across the
  intermediate edge. Replace that edge by the sharp intersection in
  the fillet input. The two inward parallels at distance r have a
  unique common centre because the determinant is positive. Orthogonal
  projection onto the original finite sides gives the same two tangent
  points as the face blend. Fillet the new upright through that intersection.
* For 12 prisms, the two tangent setbacks on each side sum to less
  than its length. The vertical fillets therefore have separate contact
  intervals. Apply the requested radii in witness order.
* For six closed rims the two radii coincide. Both witnesses are on
  the same upper circular edge. One constant fillet covers that loop.

Use the observed adapter built with the release instructions in
[the 0.2.2 record](../../../diagnostics/release022/README.md).

~~~sh
dir=$(mktemp -d)
for phase in pilot expand; do
  python3 -B observed/direct/check.py special/reductions "$phase"
  python3 -B observed/direct/exercise.py observed/direct/special/reductions.csv "$dir" "$phase"
done
~~~

## Selected face offsets

All 78 archived offset_faces IDs passed both modes at 1e-7 on 0.2.2.
Substitute supports or closures for reductions in both commands above.
These use actual sketch offsets. They make no claim about a solid-level
offset command. See [negative offset evidence](../../../diagnostics/direct-operations/shrink.md).

| Inputs | Pilots | Expansion |
| --- | ---: | ---: |
| [Boxes, cylinders and orthogonal steps](supports.csv) | [9/9](supports/pilot/outcomes.csv) | [45/45](supports/expand/outcomes.csv) |
| [Disappearing and merging boundaries](closures.csv) | [9/9](closures/pilot/outcomes.csv) | [15/15](closures/expand/outcomes.csv) |

For the [first group](../supports.py), an offset circle moves the
cylinder wall. Each selected planar support is one edge of an oversized
rectangle. All other edges are farther than the absolute displacement
from the working window. Intersect the resulting parallels with that
window. Keep the unselected strips of the stepped sections and join
the translated strip. The [independent step](../../../diagnostics/direct-operations/step.part)
has area 4 × 6 + 6 × (4 + 2) and height 3. Expected volume is 180 mm³,
measured 180.00000000000009. For −2 the volume is 108 mm³, measured
108.00000000000001. Box cap movements adjust the extrusion limits.

For the [second group](../closures.py), select the three different
meridian lengths, the three planar loop types and the three spherical
selections. A bore has reversed outward normal, so its disk grows
when the material shrinks. Union the two disks before cutting.
A clipped corner can be dropped only if the offset diagonal lies
outside the inset rectangle. Use the shifted inequality in the
translator to test it. A rounded rectangle eroded by its corner radius
returns its centre rectangle. The same argument applies to a rounded
drum in axial section. Continue a taper to the bore only after checking
the shifted tip lies below the shifted top. For the stepped shaft
with a disappearing concave root, the two shifted walls meet beyond
the old arc when the offset reaches its radius. Intersect the shifted
spherical disk with the cap plane or cylindrical wall as applicable.

## Three-way corners and post feet

[Junction manifest](junctions022.csv) · [7/9 pilots](junctions022/pilot/outcomes.csv) ·
[22/22 expansions](junctions022/expand/outcomes.csv)

All 20 [setback corners](../../../diagnostics/setback/README.md#actual-edge-rounds-on-022)
use the requested radius on three real edges. The added sectors and balls
form the tangent transition. All eight single post feet pass with one
fillet. A single selected edge has no three-way junction to set back.
Of three multi-edge feet, one passed and two were refused at the
end face. Those refusals receive no credit. One untried member remains
outside the qualified groups. Substitute junctions022 for reductions
in the reproduction commands above.

## Planar bevels

[Manifest](bevels022.csv) · [9/9 pilots](bevels022/pilot/outcomes.csv) ·
[44/44 expansions](bevels022/expand/outcomes.csv) · [Construction](../bevels.py)

The 20 chamfer_distances cases apply a different symmetric chamfer at
each of the three requested box edges. The 33 chamfer_two cases instead
create the desired bevel plane on an oversized blank and clip it to the
stock. This exercises a symmetric chamfer and a trim. It does not imply
a two-distance operator. Let U,V be the required contacts, M their
midpoint and n the inward unit normal to UV. Place a square corner at
M − Ln and set both distances to √2 L. The bevel lies on UV.
The working radius is less than L/2, so no remote side survives
the trim. The prism contacts come from the two prescribed setbacks.
For a circular side a chord c subtends 2 asin(c/(2R)).

[Control](../../../diagnostics/direct-operations/unequal.part) uses a
6 × 4 footprint of height 3 with legs 2 and 1 removed. Expected volume
is 69 mm³, measured 69.00000000000003 on 0.2.2.
[Finite outside trim](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L47)
is documented on 25 December 2026 at 0dfba3935868e6745859b5e3118919f703664e51,
no detected root licence. Reproduce with bevels022.

## Turned bevels

[Manifest](rotary022.csv) · [8/9 pilots](rotary022/pilot/outcomes.csv) ·
[2/2 expansions](rotary022/expand/outcomes.csv) · [Construction](../bevels.py)

In a radial section compute the two required contacts U,V as in
the previous analytical translations. A point on the perpendicular
bisector of UV is equally far from both contacts. Choose it outside
the intended material. The two rays through U and V extend beyond
the contacts into material removed by intersection with the original
turn. On a bore the second ray must point away from the ball centre.
Revolve the blank and apply a single symmetric chamfer at the apex
ring before the intersection. This constructs the prescribed conical
surface and leaves the curved stock to trim the two sides.

The [drum control](../../../diagnostics/direct-operations/drum.part)
has contacts (4,0) and (5,2), both 1.25 from (5,0.75).
The cylinder and frustum have combined volume π(100 + 122/3) mm³.
The measured result on 0.2.2 is 441.91736660496446 mm³.
All bored balls and turned rims passed. Two of three spheroidal caps
passed. The remaining one had no STEP mass. Reproduce with rotary022.

## Geometry-only fillets

[Dimensions](../catalog/geometry-only.csv) · [Audit](audit.py)

The catalogue covers 216 specialized IDs. Thirteen more already use
fillet commands in their original unequal-corner translations. For the
remaining 26 IDs with a geometry pass, the audit identifies 32 programs
that need a different construction or new language evidence.

* Twenty lofts have unequal end radii. Each arc spans a right angle, so
  its radius equals the chord length divided by √2. The midpoint
  supplies a second check using the half-angle chord. An ordinary
  constant-radius fillet along this straight edge has equal radii at
  both ends. The report gives each pair of radii in millimetres.
* Six conic IDs have two programs each. The report lists both diameters
  for every ellipse used in each program. At the principal vertices
  of an ellipse with semiaxes a and b the curvatures are a/b² and b/a².
  When the diameters differ, a circular fillet cannot coincide with
  any open interval of the ellipse.

These checks rule out the simple constant-radius substitution. The audit
also checks that strict selected variants cover the same specialized
request hashes as the original geometry programs.

~~~sh
python3 -B observed/direct/special/audit.py | diff - observed/direct/catalog/geometry-only.csv
~~~
