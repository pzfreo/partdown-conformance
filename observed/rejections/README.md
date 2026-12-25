# Required rejections for invalid inputs

PartUp 0.2.3 on Linux x86-64 passed nine [pilots](pilot/outcomes.csv) and six
[additional cases](expand/outcomes.csv) under Springcraft 3.1.1 B18. These
15 results are **refused-as-required**, separate from strict geometry.
The published combined ledger and its 428 exclusions remain unchanged.

These tests use ordinary circle and rectangle sketches and extrude.
See the [PartUp language reference](../../evidence/discovery/partup-reference.md).
The supplied radius is preserved even when negative. A disk of negative
radius has no points, a zero-radius disk has no area, and the product of
a square or disk with a zero-length interval has no solid interior.
The five square profiles are checked edge by edge before conversion.
Every program retains the input placement and actual dimension.

The opt-in adapter sends only required rejections to the original judge.
The judge receives an invalid-input response only for a matching
dimension error and no STEP output. Incorrect errors, unsupported
operations, timeouts and crashes earn no credit. A successful build goes
to the judge as a solid. The live translator and standalone driver use
different paths. No universal language diagnostic is inferred from
PartUp. Other implementations need their own diagnostic mapping.

The three groups have five members each. Select first, middle and last
by ID in each. Expand the two remaining IDs only after all three pass
both ways. Use a fresh directory and the [pinned executable](../../diagnostics/release023/README.md).

~~~sh
cargo build --release --locked --manifest-path original/Cargo.toml --features observed --bins
python3 -B observed/rejections/test_dimensions.py
python3 -B observed/rejections/check.py observed/rejections audit
python3 -B observed/rejections/check.py target/dimensions-new run
~~~

## Nonpositive box sizes and axis crossings

[Selection](meridians/selection.csv) · [Pilot](meridians/pilot/outcomes.csv) · [Expansion](meridians/expand/outcomes.csv)

All 13 passed B18 live and standalone on PartUp 0.2.3. The first two
and last IDs in each sorted group formed the pilot. The five boxes
have one nonpositive extent. The sketch preserves the signed side
length or the extrusion preserves the signed depth. Four rectangular
meridians straddle the axis, with radial range [−1,w] for w>0.
In four spindle tori the distance from axis to disk centre is less
than the disk radius. Both meridians cover points on either side
of the axis and overlap themselves under a full turn. The adapter
requires the explicit axis-crossing diagnostic and no STEP file.
Use `python3 -B observed/rejections/check.py observed/rejections/meridians audit meridians`.

## Oversized box edits

[Selection](limits/selection.csv) · [Pilot](limits/pilot/outcomes.csv) · [Expansion](limits/expand/outcomes.csv)

All 26 cases passed live and standalone. Each builds the original box
first. For a vertical corner of a w × d × h box a fillet of radius r or
an equal chamfer of setback r needs r on both adjoining edges. Each of
the seven fillets and six chamfers exceeds min(w,d). Opening the top
with wall t requires positive inner dimensions w−2t, d−2t and h−t.
The 13 shells violate at least one condition. Only the matching
whole-face or collapsed-solid error earns rejection credit.
Use `python3 -B observed/rejections/check.py observed/rejections/limits audit limits`.

## Edge sizes and selectors

[Selection](selectors/selection.csv) · [Nine pilots](selectors/pilot/outcomes.csv) · [Eleven additions](selectors/expand/outcomes.csv)

All 20 passed live and standalone. Nine give a negative finish size on a
valid upright edge. Five fillets and six chamfers use the centre of the
top face, strictly inside its boundary by half the smaller horizontal
dimension. The latter require the no-edge diagnostic at that exact point.
Run `python3 -B observed/rejections/check.py observed/rejections/selectors audit selectors`.

## Fillet limits on prisms and cylinders

[Selection](fillets/selection.csv) · [Nine pilots](fillets/pilot/outcomes.csv) · [Eighteen additions](fillets/expand/outcomes.csv)

All 27 passed live and standalone on [PartUp 0.2.4](../../diagnostics/release024/README.md).
Each build first checks the positive stock. Two upright rolls along the
same wall need twice their radius in wall width (16 cases). Applying
the same roll to both rims of a plate needs twice that radius between
parallel caps (8 cases, including oblique parallelograms). Verify all
twelve picks on the actual line segments. A circular rim of radius R
requires a rolling centre at radial distance R − r, negative in the
three remaining cases. Each diagnostic must identify the supplied
radius and either the axis crossing or the exact limiting face pair
and separation. No refusal from stock alone qualifies.

Run `python3 -B observed/rejections/check.py observed/rejections/fillets audit fillets`.

## Spheres, frusta and elliptic chamfers

[Selection](profiles/selection.csv) · [Nine pilots](profiles/pilot/outcomes.csv) · [Four additions](profiles/expand/outcomes.csv)

