# Direct Partdown 2 operation variants

[PartUp 0.2.3 additions](../../diagnostics/release023/README.md#six-edge-fillets-and-disappearing-edges) exercise single-command setback fillets and full pentagon offsets for 26 existing IDs.

These tests ask a compiler to perform an operation that an existing
Springcraft program may express by constructing its result. Each case
retains its original ID and judge. Keep these outcomes separate from
geometry coverage. A second successful version earns no additional ID.

Including [second constructions](followup/README.md) and [specialized requests](special/README.md), 1,574 of 1,602 distinct catalogue IDs pass strictly across releases. Another 25 fail and three have permitted refusals.

[Additional 0.2.2 direct variants](v022/README.md) include the cross-release tally.

[PartUp 0.2.2 follow-up](../../diagnostics/release022/README.md) verifies all
16 drafted tapered shells, including the nine earlier B43 failures.
The table below retains the original release results.

## Find a standalone test

The [catalogue](catalog/variants.csv) lists a directory relative to this
folder for each additional version selected for the catalogue.
Use the index in that directory to find the edit and any sibling tools.
The request column gives the Springcraft operation, the command column
the Partdown operation. The version identifies the tested build. This
selection spans multiple compiler releases.

All 1,386 cases missing calls in the five ordinary operation types now
have a variant. Of these, 1,359 passed strictly, 24 failed and three
returned permitted refusals. The [specialized operations](special/README.md)
account for a further 216 IDs. Of these 215 passed strictly and one
failed. Another [26 specialized IDs](catalog/geometry-only.csv) have
verified geometry without a justified direct version. See the
[dimensions and audit](special/README.md#geometry-only-fillets).

For **chamfer_two**, use the construction notes before interpreting
the result. The chamfer acts on a larger blank. A subsequent intersection
retains the required pair of setbacks. The **chamfer_distances** tests
apply the individual chamfers directly to the original box. Rebuild the combined catalogue offline with
`python3 -B observed/direct/catalog.py` from the repository root.

## Results on PartUp 0.2.1

**1,319 of 1,335 distinct cases passed at 1e-7** during live generation
and standalone replay. The 46 rounds used 414 pilot runs and 939
expansion runs. Eighteen pilots revisit earlier IDs. 67 cases exercise two different commands, so the
command rows overlap. The final column counts distinct operation
files in strict cases, including transformed requests.

| Command | Attempted IDs | Strict IDs | Strict edit files |
| --- | ---: | ---: | ---: |
| Fillet | 851 | 843 | 1653 |
| Chamfer | 209 | 209 | 546 |
| Shell | 139 | 137 | 272 |
| Sketch offset | 147 | 140 | 260 |
| Extrusion draft | 56 | 56 | 112 |

All these IDs had at least one corresponding edit file without the
requested command. The original programs remain available. The 16 non-passes comprise

* Five refusals involving one tilted opening and four [disappearing arcs](../../diagnostics/arc-offset/README.md).
* Ten B15 failures on two spindles, a bore closed by an offset,
  a rounded corner, a nearly vanished end cap, a turned rim, three
  [groove lips](../../diagnostics/groove-classify/README.md) and a shell.
* One Q10 failure on a wider crease with an ambiguous STEP point.

For direct runs, a
compiler declining a complete program is a refusal. Missing source
is a translation gap. Neither contributes to the strict totals.

The [drafted taper pilots](tapers/pilot/outcomes.csv) failed B43 on a
rotated plane ([PartUp #63](https://github.com/pzfreo/partup/issues/63)).
The [turned pilots](turned/pilot/outcomes.csv) revisit those same nine
IDs. Similarly, the [shelves](shelves/pilot/outcomes.csv) pilots revisit
the nine [step refusals](steps/pilot/outcomes.csv) using a transverse
extrusion. The `retry_of` column links each replacement to its original manifest.
Each must pass its own checks. Only a strict success can supersede an
earlier non-pass in the inventory. Both runs remain available for replay.

## Recorded variants

[Comparison by ID](coverage.csv) · [Fillet](prisms/pilot/cases/fillet-prisms-1036beee6e815242/02-fillet.part) · [Chamfer](prisms/pilot/cases/chamfer-prisms-022761d72e77f980/02-chamfer.part) · [Shell](prisms/pilot/cases/shells-18f67007fbc85121/02-shell.part)

| Manifest | Strict pilots | Strict expansion | Operations |
| --- | ---: | ---: | --- |
| [Prisms](prisms.csv) | [9/9](prisms/pilot/outcomes.csv) | [75/75](prisms/expand/outcomes.csv) | 30 chamfer, 30 fillet, 24 shell |
| [Parallels](parallels.csv) | [8/9](parallels/pilot/outcomes.csv) | [29/29](parallels/expand/outcomes.csv) | 38 offset |
| [Drafts](drafts.csv) | [9/9](drafts/pilot/outcomes.csv) | [47/47](drafts/expand/outcomes.csv) | 56 draft |
| [Rims](rims.csv) | [9/9](rims/pilot/outcomes.csv) | [81/81](rims/expand/outcomes.csv) | 47 chamfer, 43 fillet |
| [Corners](corners.csv) | [9/9](corners/pilot/outcomes.csv) | [59/59](corners/expand/outcomes.csv) | 68 fillet |
| [Openings](openings.csv) | [8/9](openings/pilot/outcomes.csv) | [26/26](openings/expand/outcomes.csv) | 35 shell |
| [Angles](angles.csv) | [9/9](angles/pilot/outcomes.csv) | [55/55](angles/expand/outcomes.csv) | 64 fillet |
| [Turns](turns.csv) | [9/9](turns/pilot/outcomes.csv) | [15/15](turns/expand/outcomes.csv) | 16 chamfer, 8 fillet |
| [Steps](steps.csv) | [0/9](steps/pilot/outcomes.csv) | — | 9 shell |
| [Circular](circular.csv) | [8/9](circular/pilot/outcomes.csv) | [6/6](circular/expand/outcomes.csv) | 15 offset |
| [Reliefs](reliefs.csv) | [9/9](reliefs/pilot/outcomes.csv) | [30/31](reliefs/expand/outcomes.csv) | 40 offset |
| [Sequences](sequences.csv) | [9/9](sequences/pilot/outcomes.csv) | [51/51](sequences/expand/outcomes.csv) | 20 chamfer+fillet, 20 fillet, 20 fillet+chamfer |
| [Loops](loops.csv) | [9/9](loops/pilot/outcomes.csv) | [51/51](loops/expand/outcomes.csv) | 40 fillet, 20 fillet+shell |
| [Bores](bores.csv) | [9/9](bores/pilot/outcomes.csv) | [31/31](bores/expand/outcomes.csv) | 10 chamfer, 10 fillet, 20 offset |
| [Roots](roots.csv) | [5/9](roots/pilot/outcomes.csv) | [17/17](roots/expand/outcomes.csv) | 26 offset |
| [Limits](limits.csv) | [8/9](limits/pilot/outcomes.csv) | [26/26](limits/expand/outcomes.csv) | 35 fillet |
| [Curves](curves.csv) | [9/9](curves/pilot/outcomes.csv) | [27/27](curves/expand/outcomes.csv) | 36 fillet |
| [Pinches](pinches.csv) | [8/9](pinches/pilot/outcomes.csv) | [21/21](pinches/expand/outcomes.csv) | 30 fillet |
| [Ends](ends.csv) | [9/9](ends/pilot/outcomes.csv) | [4/4](ends/expand/outcomes.csv) | 9 chamfer, 4 fillet |
| [Tapers](tapers.csv) | [0/9](tapers/pilot/outcomes.csv) | — | 9 shell |
| [Junctions](junctions.csv) | [9/9](junctions/pilot/outcomes.csv) | [3/3](junctions/expand/outcomes.csv) | 4 chamfer, 8 fillet |
| [Knives](knives.csv) | [9/9](knives/pilot/outcomes.csv) | [2/2](knives/expand/outcomes.csv) | 4 chamfer, 7 fillet |
| [Slabs](slabs.csv) | [9/9](slabs/pilot/outcomes.csv) | [7/7](slabs/expand/outcomes.csv) | 8 chamfer, 8 fillet |
| [Patterns](patterns.csv) | [9/9](patterns/pilot/outcomes.csv) | [59/59](patterns/expand/outcomes.csv) | 68 fillet |
| [Riding](riding.csv) | [9/9](riding/pilot/outcomes.csv) | [27/27](riding/expand/outcomes.csv) | 36 fillet |
| [Posts](posts.csv) | [9/9](posts/pilot/outcomes.csv) | [19/19](posts/expand/outcomes.csv) | 8 chamfer, 20 fillet |
| [Early](early.csv) | [8/9](early/pilot/outcomes.csv) | [18/18](early/expand/outcomes.csv) | 27 fillet |
| [Joins](joins.csv) | [9/9](joins/pilot/outcomes.csv) | [27/27](joins/expand/outcomes.csv) | 36 fillet |
| [Tops](tops.csv) | [9/9](tops/pilot/outcomes.csv) | [13/13](tops/expand/outcomes.csv) | 22 fillet |
| [Notches](notches.csv) | [9/9](notches/pilot/outcomes.csv) | [9/9](notches/expand/outcomes.csv) | 18 fillet |
| [Mouths](mouths.csv) | [9/9](mouths/pilot/outcomes.csv) | [9/9](mouths/expand/outcomes.csv) | 12 chamfer, 6 fillet |
| [Valleys](valleys.csv) | [9/9](valleys/pilot/outcomes.csv) | [15/15](valleys/expand/outcomes.csv) | 24 fillet |
| [Planes](planes.csv) | [9/9](planes/pilot/outcomes.csv) | [10/10](planes/expand/outcomes.csv) | 19 fillet |
| [Shoulders](shoulders.csv) | [9/9](shoulders/pilot/outcomes.csv) | [2/2](shoulders/expand/outcomes.csv) | 3 chamfer, 8 offset |
| [Sharp](sharp.csv) | [9/9](sharp/pilot/outcomes.csv) | [17/17](sharp/expand/outcomes.csv) | 3 chamfer+fillet, 20 fillet, 3 fillet+chamfer |
| [Eaves](eaves.csv) | [9/9](eaves/pilot/outcomes.csv) | [17/17](eaves/expand/outcomes.csv) | 26 fillet |
| [Terminations](terminations.csv) | [9/9](terminations/pilot/outcomes.csv) | [7/7](terminations/expand/outcomes.csv) | 6 chamfer, 10 fillet |
| [Wedges](wedges.csv) | [9/9](wedges/pilot/outcomes.csv) | [2/2](wedges/expand/outcomes.csv) | 4 chamfer, 7 fillet |
| [Cusps](cusps.csv) | [9/9](cusps/pilot/outcomes.csv) | [3/3](cusps/expand/outcomes.csv) | 12 fillet |
| [Wider](wider.csv) | [8/9](wider/pilot/outcomes.csv) | [2/2](wider/expand/outcomes.csv) | 11 fillet |
| [Ovals](ovals.csv) | [5/9](ovals/pilot/outcomes.csv) | [2/2](ovals/expand/outcomes.csv) | 8 fillet, 1 fillet+shell, 2 shell |
| [Sealed](sealed.csv) | [9/9](sealed/pilot/outcomes.csv) | [5/5](sealed/expand/outcomes.csv) | 14 shell |
| [Frustums](frustums.csv) | [9/9](frustums/pilot/outcomes.csv) | [3/3](frustums/expand/outcomes.csv) | 12 shell |
| [Turned](turned.csv) | [9/9](turned/pilot/outcomes.csv) | [1/1](turned/expand/outcomes.csv) | 10 shell |
| [Components](components.csv) | [9/9](components/pilot/outcomes.csv) | [1/1](components/expand/outcomes.csv) | 2 chamfer, 3 fillet, 5 shell |
| [Shelves](shelves.csv) | [9/9](shelves/pilot/outcomes.csv) | [7/7](shelves/expand/outcomes.csv) | 16 shell |

More examples using [offset](parallels/pilot/cases/offset-cones-to-apex-3875dabc2acac1d0/02-offset.part) and [draft](drafts/pilot/cases/closing-drafts-64f793a18369079a/02-draft.part). The operations column counts attempts.
A dash means no group qualified for expansion. The first circular
meridian triple includes a spindle with three B15 disagreements
in 4,096 samples, above the allowed one. Keep that failure. The
circular manifest partitions the 17 untested IDs by shape and
whether the parallel closes the central hole. Each has its own triple.

## What each program exercises

* **Fillet and chamfer.** Build the original stock, including prior holes and Boolean edits.
  Apply one finish to the precise Springcraft witnesses, including the
  full sum of edge selections for simultaneous edits. Witness positions
  and sizes are taken from the modelling request. No rounded vertices
  or bevels are precomputed for the requested edit. In the chain
  tests each subsequent document repeats all the earlier finish
  commands in order. A case with two command types has one row
  per operation in the comparison and one outcome in its manifest.
  For slabs, the clamped cubic control grid samples an affine height
  function at thirds, so a single plane cut gives the exact top.
  For touching prisms the repeated vertex divides the outline into
  two closed loops. Extrude both before finishing the exterior edge.
* **Shell.** Open the specified cap with a positive wall thickness.
  For a sealed box or cylinder, shell an extrusion shorter by one wall
  thickness, then add that thickness back as a lid. This tests an open
  shell followed by an additive feature. It does not establish a
  closed-shell command. Openings on two faces use a sum of face
  selectors. The nine stepped trials exercise the proximity selector
  rejected in [#64](../../diagnostics/shell-face/README.md). One
  rotated box has an unresolved directional face name. See the [checks and sources](../../diagnostics/direct-operations/README.md).
  For a ball of radius R, fillet the top of a cylinder spanning
  [−R,R] by R. Shell from the open bottom and trim away the skirt at
  the equator. Seal it with a revolved hemispherical lid of radii R
  and R−t. For a drum with rim radius r and wall t < r, shell the
  rounded blank and replace the missing planar cap with a disk of
  thickness t. Both inner and outer quarter circles have the same
  centre, so the disk radius is the drum radius minus r. At t ≥ r
  the inner rounds vanish. Shell and seal the cylinder first, then
  round only its exterior. This preserves a sharp cylindrical cavity.
  For stepped openings extrude the lower rectangular block towards
  the shelf from its back. Add the upper arm as an upright extrusion
  of a trapezoid. What remains of the first top face is precisely
  the requested opening, including on leaning arms.
  For a tapered shell, turn a straight side into a cylindrical blank
  by a revolved cut. The surviving end disks retain the names of the
  extrusion caps. A closed frustum gets its top slice back after shelling.
  Seal a cone from the base after shelling the upper portion.
  The [wall control](../../diagnostics/loft-wall/issue.md) checks normal
  thickness on this construction and identifies a discrepancy on lofts.
* **Offset.** Call the documented planar offset function. For solids
  of revolution, in a meridian the closest point on a ring is at the
  same azimuth. Distance therefore reduces to distance in the (r,z)
  plane. Offset the full symmetric axial profile and intersect it with
  r ≥ 0. A torus needs only the positive-radius generating disk, since
  the negative copy cannot be nearer. Revolve the retained region.
  In the shoulders manifest, retain the root arc when d < R. When
  d ≥ R, extend its two tangents to a sharp corner before offsetting.
  For these concave circular joins the sweep is at most 90°. The added
  fillet material lies in the triangle of the two contact points and
  the sharp corner, within R of that corner. Outside the rounded stock,
  any nearest point interior to the arc lies on a radius toward the
  centre, at distance at most R (beyond the centre it is a maximum).
  This radial segment is within R of the closer contact point, since
  the angle there is at most 45° and both ends are within R.
  Thus the extra material cannot extend the d-parallel. The earlier
  [roots](roots/pilot/outcomes.csv) trials still test literal arc loss.
  For a convex prism extend the offset footprint by the distance d at
  both ends and round both rims by d. At height u past either end this
  leaves the footprint grown by √(d²−u²), the parallel solid's section.
  This tests sketch offset plus solid operations. No solid offset call
  is inferred from the sketch syntax. The same construction applies
  to an L when the parallel stays inside both arm ends. For drilled
  blocks retain the exterior parallel and restore the residual bore
  using the [derived radial section](../../diagnostics/direct-operations/README.md#offsetting-an-angle-and-a-drilled-plate).
  Consecutive offsets apply the function twice in the same sketch.
* **Draft.** Use the [Partdown 2 draft argument](../../diagnostics/placed-draft/README.md)
  on an extrusion. Each selected side advances z tan α. Pad unselected
  sides beyond the maximum run and trim to the original footprint.
  For opposing sides that meet early, or a moved frame, use a drafted
  tool per side. In the inward coordinate of that side the reversed
  tool covers x ≤ (h+1)tan α − (h+1−z)tan α = z tan α. Its other
  three walls remain outside the stock. Each cutting tool is a
  sibling Partdown file identified by its SHA-256 digest. Use both
  files together. The version 3 standalone draft form is excluded.

## Standalone replay

Run `python3 -B observed/direct/summary.py` for an offline check of all
archived manifests, the operation inventory and distinct case totals.
This reads saved programs and verdicts without invoking a compiler.

From the repository root, audit the files offline with the first
command. With the [adapter and a STEP driver](../../suite/README.md#replay)
installed, the second command runs only the archived nine pilots.
Substitute another manifest name or use `expand` for the other phase.
Choose a fresh output directory.

```sh
python3 -B observed/direct/check.py prisms pilot
python3 -B observed/direct/check.py prisms pilot --driver my-driver --out target/replayed-prisms
```

## Reproduction

Use the [pinned compiler](../../diagnostics/release021/README.md) for
the recorded version. From the repository root build the unchanged
Springcraft adapter and driver as described in [suite](../../suite/README.md).
Set PARTUP to the executable's absolute path. Choose a manifest and
a fresh output directory. For example

```sh
python3 -B observed/direct/exercise.py observed/direct/prisms.csv target/direct-prisms pilot
python3 -B observed/direct/exercise.py observed/direct/prisms.csv target/direct-prisms expand
```

The pilot selects nine IDs, three per group. Expansion selects only
remaining members of groups with three strict passes. Each run checks
the programs for the requested operation, replays them without a
translator, and requires agreement on outcome and tier for every ID.
The timeout is 60 seconds. The original judge compares at 1e-7.

The [inventory script](inventory.py) scans the combined archives,
preferring an isolated strict pass when one exists. It counts distinct
edit files for each ID and operation. Repeated requests for the same
file count once. A call count measures files containing the operation,
not how many times it was invoked inside each one. A command used in a
different request, for example a stock fillet before offset, is not a
direct variant of that offset. Blank variant fields indicate no
recorded trial. Regenerate the comparison with

```sh
python3 -B observed/direct/inventory.py > target/direct-coverage.csv
```
