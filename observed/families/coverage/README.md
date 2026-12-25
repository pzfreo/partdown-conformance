# Pilot coverage of the 38 frozen families

[Family ledger](families.csv) · [Pilot selections](selection.csv) · [Translator](../followup.py) · [Earlier compiler](../healing/compiler.json) · [Compiler from round 50](../../../diagnostics/c310/README.md) · [Compiler from round 62](../../../diagnostics/v020/README.md) · [Compiler from round 81](../../../diagnostics/release021/README.md) · [Compiler from round 86](../../../diagnostics/release022/README.md) · [Compiler in rounds 91–96](../../../diagnostics/release023/README.md) · [PartUp 0.2.4](../../../diagnostics/release024/README.md)

The [initial survey](../reports/results.csv) sampled three IDs in each of
38 families. All 30 modelling families now also have a follow-up or
expansion. The remaining eight are the four STEP exchange groups and
four rejection-policy groups. All 24 of their survey entries were audited
against the inventory, including the [12 unscored rejection probes](../reports/negative.csv).
Two invalid builds were accepted in those diagnostics. No rejection policy
has been inferred from a compiler response. The 428 published exclusions have a [separate ledger](../../supplements.csv).

The inventory groups 2,387 historical gaps. It does not partition all
5,217 cases or the earlier 37 failed and refused cases. The ledger's
combined columns come from the published replay. Its isolated column counts
distinct strict wins outside the combined passes. The 1,460 isolated wins comprise the previous 343
and 1,117 additional passes below. Of 1,729 combined unsupported IDs,
1,413 now have a strict isolated win and 316 remain open. Another
14 came from 14 refusals and 33 from 35 failures. The [generator ledger](generators.csv)
covers all 5,217 cases, leaving 318 unresolved modelling cases.
The historical family ledger contains 1,433 isolated wins because
27 passes lie outside its inventory.

The [case lookup](cases.csv) lists all 5,217 IDs. Published programs
live at `suite/cases/<id>/index.json`. The separate isolated columns
give the latest batch, outcome, tier and repository-relative index
path for the 1,525 IDs in the post-combined trials. A blank means no
such record. Historical family is blank outside the original inventory.
Retries preserve earlier archives. No row replaces a published verdict.

## Remaining Partdown 2 work