On PartUp 0.2.4 all 13 passed live and standalone. Five spheres retain
their nonpositive radius in a disk trimmed to a meridian before turning.
Five cones have zero radius at both ends. Linear interpolation leaves
zero area at every height. Both groups require a length error. These
complete the 30 invalid-size cases. Positive controls with radius 2
and a frustum of radii 3 and 2 at height 6 measured 33.510321638291
and 119.380520836412 mm³, agreeing with 32π/3 and 38π.

Three chamfers use an ellipse reconstructed from four quadratic arcs
with weights √½. Its curvature radius at parameter t is
(a² sin² t + b² cos² t)^(3/2)/(ab) with minimum b²/a for a > b.
A larger inward setback folds the offset. Require the specific
foldback diagnostic after the stock builds. For axes 8 and 4, a
1 mm chamfer built and a 2.001 mm chamfer hit this limit.

Run `python3 -B observed/rejections/check.py observed/rejections/profiles audit profiles`.

## Face displacement through a neighbour

[Selection](displacement/selection.csv) · [Nine pilots](displacement/pilot/outcomes.csv) · [Nine additions](displacement/expand/outcomes.csv)

These are [directed height constructions](../../suite/displacement.py).
On PartUp 0.2.4 all 18 passed live and standalone. For eight top
translations and five normal offsets the new height is h + Δz. Require
the actual face centre and verify the entire translation matrix when
present. In five stepped prisms the low ledge rises by d, so the
upper extrusion starts at low + d and has height high − (low + d).
When that becomes negative the oriented riser has reversed. A positive
control 8 × 4 with low 2, high 6, upper width 4 and rise 1 measured
144 mm³, agreeing with 8 × 4 × 3 + 4 × 4 × 3. Rise 5 failed.

The stock must build first. Leave the height calculation in Partdown
and accept only the positive sweep depth diagnostic. These programs
test the geometric consequences of displacement. They earn no direct
face-edit command coverage.

Run `python3 -B observed/rejections/check.py observed/rejections/displacement audit displacement`.

## Rolling ball reach

[Selection](rolling/selection.csv) · [Pilot](rolling/pilot/outcomes.csv) · [Expansion](rolling/expand/outcomes.csv)

On PartUp 0.2.4 all nine pilots passed B18 live and standalone.
The remaining two passed both ways. Choose first, upper middle and last
by ID for each family. Each stock must build before the fillet request.
Only the specific invalid-input diagnostic for the failed geometric
condition qualifies. Audit with
`python3 -B observed/rejections/check.py observed/rejections/rolling audit rolling`.

For [all-edge rounds](../../upstream/suite/src/generate/bodies.rs)
a ball inside a half disk of radius R has radius at most R/2 by the
distance between diameter and opposite tangent. In the lens formed
by equal circles centred at ±d the corresponding bound is R−d.
Check all six edge picks and the prism height independently.

For [openings in a sphere](../../upstream/suite/src/generate/posts.rs)
of radius R the centre of an internal rolling ball of radius r is at
distance R−r from the origin. On the high wall x = a its x coordinate
is a+r. Hence its reach in Y is at most √((R−r)²−(a+r)²). The original
edge spans the opening. The ball cannot reach either end for the
single-wall requests, or the low-Y corner for the paired requests.
The adapter verifies picks on the original sphere and walls.

## Tight bends and crossing profiles

[Selection](folds/selection.csv) · [Pilot](folds/pilot/outcomes.csv) · [Expansion](folds/expand/outcomes.csv)

PartUp 0.2.4 passed four of nine pilots and one expansion in both modes.
The [documented tube](../../evidence/discovery/partup-reference.md) follows
the original frame. Its two straight runs meet at 15 mm from each end.
A 5 mm bend trims 5 mm off each, leaving the required 10 mm straights
and quarter circle. The disk reaches past the bend axis. The local
sweep scale 1−u/5 vanishes inside the disk and changes sign. The
adapter requires the exact invalid tube diagnostic. With the same
stations, diameters 8 and 9.99 built and 10.01 failed. See
[generator](../../upstream/suite/src/generate/bends.rs) and
[frame transport](../../upstream/protocol/src/model.rs).

The meridian through a negative radial point crossed the axis.
The two elliptical meridians were rejected as unsupported combinations.
Three arcs retracing the same circle were also reported as unsupported.
These five receive no credit. Choose first, upper middle and last sorted
IDs among four circular or elliptic dips, four bends and three retraces.
Only the bends qualified for expansion.

Run `python3 -B observed/rejections/check.py observed/rejections/folds audit folds`.

## Plane order, draft and crossed outlines

[Selection](planes/selection.csv) · [Pilot](planes/pilot/outcomes.csv) · [Expansion](planes/expand/outcomes.csv)

PartUp 0.2.4 passed six pilots and ten additions live and standalone.
Choose first, upper middle and last by ID for each group. The three
crossed quadrilaterals produced unsupported diagnostics. Leave the
fourth out of the expansion and award none of those IDs.