See [round 50](#partdown-2-round-50) for the first results with the
new wheel. The [live ledger](open.csv) classifies the next obstacle
using the current controls while retaining each latest scored result.

The [audit of the first 52 rounds](expansions52.md) reconciles the
pilot triples, expansions and remaining cases sharing their generators.
The [60-round audit](expansions60.csv) records 428 strict passes in
540 pilot slots. Of 131 successful triples, 107 had direct expansions
with 540 strict passes in 561 additional attempts. Counts here are
per attempt, so retries are included. Rebuild offline with
`python3 -B observed/families/expansion_audit.py --through 60`.
The five new strict triples with no direct additions are the three
equal tee chamfers, the three matrix fillets, the three foot
transitions and both three-member drafted angle groups. The remaining
tee and matrix gaps require unequal setbacks.

Of 318 open modelling IDs after round 102, 278 need language evidence,
12 need translation work,
6 have compiler blockers and 22
need infrastructure investigation. The [14 skew bevels](../../../diagnostics/skew-setbacks/README.md) require variable ruling lengths. The
affine cones, helices, threads and lofts previously blocked on #18 and
#20 have independent constructions in rounds 73–75. These tests do
not exercise the original placement defects.
In round 50 the 42 cases moved from old compiler blockers to translation work
include 36 ellipse cases, four tight pockets and two partial horns.
No credit was awarded for passing an issue control. The
[round 51](#partdown-2-round-51) and [round 52](#partdown-2-round-52)
recordings resolved 30 of those 42.

### Historical breakdown after round 49

The [open ledger](open.csv) records the last attempt for each unresolved
modelling ID. The counts below partition the 136 missing translations
across 30 generators. All involve edge treatments. A failed selector
control blocks a route to the operation. It does not establish that
every input using that route would otherwise pass.

| Geometry | IDs | Independent check needed before expansion |
|---|---:|---|
| Off-axis and ring pairs, surface matrix | 37 | Identify the intended intersection branch. For rounds, solve both signed offset equations. For chamfers, carry both setbacks separately on the original faces. |
| Tee junctions | 16 | Distinguish the joint from both free rims, and the inner from the outer loop when bored. Check the feature-pair control first. |
| Leaning feet, posts, sloping rims, deck and bore crossings, rounds riding a root or rim | 41 | Follow the same chain across the wall transition. An inclined plane cutting a circular cylinder generally gives an ellipse. A constant-height meridian changes the contact. |
| Fillets ending at tangency | 12 | The crossed-cylinder centre moves as (A+a cos θ, a sin θ, −a sin θ). Its in-plane semiaxes are a and √2 a. Stop at the actual tangency. |
| Convexity changes | 8 | Determine which side to keep along the branch. A single convexity filter can lose part of the edge. |
| Askew eaves and vanes on a crown | 12 | Resolve the non-coaxial contact and its terminations against the neighboring faces. |
| Drafted L | 6 | A circular round on the reentrant upright has axis parallel to (−tan β, −tan β, 1). Its horizontal slice is elliptical for nonzero draft. Keep that tilt through both cap loops. |
| Crowned bar in two calls | 4 | The smaller second ball follows the earlier end ring. The equal or larger side-ball construction in round 34 does not describe this locus. |

The 98 fillets and 38 chamfers need either a supported edge selection
on the constructed stock or an independent exact construction of the
contact surfaces. Test [near](../../../diagnostics/near/issue.md),
[feature pairs](../../../diagnostics/feature-pair/issue.md),
[side and wall sets](../../../diagnostics/side-wall/issue.md)
and [whole features](../../../diagnostics/all-edges/issue.md) on a
new executable before selecting new triples. Existing placed cap
selectors cover entire rims of a single extrusion. They cannot by
themselves identify a trimmed branch between two solids.

For the other 720 open IDs the working classifications are as follows.

* 630 need additional language evidence. The largest groups are 186
  spline cases, 64 radius-law or continuity cases, 60 corner patches,
  57 bicubic height fields and 54 weighted conic or unequal-axis
  sections. A point-list spelling alone does not fix knots or weights.
* 61 have a reproduced compiler blocker on the attempted route.
  These comprise 55 ellipse inputs, four floor loops and two horn cuts.
* 29 require measurement investigation. The outer-sheet diagnostic
  clears 23. Two thin annuli, two nearly coincident box differences,
  a near-equal crease and a full horn crossing remain unattributed.

The 428 exclusions are separate. All 38 historical groups have been
surveyed. No additional STEP exchange or rejection-policy credit is
implied by the geometric constructions.

## Open cases and circular loft expansion

[Open work](open.csv) identifies each unresolved modelling ID, the last
recording and a working classification. Regenerate after cases.csv and
generators.csv with `python3 -B observed/families/open_cases.py`.
Each generator count must agree with the audited ledger. A family-level
evidence gap describes the general operation needed. A failed measurement
flags an infrastructure investigation and does not assign compiler fault.

The [circular expansion](extend19circles/outcomes.csv) recovered one
more strict live and replayed pass. The same radius 5 circle occurs
at every height in four cases of bends.rs curved_equal_lofts.
Rounds 9 and 19 already verified three of them. The fourth uses
the same extrusion across the full height. The four other inputs
have elliptical sections with semiaxes 6 and 3 and differing starts.
They passed in round 51.
The 19 remaining two-section lofts all scale at least one off-centre
arc by a factor other than one. Their moving circle centres prevent
a perpendicular circular frustum construction. The 33 then remaining
affine inputs comprise eight spheres, eight tori, ten cylinders
and seven cones. No untested planar box reduction remains there.

## Round 87 with a small sphere and unit slopes

[Live](round87/small-unit/live.csv) · [Replay](round87/small-unit/outcomes.csv) · [Audit](expansions91-small.csv)

Use the [small junction](../../../diagnostics/small-corner/README.md)
at radius r and let R be the largest radius. For each larger edge t,
grow from r to t over the axial span Δ = t−r centred at r + 1.5R.
The first station lies at least R/2 beyond 2r and the second
at least R/2 before 3R. Shoulder radii min(r,Δ)/2 give the same
π/8 bound as round 91 and consume less than 0.1Δ at either end.
This avoids the short transition between the two largest radii.

On PartUp 0.2.3 one medium-contrast case passed, five STEP exports
lacked mass and all three high-contrast cases were refused. Both
modes agreed. The pass already had credit. The remaining corner
4aff8497372797ce still lacks mass. No group qualified for expansion.

~~~sh
PARTDOWN_SMALL_CORNER=small-unit python3 -B observed/families/rims.py target/small-unit --pilot round87
original/target/release/examples/operation_inputs |
  python3 -B observed/families/check_uneven.py --small-unit observed/families/coverage/round87/small-unit
python3 -B observed/families/expansion_audit.py --small-corner --middle-corner --small-unit
~~~

## Partdown 2 round 102

[Construction](../../../diagnostics/placements/README.md) · [Live](round102/live.csv) · [Standalone](round102/replay.csv) · [Credited](round102/outcomes.csv) · [Audit](expansions102.csv)

Clipping parallel prisms to their common interval recovered dcbf2418f8ed5c2a
at 1e-7 on PartUp 0.2.4. The moved intersection for b7f34ce861a18637
passed live but exceeded 60 seconds in standalone replay. It remains
uncredited. The third distance check failed at a plane face split.
All three rotated Booleans and both periodic chamfers were refused.
The periodic fillet timed out. No group qualified for expansion.
The largest placement residual across all nine was below 2.25 × 10⁻¹² mm.

## Partdown 2 round 101

[Construction and independent checks](../../../diagnostics/mitres/README.md) · [Live](round101/live.csv) · [Standalone](round101/outcomes.csv) · [Audit](expansions101.csv)

On PartUp 0.2.4 the three upright contact disks passed at 1e-7 in
both modes. These complete the six upright spline fillets with the
three earlier passes from round 94. The remaining three raised bosses
and three pockets in this pilot timed out during the final fillet in
both modes. Their fourth members remain outside the pilot. The direct
command issues [#78](../../../diagnostics/projected/seam/README.md)
and [#79](../../../diagnostics/projected/pocket/README.md) remain
separate from the geometric construction.

## Partdown 2 round 100

[Construction and independent checks](../../../diagnostics/chord/README.md) · [Live](round100/live.csv) · [Standalone](round100/outcomes.csv) · [Audit](expansions100.csv)

All three unequal chamfers naming the first spline wall passed. The
other three intersection chords also passed. These complete the eight
upright spline chamfers, including the two earlier union passes.
The first bottom-plane cut missed the stock. The corrected programs
cut from above the top through the base. Each contact pair was checked
against the original cubic basis. The direct command still has a
[separate limitation](../../../diagnostics/projected/chamfer-seam/README.md).

The three raised boss chamfers tried intersecting separately bevelled
prisms. Each was refused on a curved bevel before the intersection.
The remaining boss was excluded from expansion.

## Partdown 2 round 99

[Selection](../../../diagnostics/ridge/local.csv) · [Live](round99/live.csv) · [Standalone](round99/outcomes.csv) · [Expansion](extend99/outcomes.csv) · [Audit](expansions99.csv)

Three [named-chain finishes](../../../diagnostics/ridge/README.md)
and three sloped-rim fillets passed both ways. The fourth member
of each group also passed both ways. This completes all eight
double-knot IDs across the two methods and all four sloped rims.

Reverse the operands of each spline lens. The two intersections
still failed on curved chamfer contact. The union passed both ways
after routing a pair of spline profiles separately from a polygon
and spline. Thus seven pilots and two additional cases passed.
Maximum recovered station error was below 1.15 × 10⁻¹² mm for
the ten periodic profiles and 1.75 × 10⁻¹⁴ mm for the roof tools.

## Partdown 2 round 98

[Selection](../../../diagnostics/ridge/selection.csv) · [Live](round98/live.csv) · [Standalone](round98/outcomes.csv) · [Audit](expansions98.csv)

A [tilted profile](../../../diagnostics/ridge/README.md) makes both cubic
spans interpolate exactly. All six roof blanks built. Two fillets and
two chamfers passed in both modes. Each remaining point lay at the
join and selected two edges. The lens union passed. Both intersection
chamfers were refused for end-face contact. Verification of the six
lens operands gave maximum station error below 1.15 × 10⁻¹² mm.

## Partdown 2 round 97

[Live](round97/live.csv) · [Standalone](round97/outcomes.csv)

Use the six common-axis pairs from round 96 and three outstanding unions.
Reverse the operands of commutative operations and preserve subtraction
order. All three counterclockwise pairs passed on 0.2.4. Two clockwise
pairs passed and the last timed out. The unions produced two refusals
and a timeout. Both modes agreed on all nine. The 18 original operands
checked within 9.15 × 10⁻¹³ mm.

[Expansion live](extend97/live.csv) · [Standalone](extend97/outcomes.csv)

The remaining six counterclockwise pairs yielded five strict passes
on PartUp 0.2.4. This gives eight of nine overall. The distance check
on 54e4f9845b8be5c1 reported an open face split in both modes.
The twelve additional operand checks had maximum projection error
below 3.09 × 10⁻¹² mm.

## Partdown 2 round 96

[Selection](../../../diagnostics/projected/axes.csv) · [Live](round96/live.csv) · [Standalone](round96/outcomes.csv) · [Audit](expansions96.csv)

For the remaining pairs with three or more continued spans, separate
tilted axes from coaxial pairs. Split the coaxial pairs by the sign
of the second profile’s initial control angle. Choose the first, middle
and last ID of each group.

For coaxial prisms restrict both to the common axial interval before
applying both sets of exterior cuts. All six failed when a redundant
cutter missed the remaining stock. For tilted prisms compute B ∩ A
as B minus the complement of A in a bounding box. These three passed
live and standalone on 0.2.3. Independent checks on the 18 original
operands gave maximum projection error below 3.69 × 10⁻¹² mm.
Run `python3 -B observed/families/rims.py target/axes96 --pilot round96`.

[Expansion live](extend96/live.csv) · [Standalone](extend96/replay.csv) · [Credited outcomes](extend96/outcomes.csv)

PartUp 0.2.3 passed six of the seven additional tilted pairs in both
modes. This gives nine of ten including the original pilots. The union
5655066fbe0e0416 timed out live and passed only on replay. The ledger
retains the timeout. All fourteen additional operand checks had maximum
projection error below 5.75 × 10⁻¹² mm.

## Partdown 2 round 95

[Live](round95/live.csv) · [Standalone](round95/outcomes.csv) · [Expansion audit](expansions95.csv)

The intersection of two projected prisms forms the boss or pocket.
Apply the original two edge witnesses in a single operation on the
assembled solid. The 18 constituent prisms matched their request
digests with projection errors below 1.32 × 10⁻¹² mm. On PartUp
0.2.3 the three boss fillets timed out and the three boss chamfers
were refused at a curved end face. Smaller adjacent cubic controls
showed the previously reported loop break in #77. The cause of the
end-face diagnostic remains open. The three pocket fillets need
a tangent corner patch, independently reproduced in
[PartUp #79](../../../diagnostics/projected/pocket/README.md).
Both modes agreed. No strict wins or eligible expansions.
Reproduce with `python3 -B observed/families/rims.py target/corners95 --pilot round95`.

## Partdown 2 round 94

[Live](round94/live.csv) · [Standalone](round94/outcomes.csv) · [Expansion audit](expansions94.csv)

Direct 1 mm fillets use the original witness on each projected body.
These nine cases exhaust the three groups. All three reentrant
union seams passed at 1e-7. The three convex intersection seams
reported contact crossing onto another face, independently reproduced
with a flat wall in [PartUp #78](../../../diagnostics/projected/seam/README.md).
One upper rim passed and the other two exceeded 60 seconds when moved.
Both modes agreed on all nine verdicts on PartUp 0.2.3. The 15
initial spline operands matched their constructor digests. Reconstructing
the projected spans gave a maximum discrepancy below 1.15 × 10⁻¹² mm.
Reproduce with `python3 -B observed/families/rims.py target/fillets94 --pilot round94`.

## Partdown 2 round 93

[Live](round93/live.csv) · [Standalone](round93/replay.csv) · [Credited results](round93/outcomes.csv) · [Expansion audit](expansions93.csv)

Group the [remaining prism pairs](../../../diagnostics/projected/screen.csv)
by the number of spans continued past a knot and clipped to their
original sectors. The 1–2 span group passed 3/3. Both the 3–4 and
5–8 span groups passed 2/3 in both modes on PartUp 0.2.3.
The former includes a refused difference at a relative rotation of
0.000001 rad (e208828cf6a3dadf). In the latter, the moved intersection
in b7f34ce861a18637 timed out live and passed on replay. Retain
the timeout in the ledger. Only the first group qualifies for expansion.
The [expansion live](extend93/live.csv) and [standalone](extend93/outcomes.csv)
results agree on 18 strict passes, one refused union (81015a3ee623fd46)
and one union timeout (d05aa952b1148e2b). Across the 40 additional
operands the largest projection discrepancy was below 3.05 × 10⁻¹² mm.
Use `--pilot extend93` with a fresh output directory for that group.
The [updated audit](expansions95.csv) includes the expansion.

Independent evaluation of all 18 pilot operands gave a maximum discrepancy
below 3.31 × 10⁻¹¹ mm. Timing can vary. The runner reports any
live versus replay disagreement.

~~~sh
python3 -B observed/families/rims.py target/pairs93 --pilot round93 --jobs 3
for arg in 1 2; do
  which=first
  if [ "$arg" = 2 ]; then which=second; fi
  grep '^round93,' observed/families/coverage/selection.csv | cut -d, -f3 |
    original/target/release/examples/curve_inputs "--$which" |
    python3 -B diagnostics/projected/check.py "$arg" observed/families/coverage/round93
done
~~~

## Partdown 2 round 92

[Live](round92/live.csv) · [Standalone](round92/outcomes.csv) · [Expansion audit](expansions92.csv) · [Projection and geometry controls](../../../diagnostics/projected/README.md)

**Irregular cubic prism pairs.** These are all nine pairs for which
both operands passed the unextended sample search. Group by the
number of spans on the first operand. PartUp 0.2.3 passed 3/3
eight-span, 2/3 ten-span and 3/3 twelve-span cases in both modes.
The ten-span union 5047af56fefb81d4 failed when the enclosure was cut
by nearly aligned splines. [PartUp #76](../../../diagnostics/rotated-rims/README.md)
concerns small rotations of ellipses and has a separate reproducer.
It does not establish the cause of this failure.

The [offline check](../../../diagnostics/projected/check.py) matches both
operand request digests and projects each lifted polynomial back to
the original coordinates. Over 18 solids the largest discrepancy
was below 1.71 × 10⁻¹² mm. The 51 other pairs need at least one
continued arc in the sampled construction.

~~~sh
python3 -B observed/families/rims.py target/pairs92 --pilot round92 --jobs 3
for arg in 1 2; do
  which=first
  if [ "$arg" = 2 ]; then which=second; fi
  grep '^round92,' observed/families/coverage/selection.csv | cut -d, -f3 |
    original/target/release/examples/curve_inputs "--$which" |
    python3 -B diagnostics/projected/check.py "$arg" observed/families/coverage/round92
done
~~~

## Partdown 2 round 91

[Live](round91/live.csv) · [Replay](round91/outcomes.csv) · [Expansion](extend91/outcomes.csv) · [Audit](expansions91.csv) · [0.2.3 wheel and independent controls](../../../diagnostics/release023/README.md)

### Elliptic drums

The [constructor](../../../upstream/suite/src/generate/rims.rs#L435-L483)
names the top or the wall. Measure t across the top and w down
the wall. Exchange the two input distances when the wall is named.
The [translator](../drum.py) extrudes the full ellipse to height
8−w and adds a second extrusion drafted inward through atan(t/w)
for height w. Its cross-section at height 8−w+z is the inward
parallel at distance zt/w. All t are at most 2 mm, below the
minimum curvature radius 6²/10 = 3.6 mm.

Write A = 60π and let L be the ellipse perimeter. At distance s the
parallel section has area A−Ls+πs² and perimeter L−2πs by the
[normal strip calculation](../../../diagnostics/oval-parallel/README.md).
Integrating gives volume 8A−tw(L−2πt/3)/2. Adding both caps, the
straight wall and the drafted wall gives surface area

    2A − Lt + πt² + (8−w)L + hypot(t,w)(L−πt).

This tests unequal chamfer geometry through established draft syntax.
It adds no direct two-distance command. The pilot covers both face
choices and both √3 orders. Each group passed 3/3 in both modes on
0.2.3. The remaining one top and three wall cases passed as well.
The independent [input check](../check_drum.py) reconstructs the
request hashes, verifies all placements and recovers both setbacks
from the emitted lengths and angles. The maximum setback discrepancy
over both poses of all ten was below 5 × 10⁻¹⁶ mm.

### Unequal corners

The three remaining high corners use the largest radius R at the
sphere. A smaller radius r grows to R over a length R−r, centred
at depth 2R. Thus the slope is one even for nearly equal radii.
The maximum normal section turn is atan(√2−1) = π/8. A shoulder
radius min(r,R−r)/2 has tangent setback bounded by
(R−r)tan(π/16)/2, less than a tenth of the span. Both shoulders
remain between depths R and 3R. No feature radius changes.
Two cases passed live and standalone. One still lacks STEP mass.
This brings unequal corners to 19/20 across all constructions.

Initial recording lacked the three-radius capability and moved
oval support. After correcting both, the same nine cases on 0.2.2
gave two strict corner passes and six draft refusals. Keep the
[older live](../../../diagnostics/release023/previous/live.csv)
and [replay](../../../diagnostics/release023/previous/outcomes.csv)
records separate. Only the new 0.2.3 run contributes to this
round's ledger.

~~~sh
python3 -B observed/families/rims.py target/new91 --pilot round91
python3 -B observed/families/rims.py target/more91 --pilot extend91
cargo run --offline --locked -q --release --manifest-path original/Cargo.toml \
  --features observed --example operation_inputs -- --elliptic-drums |
  python3 -B observed/families/check_drum.py target/new91 target/more91
original/target/release/examples/operation_inputs |
  python3 -B observed/families/check_uneven.py --unit target/new91
python3 -B observed/families/expansion_audit.py --small-corner --middle-corner
~~~

## Round 87 alternative with an intermediate junction

[Live](round87/middle/live.csv) · [Replay](round87/middle/outcomes.csv)

Use the middle radius m for the spherical junction. The smaller
edge grows towards m as in the original scaled construction with m
in place of R. Its two stations are inside depth 3m and therefore
inside 3R. The larger edge grows away from m as in the small
junction alternative below. It first grows beyond m deeper than
both R and 2m. Thus its cut remains disjoint from the smaller
spandrel and clear of the sphere. Both checks use the original radii.

The same nine IDs returned three strict passes, five missing mass
failures and one rolling fillet refusal in both modes. One pass was
new, bringing unequal corners to 17/20. Maximum station or placement
error was below 2 × 10⁻¹⁵ mm. No triple qualified for expansion.

~~~sh
PARTDOWN_SMALL_CORNER=middle python3 -B observed/families/rims.py target/middle --pilot round87
original/target/release/examples/operation_inputs |
  python3 -B observed/families/check_uneven.py --middle observed/families/coverage/round87/middle
python3 -B observed/families/expansion_audit.py --small-corner --middle-corner
~~~

## Round 87 alternative with a smaller junction

[Live](round87/small/live.csv) · [Replay](round87/small/outcomes.csv) · [Construction and volume check](../../../diagnostics/small-corner/README.md) · [Expansion audit](expansions90-small.csv)

After round 90, repeat the exact round 87 triples with the minimum
radius defining the spherical octant. Two of nine entries already
had strict passes. The new version passed three previously open IDs
in both modes. Six, including both earlier successes, had missing
STEP mass. Keep both archives. The ledger preserves each earlier win.
No triple qualified for expansion. Across constructions 16 of the
20 unequal corners have strict passes. Attachment and station
checks measured zero error for all nine.

~~~sh
PARTDOWN_SMALL_CORNER=1 python3 -B observed/families/rims.py target/small --pilot round87
original/target/release/examples/operation_inputs |
  python3 -B observed/families/check_uneven.py --small observed/families/coverage/round87/small
python3 -B observed/families/expansion_audit.py --small-corner
~~~

## Partdown 2 round 90

[Live outcomes](round90/live.csv) · [Standalone outcomes](round90/outcomes.csv) · [Expansion audit](expansions90.csv) · [Independent calculation](../../../diagnostics/cubic-spans/README.md)

The remaining three periodic rotations passed at 1e-7 in both modes
on PartUp 0.2.2. Each regular octagonal control polygon yields eight
cubic segments. Pick two interior points of each so that the ratios
of chord length to parameter interval agree. Each command then has
four samples including its start. Apply the [two opposite turns](../bowed.py)
from the sector bisector for the quarter, half and three-quarter
revolutions. The original periodic spline determines the radius at
every angle. A circular substitute would change the boundary.

For irregular eight-span prisms and chamfered loft caps, take the
first, median and last untried ID in sorted order for each generator.
The initial loft trial lacked the loft capability. Repeat just those
three IDs with section support enabled and retain the resulting base
requests. All six stay unsupported. The [integer certificate](../../../diagnostics/cubic-spans/results.csv)
excludes four chord-parameter samples per whole span on at least one
span in every remaining periodic cubic ID. No additional ID shares
the successful regular construction.

## Partdown 2 round 89

[Live](round89/live.csv) · [Replay](round89/outcomes.csv) · [Curved translator](../curved_sew.py) · [Alternative cutters](round89/spaces/outcomes.csv)

The three remaining sewing cases passed live and on standalone replay.
Follow the open shells and oriented boundaries of the supplied STEP
surface model. Every directed edge must have exactly one opposite mate,
including interior control points. A seam on a single face pairs with
itself in reverse. The fit requires exact closure, so these inputs
require no movement within the sewing tolerance.

* For the ball, the meridian comprises two rational quadratic quadrants.
  The angular direction comprises four. Each control corner between
  consecutive axis points has weight 1/√2 and the tensor net uses the
  product of the two weights. The rational quadratic with controls
  (1,0), (1,1), (0,1) and weights 1, 1/√2, 1 lies on the unit circle
  by expansion of x²+y². Check every net position and weight and
  both pole positions before revolving the semicircle.
* For the cone the same four quadrants shrink linearly to the common
  apex. Verify the matching base circle and its plane. Revolve the
  resulting right triangle.
* For the lens require two linear extrusions of quadratic Bézier
  segments and two matching caps. Equal-length control legs place
  the halfway sample at the midpoint parameter. The segments share
  endpoints and have distinct middle controls, so the cap retains
  both edges. Use the [symmetric interpolation control](../../../diagnostics/quadratic-path/README.md).

The first construction for the remaining two triples repeats the
round 82 gear and sweep programs on 0.2.2. For the two helical gears
also try [one tooth-space cutter](../space_cutter.py) using the
[helical slot and relief controls](../../../diagnostics/helical-ports/README.md).
Cut each elliptical patch out of the swept negative tool. For the
left-handed gear, begin below XY with the last section and reflect
the sweep and each cut. Remove the negative copy. Spin the imported
cut at the tooth period around the cylindrical blank. Both alternative
programs exceeded 60 seconds on the base in both modes.

~~~sh
PYTHONPATH=observed python3 -B observed/families/test_curved_sew.py
python3 -B observed/families/check_sewing.py
python3 -B observed/families/rims.py target/new89 --pilot round89
~~~

### Completing the moved requests

In [the judge](../../../upstream/suite/src/run.rs#L4718), a timeout
on the moved operands can prevent the following intersection request.
A replay may reach it instead. The case index can therefore be
incomplete even when the overall verdict says timeout.

For the two 128-turn inputs, [generate](../../../original/examples/moved_operands.rs)
the moved operands from the same public model and motion. The
[completion tool](../moved_inputs.py) verifies the recorded moved
sweep by exact request digest and program bytes, checks the box
where present and writes an independent copy with any missing
requests. Preserve the original index and both verdicts. The
[supplements](round89/supplements/supplements.json) are unscored.
The extra box exported a STEP file. Both extra intersections exceeded
60 seconds with the standalone driver on PartUp 0.2.2.

~~~sh
grep '^round89,.*sweeps-twisted-' observed/families/coverage/selection.csv |
  cut -d, -f3 | cargo run --quiet --locked --release --manifest-path original/Cargo.toml \
    --features observed --example moved_operands |
  python3 -B observed/families/moved_inputs.py target/completed89
diff target/completed89/supplements.json observed/families/coverage/round89/supplements/supplements.json
~~~


The [live results](round89/live.csv) contain three strict passes and
six timeouts. [Standalone replay](round89/outcomes.csv) recorded the
same three passes, five timeouts and one unsupported result. Both sweep
traces lack the moved intersection. The judge reports unsupported for
`45d01cd83ce270d5` and timeout for `b9dd1be5123dbfad` even though both
replay reasons mention the missing request. Neither supplement changes
the recorded result. All 27 sewing IDs now have strict passes across
rounds 88 and 89.

## Partdown 2 round 88

[Pilots](round88/outcomes.csv) · [Expansion](extend88/outcomes.csv) · [Audit](expansions88.csv) · [Translator](../sewing.py)

The [B36 contract](../../../upstream/suite/src/run.rs#L3742) supplies
individual planar STEP faces and a sewing tolerance. The adapter now
sews these into a right prism and emits one placed polygon extrusion.
This is translation coverage. The compiler sees only the resulting
Partdown 2 program. No native STEP or sewing syntax is assumed.

The [writer](../../../upstream/suite/src/step.rs#L235) translates each
face along its normal and may reverse its loop. For a candidate parallel
cap pair, translation preserves every in-plane coordinate. A side normal
is perpendicular to the prism axis, so the extrema of all side vertices
along that axis give the two true end planes. Project a cap onto both.
Require every side and both caps to match the reconstructed face loops,
including cyclic shifts and reversal. Each wall must have exactly one
mate, consumed once. Vertex displacement bounds the displacement of
every line segment by convexity. The fit uses only the request text
and its tolerance. No case ID, expected mass or original solid is
available to it.

Choose the first, middle and last ID after ordering by side count,
height and ID within each group of three, four and five or more sides.
The initial adapter lacked an observed build of the sew method. After
enabling it, all nine passed using region intersections. The archived
shorter line paths passed the same nine live and on replay. All 15 additional prisms then passed both ways at 1e-7 on 0.2.2.

~~~sh
PYTHONPATH=observed python3 -B observed/families/test_sewing.py
python3 -B observed/families/rims.py target/new88 --pilot round88
python3 -B observed/families/rims.py target/more88 --pilot extend88
~~~

## Partdown 2 round 87

[Outcomes](round87/outcomes.csv) · [Control](../../../diagnostics/loft-mass/README.md#scaled-tangent-setback) · [Audit](expansions87.csv)

All nine remaining unequal corners have previous missing mass records.
Partition by minimum/maximum radius ratios below 1/2, from 1/2 up to
2/3 and at least 2/3. Each band contains three cases. On PartUp 0.2.2
keep the spherical junction and the original three radii. Adjust the
two smaller edge transitions to have rolling radii half the local
circle radius, r/2 and R/2.

Write q = √(1−r/R). Place the two shoulders at depths R(2 ± q/2)
so the axial span is Rq and the slope is q. The section turn is at
most atan((√2−1)q) by the round 86 calculation. The tangent setback
at either end is at most (R/2) tan(atan((√2−1)q)/2), less than
0.104 Rq. This keeps the two rolls apart even for nearly equal radii.
Both ends are more than R/2 from the protected sections. Use
`--scaled` with the round 84 input check to verify both local rolling
radii, the placements and stations.

The maximum station or placement discrepancy was below 2 × 10⁻¹⁵ mm.
Both modes returned two strict passes, five missing mass failures,
one unsupported shoulder roll and one 60-second timeout. No group
qualified for expansion. Of the 20 original unequal corners, 13 now
pass strictly. Keep the other seven earlier missing mass diagnostics
available alongside their current outcomes.

## Partdown 2 round 86

[Live and standalone outcomes](round86/outcomes.csv) · [Independent control](../../../diagnostics/loft-mass/README.md#longer-shoulder-control) · [Expansion audit](expansions86.csv)

On [PartUp 0.2.2](../../../diagnostics/release022/README.md), retain
the three radius-ratio bands from round 85. Among 14 unresolved
corners take each band's minimum, lower median and maximum ratio.
This selects the last two untried members and seven earlier Q2 failures.

Use the [same spherical corner](../../../diagnostics/unequal-rounds/README.md)
and a longer transition. For maximum radius R and smaller radius r ≥ R/3
the slope (R − r)/(1.5R) is at most 4/9. On the retained quadrant
the moving circle's normal speed is the slope times
|cos θ + sin θ − 1| for 0 ≤ θ ≤ π/2. Thus the maximum turn is below
atan(0.185). For a rolling radius R/4 the normal-section tangent
setback is below 0.024R, well within the R/4 clearance at either
end of the [R,3R] corner interval. The joining stations are 1.25R
and 2.75R from the corner. The original three cylindrical radii,
attachment frames and corner octant are unchanged.

Use the round 84 independent input check with `--long` and the
round86 folder. It also checks that both shoulder fillets use R/4.

Five pilots passed at 1e-7 in both modes. The large-contrast group
qualified for [three additional cases](extend86/outcomes.csv).
Those three and the other four pilots all lacked STEP mass. The
maximum placement or station discrepancy was below 3 × 10⁻¹⁵ mm.
All 20 unequal corners now have a recorded trial, 11 with strict
passes. The remaining nine have missing mass in their latest trial.

## Partdown 2 round 85

[Recorded trials](round85/outcomes.csv) · [Fixed slope control](../../../diagnostics/unequal-rounds/README.md#fixed-slope) · [Mass diagnostic](../../../diagnostics/loft-mass/README.md)

Partition the remaining 16 ordinary unequal-radius corners by
minimum/maximum radius ratio. Large contrast is below 0.5, medium is
[0.5,0.65), small is at least 0.65. Take the lowest, middle and highest
ratios among the as-yet untried members of each group. Preserve the
two smaller edge radii until their transitions to the common corner.
The [translator](../uneven.py) now sets each transition's length to
twice the radius change. This holds the slope at 1/2. Neither
transition reaches the boundary of the corner zone.

The [independent input check](../check_uneven.py) uses the round 84
command with `--fixed` and the round85 folder. The [expansion audit](expansions85.csv)
now shows the earlier wider joins separately. Groups never pool
successes across alternate constructions. No group qualified here.

Two IDs passed both modes at 1e-7 and seven returned no STEP
mass. The measured maximum station and placement error was zero.
Across rounds 84 and 85, six of the 20 unequal corners have
strict passes, 12 have reader problems on the attempted geometry
and two have yet to be sampled. The small unscored reader example
isolates the missing mass on one shoulder with no other fillets.

## Partdown 2 round 84

[First run](round84/outcomes.csv) · [Wider joins](round84/wide/outcomes.csv) · [Construction](../uneven.py) · [Independent controls](../../../diagnostics/unequal-rounds/README.md)

Group by the largest edge radius, picking the first, middle and
last cases ordered by largest/smallest radius ratio in each group.
The first run used a join radius of R/8 and returned three strict
passes and six missing mass failures. The second used min(R/2,3r/4)
only on the intermediate joins of the loft. The original edge radii
r and R and their witnesses never change. All nine IDs in each run
agreed between live and standalone. Wider joins gave one different
pass, three mass failures and five refusals. The two archives retain
every outcome. The case ledger keeps the three original wins and
the one additional strict win from the second run. No group earned
a strict triple using either construction. The [expansion audit](expansions84.csv)
uses the first run. The second has one X win and no Y or Z wins.

Both loft tools start at the far end of the stock. Their sections
meet the common corner ball of radius R at the three corresponding
equators. The freely chosen transitions lie inside the zone of
side 3R. In particular the maximum transverse slope in the active
quadrant is (√2−1)(1−r/R). This leaves the constant circular
sections intact at the zone boundary. For the missing mass in
bee7dcf6994d4add, the narrow export had no mass on faces 10 and 11,
both loft blends, without a net or integration refusal. The wider
variant passed. The [reflection defect](../../../diagnostics/loft-reflection/issue.md)
concerns a different orientation. No failure here has been attributed
to that defect.

With the observed adapter built, regenerate the inputs and check
the two archived sets of placements independently.

```sh
cargo run --locked --offline -q --release --manifest-path original/Cargo.toml \
  --features observed --example operation_inputs >target/uneven-inputs
for folder in observed/families/coverage/round84{,/wide}; do
    python3 -B observed/families/check_uneven.py "$folder" <target/uneven-inputs
done
```

Both checks measured zero maximum station or attachment error in
the emitted coordinates. To regenerate the second version set
`PARTDOWN_WIDE_JOIN=1` with the same round84 pilot selection.

## Partdown 2 round 83

[Pilots](round83/outcomes.csv) · [Expansion](extend83/outcomes.csv) · [Construction](../setback.py) · [Independent control](../../../diagnostics/setback/README.md)

All 20 ordinary circular setbacks passed at 1e-7 live and in
standalone replay. Divide the public setback/radius interval
[2.5,3.5] into equal thirds. Choose the first, middle and last
of each group ordered by ratio. Expand only after all three
strict passes per group. See the [audit](expansions83.csv).

For lengths w, radius r and setback s, start with the positive
box ending at L = w − (r,r,r). Clip its high corner by
Σ(Lᵢ − xᵢ) ≥ s − r. The resulting triangular face has vertices
L − (s − r)eᵢ, so each original edge of the core ends precisely
at coordinate wᵢ − s. Grow the core on its high sides by r.
The associated axial quarter cylinders end at the requested
setbacks. Each new triangular edge carries a sector of angle
acos(1/√3) and each vertex contributes the exposed part of its
ball. A convex core has unique nearest points, giving a continuous
normal on the whole exterior patch. Face, edge and corner cells
meet tangentially. These are ordinary circular cases only.
Curvature continuity requires a different argument.

The judge also cuts the actual corner zone from each part.
All 20 archives include this difference. These programs test
geometry and earn no direct fillet command credit.

## Partdown 2 round 82

[Nine trials](round82/outcomes.csv) · [Dispatcher](../recheck.py) · [Compiler](../../../diagnostics/release021/README.md)

* [Helical gears](../helical.py) use the swept tooth chords and
  separate swept elliptic segments repeated at the tooth period.
  For negative twist start at the rotated end, sweep positively
  from −h to zero, then reflect across the base. Both base builds
  exceeded 60 seconds. Two earlier meshing pairs still timed out at
  union. A single spun cut would need [PartUp #62](../../../diagnostics/spun-cut/README.md).
* [Placed sweeps](../placed_twist.py) split at 64 integral turns.
  The second sketch therefore has the original orientation halfway
  along the actual axis. Both 128-turn IDs timed out. The small
  [inclined control](../../../diagnostics/release021/oblique.part)
  establishes the join separately.
* Intersect the two thin annular plates by constructing coaxial
  sleeves directly. Rotate the ring chamfer meridian by two
  successive 45° rotations. B9 on both sleeves and B15 on the
  chamfer still returned ambiguous point classifications.

No strict passes. None of these groups qualifies for expansion.

**Provisional only.** [Live](round82/live.csv) had six timeouts and
three failures. [Replay](round82/outcomes.csv) had five timeouts,
three failures and one unsupported request. In 45d01cd83ce270d5
the live run timed out on the moved intersection. Replay requested
a construction absent from its recorded index. The agreement check
failed. Preserve both reports, classify this as infrastructure and
award no credit. Never substitute another intersection by name.

## Partdown 2 round 81

[Programs and outcomes](round81/outcomes.csv) · [Construction](../collars.py) · [Circular input inventory](../../../original/examples/loft_stations.rs) · [Control](../../../diagnostics/loft/README.md#rounded-transitions-between-stations)

The 24 circular lofts divide into five with three stations, eleven
with four and eight with five. The public input fixes the profiles
and heights. It does not prescribe an intermediate spline or a
tangent field. Place every internal circle strictly inside one
ruled span. For matching circles, a linear blend of corresponding
points gives a circle with linearly varying centre c and radius r.
Extend each such segment past its fixed circle, or insert a short
linear bridge through a fixed circle. Verify all coordinates and
radii by interpolation before emitting any geometry.

At each added junction require |Δr′| > ‖Δc′‖ + 0.04, so that in
every horizontal unit direction n the support F = n·c + r changes
slope in the same sense. Round each inserted crease individually
using its positive X extremity as witness. The rolling radius ρ is
at most a third of the nearest station gap and a fifth of the
smallest control radius. A straight span has supporting planes
n·x = F(z). Offset by ρ changes the right side by ±ρ√(1+F′²).
The difference of the two shifts across the joint is bounded by
ρ|ΔF′| since the derivative of √(1+s²) has magnitude at most one.
Beyond distance ρ from the joint one set of offset inequalities
is strictly inside the other. Thus the ball centre where the two
offsets meet lies within ρ of the joint. Its contacts are within
2ρ, preserving the specified circles on their original spans.
The ball blend supplies tangency between spans.

Use a local rounded cavity to trim covering stock or the actual
crossing box. For the reverse subtraction use the positive loft
as cutter. Place both by the inverse attachment frame. All pilots
use [PartUp 0.2.1](../../../diagnostics/release021/README.md).

[Full expansion](extend81/outcomes.csv) · [Station checker](../check_stations.py)

Recheck the actual Partdown files against the public input generator
without calling any compiler or running any benchmark cases.

```sh
cargo run --locked --offline -q --release --manifest-path original/Cargo.toml \
  --features observed --example loft_stations |
  python3 -B observed/families/check_stations.py \
    observed/families/coverage/round81 observed/families/coverage/extend81
```

All nine pilots and all fifteen additional IDs passed live and
standalone at 1e-7. The checker reads 77 tools spanning the 24 IDs.
The largest Euclidean error across the two centre coordinates and
radius is below 9.16 × 10⁻¹⁶ mm. The smallest separation of a
required station from the 2ρ blend bound exceeds 0.1984 mm.
These are checks on the emitted instructions, independent of the
judge's measurements. See the [expansion audit](expansions81.csv).

## Partdown 2 round 80

[Programs and outcomes](round80/outcomes.csv) · [Generator](../elliptic_teeth.py) · [Additive control](../../../diagnostics/spun-cut/README.md)

The gear flanks in [Springcraft](../../../upstream/suite/src/generate/parts.rs#L496-L528)
are chains of rational quadratics, each given by endpoints A and B,
tangent intersection P and weight 0 < w < 1. Preserve these exact
segments, including the generator's own approximation of the involute.
Set M = (A+B)/2, D = P−M, E = (B−A)/2 and k = 1−w².

    C = M − w²D/k
    U = wD/k
    V = E/√k

The ellipse C + U cos θ + V sin θ has endpoints at cos θ = w,
sin θ = ±√k. Their tangents meet at C + U/w = P, so the minor
arc has the original weight and controls. Diagonalize UUᵀ + VVᵀ
for the two semiaxes. The installed sketch uses full diameters.
Orient the major axis along the positive projection of the chord.
Both local endpoint ordinates lie below zero. The lower graph
between the two abscissas therefore gives exactly the requested arc.

Extrude the outline with all conics replaced by their chords and
add each clipped ellipse from the lower graph to slightly above the
higher endpoint, still below zero. This includes the segment and
a strip inside the blank. A separating axis check excludes other
edges from the open strip, enclosing each circular arc by its two
endpoints and tangent intersection. The first tooth repeats about Z
only after checking the rotated control data and weights. The first
implementation emitted each displaced segment individually and
subtracted a complete gear from the ring. Large histories reached
the [feature limit](../../../diagnostics/history-bound/issue.md) or timed out.
The repeated cutter below avoids spinning cuts directly (#59).

For the tips the quadratic controls (0,0), (4,0), (8,8) give
(r,z) = (8t,8t²). The symmetric extension z = r²/8 is a round 77
quadratic through (−8,8), (0,0), (8,8). Clip to r ≥ 0 before the
turn. A single one-sided interpolating list would have different
chord lengths and does not justify the half parameter. The three
pilots span box heights 1.01, 1.0001 and 1.000001.

### Pairs

For each profile, join the gear centre to an enclosing triangle
of every curved boundary piece and to each line segment. Use the
control triangle for a positive-weight conic, and subdivide each
circular arc into eight arcs before computing its tangent triangles.
These convex hulls cover the complete profile because any ray from
the centre to an interior point can be extended to the boundary.
A separating projection for every cross-pair certifies clearance.
Consequently the directed differences are exactly the corresponding
left operands. The intersection can use two enclosing extrusions with
the convex elliptic flanks enlarged to their tangent edges. The
enclosures still miss. The union needs both exact tooth sets.
Start with the displaced wheel, rotating each space about its own
centre in the local plane. Add the centred pinion and its complete
elliptic array. Preserve the placement of the original request.

### Repeating a tooth space

[Placement](../../../diagnostics/attached-cutter/README.md) · [Two slots](../../../diagnostics/spun-cut/slots.part)

For a larger wheel start with the tip cylinder. Follow the profile
from the end of one tip arc to the start of the next, carrying the
root arcs and intervening lines intact. Extend the two radial ends
out to 1.1 times the tip radius and close the tool. The closing
chord stays outside since 1.1 cos(π/N) > 1 for these tooth counts N.
Remove the elliptic segments from this tool. Its exposed side now
follows the full profile. For an internal gear start with an annulus
and cut the tooth spaces outwards from its bore, extending the
cutter inwards to 0.9 of the bore radius. Add the elliptic segments
to that tool. Place each cut by the inverse rotation at successive
integer pitches. The independent slot example starts with volume
432 mm³ and removes two disjoint 2 × 2 × 3 prisms. The reader
measured 408 mm³.

On 0.2.0 the three external gears and the internal ring all pass
at 1e-7 live and standalone. This exhausts the external spur group.
Both meshing pairs timed out on union in both modes. The three
one-sided tips were refused. No credit for those five. The later
[0.2.1 control](../../../diagnostics/release021/README.md) resolves
the four-port example for #59. It does not change these results.

## Partdown 2 round 79

[Pilots](round79/outcomes.csv) · [Expansion](extend79/outcomes.csv) · [Sweep controls](../../../diagnostics/transverse-helix/README.md)

All four moderate twists (4 and 16 turns) and both inserts passed
live and standalone. The third toothed profile, a helical gear, needs
weighted tooth flanks. Neither the dense group nor the toothed group
qualified for expansion.

* The straight cubic path has controls at heights 0, h/3, 2h/3 and h,
  so its height at parameter t is ht. A transverse section with total
  rotation T has screw pitch 2πh/T. Each disk is moved by the same
  inverse frame construction as in round 73. See [twisted.py](../twisted.py).
* The insert has opposite-handed bands. For T < 0 start the positive
  sweep at −z₀−h with the profile rotated by T. After reflection across
  XY, relative height s corresponds to h−s in the original sweep.
  Its angle is T + |T|(h−s)/h = Ts/h. Clear the construction on the
  negative side. The threaded core and both bands are above z = 0.
  See [knurls.py](../knurls.py).
* The 128-turn pilot was refused both ways. [PartUp #57](https://github.com/pzfreo/partup/issues/57)
  records independent 100 and 101 turn controls. Two 64-turn sections
  would meet at the same phase. This separate diagnostic reached the
  unchanged 60 s timeout both ways. Its first operand took 132.8 s
  outside the judge. The other 128-turn ID remains untested here.

Both 64-turn disks passed live and on replay. Seven of nine pilots
and the fourth moderate disk therefore add eight distinct strict
passes. See the [round audit](expansions79.csv). The [affine check](../../../diagnostics/affine-axes)
and [skew joints](../../../diagnostics/skew-setbacks) are offline diagnostics.

## Partdown 2 round 78

[Translator](../bowed.py) · [Expansion audit](expansions78.csv)

Both triples on parabolic walls and all six further cases passed live
and standalone. For the bowed wall, use the quadratic midpoint
(10.45,5) between (10,0) and (10,10), then carry the transverse rod
through it. Cutting the room and rod successively out of the tub
removes their union. The given floor witness selects the single edge
in each pose. Each triple covers the straight, tilted and oblique rod.

All three partial parabolic turns also passed live and standalone.
Cutting quadrants out of the full turn failed twice with different
seams. See [PartUp #56](../../../diagnostics/axis-parabola/issue.md).
The public [angle evidence](../../../evidence/discovery/dec25/README.md#partial-revolution-direction)
establishes the syntax but exposes a sign issue under #36. A single
placed sweep passed all three on this wheel. It is excluded from
the ledger because its sign convention could reverse the sector.

Instead take the radial bisector of the requested angular interval.
From that radius turn by half the angle about each of the two opposite
axial directions. The meridian is symmetric in height. Reversing both
sweep signs exchanges the pieces without changing their union or any
subsequent boolean. For reversed differences use that whole sector as
a sibling Partdown cutter with the inverse placement from round 73.

## Partdown 2 round 77

[Translator](../quadratic.py) · [Parabolic controls](../../../diagnostics/quadratic-path)

All nine passed live and on standalone replay at 1e-7, covering every
remaining quadratic prism and all six weight-one conic profiles. For
a symmetric quadratic Bézier (A,C,B) give the interpolant A, its
midpoint (A+2C+B)/4 and B. Equal distances from C to each endpoint
give equal consecutive chord lengths, so the three parameters are
0, ½ and 1. A quadratically exact interpolant recovers the span.
For a periodic degree-two uniform spline each triplet P,Q,R yields
the Bézier controls (P+Q)/2, Q and (Q+R)/2 by knot insertion.
Verify periodicity, uniform spacing and equal legs before applying
the construction to each of the 48 spans. No sampling approximation
or assumption of cubic reproduction is involved.

The construction depends on three-point quadratic reproduction.
This is independently testable on the supplied wheel, with no claim
that every interpreter uses it. The [spline window](../../../diagnostics/spline-window/issue.md)
fails separately under [#55](https://github.com/pzfreo/partup/issues/55).

## Partdown 2 round 76

[Shoulder inventory](shoulders.csv) · [Translator](../shoulders.py) · [Original control](../../../diagnostics/elliptic-shoulder)

A conic prism asks for two contacts at distance d along the incident
edges and shoulder parameter ρ, with weight w = ρ/(1−ρ). Use the corner
as origin and the inward bisector as X. The contacts are (h,±k).
The rational Bézier numerator is (h((1−t)²+t²), k(2t−1)) with
denominator (1−t)²+2wt(1−t)+t². Eliminating t gives

    y²/k² = (x/h)² − (1−x/h)²/w².

For 0 < w < 1 complete the square to get an ellipse centred at
(h/(1−w²),0) with semiaxes hw/(1−w²) and k/√(1−w²).
Extrude the convex polygon clipped to its contact chords. Add each
elliptic segment with x ≤ h via an aligned rectangle intersection.
The segment stays inside the original tangent triangle, and contacts
are less than halfway along each incident side, so interiors do not overlap.

All three one/two-corner and three four/five-corner pilots passed live
and standalone at 1e-7. They exhaust the elliptic subset. At w > 1
the quadratic terms have opposite signs. The smallest, upper median
and largest such ρ stopped at the guard. All 18 hyperbolic cases
remain open. No expansion by approximation.

## Partdown 2 round 75

All nine pilots and four further affine cones passed live and standalone at 1e-7.

[Original oblique control](../../../diagnostics/attached-cutter) · [Translator](../posed.py)

For an affine image of a cone let u,v be the images of the original
disk basis and w the image of the unit axis. Diagonalising the Gram
matrix of u,v gives orthogonal ellipse axes with scale factors a,b.
Choose the section normal n towards w and a right-handed local frame
x,y,n. Put the second ellipse on XY at h(w·n) with centre
(h(w·x),h(w·y)). Use the same axes at both ends. The linear interpolation
of their radii and centres follows from applying the affine map to the
original family of disks. The containing radius is bounded by
h‖w‖ plus the larger end radius times the larger scale factor.
Use the inverse attachment from round 73 to place the socket.

For triangular and trapezoidal helices use the closed radial polygon
as the cutting section. For the trimmed thread let H be that sweep,
D the limiting cylinder and A the revolved core. Intersect the core's
meridian with the rectangle [0,r] × [z,z+h] of the coaxial cylinder
before revolution. The result A ∩ D lies inside the thread tool box.
Removing the box with the thread void gives (A ∩ D) ∩ H. Placement
commutes with these set operations. The original local stock restoration
and subtraction identities from round 43 still apply.

## Partdown 2 round 74

All nine pilots and ten further lofts passed live and standalone at 1e-7.

Use the same inverse attachment with a socket cut between two XY
sections. Both outlines start immediately after the same straight
edge, so the implicit closing segment is straight on each. Preserve
the supplied endpoints, arc midpoints and correspondence. A disk
centred at the origin with radius at least each arc centre distance
plus radius and each line endpoint distance covers both sections.
It covers all intermediate homothetic sections by convexity.
Keep the whole loft in the retaining box, then use ordinary booleans
or clip by the other operand. A reversed subtraction can cut the
loft directly. See the original [stadium control](../../../diagnostics/attached-cutter).

The [profile inventory](loft_profiles.csv) separates four-edge
capsules, five to nine edges and ten to eleven edges. For each,
use the lowest, median and highest scale as the three pilots.

## Partdown 2 round 73

All nine pilots and 19 further rectangular and circular helices passed live and standalone at 1e-7.

A [public valve body and three original controls](../../../diagnostics/attached-cutter)
establish the attachment convention for an imported cut. For placement
Rx + b give the tool the inverse frame (Rᵀ, −Rᵀb). In local coordinates
cut the whole helix H from a box C. Cutting that tool from any stock
inside the moved box leaves exactly the stock intersected with RH + b.
For a complete helix the retaining box extends past the largest section
radius and the sum of axial section extent and total rise. For an
intersection enlarge the tool box past the distance to the other origin
plus its full primitive dimensions. Ordinary union and difference then
work on the retained solid. The reversed difference cuts directly.

If both cylinder endpoints have radial distance less than the inner
helix radius minus cylinder radius, convexity bounds the entire cylinder
inside the central opening. In this disjoint case clip the positive helix
with the actual cylinder via an outside cut. This preserves the existing
empty-result diagnostic. The first imported intersection for
`helices-1ead403ebcbe241b` had an unrecognised empty boolean diagnostic.

Every imported source travels with its entry file in the same case
directory. The index binds it by SHA-256 and replay checks the import
before invoking the compiler. The tool is ordinary Partdown 2 source.
No intermediate geometry is read back into the translation.

For a round section the helix centreline has constant speed
√(radius² + rise²) per radian. On 4,096 equal angular intervals,
inflate the section radius by this speed times half the interval width.
If every midpoint lies farther from the cylinder axis than this bound
plus the cylinder radius, even the enlarged balls miss the cylinder.
This also proves separation for `helices-fa184c2d6e740974`. The bound
selects the construction only. Both solids and their actual intersections
are built without sampling, for both placements.

## Partdown 2 round 72

All [nine pilots](round72/outcomes.csv) and the
[last leaning room](extend72/outcomes.csv) passed live and on replay.
The [72-round audit](expansions72.csv) accounts for all ten.

Reuse the two exact cylindrical cuts or fills in round 37. The upright
is tangent to their intersection, so a single edge witness follows
the chain. With R = 2, upright radius r and initial cylinder axis
height h, the centre in an orthogonal corner obeys x = y and
(x − R)² + (z − h)² = (R − r)² from both tangency conditions.
This includes r = 1.999998 with no rounding of the input.

In a leaning room write x = z tan λ. The stock clips the rotated
box to x ≥ z tan λ, 0 ≤ z ≤ 14, 0 ≤ y ≤ 24 and x ≤ 24.
Here the 14 and 24 limits come from the second cutting box, before
the tool meets the stock. With s = sin λ, c = cos λ, use centre
(d,R) where d = R(1+s)/c. Its signed distance cd − Rs from the
wall is R. The arc touches the floor at (d,0) and the wall at
(sd,cd). Add the side fill and let the sharp intersection trim
both, then use the original upright witness for the second fillet.
The first draft used a straight-only path outside the local grammar.
The recorded construction uses the established polygon reducer.

## Partdown 2 round 71

All [nine pilots](round71/outcomes.csv) passed live and standalone.
This closes the remaining clipped elliptic prisms, sunken posts and
post holes. No direct expansions remain for these triples. See the
[71-round audit](expansions71.csv).

The closing chord at x = 4 joins (4, ±1.8) on the ellipse of semiaxes
5 and 3. In unit coordinates the endpoints are (0.8, ±0.6). The
opposite point is (−1,0), the tangent intersections are (−1, ±3),
and each half-angle cosine is √((1 − 0.8)/2). These are exactly the
two rational quadratics after scaling. Intersect the full ellipse
with x ≤ 4 for the stock. Removing the chord face restores the full
ellipse over the original 6 mm extrusion.

The three selected edges of each junction are the rod rim and both
parts of the floor to wall edge. Springcraft specifies mutual trimming
of the two fills at the sharp third edge. Thus the post is the union
of the separately rounded rod and wall on the slab. The hole is the
dual intersection of the retained regions. Round the entire rod rim
before adding the wall or cutting away the outside of the wall. Any
extension behind the wall is buried in its 3 mm thickness or removed.
In the hole version the temporary blank extends to y = 6, outside both
the rim and the final wall for every lean.

For lean λ let s = sin λ and c = cos λ. In wall section (y,z) the
centre (−d,r) has height r and signed wall distance −cd − sr = −r,
so d = r(1 − s)/c. The tangent points are (−d,0) and (sd,cd).
Extrude the exact intervening arc along X. This avoids relying on
the unresolved three-witness parser issue [#16](../../../diagnostics/edge-addition/issue.md).

## Partdown 2 round 70

All [nine pilots](round70/outcomes.csv) passed live and on standalone
replay. These exhaust the six remaining adjoining sweeps and all
three elliptical horns. The [70-round expansion audit](expansions70.csv)
keeps the attempts separate from distinct IDs.

For stock minus sweep, enclose the entire extended round 47 footprint
and stock in a box. Cut an internal prism of height 2h and roll the
two interior rims from witnesses on the straight lead. The lower
round reaches at most halfway to the upper edge. Its complement is
exactly the rounded tool section by the [round 47](#partdown-2-round-47)
offset argument. At r = h the rounds meet in the middle. Restore
the two outward end masks, then intersect with the original stock.
See the [independent cavity controls](../../../diagnostics/cavity/README.md)
for the finite wall and limiting cases.

For each horn, scaling local coordinates about (4,0) by 1/4 and
1/9 gives four exact unit quarter circles with tangent intersection
controls and weight √½. Thus the meridian is an 8 × 18 ellipse
tangent to the axis. A complete turn can start on the opposite
side. Remove the appropriate half-planes in the original frame to
keep 90°, 180° or 270°. For the reverse difference, cut the whole
turn, restore the excluded angles and clip to the stock.

## Partdown 2 round 69

[Six of nine](round69/outcomes.csv) passed live and on standalone
replay. All three successive rounds passed and no open member of
their generators remains. See the [69-round audit](expansions69.csv).
All 23 diagnostic spindle recoveries now have strict translations
with the unmodified reader across rounds 67–69.

* Reuse the lower corner column for the two inside fillets. Emit
  the small core width in decimal notation. For the turned shoulder
  split at the cylinder tangent height and at the sphere join.
  The meridian disk centred at radial distance x is clipped to this
  height interval. The outer radius decreases to u > x, so fill the
  axial core of radius x throughout. The first attempt omitted this
  core and failed B14 on a small internal cavity.
* For a plate with a hole of radius b smaller than the offset r,
  the outward extent at radius ρ ≤ b past either end is
  √(r² − (b − ρ)²) by distance to the rim. Replace the two full
  end cylinders in the expanded blank with this clipped disk turn.
  The [thin sleeve diagnostic](../../../diagnostics/thin-tube/)
  explains both remaining B9 ambiguities.
* Turn an equal-axis ellipse tangent to the axis, then remove the
  unwanted half or quadrant in the original frame. The first draft
  handled the operand alone. Apply the same trim inside each Boolean
  request. Both partial horns now pass. The linked torus chamfer
  builds with a 45° change to the second starting meridian but B15
  remains ambiguous. [#27](../../../diagnostics/ring-chamfer/issue.md)
  concerns a separate reflected frame.

## Partdown 2 round 68

[Round 68](round68/outcomes.csv) and [expansion](extend68/outcomes.csv)
added eight strict wins with the original reader on 0.2.0. Seven of
nine pilots passed live and standalone. The last rounded polygon
also passed both ways. The [expansion audit](expansions68.csv)
records the groups.

At height z above the start of a top round of radius r, dilate the
convex polygon of corner centres by a disk of radius
R − r + √(r² − z²), for 0 ≤ z ≤ r. Below that use radius R.
The core polygon, swept tangent strips and full corner disks cover
the dilation. Each corner turn uses a clipped equal-axis ellipse
and retains the positive R − r flat. Mirror the same section for
the lower elbows, including the inner tool for the shell.

For the horn, turn a complete equal-axis ellipse tangent to the axis.
This also recovers the union in the [ray investigation](../../../diagnostics/horn-ray/).
For the two 0.0001 mm overlaps, subtract a coaxial bore from a disk
extrusion over the plate height. B9 still reports ambiguous points.
A separate attempt using equal-axis ellipses for the original operands
was refused at the plate sketch. Neither clearance is credited.

## Partdown 2 round 67

[Pilots](round67/outcomes.csv) · [Expansion](extend67/outcomes.csv) · [Translator](../clipped_circles.py) · [Audit](expansions67.csv)

The [two original controls](../../../diagnostics/clipped-disk/README.md)
establish volumes and ray behaviour for equal-diameter ellipses
intersected with rectangles. All scored cases use the unchanged
Quiddity 0.7.3 reader. None of the results below uses outer-sheet
filtering from the earlier diagnostic.

For an offset of a torus with major radius M, grow its tube radius
to r by adding the displacement. Once r exceeds M, the filled
meridian at radius ρ ≥ 0 satisfies (ρ−M)² + z² ≤ r². Intersect
a disk centred at −M with the left half-plane before turning.
This also reproduces the apple profiles whose two endpoints lie
on the axis. For those Booleans the box base contains the spin axis
and its normal is the profile frame's X direction. The first three
apple tests gave B9 ambiguity or classification disagreements.
Use the perpendicular radial basis Y,−X consistently so the seam
lies in the box base. All three passed live and on standalone replay.

For the end-rim fillets of radius r on a cylinder of height h and
radius R, retain the full cylinder to h−r and a core of radius R−r
above it. Fill the balance with a revolved upper quarter disk, with
centre (−(R−r),h−r) and radius r, tangent to both wall and flat.
This keeps the small top disk at its authored size.

All nine pilots and four remaining apple cases passed at 1e-7 live
and on standalone replay. The offsets and three nearly full-radius
rims have no remaining members in these subgroups. The four apple
expansions were previous combined failures outside the unsupported
inventory. Exclude the apple that already passed in round 27.
These 13 wins supersede diagnostic-only recoveries for the same IDs.
The original recordings, reader version and judge remain intact.

## Partdown 2 round 66

[Pilots](round66/outcomes.csv) · [Translator](../reflected.py) · [Audit](expansions66.csv)

For a complete circular orbit the start direction may be reversed.
Use the left half ellipse for both operands of the coincident cases.
On the horn and perpendicular ring pairs, reverse both transverse
basis vectors, keeping the axis and handedness. No dimensions or
witness coordinates change. For the chamfers use the left cap from
round 65 and the round 64 chord tool. An equal chamfer uses the
same distance along the flat and as a chord on the curved face.

Seven of nine passed on 0.2.0. The [last cap chamfer](extend66/outcomes.csv)
also passed. All 24 spheroid Boolean cases and all 12 spheroid cap
treatments now have strict passes. Two perpendicular ring fillets passed.
The ring chamfer failed to close a loop in this representation.
[PartUp #27](https://github.com/pzfreo/partup/issues/27) includes an
[original two-ring control](../../../diagnostics/ring-chamfer/issue.md).
This goes beyond the seam-dependent fillet in #22.

The initial audit detected two missing programs when the cylinder
preceded the horn. After routing both operand orders through the horn
translator, that same case still had three crossings against two (B26).
All 98 pilot requests and eight expansion requests are backed by
standalone files. Every final replay agreed with its live result.

## Partdown 2 round 65

[Outcomes](round65/outcomes.csv) · [Translator](../cap_turns.py) · [Audit](expansions65.csv)

The [reflected control](../../../diagnostics/v020/README.md#reflecting-the-meridian)
uses a left half instead of a right half. At any height the swept
circle of radius |x| is unchanged. Use this same convention on each
elliptical turn in all placements and on both operands. Circular
sections retain their exact arc.

For a cap fillet of radius r on the ellipse (a cos t,c sin t), let
(u,v) be the unit vector along (c cos t,a sin t). The rolling centre
is the contact minus r(u,v) and its height is c/2 + r. Since r is
below both extreme curvature radii, the inward parallel height increases
along this arc. The starting height is below the target, and c − r is
above it because r < c/4. Bisect for the unique contact. The normalised
sum of the radial directions (0,−1) and (u,v) gives a midpoint on
the fillet. Revolve a subtractive profile along that arc and close
the tool outside the retained cap.

All nine pilots and all [twelve expansion cases](extend65/outcomes.csv)
passed at 1e-7 on PartUp 0.2.0, including six previous round 62
failures and two previous round 63 failures. The 84 pilot and 116
expansion requests all have standalone files. Replay matched the
live outcomes. This covers every touching pair, spheroid and box,
and cap fillet. Coincident pairs and cap chamfers remain separate.

## Partdown 2 round 64

[Outcomes](round64/outcomes.csv) · [Translator](../meridian_cuts.py) · [Audit](expansions64.csv)

For the unequal cap chamfer the second witness lies on the flat.
Move inward by its setback and find the other contact on
(a cos t,c sin t) by chord distance from the original rim. Between
π/6 and π/2 the horizontal and vertical displacements both grow.
Bisection therefore selects a unique contact. Extend the line through
the two contacts and turn a polygonal cutter about the axis.

For the lower groove write Q = (6 − 3 sin t,6 − 1.5 cos t).
The outward ellipse normal points along (−sin t,−2 cos t).
With (u,v) the positive unit components, the rolling centre is
Q − r(u,v). Tangency to the drum fixes its radius at 6 − r,
so solve 3 sin t + r u = r. Both terms increase on the first
quadrant. The circular cutter starts at the cylindrical tangent,
passes through the bisecting radius and ends at Q. Its two closing
segments run outside the retained stock. This construction uses
only the supplied radius and profile data.

On the sloped block the four weight √½ quarter conics have control
points (±3,±3) and intercepts ±3. They describe a circular tool of
radius 3. Extrude the supplied quadrilateral, add or subtract the
exact cylinder, then round the intersection at the supplied witness.

The three earlier native groove fillets in round 63 also have the
expected toroidal supports. For radii 0.4414776913019212, 0.5 and
1.079639922043932 the independent solution places the centres
at heights 4.073719017, 4.019339153 and 3.504444057 respectively.
In each original-position export the z coordinate of STEP #39 agrees
to nine decimals and torus #43 has major radius 6 − r. These support
checks alone cannot distinguish trim and classification errors.

On 0.2.0 the direct groove cut and sloped block groups both
passed three of three. The circular two-setback treatment passed.
Two unequal-axis caps still lack mass at B1 and B43. The
[qualified expansion](extend64/outcomes.csv) includes both B15
grooves from round 63 and the fourth sloped circular profile.
All three passed at 1e-7. All 60 pilot and 20 expansion requests
have standalone files. Four sloped tools defined by splines remain
outside the circular construction.

## Partdown 2 round 63

[Outcomes](round63/outcomes.csv) · [Translator](../oval_edges.py) · [Audit](expansions63.csv)

Nine IDs on [0.2.0](../../../diagnostics/v020/README.md), 72 standalone
requests. The first construction had six missing mass results and
three refusals for sketch subtraction. [PartUp #26](https://github.com/pzfreo/partup/issues/26)
has an [original rectangular control](../../../diagnostics/ellipse-notch/issue.md).
Retesting the same nine with the following exact specialisations
gave one strict pass per triple. All outcomes matched on replay.
No triple qualified for expansion.

For equatorial and polar radii a,c the rim is (√3 a/2,c/2).
The arc from there to (0,c) spans 60° in the unit circle before
scaling, so the rational control is the tangent intersection (a/√3,c)
and its weight is cos(30°). Intersect the ellipse with a rectangle
starting at (0,c/2). For a = c = 2 the circular arc passes through
(1,√3). Both circular finishes passed. Unequal-axis fillets and
chamfers lack mass at B1 or B16.

The groove quadrants have weight √½ and control points (3,4.5)
and (3,7.5). Removing the full elliptic turn of radii 3 and 1.5
centred at (6,6) from a radius 6 drum leaves exactly the inner half
of that ellipse. Apply the finish at the supplied lower-mouth witness.
One passed, one gave an ambiguous point and one disagreed on seven
classifications near the blend. Keep both B15 failures open.

## Partdown 2 round 62

[Programs and outcomes](round62/outcomes.csv) · [Translator](../spheroids.py) · [Audit](expansions62.csv)

On [PartUp 0.2.0](../../../diagnostics/v020/README.md), all 90 requests
had standalone files. The live and replay outcomes agreed. Two rational
quadrants of weight √½ with tangent-intersection control points describe
the right half of the ellipse. Clip to x ≥ 0 by intersecting with a
rectangle extending beyond both poles and the equator. Revolve about
the closing diameter using the supplied frame. Use the same profile
for a second additive or subtractive turn, retaining the inside for an
intersection.

One of three coincident cases passed at 1e-7. Neither the touching
nor the box triple had a pass. Seven failures lack mass for an operand
and one for a difference (B1). The independent placement controls
reproduce missing mass on an uncut spheroid. No group qualified for
expansion. Ten further unequal-axis cases remain untested by this route.

## Partdown 2 round 61

Nine cases replayed on c310fa9. Two earlier B1 failures passed at
1e-7. Neither win changes the archived combined score. No triple
qualified for expansion.

For both nearly coincident differences, cyclically permute each
box's local axes and dimensions from XYZ to YZX. Cut inward from
the tool's positive X face by exactly its X extent. This preserves
the complete rotated boxes and the tiny differences in placement.
The near-equal room still lacks 304 Q11 answers. During recording
the sphere cut was passed to the linear helper. Corrected this to
the existing rotary helper and reran the same selection.

For both thin annuli draw each circle as two semicircles. B9 still
finds an ambiguous point. The two-arc horn with a rotated meridian
refuses the union. For the three ring pairs choose a complete first
turn with frame (−Y,−X,−Z), moving its meridian away from the
contact. All three now build but fail B15 classification. See the
[independent seam control](../../../diagnostics/ring-seam/issue.md).

## Partdown 2 round 60

The three two-call drafted angles and three crowned bars passed live
and on standalone replay at 1e-7. The last crowned bar also passed
both ways. All three ring programs still have unresolved outcomes.

* Reconstruct both L sections as in [round 58](#partdown-2-round-58).
  The first point is the midpoint of the fourth upright, the concave
  corner. Apply its radius alone. On each cap the two edges at the
  rounded corner are joined by a tangent arc. The 15 remaining witnesses
  select the other five uprights and five sharp chains per cap.
  Match the points to those midpoints and apply the second radius
  to the wedge's remaining sharp edges. The first radius stays distinct.
* Use [the crowned bar construction](../crowns.py) through the end
  treatment. The two side witnesses lie at y = ±1.5 and
  z = 2.5 + √(9 − 1.5²). Their ball centres lie at y = ±(1.5−r)
  against the two parallel walls. Even the inward extrema of the balls
  stay at least 1.5−2r ≥ 0.3 mm away from the symmetry plane for
  r ≤ 0.6. The two operations act in disjoint regions, including
  their contacts on the earlier end round, so apply the two witnessed
  fillets in order. This argument does not extend to interacting edges.
* For the perpendicular rings, reversing local X and Z on the full
  first revolution preserves both radial and axial squared distances.
  The first meridian then lies on the negative X side, away from
  the second ring which has x ≥ 3. The second meridian lies beyond
  the first ring's maximum x = 13. Preserve the original Boolean,
  treatment size and witness point. This did not clear the two
  [round 53](#partdown-2-round-53) measurement failures.

### Other geometry reviewed alongside round 60

The 19 moving two-section lofts require the original judge's
transformed intersection (Springcraft 3.1.1, suite/src/run.rs lines 4718–4722).
For all 19 input rotations the greatest absolute component of the
transformed Z direction is below 0.992. No principal plane represents
those sections. The direct loft route is blocked by [PartUp #20](../../../diagnostics/placed-loft/issue.md).
A [subtractive control](../../../diagnostics/placed-loft/placed-bore.part)
fails as well. No loft score changed.

A lexical screen of 5,705 distinct cached public Partdown 2 texts
found 195 chamfer calls. Two had a third argument, both run_on.
Two indexed arrays selected a single value. No call demonstrated two
independent setbacks. [PartUp #21](../../../diagnostics/run-on/issue.md)
records the two public option examples and independent parser controls.
This evidence is limited to the surveyed texts.

For the ten elliptic drums with semiaxes 10 and 6 the inward parallel
at distance t has support function √(100 cos² θ + 36 sin² θ) − t
since 0 < t ≤ 2 < 3.6, the minimum curvature radius. An ellipse would
have to have semiaxes 10−t and 6−t from the axial supports. At 45°
its squared support is 68−16t+t², different from 68−2√68 t+t².
Even a loft with the correct end intercepts would miss this boundary.
The 14 other unequal treatments need separate contact analysis.

The two B15 ambiguities in round 60 are the union chamfer and
difference fillet. The union fillet now refuses the rolling sections.
Its earlier STEP ambiguity remains unresolved. No credit is assigned
to any of the three ring cases.

## Partdown 2 round 59

Six stretched cylinders and four near-similarity cylinders passed at
1e-7 on c310fa9. Both pilot triples passed before all four remaining
members were admitted. The three stretched cone pilots were refused.
All 13 results repeated from 26 standalone programs.

Write u, v, w for the linear images of the original frame axes. Take
z = w / |w|. Project the two radius vectors r u and r v into the
plane perpendicular to z. Rotating the disk parameters by half the
angle atan2(2 U·V, U·U − V·V) for projected vectors U,V makes the
resulting columns orthogonal. Their lengths are the ellipse semiaxes.
The affine image of the unbounded cylinder consists of all lines
parallel to w passing through this ellipse. The largest displacement
along z of a transformed cap about its centre is
r hypot(u·z,v·z). Extrude with this allowance plus 1 mm at each end.
Cut back to the original transformed cap planes with normals parallel
to u × v, orienting their retained sides using the sign of (u × v)·w.
The original affine matrix is used even in the near-similarity cases.

For frusta use u,v directly in the same diagonalisation. At each
height the disk centre and both semiaxes interpolate linearly between
the two caps. Corresponding angular parameters therefore give a
two-section loft on parallel placed frames. [PartUp #20](../../../diagnostics/placed-loft/issue.md)
rejects even axis-aligned explicit frames in this operation, although
the equivalent xy control builds. The seven affected cone inputs
include two near-similarity transforms. Only three cones were run.
The other 16 unresolved affine inputs are spheres or tori.

## Partdown 2 round 58

All three fillets and three chamfers across a change of convexity and
three single-call drafted angles passed live and on replay at 1e-7.
Both remaining convexity cases passed in the same two modes.

For the four-by-four height net both clamped cubic knot vectors have
one span. Every control height equals the bilinear function at (i/3,j/3).
The cubic Bernstein basis sums to one and reproduces its linear parameter,
so the tensor surface equals that function exactly. Loft the two end
polygons on parallel yz planes. The flat box shares the entire first
section and leaves the selected straight top edge. Preserve each supplied
witness and scalar. The [midpoint control](../../../diagnostics/saddle/issue.md)
is a separate compiler failure. It gives no reason to reject every edge
with a change in convexity.

For each drafted arm, intersect the plane triples and check the eight
vertices, twelve edges, six faces and rectangular caps. Convexity gives
the hull of the cap rectangles. Their matching sides vary linearly with
height. The two arms have common lower bounds and the same strict ordering
of opposite sides at both ends, so their union has the interpolated L
section everywhere. Use the [two-section loft](round7/outcomes.csv).
Verify a bijection between the supplied points and the twelve cap and
six upright edge midpoints before [rounding the whole feature](../../../diagnostics/all-edges/issue.md).
The three two-call variants have different radii and remain separate.

The 40 standalone slab inputs fail the same linearity screen. For each
row and then each column compare control j to endpoint interpolation at
the cubic Greville abscissa (k[j+1]+k[j+2]+k[j+3])/3. Take the maximum
absolute residual per direction, then the smaller of the two. The minimum
over the 40 nets exceeds 1.64 mm. Uniqueness of B-spline coefficients
rules out linear interpolation in either given direction. This screen
uses only input data and gives no scoring credit.

## Partdown 2 round 57

The nine pilots and seven expansion cases passed live and on standalone
replay at 1e-7 with 128 programs. These cover eight askew eaves, four
vanes on crowns and four sloped rims. For an extrusion the witness lies
inside its height on a finite profile segment or arc. For a full revolution
the local radial distance and axial height identify the meridian segment.
For intersected boxes the point satisfies every slab bound with exactly
one tight plane. Keep the input Boolean operation and select the shared
edge by its given point for a fillet or equal chamfer as in round 52.
The eight other sloped rims need separate spline or conic analysis.

## Partdown 2 round 56

All nine pilots and five expansion cases passed live and on standalone
replay at 1e-7 with 70 programs. Six straight, four leaning and four
turned cases place a rod or bore at a wall. The witness lies on the
wall's base edge outside the tool radius. For bores the ledge meets
the wall bottom exactly. For rods the stock edge survives outside the
rod. Preserve the stock and tool operations and use the point selector
with one radius as in round 50.

## Partdown 2 round 55

[All nine pilots](round55/outcomes.csv) and [ten additional cases](extend55/outcomes.csv)
passed live and on standalone replay at 1e-7 on c310fa9. All 148 requests
have standalone programs. This completes the three deck feet, four bore
rims crossing a tangent edge and twelve rounds ending at tangency.

The [translator](../tangent_edges.py) retains the original point and
radius with the [single near selector](../../../diagnostics/near/issue.md).
For a deck or bore, project into the extrusion frame. Require exactly
one line segment or circular arc containing the point in its interior,
and axial coordinates inside both the extrusion and cylinder. The
cylindrical radial distance must equal the tool radius. Tangent changes
elsewhere along this edge do not change the witnessed branch.

For the nested cases, the two cylinder equations in the common frame
are (x−5)²+y² = 25 and (x−5)²+z² = 25. Thus z = ±y. The boxes continuing
each cylinder leave the y < 0, z > 0 branch exposed. The translator
checks both cylindrical walls, excludes both continuation boxes and
requires the point inside the outer clipping box. It keeps the original
difference or intersection. The end of the round where the faces
become tangent is determined by the geometry. No substitute stopping
plane or adjusted radius is used.

A separate [placed helical cut control](../../../diagnostics/placed-helix/issue.md)
reproduces [PartUp #18](https://github.com/pzfreo/partup/issues/18).
The pinned reader measured one valid solid of volume 1091.494937688037
mm³ for standard.part. Both straight.part and tilt.part were rejected.
This blocks the current moved-intersection construction in rounds 41
and 43, covering 30 helices and four runouts. A fix needs new testing
of the full construction before any case can receive credit.

## Partdown 2 round 54

[All nine pilots](round54/outcomes.csv) and [both remaining cases](extend54/outcomes.csv)
passed at 1e-7 live and on standalone replay using c310fa9.
All 44 requests have programs. These 11 wins cover the eight off-axis
fillets and the remaining three analytic surface matrix fillets. The
six matrix cases with spline or weighted conic stock remain open.

The [round 53 face equations](#partdown-2-round-53) apply unchanged.
For the off-axis unions and differences the triples cover cylinder/cone,
cone/cone and torus/cylinder. Expand each to sphere/cylinder only after
all three pass. The matrix triple covers cylinder/sphere, cone/sphere
and torus/cylinder. In every case the point supplied to the single
near selector is on both faces. The Boolean determines which side of
the second face remains material. The perpendicular ring pair has a
different contact geometry and remains outside these groups.

## Partdown 2 round 53

The [expansion audit through round 52](expansions52.md) identified
a single-witness construction across several generator names. The
[nine pilots](round53/outcomes.csv) scored eight strict passes.
All three equal-setback pipe tee chamfers passed, as did the three
analytic chamfer pilots on cylinder/cone, ring/ring and sphere/cone.
These cover both union and difference. The fillet pilots included
a box/cylinder already supported by round 50 and a sphere/cone cut.
Both passed. A union of two perpendicular rings failed B15. Keep the
other 12 analytic fillets outside this expansion.

The [translator](../analytic_edges.py) checks the witness in each
operand's local coordinates. Let ρ = hypot(x,y). The existing
[box and cylinder test](#partdown-2-round-50) covers a cap interior
or a cylindrical wall between the caps. Require hypot(ρ,z) = R for a
sphere, hypot(ρ−M,z) = r with M > r for a ring, and
ρ = r₀ + (r₁−r₀)z/H with 0 < z < H for a cone. Thus the point lies
on both supporting faces, specifying the local branch even if the
intersection has multiple loops. The largest absolute equation
residual among the 29 candidates was below 4e−14 mm for the new
surfaces. Preserve the Boolean order, point and size. The public
[near fillet](../../../diagnostics/near/issue.md) and
[near chamfer](#partdown-2-round-52) use a single scalar. No
two-distance treatment was replaced with an equal chamfer.

The [eight remaining equal analytic chamfers](extend53/outcomes.csv)
are enumerated in [subgroups.csv](subgroups.csv). Seven passed.
All 17 outcomes repeated with the standalone programs and the
[c310fa9 wheel](../../../diagnostics/c310/README.md), with every
pass at 1e-7. The 68 requests have 68 standalone programs.

The [fillet](round53/cases/fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73/04-fillet.part)
and [chamfer](extend53/cases/chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f/04-chamfer.part)
of the same two-ring union failed B15 with ambiguous STEP classification.
The pinned reader reported one geometrically valid solid for each
finished file. This alone cannot distinguish an export problem from a
reader problem. Both cases remain uncredited.

A replay with `PARTDOWN_TRACE_AMBIGUITY=1` for the fillet reported
(6.529782119669989, 1.432497951523306, −1.2046325850054593)
and (5.692865006134928, 3.7215584990731236, −1.3471910300058814).
Calling the pinned classifier on the finished STEP independently
returned unknown for both. The first point has signed tube distance
hypot(hypot(x−16,z)−10,y)−3 ≈ −1.497439 mm from the second torus.
It is interior before blending and must remain inside when adding
a concave fillet. The second point is outside both original tubes.
Its final status needs an independent check of the rolling surface.
These are diagnostic observations only.

## Partdown 2 round 52

The [nine pilots](round52/outcomes.csv) passed live and on standalone
replay at 1e-7 with [c310fa9](../../../diagnostics/c310/README.md).
For semiaxes a ≥ b, sort by treatment size d divided by the minimum
curvature radius b²/a. Take the lowest, upper middle and highest in
each generator. Both plate samples include a boss and a through hole.
The tightest rim chamfer reaches 99.9999% of that radius.

The [translator](../oval_treatments.py) uses the exact quarter conics
from [round 51](#partdown-2-round-51). It checks the witness against
the ellipse in local coordinates. A free rim lies at extrusion height.
For a boss the witness lies at the start of the extrusion on the plate
top. For a hole the cutter crosses that plane strictly between its ends.
The witness must be interior to the plate footprint in both cases.

For perimeter L the area swept out to normal distance u is Lu + πu²
outside and Lu − πu² inside, by integrating the offset length L ± 2πu.
The inward offset stays below the minimum curvature radius. Integrating
the band in height z from 0 to d gives the volume change in magnitude.
An equal chamfer has u = d − z, giving Ld²/2 ± πd³/3. For a quarter
round u = d − √(d² − (d − z)²), giving Ld²(1 − π/4) + πd³(5/3 − π/2)
for the exterior band. A boss gains the exterior band, a bore loses
it and a free rim loses the interior band. These geometric checks
justify the construction independently of the unchanged judge.

Public Partdown 2 selector evidence, with commits pinned in the links

- [cell_door.part.txt, lines 14–21](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/cell_door.part.txt#L14-L21)
  uses `chamfer(edges(near: ...), ...)` on a bore (2026-12-23 UTC, MIT).
- [n_post.part.txt, lines 7–9](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/nature/n_post.part.txt#L7-L9)
  uses `chamfer(edges(post.end, post.sides), 3.4)` (2026-12-22 UTC, MIT).
- See the earlier [near fillet](../../../diagnostics/near/issue.md) and
  [ellipse dimensions](../../../diagnostics/ellipse/issue.md) evidence.

[All seven remaining cases](extend52/outcomes.csv) also passed live
and on replay at 1e-7. The 64 standalone files cover all 88 requests
including repeated calls. All 16 IDs were previously unsupported.

| Generator | Pilot passes | Expansion passes | Total |
|---|---:|---:|---:|
| Elliptical prism rim chamfers | 3 | 5 | 8/8 |
| Elliptical foot and hole chamfers | 3 | 1 | 4/4 |
| Elliptical foot and hole fillets | 3 | 1 | 4/4 |

## Partdown 2 round 51

[All five remaining cases](extend51/outcomes.csv) passed at 1e-7
live and on replay. This adds 14 distinct strict passes in total.
The three generators now have 4/4 tight pockets, 6/6 filleted
elliptical rims and 8/8 equal curved lofts, including the four
circular lofts already verified. The 14 new cases contain 92
standalone programs for 114 requests.

The [nine pilots](round51/outcomes.csv) use three tight pocket
floors, three equal-section elliptical lofts and three elliptical
rims spanning the low, middle and high axis ratios. All passed
live and on standalone replay with the [c310fa9 wheel](../../../diagnostics/c310/README.md).
The [translator](../oval_loops.py) uses only protocol geometry.

**Equal sections.** Each quarter has endpoints on consecutive
coordinate axes, the intersection of their tangents as control and
weight √½. Scaling a unit rational circular quadrant by a and b
gives exactly this conic. Check all four quarters in cyclic order
at every height, allowing different starting vertices. Equal sections
therefore give an [ellipse](../../../diagnostics/ellipse/issue.md)
of full widths 2a and 2b extruded from first to last height in the
supplied frame. Its volume is πab times the height. Keep the box
operations, including reverse subtraction and the moved intersection.
For intersection, remove both axial exteriors and then the lateral
complement over the box height. The finite clip distance exceeds
the frame separation plus both bounding diagonals.

**Elliptical rims.** The upper cap meets one closed wall loop.
The supplied point lies on that ellipse at the top height. The
[cap and sides selector](#partdown-2-round-44) rounds the whole loop.
For a≥b the radius of curvature is
(a² sin² θ + b² cos² θ)^(3/2)/(ab), so its minimum is b²/a.
Each rolling radius is strictly below this minimum and the stock
height. At depth d in [0,r] the inset is r−√(2rd−d²).
The area removed from an ellipse of perimeter L by inset u is
Lu−πu² in this range, giving an independent section check.

**Tight floors.** A blind cut with a single closed outline selects
the [floor and wall loop](../../../diagnostics/pocket-rim/issue.md).
The picked point is on exactly one boundary segment at the floor.
Retain the two tight corners and the requested radius. Q4 removes
two spherical zones sequentially. Each sphere is a revolved
semicircle about its diameter. The initial pilot translation missed
the second subtraction, which the judge can skip. The archived
pocket recordings and replays include both cuts. No missing request
is counted as a construction.

## Partdown 2 round 50

[All nine pilots](round50/outcomes.csv) and [all eleven remaining
cases](extend50/outcomes.csv) passed at 1e-7 live and on standalone
replay. This completes ten pipe tee junctions, six leaning cylinder
feet and four slant-cut rims. The 20 passes are isolated results.

The [new compiler](../../../diagnostics/c310/README.md) is used from
round 50. Earlier archives retain their original compiler identities.
The [published selector](../../../diagnostics/near/issue.md) takes
a point in model coordinates. No experimental option is enabled.
The [translation](../near_edges.py) uses the supplied feature point
and radius unchanged. In each operand frame, a cylindrical side
requires x²+y²=R² with 0<z<h. A box cap requires z=0 or z=h and
the point strictly inside the rectangle. These checks distinguish
the tee intersection from the free rims and identify the intended
inclined join on the feet and slant cuts. They establish selection
only. The unmodified judge tests the resulting blend.

## Partdown 2 round 49

All six adjacent-edge [pilots](round49/outcomes.csv) and
[both remaining cases](extend49/outcomes.csv) passed at 1e-7 live
and on replay. Both box differences still lack B1 mass. The room
still fails Q11. No score changed for those three.

The [two-square construction](../touching.py) checks every input
edge, including both visits to (s,s). Each square has area s².
They meet along a single vertical line, which contributes no volume.
The requested upright is at (0,0) on the first square. Removing a
right triangle of legs d subtracts sd²/2. Rounding with a quarter
circle centred at (d,d) subtracts sd²(1−π/4). The second extrusion
retains the touching edge and the whole remote square. No gap or
overlap is inserted.

For three differences between congruent boxes, place the cutting
sketch at the centre of the tool's top face. A depth h in the inward
direction removes exactly its local interval [0,h]. Retain the
original motion and all small dimensions, including the room's
subsequent blends and sphere cut.

## Partdown 2 round 48

[One strict win in nine](round48/outcomes.csv), offset 6246, live
and on replay. No group qualified for expansion. The
[meridian construction](../axis_limits.py) uses major radius R and
dilated tube radius r>R. The axis endpoints are at ±√(r²−R²).
Put a break at maximum radius R+r and trace each arc through the
point at half its central angle acos(−R/r). The two other spindles
failed B15. The unchanged judge alone determines the ledger.

Four quarter arcs through the horn's extrema let the full horn union
build, followed by an extra B26 ray crossing. Both partial turns still
refuse on splitting at the pinch. [PartUp #13](../../../diagnostics/horn/issue.md)
reproduces that split on a separate radius 4 disk and includes controls.
The full horn B26 discrepancy has no assigned cause.

For two coaxial clearances the through pin extends past both ends of
the bored plate. Revolving the rectangle between the bore and pin
radii over the plate height gives their exact annular intersection.
Both still fail B9. The near-equal internal blend now includes its
sphere subtraction as an explicit revolved semicircle cut. Q11 still
lacks answers at 304 of 408 points. Its 0.000002 mm flat is retained.

## Partdown 2 round 47

[Three strict wins](round47/outcomes.csv), one in each group of three
[adjoining paths](adjoining.csv). All nine use the same
[planar construction](../adjoining.py). For section half-width w,
half-height h and corner radius r, trace both offsets of the centreline
at radii R±w and close the ends with semicircles. Extrude through 2h.
Roll both rims with the round 44 selector. At depth d ≤ r from either
cap the remaining half-width is w−r+√(2rd−d²), exactly the requested
section, including the disk limit w=h=r. Local outward half disks of
radius 1.05w remove the end extensions. The offsets recede from each
end plane through the first quarter turn since R>w. Beyond it, bound
the travel of every offset point from its interval midpoint by
(R+w)Δθ/2 or half the straight subinterval. Require separation from
the trimming disk or its outward half-plane.

For reverse subtraction, distance to the stock is 1-Lipschitz. Bound
each moving section by its half-diagonal and add (R−u)Δθ/2 for travel
of its centre at inward offset u. This proves both bends clear in
b474 and f4ec. For d602 the four r by r corner squares of the first
bend clear the cylinder. Its sharp sector thus cuts exactly the same
subset of the stock. Subtract the second bend by the full meridian
and sector restoration, then cut the straight run. The six other
requests for stock minus sweep stay unsupported. None of the three
groups qualifies for expansion.

## Partdown 2 round 46

The [remaining upright](extend46/outcomes.csv) passed at 1e-7 on both
recording and replay. This closes all eight direct crossings and both
previously open sequential boxes.

[Two-run corners](../end_trims.py) use the same through-arc outline
and end-rim selector as round 44. The [input register](crossings.csv)
groups upright radius ρ relative to rolling radius r into ρ/r below
0.4, 0.4 through 0.5 and above 0.5. These are sampling groups only.
The construction uses the original two radii in all cases.

Extend the ends to x = −4r and y = b+4r and round the four uprights
to ρ. The target upright remains at (a−ρ,ρ). Its centre-path pivot
is at (a−r,r,h−r). Each added pivot is at least 3r beyond one of
the original ends. Springcraft tight.rs gives the corner neighbourhood
radius (1+√2)r, strictly less than 3r. The auxiliary turns and the
two return runs therefore disappear when cutting back to x ≥ 0 and
y ≤ b. Only the requested tangent runs and corner remain.
For the two-call box use the right-handed coordinates (w,a−u,b−v)
to map that same construction into the box frame. Keep the first
edge operation as a separate program.

[All nine pilots](round46/outcomes.csv) passed live and on replay,
including spherical outside-volume cuts. This replaces the failed
pivot transitions for three crossings and both two-call boxes.

## Partdown 2 round 45

All [ten further chains](extend45/outcomes.csv) passed at 1e-7
on recording and replay. The generator has one earlier combined
pass and 19 distinct isolated passes.

All [nine tight chains](round45/outcomes.csv) passed live and on
standalone replay, including the spherical subtractions for the
outside-zone volume. Group the [input outlines](chains.csv) by
four, five to six, and seven to eight turns. In each group take
the shortest, middle and tallest outstanding prisms by extrusion
height. The one previously passing four-turn case stays untouched.

Every profile has one closed tangent chain on its top. Use the
[placed end and side selector](../placed_rims.py) from round 44,
retaining each supplied arc and the requested radius even where
the new round is wider than the upright. Springcraft allows the
local transition to vary inside its prescribed balls. Its checks
on the volume outside, contacts and smoothness stay intact.

## Partdown 2 round 44

The [six remaining cases](extend44/outcomes.csv) gave two more strict
passes. Four polygon rims still failed B15. Earlier diagnostic reader
successes for those IDs used different programs and remain uncredited.

The [placed tank rim](https://github.com/moshrell/demo/blob/c17405a45ea4629f394a737234ffdaf4ed6576af/gegenlauf/tools/motor-cad/ladeluftkuehler_black.part.txt#L8-L11)
uses a frame and selects the end and sides of its extrusion. The
snapshot c17405a45ea4629f394a737234ffdaf4ed6576af is dated
2026-12-24 UTC, no detected root licence. See the [public index](../../../evidence/discovery/candidates.csv)
and [paired rim review](../../../evidence/README.md). An end/sides
selection on a single smooth closed loop gives exactly its cap rim.
The [translator](../placed_rims.py) checks the seed, endpoint
coordinates and tangent directions. It uses no point selector.

For a convex plate with all edges selected, let K be its planar inset
by the requested radius r. The desired solid is the dilation of
K × [r,h−r] by a ball of radius r. At a distance t from the nearer
cap with 0 ≤ t ≤ r, the cross section is K dilated by a disc of
radius √(2rt−t²). In the middle it is K dilated by a disc of radius r.
This is precisely the result of rounding both rims of that middle
profile extruded the full height. Keep the actual finite band h−2r.

[All nine pilots](round44/outcomes.csv) passed live and on replay.
The first version left the optional outside-zone query unsupported.
The archived tight-loop programs include both sphere subtractions
and passed again with Q4 evaluated. All three thin plates, three
rounded polygons and three tight loops are credited once each.

## Partdown 2 round 43

The [threaded parts](../screws.py) reuse the positive pitch and
trapezoidal gaps of round 42. The hex heads add a turned corner cut
confined to the head, clear of the shank and ridge. For the rod,
a top witness picks the core's outside rim. The ridge ends below
the entire bevel. Revolve the triangle with both legs equal to
the setback. The cap's threaded wall is rebuilt by joining its clipped
ridge to the shell and knurl, then adding the seal, band and bridges.

Three runouts start on the full shank or at the start of its taper.
The fourth starts on the cone. For a ridge T bounded by a cylindrical
slab S enclosing the core C radially, C ∖ (T ∩ S) is the union of
C ∖ T with the parts of C above and below S. Restore those two
meridians after the helical cut. The opposite subtraction cuts the
core out of the bounded ridge. Both intersections use the same
rotational trim. The rotation of the whole assembly still requires
a helical cut with a tilted profile.

[Five passes and four moved-intersection gaps](round43/outcomes.csv)
repeated on replay. The rod, three hex heads and bottle cap pass
strictly. The four runouts remain unsupported. This accounts for
the remaining radial screw parts. Neither twisted gear uses that
section transport.

## Partdown 2 round 42

The [fine-pitch nut expansion](extend42/outcomes.csv) passed live and
on replay. The same flank inequalities hold at pitch 1.25 mm. The 5 mm
wall spans four turns and the two extra end turns bring the untrimmed
ridge to six turns, exercising the integer end construction.

[All nine cases](round42/outcomes.csv) passed at 1e-7 in the pinned
judge on recording and standalone replay. The [translation](../screws.py)
uses the same helical subtraction as round 41. The two compression
springs use the split circular gap. The split washer turns through
more than π but less than 2π. Clip the blank to the union of the
two inward half planes at its ends and trim above and below the
rectangular section for exactly that turn. There is no inter-turn gap.

For three hex nuts and three socket screws the thread section is a
trapezoid. At each radius the two flank heights L and H are affine.
Check 0 < H−L < P at both radial limits. It holds throughout by
linearity, so the gap from H to L+P is a simple trapezoid and adjacent
turns do not overlap. For integer turns split the upper end into
two half turns, as for the lower end. Trim the ridge to the cylinder
and, where specified, the tip cone before adding the original stock.
This union order preserves the overlap at the root and runout. Apply
the subsequent countersinks, corner cuts or socket cuts in input
order. The judge checks the resulting parts without an arbitrary
rotation. The earlier unsupported spring recording remains in round 4.

The updated [open ledger](open.csv) distinguishes a tested compiler
blocker from a missing language rule. [PartUp #6](../../../diagnostics/ellipse/issue.md)
blocks the ellipse profile for 55 proposed reductions. Four equal
section lofts can use a 12 × 6 ellipse, 19 spheroids can use a half
ellipse closed on its axis, and 32 rim or foot cases start with an
elliptic prism. These are candidate uses. A parser fix alone does
not prove they will pass. The general conic profiles use parabolic
and hyperbolic arcs. The two helical gears twist a toothed planar
section along the axis and therefore do not use this radial sweep.

## Partdown 2 round 41

Three rectangular screws and three circular screws on either side of
two turns were selected from the [30 inputs](helices.csv). All
[nine replays](round41/outcomes.csv) stop at the moved intersection.
The [helical cuts](../screws.py) use the [public Partdown 2 evidence](../../../evidence/discovery/helical-motion.md).
For pitch P and T turns, start with the radial annulus spanning the
entire profile and rise. At azimuth 2πa with 0 ≤ a < 1 the section
appears at heights P(a+k) for integers 0 ≤ k ≤ T−a. Sweep the gap
between consecutive sections for T−1 turns. Cut below the first
section in two half turns and above the last in two intervals split
at the fractional part of T. Reversing the axis reverses both rise
and rotation. Long circular gaps touch the next turn at the two
extreme radii if used whole, so split them halfway up the pitch.

As a separate check, the cylindrical map has Jacobian equal to radius.
The volume is the section's first radial moment times the angle.
[All nine standalone operands](round41/volume.csv) had one geometrically
valid solid and absolute volume difference below 1.83e-10 mm³. Reproduce
with `cargo run --release --locked --manifest-path original/Cargo.toml --example screw_volume`
and the pinned PARTUP. This earns no credit. The placed sketch for
a tilted screw was rejected and the reviewed public examples only
establish the XZ profile here. No expansion.

## Partdown 2 round 40

[Two of nine](round40/outcomes.csv) passed live and replayed.
The [turn constructions](../turns.py) use the explicit limit in
crowned_bar.rs TWOS and the Inputs at a limit provision of
Springcraft doc/api.md. For the 0.8 mm end round and side radius
0.8(1−10⁻⁶), the generator marks the stationary equal-radius turn
as a formed limit. Its centre is the intersection of the inset end
plane, side plane and crown cylinder. The 0.6 mm side instead needs
a moving centre on the earlier ring.

The upright cases at 2±0.000002 mm are outside the limit margin.
Two need an elliptic centre path. The wider room used the exact
round 37 meridian, with no detected crease but 304 missing answers
in Q11. For the three tight crossings the top quarter cylinders
end at x=a−r and y=r. An octant of the pivot ball completes their
lower volume bound. The smaller upright leaves a ledge at z=h−r
and all three failed Q11. None of these groups was expanded.

## Partdown 2 round 39

[All nine pilots](round39/outcomes.csv) repeated B15 ambiguity both live
and in standalone replay. The [split sections](../quarters.py) retain the
finite flat on each cylinder and convex polygon and retain the shell's
inner and outer radii. Bisect the quarter circle at M. For chord midpoint O,
the centre is O−(M−O)/(√2−1). Project each new chord midpoint radially to
get the corresponding through point. This changes the sketch subdivision
without changing the surface. No expansion or credit.

The [cylinder diagnostic](../../../original/examples/rim.rs) isolates the
first rim. Its STEP face selects the outer spindle sheet. At half the
tube radius above the arc centre, the radial exit must be flat radius
plus √3/2 times tube radius. The native reader found that exit at
3.837780302575 and another at 3.836894018890, exactly the excluded
sheet where the flat radius is subtracted. Of 4,096 independent points
in the bounding box, 865 disagreed and 234 were ambiguous. This
establishes a reader problem on this input. It does not establish
the cause of every B15 failure.

## Partdown 2 round 38

The [nine pilots](round38/outcomes.csv) use [input section counts and gaps](bends.csv)
from Springcraft's generated sweep paths. Three short gaps passed, followed
by [both remaining cases](extend38/outcomes.csv), live and on replay.
The six adjoining paths have zero gap, so no positive band width follows
from this construction. Placed partial turns still lack sufficient evidence.

For the [band construction](../separated.py), measure radial offset u
outward from the path, |u|≤r. From the axis of bend A, a point on bend B
at angle θ from the gap g has planar distance
D = hypot(A−B+(B+u)cos θ, g+(B+u)sin θ). At fixed u the only interior
stationary point in (0,π) maximizes the dot product with (A−B,g).
By the triangle inequality D−A−u is nonincreasing in u. Take the minimum
m of this clearance at u=r and both endpoints, in both directions.

For each strip [lo,hi] of width less than m, revolve the exact clipped
section and trim outside its sector up to radius A+(hi+lo+m)/2.
That covers A+hi and stops before A+lo+m. Alternating the bends from
the outside inward leaves the other bend entirely beyond the trim
because all its completed offsets are at least lo. Reverse subtraction
uses complementary fills in the same order. The straight runs come last.
No polygonal approximation of any arc is involved.

## Partdown 2 round 37

The [crease construction](../creases.py) mirrors the box in the room's
empty space. At equal radii the rolling centre stops, so a ball octant
meets the upright and both earlier rounds. For smaller uprights the
centre follows an ellipse in the diagonal plane. Five [pilots](round37/outcomes.csv)
still require that sweep.

For wider upright radius t and earlier radius r, measure z from the
rounded end. Inside the corner square of side t, keep the quarter disk
centred at (t,t) reaching both side insets tangentially. Its radius
is t−r+√(z(2r−z)) to z=r and t thereafter. This is a circular meridian
about the upright. It stays within the earlier solid and contains
the terminal ball because the inset s−√(z(2s−z)) increases with s for
s≥z (its derivative is 1−√(z/(2s−z))). For z≥r the disk already has
the full upright radius. All changes from the ball construction
are confined to the corner column within t of the end, hence inside
the permitted zone in Springcraft's crease_run.rs. Revolving the
full disk changes nothing outside the column, since each horizontal
disk lies inside the two inset half planes.

Three strict live passes replayed, the equal room and two wider boxes.
The wider room first had a Q11 crease with just the terminal ball.
The smooth meridian cleared Q11 but Q10 reported an ambiguous STEP
point, including with the same arc split in two. No attribution to
the compiler. The wider triple remains incomplete, so the fourth
wider case stays untested.

## Partdown 2 round 36

[All nine pilots](round36/outcomes.csv) and [eight expansions](extend36/outcomes.csv)
passed live and on replay. Together with round 35 and seven published
passes this accounts for all 28 cases of slight kinks between arcs.
The [signed turns](kinks.csv) come from the second arc start minus
the first arc end in the Springcraft input profile. The two outward
groups separate angles through 1e−6 radians from those at least 1e−5.
Grouping never changes the input values.

The [construction](../waists.py) uses the same split at the line of
centres as the 15° cases. For a slight kink both disks have a rounded
top rim, even if only one edge is named. At each height both radii
shrink by the same distance. Their difference remains constant, so
the small circle continues to project beyond the large one on the
line of centres. The inner envelope trims the crossing rounds. The
outer envelope keeps material that either run retains at the miter.
No angular snapping is applied.

## Partdown 2 round 35

[All nine pilots](round35/outcomes.csv) and [three expansions](extend35/outcomes.csv)
passed live and on replay. The [waist constructions](../waists.py)
continue the straight quarter circle until stopped by each waist cylinder.
At a concave root extrude the bridge down before trimming the underside.
At a cusp remove the upper corner directly. Four further cases have a
15° break between two circular edges. The round stops on the second
cylinder. Split the footprint at the line of centres. At the inward
corner intersect the turned large disk with the union of the start
half-plane and the small disk. At the outward corner unite the small
disk with the portion of the large disk on the start side. Trim at
both end rays. No small-angle case is included in these results.

## Partdown 2 round 34

[Eight pilot passes](round34/outcomes.csv) and [both expansion cases](extend34/outcomes.csv)
cover four simultaneous, four wider and two equal-radius [crowned bar](../crowns.py)
constructions. The root circle centre lies one radius beyond the side
and one radius outside the hub. The crown contacts use internal tangency.
For a simultaneous call, intersect the side-rounded extrusion with the
end ring above the crown axis. For sequential calls the side treatment
continues down the end. At equal radii the ball centre stops at the end
of the side run. Retain the ring to the radial plane through that centre
and add the stationary ball. Wider rounds use the permitted sharp turn
and its ball octant. The smaller-radius pilot remains unsupported.
Its centre must roll along the intersection of a plane and an inset
torus. All six smaller cases stay open, including two very near equality.

## Partdown 2 round 33

[All nine pilots](round33/outcomes.csv) and [seven further ledges](extend33/outcomes.csv)
passed live and on standalone replay. All 16 previously had unsupported
translations. The [overhang sections](../eaves.py) cover a rounded
footprint, upright edges rounded by a preceding call and a single ledge
with sharp ends. When the gap g is less than the sum of the two radii S,
external tangency fixes the vertical separation of the centres at
√(S²−(g−S)²). Keep the first centre fixed and move the second.
Wider gaps retain the intervening flat. A rounded footprint is a core
plus straight runs and corner turns. At each height the full corner
disks lie within this union. Beyond a lone ledge the outer circle
stops at the underside plane.

## Partdown 2 round 32

[All nine pilots](round32/outcomes.csv) and [14 more cases](extend32/outcomes.csv)
passed live and on replay. The observed adapter forwards radius lists
and setback requests for this round. These are input operations.
The [programs](../feet.py) use established Partdown 2 cuts and turns.
A single named edge cannot select a three-edge setback patch, so its
radius determines the round. For multiple post walls extend the box
by each contact offset. Cut the exterior of each turned arc in its
own band, then add the sphere. At a shared corner the remaining
material satisfies both wall constraints, forming the miter specified
in Springcraft posts.rs. This choice also passed the open unequal-radius
cases. In a pocket the centre distance is R−r, giving an internal
tangency instead. Four G2 and three conic cases remain outside the
circular construction.

## Partdown 2 round 31

[All nine pilots](round31/outcomes.csv) and [14 further cases](extend31/outcomes.csv)
passed live and on replay. These [spherical junctions](../feet.py) cover
nine additional filleted posts, eight bevelled posts and six bevelled
square pockets. In a meridian about the wall normal the sphere of
radius R intersects the wall x at radial distance √(R²−x²).
For a post fillet of radius r, the centre is at x−r and distance
R+r from the ball centre. Scale that centre vector by R/(R+r)
to find the sphere contact. For a bevel of size d move d along the
wall and turn 2 asin(d/(2R)) around the sphere, which gives chord d.
Revolve this section, then clip to the side faces and floor. For a
pocket the wall distance decreases. Fill the cone inside the opened
slot, trim to the sphere and remove the square pocket.

## Partdown 2 round 30

[All nine pilots](round30/outcomes.csv) and [two additional lofts](extend30/outcomes.csv)
passed live and on replay. The [reductions](../stars.py) check three
special cases.

* For a regular alternating star of radii a and b with angular interval
  θ and a cos θ > b, every valley has an outward notch between the
  rays towards its neighbours. Other tips project no farther along the
  valley direction. At every height, the notch removes the outside up
  to both neighbouring tips and continues beyond them. Together the
  notches leave exactly the star. Positive uniform scaling preserves
  those ray directions and moves each valley along a straight edge.
  Extrude each notch parallel to that edge. Projection onto the normal
  plane shortens the radial component by the cosine of the tilt.
  Reverse subtraction joins the notches and the two exterior slabs
  before clipping to the other operand.
* Equal perpendicular conic legs and middle weight √½ give a circular
  quadrant. Turning it yields a hemisphere. Removing the planar cap
  continues the sphere. The three elliptical prisms remain open.
* Springcraft's invalid_blend_size permits a sharp edge when the size
  is exactly zero. Verify the selected upright before emitting the box.
  This tests the limiting geometry only. It does not establish native
  zero-size operator behaviour or cover any negative-size rejection.

## Partdown 2 round 29

[Six pilot wins](round29/outcomes.csv) and [all four remaining cases](extend29/outcomes.csv)
cover convex boxes with drafted walls or a tilted floor. The [translator](../draft.py)
verifies that four upright witnesses span the wall intersections.
Each additional equal-radius end selection propagates around its tangent
loop. Move any unselected end out by 3r. Inset the resulting half-spaces
by r, then dilate the intersection with a ball of radius r. The closest
point in the inset lies in the core, on a face, on an edge or at a
vertex, giving the core, face prisms, edge cylinders and vertex spheres.
The extended end's inset plane remains 2r outside the original cut,
so it cannot constrain a ball reaching the retained side. Trim at
the original unselected ends. All ten cases passed both ways.

Rotating the full horn section by −45° while retaining the original
clipping planes did not resolve either partial turn. The remaining
full horn also refused during union. All three stay open.

## Partdown 2 round 28

[Four pilot wins](round28/outcomes.csv) and [two more sweeps](extend28/outcomes.csv)
passed live and on replay. For [separated bends](../separated.py), put
the larger radius A first, the smaller B second in the program. Let g
be the intervening straight length and r the section half-width in the
bend plane. At any meridian radius u of the first bend, distance
squared to the second centre increases from the near endpoint by
2u((A−B)(1−cos θ)+g sin θ) for 0 ≤ θ ≤ π. Thus the minimum distance
is √(g²+(B−r)²). When g² > 4Br a disk between B+r and this bound
can trim the second revolution without touching the first. The same
disk limits restoration after a reverse cut. Clip the temporary cube
with tools spanning its diagonal and the displacement between frames.
All five eligible paths passed. The argument excludes adjoining bends.

Two semicircles meeting on the axis recovered one full horn torus.
The half and three-quarter turns still refused at the pinch. Three
cylinder ends outside the dome band retained their exact flat R−r
and failed B15 with ambiguous STEP classifications.

## Partdown 2 round 27

[Five strict passes in nine](round27/outcomes.csv) using [axial sections](../axial.py).
The three cylinder ends meet the ten-tolerance limit in Springcraft
rolling.rs, so the limiting hemisphere is permitted. The near-breaking
hole closes at the stock wall with chord half-length √((r−x)(r+x))
for centre distance x. In the spindle meridian the axis meets the
circle at ±√(r²−c²) for signed centre offset c. Splitting at maximum
radius recovered the lemon. Both apples and two concentric plate
queries still gave ambiguous B9 classifications, including after
varying the seam or revolving the narrow annulus. No defect attributed.

## Partdown 2 round 26

[Four of nine](round26/outcomes.csv) passed live and on standalone replay.
The two remaining straight-sided turned shoulders use the earlier offset
circles or ledge contact. The second convex upright loop passed with
the rolling construction. One previously refused plate passed using
[straight runs before full turns](../caps.py), retaining the true
0.00002 mm band. Neither the rounded-cap B15 ambiguity nor the other
two plate refusals cleared. Two rounded polygon cases outside the
historical inventory still refused. The three geometric groups are
validated by generator and recorded separately from historical families.

An independent [two-extrusion diagnostic](../../../diagnostics/short-flat/issue.md)
failed in both orders on the pinned wheel. The separate pieces and
the larger-flat control built. Filed [PartUp #4](https://github.com/pzfreo/partup/issues/4).
This diagnostic contributes no benchmark credit.

## Partdown 2 round 25

[Seven of nine pilots](round25/outcomes.csv) and [both additional cases](extend25/outcomes.csv)
passed live and on standalone replay. The [knife-edge construction](../knife.py)
rounds a wall tangent to a circular groove of radius R. A radius r tangent
to the wall and groove has horizontal centre separation R−r and total
separation R+r, so the vertical drop is 2√(Rr). For a chamfer the angle
subtended by the chord is 2 asin(r/(2R)). All four grooved cases passed.

Four previously refused plates use the permitted limit in Springcraft
`generate/tight.rs::plate_all_edges_at_half_thickness`. Dilate the inset
core by a ball of half the thickness. A segment gives a capsule and a
point gives a sphere. The four other refused plates are outside the
band and remain uncredited.

One convex prism with rounded uprights and a rolled top passed. For the
two wider second rounds, the exact straight runs and pivoting ball
still leave a crease at the transition from the smaller round. Q11
detected one crease in each. These are translation gaps. Neither is
credited and the group was not expanded.

## Partdown 2 rounds 23–24

All 18 pilots and 11 expansion cases passed live and on standalone replay.

* [Round 23](round23/outcomes.csv) and [seven more](extend23/outcomes.csv)
  cover six degree-one spline prisms, seven near similarities and three
  box corners. Each degree-one span is the segment between its control
  points irrespective of knot spacing. Require strictly increasing knots
  and a closed control polygon. For the within-limit transform draws in
  Springcraft's `generate/limits.rs`, only row zero of a scaled orthogonal
  matrix is perturbed. Recover the common scale from the two unperturbed
  rows and check all row directions for orthogonality. General shears,
  stretches and past-limit draws are outside this [reduction](../linear.py).
* [Round 24](round24/outcomes.csv) and [four more](extend24/outcomes.csv)
  cover boxes, posts and pockets. A first bevel stops the next round at
  its plane. A first round carries the next cut around its end and down
  the upright. Revolve the end profile, using a cone for a second bevel.
  Two wider rounds are within the specific equal-radius limit described
  by `generate/two_calls.rs`. At a [post or pocket](../mitered.py)
  the runs meet along a crease. In the overlap, keep only the intersection
  of the continued sections by undoing the excess outside the first.

## Partdown 2 round 22

The [meridian constructions](../meridians.py) passed 8/9 pilots and
2/3 expansion cases in both modes. All three asymmetric bore chamfers
use the spherical chord angle 2 asin(d/(2R)) and a straight setback on
the cylinder. On a slope the setback of a tangent round is r tan(θ/2)
for turn θ. Opposite rounds meeting each other require centre distance
r+s. At a spherical cap the upper centre lies on both the inset sphere
and inset cylinder. Two intersecting convex rounds trim at their common
point. Five of six turned cases passed. The remaining rounded cap
321cdf91dcaa3d74 gave an ambiguous B15 classification.

The spindle subgroup passed two of three pilots. Its failure is
documented below. The remaining offsets were not expanded.

## Partdown 2 round 21

All nine pilots and all 18 expansion cases passed live and on replay.
Seven one-bend sweeps have a centred rounded square invariant under
reflection across the radial midline. Translate the reflected profile
by the bend radius and use the same sector construction as round 20.

The [planar reductions](../planar.py) cover eight slab edges and twelve
post or pit edges. The clamped cubic Bernstein basis sums to one and
its weighted mean of i/3 equals the parameter. Thus heights a+(bi+cj)/3
reproduce exactly a+bu+cv. Verify the knot vectors and grid, then trim
a box at this plane. At a top edge of interior angle α the two contacts
lie r cot(α/2) along the faces for a fillet and the prescribed straight
distance for a chamfer. Cut the normal section through both slab ends.
At a vertical edge modify the post or pit footprint before the Boolean.
General bicubic surfaces remain unsupported.

## Partdown 2 rounds 19–20

[Single bends and circular reductions](../bends.py) gave 6/9 and 9/9 strict
pilots, followed by 3/3 and 5/5 on the corresponding expansions. Round 20
uses [explicit subgroup membership](subgroups.csv) because generator names
also include shapes outside the proof. Every pass repeated from standalone
source. Rounds 14–20 together used 795 programs for 1,076 requests.

A centred circle carried around one bend traces a toroidal sector. In
the initial frame the centre of rotation is (R,0,L) and the outgoing
tangent is (sin θ,0,cos θ). Clip a full revolution to the two radial
planes, then join the straight runs. For reverse subtraction remove the
sector and each run in turn. Identical corresponding loft sections
interpolate to a prism. A rational quadratic quarter with perpendicular
equal legs and middle weight √½ is a circular arc. Two such quarters on
one meridian give a sphere. No ellipse is replaced by a circle. Two
unequal spheroids and one varying loft in round 19 remain unsupported.

## Partdown 2 rounds 17–18

The [envelope constructions](../envelopes.py) added 47 strict passes.
All 47 tiers matched standalone replay. Fourteen earlier unsupported
valley cases from extend5 now pass. The round 4 prism pass stays separate.

| Round | Three strict triples | Additional strict passes |
| --- | --- | --- |
| [17](round17/outcomes.csv) | Curved prisms, valley feet, chamfered wedges | [15](extend17/outcomes.csv) |
| [18](round18/outcomes.csv) | Opposite rounds, stopped feet, partial hole mouths | [14](extend18/outcomes.csv) |

For a convex prism the centre locus of an inscribed ball is the inset
outline between inset caps. Intersect rounded circular sweeps and remove
the regions beyond the tip contact rays. A capsule at each tip restores
the spherical and cylindrical boundary. The half disc also needs the
straight strip below the chord. For a valley or ridge, clip a turned
spandrel to the ramp angle before adding the two straight runs. At the
axis limit the added backing lies fully inside the subsequent wall.
End plates meet the flush ends of the same construction. These follow
bodies and valley_walls. In rolling and partway, respectively, externally
tangent opposite arcs meet at centre distance equal to the radius sum,
and a uniform edge cut continues through the opening in the plate.

## Partdown 2 rounds 14–16

All 59 selected cases passed at 1e-7 in both recording and standalone
replay. Ten previously unsupported cases from extend5 were retried.

| Round | Three strict triples | Additional strict passes |
| --- | --- | --- |
| [14](round14/outcomes.csv) | Half-thickness plates, short sides, drafted floors | [20](extend14/outcomes.csv) |
| [15](round15/outcomes.csv) | Bore keys, symmetric and asymmetric half-cylinder chamfers | [5](extend15/outcomes.csv) |
| [16](round16/outcomes.csv) | Lens tips, shallow corners, fillets removing voids | [7](extend16/outcomes.csv) |

The [limit constructions](../limits.py) follow tight, rolling and floor_loops
in the pinned Springcraft generators. At half thickness the prism inset is
planar and its dilation by a ball gives the finished plate. A segment or
point gives a capsule or sphere. Only the explicit limit band in the
plate contract admits this construction. Two crowded rounds on a short
side meet at a circle intersection lying on both contact arcs. The earlier
round 4 success is excluded. For draft angle α, tangency to the floor and
wall puts the centre r(1−sin α)/cos α in from the wall foot. Sweeping this
fill to the end walls and taking its union with stock gives a mitre within
the allowed corner region. The original soundness checks remain active.

The [chord and tip constructions](../chords.py) follow bodies, curved,
lens_tips, kinks and rolling. A setback d on a cylinder subtends
2 asin(d/2R). In a bore the fillet centre lies on the circle of radius
R−r and the line offset r from the key. In a lens it lies on both inset
circles. At a shallow concave apex the side envelope is the larger of two
linear functions. The same offset on each side keeps their intersection
on the midplane. For a void within a wedge the program removes the void
before applying the full edge cut.

## Partdown 2 rounds 6–13

All 171 outcomes and tiers matched standalone replay. The 99 expansion
cases were all strict passes. Only the named constructions were expanded
within the broader inventory groups. The ledger rechecks the previous
unsupported status of three shells from extend2 and 24 cases
from extend5. Each ID earns credit once.

| Pilot | Three groups | Strict passes per triple | Further strict passes |
| --- | --- | --- | --- |
| [6](round6/outcomes.csv) | Tight top, pocket floor, inside shell | 0, 0, 0 | None |
| [7](round7/outcomes.csv) | Equal polygons, unequal chamfers, varying radii | 3, 3, 3 | [40](extend7/outcomes.csv) |
| [8](round8/outcomes.csv) | Holed sections, equal rim radii, flared mouths | 3, 3, 3 | [9](extend8/outcomes.csv) |
| [9](round9/outcomes.csv) | Boss offsets, slotted floors, curved sections | 3, 3, 1 | [12](extend9/outcomes.csv) |
| [10](round10/outcomes.csv) | Triangular offsets, short edges, duplicate witnesses | 3, 3, 3 | [13](extend10/outcomes.csv) |
| [11](round11/outcomes.csv) | Full chamfer, ledge, pocket rim | 3, 3, 3 | [8](extend11/outcomes.csv) |
| [12](round12/outcomes.csv) | Narrow bevel stops, joined feet, mixed top edges | 3, 3, 3 | [11](extend12/outcomes.csv) |
| [13](round13/outcomes.csv) | Notches, concave L rims, full domes | 3, 3, 3 | [6](extend13/outcomes.csv) |

The [section translator](../sections.py) matches oriented loops bijectively
up to cyclic starting point. Identical sections extrude through the height
difference. A variable quarter circle with a fixed corner has both centre
coordinates and radius affine in height. The two named sections use R085a.
This does not establish interpolation for arbitrary lofts. Each equal bevel
setback d clips a plane where the two inward coordinates sum to d.

The [swept sections](../pivot.py) follow the pinned generators in bends,
rolling, limits, floor_loops, edits, faces, hard, curved and tight.

- A tight pivot swept by a ball leaves a crease where its cap joins the
  stock. Q11 rejects all six. At a concave shell corner with wall t the
  vertical radius increases from q to q+t while the floor radius decreases
  from r to r−t. B15 still reports an ambiguous point in all three cases.
- A constant closed-chain radius rounds one meridian. At height u above
  a pocket bevel base, its core expands by a disc of radius ρ+u. Straight
  strips and four frusta cover the result.
- Offsetting a boss translates the flank along its unit normal. The root
  shrinks by the offset until the translated flank meets the base plane.
  At slotted floors the extensions of two runs at a parted corner overlap
  only in their intersection. An ordinary inside corner takes their union.
- A triangular prism expands by swept side sections and turned vertex caps.
  Independent upright radii fit while the contact intervals remain disjoint.
  Two witnesses inside one edge select a single spandrel.
- A bevel reaching the axis ends in a cone. At a ledge of reach g capped
  at radius r, tangency gives a rise of sqrt(g(2r−g)). A rounded pocket
  corner carries the upper rim around a torus of major radius ρ+r.
  Sharp corners instead trim two extended cuts at their mitre.

Use the replay commands below with any round or expansion name.

The [joint translator](../joints.py) follows floor_loops and rolling.
For a chamfered recess, extending each floor strip between the end walls
overlaps stock beyond each diagonal, leaving exactly the portion inside
the recess as new material. At a convex boss foot a transverse cylinder
trims the extended fill. For a re-entrant top edge the equivalent
subtraction restores the union of the two quarter discs.

The notch tool is the sum of the inward-shifted octant and a ball. Three
slabs cover the faces, three cylinders cover the edges and the ball closes
the corner. For the L-shaped rim, the ball centre follows a quarter circle
of radius ρ+r. The rest of the turned cutter falls in empty space or in
the straight cuts. When the round radius equals the cylinder radius, the
upper meridian ends on the axis as a quarter circle. This reduction only
covers exact equality.

## Earlier full family selections

All ten families with successful triples in contacts and rounds 1, 2 and 4
were extended over their remaining combined unsupported IDs. Prior pilot
IDs, including the six repeated-family successes from round 5, are excluded
from the expansion counts. All 469 additional outcomes and tiers matched
standalone replay with the same compiler and unchanged judge. The archive
adds 2,018 standalone programs and 3,022 recorded requests. Each unsupported
request remains in its case index with its reason.

| Batch | Additional IDs | Strict passes | Unsupported | Refused |
| --- | ---: | ---: | ---: | ---: |
| [Rims, blends and turns](extend1/outcomes.csv) | 111 | 99 | 10 | 2 |
| [Movement, thickening and shells](extend2/outcomes.csv) | 103 | 100 | 3 | 0 |
| [Engineering parts](extend4/outcomes.csv) | 5 | 5 | 0 | 0 |
| [Joined edges, partial sets and affine](extend5/outcomes.csv) | 250 | 22 | 228 | 0 |
| Total | 469 | 226 | 241 | 2 |

**Independent reductions.** A tapered symmetric rib of height h, lower
half-width b and upper half-width a has centre (0,h−r). Equating its
distance to the sloped side to r gives r = a(hypot(h,b−a)+b−a)/h.
Face selection is cyclic, including bevels crossing the start of a loop.
At the intersection of equal spheres a fillet centre lies on both offset
circles of radius R−r for the convex lens and R+r for the concave waist.
A ledge narrower than r limits the contact point to its rim. With reach g
the centre rises by sqrt(g(2r−g)). Exact quadrant boundaries avoid
scientific notation from trigonometric roundoff.

For a moved planar side transform its normal and one point, then intersect
with the fixed neighbour lines. A moved circular cap meets its carrier at
the radius given by the Pythagorean theorem. For parallel offsets intersect
the shifted supports and discard vanished caps. On an inclined wall
x = c + m(y−d) the inward horizontal setback is t hypot(1,m). Box slabs span
the original and displaced planes. Sphere walls span the ordered radii.
Adjacent planar slabs meet at their common offset corner. An inset rounded
puck retains radius r−t while t < r. On a drilled plate the cavity expands
the bore exclusion by t. Engineering parts compose annuli, tangential
quarter circles, and finite section cuts or additions in the local frame.

**Limits.** The ten remaining rim cases need interacting rounds or rod and
hole contacts. Three shell histories need an earlier rim fillet. Two
axis-tangent turns encounter topology refusals after sector clipping.
Keep these uncredited pending independent isolation. The contact trial
covers planar boxes and stopped edges. Curved affine stock, nonparallel
joins and further interacting edge sets remain translation gaps.
The selection is exhaustive for these unsupported IDs, the reductions
are specific to the guarded geometries. No change to the default replay.

To record or replay, use the commands below replacing round1 in both
arguments with extend1, extend2, extend4 or extend5. Each expansion
requires its archived pilot and the combined baseline.

## Five rounds

The same nine IDs were used throughout each investigation. Rounds 1–4 and
sewing reuse the original triples. Round 5 also takes the three remaining
stretched boxes and the next three low steps in ID order after the contacts
sample. All 45 live outcomes and tiers agreed with replay. The archives
contain 318 requests and 226 standalone files. No automatic expansion.

| Round | Families in selection order | Strict passes per triple | Other outcomes |
| --- | --- | --- | --- |
| [1](round1/outcomes.csv) | Turned rims, face-driven blends, revolutions | 3, 3, 3 | None |
| [2](round2/outcomes.csv) | Face movement, thickening, shells | 3, 3, 3 | None |
| [3](round3/outcomes.csv) | Other offsets, edge continuity, asymmetric bevels | 2, 1, 1 | Four unsupported, one B15 failure |
| [4](round4/outcomes.csv) | Meeting rounds, engineering parts, helices | 2, 3, 0 | Three unsupported, one refusal |
| [5](round5/outcomes.csv) | Sewing, joined boxes, affine boxes | 0, 3, 3 | Three unsupported |

## Independent basis and limits

The source contracts come from Springcraft 3.1.1 at
[a3d86dc](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269),
particularly protocol/src/model.rs, protocol/src/lib.rs and suite/src/generate
(rolling, blends, bodies, faces, edits, partway, parts and files).
[Evidence](../../../evidence/README.md) covers explicit frames, absolute
lines and through arcs, sketch Boolean operations, bounded linear tools
and full turns. Each emitted file passes the existing validator. New
bridge request types describe Springcraft edits only.

1. A meridian fillet centre lies on the intersection of the inward offsets
   of both supports. A chord distance d on radius R subtends 2 asin(d/2R).
   Across a bevel, intersect the two retained side lines offset by the blend
   radius and project back to those lines. For the parallel rib, half its
   width is the full-round radius. Angular sectors are intersections of
   two half disks up to π and unions beyond π. Bound them outside the stock.
   Reverse subtraction uses B intersected with the union of the exterior
   of the full turn and the exterior of the sector. This general construction
   failed B4 on the tangent quarter turn. For the aligned box the tool
   interior is confined to the positive quadrant. Cut that quadrant alone
   and restore the other three. Exact axis coordinates and decimal output
   avoid exponent notation. No partial-turn syntax is required.
2. A cone radius varies linearly with axial position. Translate the cap
   and evaluate that line at the new position. For an all-face inset of
   a rounded puck the rounds disappear once the wall reaches their radius.
   A thickened cylindrical side sweeps an annulus, reversing sign on a bore.
   A torus sweeps the difference of two concentric tubes. Shells subtract
   the inward offset, keeping the open side at the original plane. Convex
   arcs shrink and reflex arcs grow by the wall thickness.
3. The outward offset of a triangular prism adds straight strips and
   revolved vertex sections to its extended core. On a stepped shaft,
   grow convex radii and shrink the root radius. Unequal upright rounds
   use independent tangent points on both sides of the short face. A bored
   ball bevel joins a point down the bore to a point a chord distance along
   the ball. The skew cone pair and tilted cylinder on a plane require
   varying contact curves. The other missing constructions are a G2 blend
   on a ball and a saddle with changing convexity. These four have insufficient
   language evidence for an exact translation.
4. Two convex rounds on a short side meet at the crossing of their circles.
   Opposite curvatures give externally tangent circles whose centre separation
   is the sum of the radii. Keep the earlier centre fixed. The enclosure
   uses an inset cavity followed by bosses, bores and a port. The motor mount
   adds a constant root section before cutting its holes and slots. Chamfer
   the two end rims of the stepped shaft in the meridian before the keyway
   and cross bore. All three thread cases require axial advance during
   rotation. Full turns alone cannot establish that operation.
5. Sewing requires constructing a solid from the supplied faces. Rebuilding
   an equivalent ball or cone would bypass the test. Leave all three
   unsupported. The [box constructions](../contacts/README.md) use the
   clipped radius at a low step and six mapped face planes for a shear.
   All six affine boxes across the two trials now pass in isolation.

## Outstanding diagnostics

**Moved plate.** The 0.00002 mm band between its two rounds is retained.
Both the diagonal and strip-aligned full-turn placements refused the moved
join. The [independent compiler handover](../../../diagnostics/corner/compiler-prompt.txt)
isolates a two-operation orientation defect. Its control builds one solid.
Retest the complete pilot before assigning any credit.

**Offset torus.** B15 reports three wrong points of 4,096 with one allowed.
For major radius M and expanded tube radius r, a point is inside exactly
when hypot(hypot(x,y) − M,z) < r. The closest point on the generating
circle shares the point's polar angle. Clip the meridian at the two
axis contacts z = ±√(r² − M²). A single arc, exact zero-radius endpoints
and two arcs split at the equator all gave the same count. The pinned reader
reported outside for points with distance residuals −0.49745, −1.19529
and −0.82983 mm. The exported degenerate toroidal surface carries the
intended radii. Round 22 reproduced
the problem on 2e50f3612cc3ddd8 with nine wrong points of 4,096.

**Conformance infrastructure problem.** Both exports specify
`DEGENERATE_TOROIDAL_SURFACE` with select_outer true. Set ρ = hypot(x,y).
At the first misclassified point the two initial clean rays of the
locked classifier each return two crossings. One satisfies the selected
surface hypot(ρ−M,z) = r. The other satisfies hypot(ρ+M,z) = r and
lies strictly inside the selected solid. That extra crossing reverses
parity. The unwanted hits have outer residuals −0.48032 and −0.44276 mm
in round 3 and −1.78327 and −1.80205 mm in round 22. These are far from
the seam or a rounding discrepancy. Both B15 failures stand. The
diagnostic only reports hits. A future reader regression should require
that every accepted crossing belongs to the selected sheet.

## Reproduce

Use the [observed bridge setup](../healing/README.md) and a supplied
default-feature executable. From the repository root substitute the chosen
round number, one round at a time. Recording needs a fresh directory.

```sh
mkdir -p target
python3 -B observed/families/rims.py target/new-round1 --pilot round1
python3 -B observed/families/rims.py observed/families/coverage/round1 --pilot round1 --replay-only
python3 -B observed/families/audit_coverage.py > target/families.csv
diff -u observed/families/coverage/families.csv target/families.csv
python3 -B observed/families/audit_coverage.py --index > target/cases.csv
diff -u observed/families/coverage/cases.csv target/cases.csv
python3 -B observed/families/audit_coverage.py --generators > target/generators.csv
diff -u observed/families/coverage/generators.csv target/generators.csv
```

To inspect the recorded B15 failure with the same reader and analytic
membership, use a fresh output path. This diagnostic never supplies a verdict.

```sh
"$PARTUP" build observed/families/coverage/round3/cases/offset-tori-past-the-hole-02186cb79c128848/02-offset.part -o target/spindle.step
cargo run --release --locked --manifest-path original/Cargo.toml --features observed --example spindle -- target/spindle.step
"$PARTUP" build observed/families/coverage/round22/cases/offset-tori-past-the-hole-2e50f3612cc3ddd8/02-offset.part -o target/spindle22.step
original/target/release/examples/spindle target/spindle22.step round22
```