The [loft generator](../../upstream/suite/src/generate.rs) deliberately
lowers one section. Check the common frame is orthonormal and right-handed,
then express each disk in that local frame with the original signed
height. Never sort the list. The first world placement test stopped
at an unsupported plane configuration and earned no credit. In the
local frame the compiler explicitly diagnosed the reversal of direction.

The [draft requests](../../upstream/suite/src/generate/limits.rs) pick
the centre of the low-X wall, with the pull in +Z from z = 0. Extend
the other three sides and clip to their original planes after draft.
Beyond a quarter turn the rotated upward generator has negative
vertical component. It cannot reach the top. Require the angle-specific
diagnostic and a successful build of the original box.

Run `python3 -B observed/rejections/check.py observed/rejections/planes audit planes`.

## Short pitch and excessive contact distances

[Selection](contacts/selection.csv) · [Pilot](contacts/pilot/outcomes.csv) · [Expansion](contacts/expand/outcomes.csv)

PartUp 0.2.4 passed the first, upper middle and last sorted ID of
each group, then all five additions, live and standalone. These
[B18 probes](../../suite/contact_limits.py) have three different
geometric reasons for rejection.

* A screw rises by 2π times the specified rise per radian each turn.
  With two turns and smaller pitch than axial profile height, adjacent
  turns overlap. A [positive control](contacts/controls/thread.part)
  of pitch 3, section 1 × 2 at mean radius 4.5, and two turns has
  volume 2 × 4.5 × 4π = 36π mm³. PartUp reported 113.097 mm³.
* A bevel of equal setback s on an upright corner needs at least s
  of width on each adjacent face. Check the corresponding widths
  for each of the three requested axes. The planar bevel cuts are
  intersections of half-spaces. Put the largest first on the original
  box and retain all three edge picks and distances. Require the
  whole-face diagnostic.
* For the unequal setback on x = w use distances a in Y and b in X.
  Partition the remaining footprint into the full-depth core of width
  w−b, the strip b × (d−a) and the triangle joining the contacts. Only
  d−a is negative. Require the positive-length diagnostic. This tests
  the signed geometry of the contacts. A [6 × 4 × 3 control](contacts/controls/unequal.part)
  with a = 2 and b = 1 gave (24−1) × 3 = 69 mm³.

Replay the archive audit with
`python3 -B observed/rejections/check.py observed/rejections/contacts audit contacts`.

## Four-face edge and crossed semicircle

[Selection](joints/selection.csv) · [Pilot](joints/pilot/outcomes.csv) · [Expansion](joints/expand/outcomes.csv)

[Springcraft](../../upstream/suite/src/generate/limits.rs#L243-L268)
requires refusal of either finish along the line where the two cubes
touch. The eight directed boundary segments split at the repeated corner
into two squares of side h. Extrude both by h with no gap. At (h,h,z),
0 < z < h, four walls meet. No unique pair defines an edge to finish.
Keep the exact witness and size. Require a successful stock build and
a refusal naming that precise point. A missing edge elsewhere, another
failure or an unchanged solid earns no credit.

Choose the first, upper middle and last ID for each finish. On PartUp
0.2.4 both triples and both remaining IDs passed live and standalone.
As controls, take the two rectangles [−4,0] × [−5,0] and [0,7] × [0,2]
at height 3. At z = 1.5 both operations of size 0.25 build on each
outer corner (−4,−5) and (7,2) and refuse (0,0).

For the third triple, normalize the semicircle to unit radius and centre
(0,0). From (−1,0) and (1,0) the lines to (1/2,2) meet the circle again
at parameters 12/25 and 4/17 respectively, both strictly inside.
The two extrusions and one revolution returned unsupported and remain
uncredited. Run `python3 -B observed/rejections/check.py observed/rejections/joints audit joints`.

## Winding and meridian checks on PartUp 0.2.4

[Selection](winding/selection.csv) · [Live](winding/pilot/live.csv) ·
[Standalone](winding/pilot/outcomes.csv) · [PartUp #86](https://github.com/pzfreo/partup/issues/86)

* For the remaining circular dip the centre x is 1.3047453798620612 and
  the radius is 2.386468108803843. The arc includes angle π, giving a
  negative minimum radius and positive points on the opposite wall.
  Both builds diagnosed the axis crossing. The two elliptical caps
  used a left half-window joined to the rectangular base. The compiler
  rejected the ellipse combination before the revolution.
* Three 450° arcs are split into three 150° arcs with midpoint
  witnesses. The first 90° of the circle is traversed twice.
  The final straight chord is implicit. The repeated start point is
  at (centre x + radius, 0).
* For three bow ties the two diagonal lines meet at (h/2,h/2).
  Explicit paths preserve the traversal and implicit closing diagonal.

The six path diagnostics locate a crossing but explicitly report
unsupported. Keep them uncredited. See the [independent rectangle
control](../../diagnostics/crossing-kind/README.md). The original judge,
diagnostic matching rules and tolerance are unchanged. No triple
qualified for expansion.

Run `python3 -B observed/rejections/check.py observed/rejections/winding audit winding`.
