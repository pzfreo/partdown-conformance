# B22 STEP translation supplement

All **110 generated STEP input cases** passed at 1e-7 live and in
standalone replay with [PartUp 0.2.3](../../diagnostics/release023/README.md)
and the original Springcraft 3.1.1 judge. These exercise a restricted
STEP reader in this repository followed by standard Partdown 2 compilation.
They establish no native STEP input support in PartUp. The [documented
imports](../../evidence/discovery/partup-reference.md) include Partdown and STL.
No STL conversion, meshing of analytic faces or new language constructs
are needed here.

| Input | Pilots | Additional | Total |
|---|---:|---:|---:|
| Planar B-rep | 3 | 42 | 45 |
| Cylinders and conical frusta | 3 | 42 | 45 |
| Triangulated AP242 | 3 | 17 | 20 |

[Selection](selection.csv) · [Pilot live](pilot/live.csv) · [Pilot replay](pilot/outcomes.csv) · [Expansion live](expand/live.csv) · [Expansion replay](expand/outcomes.csv)

The [reader](reader.py) receives only the STEP text issued by the
[upstream writer](../../upstream/suite/src/step.rs). It does not receive
the generator, shape parameters, expected properties or case ID. The
adapter binds each request to the SHA-256 of its original STEP payload.
Each standalone case contains one ordinary Partdown program. Replay
looks up the same request and bypasses translation. The judge checks
validity, area, volume and point classification on the resulting export.

* For a planar solid, walk the oriented loops and require paired uses of
  each edge in opposite directions. Check the lines through their actual
  vertices and the plane of each face. Identify two congruent parallel
  rings and one rectangular wall per rim edge. This proves a right extrusion.
* Two circular ends and a straight seam on a matching cylinder or cone
  establish the radius at each end. Verify the axial separation, cap
  normals and slope before emitting a disk extrusion or a revolved trapezoid.
* For a closed, consistently oriented triangle mesh, cancel shared
  interior edges within each coplanar group. Trace the remaining boundary
  and apply the same right-prism test. This preserves the input facets'
  geometry. The 1e-9 mm incidence test is internal to translation.

This subset targets the generated files only. It does not claim general
STEP validation, malformed-input rejection, NIST coverage or round trips.
Later supplements appear below. The combined benchmark
and its original exclusion flags are unchanged.

~~~sh
cargo build --release --locked --manifest-path original/Cargo.toml --features observed --bins
python3 -B observed/exchange/test_reader.py
python3 -B observed/exchange/check.py observed/exchange audit
python3 -B observed/exchange/check.py target/exchange-new pilot
python3 -B observed/exchange/check.py target/exchange-new expand
~~~

## Fillet chain round trips

[Selection](chains/selection.csv) · [Nine pilots](chains/pilot/outcomes.csv) · [Eleven additions](chains/expand/outcomes.csv)

All 20 passed at 1e-7 live and in standalone replay. For polygons with
four, five to six, or seven to eight corners, build the prism and apply
a fillet to the requested upright edges. The [worker](../../suite/roundtrip.py)
checks that the judge returns exactly the bytes of the filleted STEP.
It writes a separate file for a fresh Quiddity read in the adapter.
No cached solid or reconstruction from the prism parameters is used
for that read. Run `python3 -B observed/exchange/check.py observed/exchange/chains audit chains`.

[Published Partdown 2 designs](../../evidence/discovery/edits/README.md)
establish direct STEP import. [PartUp 0.2.3 rejects that form](https://github.com/pzfreo/partup/issues/80).
All 140 exchange passes here involve the adapter.

## Spherical faces and planar spline roofs

[Selection](surfaces/selection.csv) · [Nine pilots](surfaces/pilot/outcomes.csv) · [Expansion](surfaces/expand/outcomes.csv)

Ten handwritten inputs passed at 1e-7 live and standalone on PartUp
0.2.4. The [reader](analytic.py) follows the representation and closed
shell, without using filenames, case IDs or the STEP description.

* The two vertex loops of the full sphere must be at opposite poles.
  For a hemisphere, check the shared great circle and combine the
  oriented edge sense with the bound sense. Turn the quarter disk
  towards the interior, opposite the cap's outward normal.
* On the seven slabs, each tensor-product grid has ordered independent
  x and y coordinates and all controls in the same plane. The basis
  sums to one and is nonnegative. Hence the patch is planar. Monotone
  coordinates spanning the rectangular domain also handle a repeated
  first row. Check the exact corners, five planar faces, oriented edge
  pairings and closed loops before cutting a box to the plane.
* For redundant line geometry, check the distance of each exact vertex
  to its STEP line against the file's declared uncertainty. The largest
  discrepancy in the loose file is below 7.25 × 10⁻⁶ mm, inside the
  file's 10⁻⁵ mm uncertainty. No vertices are adjusted. The original
  judge still checks the output at 1e-7. Two cases also apply direct
  chamfer and fillet commands to the front upper edge. Their replay
  keys include the original stock's STEP digest.

Run `python3 -B observed/exchange/check.py observed/exchange/surfaces audit surfaces`.

## Placed components, parabolic segments and rounded annuli

[Selection](components/selection.csv) · [Live](components/pilot/live.csv) · [Standalone](components/pilot/outcomes.csv) · [Reader](components.py)

On PartUp 0.2.4 the assembly and parabola passed at 1e-7. The NIST
FTC 11 AP203 file passed **Q1 and Q2 only**. The report labels the
result 1e-7, but [run_nist](../../upstream/suite/src/run.rs) grades
completion and validity. No stated mass is provided for this file.
The supplemental ledger distinguishes this result from the strict
cases. The hyperbola and five other STEP inputs were unsupported.

Take the three remaining positive handwritten fixtures, then the first
three files by ascending count of ADVANCED_FACE records and filename
in each of ap203 and ap242. No triple qualified for expansion. The
[public NIST archive and terms](../../upstream/nist/NOTICE) are pinned
by SHA-256. Fetch those inputs with the original upstream downloader
before a fresh pilot. The offline audit requires only the recordings.

* Follow placement occurrences back to product definitions. Apply
  target axes times the transpose of source axes, including the
  change of origin. A point receives translation, a direction does
  not. Each post is a separate use of one definition. The block and
  two posts are disjoint, so volume is 6000 + 500π mm³ and area
  2200 + 300π mm².
* Match two parabolas of focal length f on parallel planes. For
  x = y²/(4f), equally spaced values −b, 0 and b have equal chord
  lengths. Quadratic interpolation through those three points
  recovers the parabola. With f = 1, b = 4 the area is 64/3 mm²
  and the 2 mm extrusion has volume 128/3 mm³. This construction
  cannot reproduce the rational hyperbolic arc.
* For the annulus, pair both uses of each circular edge. Recover the
  coaxial meridian from two cylindrical walls, two flat annuli and two
  toroidal arcs. Its symmetry radius is 23.75 mm. With r = 1.5,
  z = 0.425, a = asin(z/r), and d = √(r²−z²), the meridian area is
  15.5r + 12.5z + πr² − zd − r²a. Its perimeter is
  31 − 2d + 2r(π−a). Multiplying by 47.5π gives volume 5129.38613642 mm³
  and area 5474.47868298 mm². PartUp info displayed 5129.386 mm³.

Use `python3 -B observed/exchange/check.py observed/exchange/components audit components`.

## Held geometry, collapsed edges and machined plates

[Selection](recovery/selection.csv) · [Live](recovery/pilot/live.csv) · [Standalone](recovery/pilot/outcomes.csv) · [Plate reader](plate.py)

The nine pilots use the three remaining incomplete or malformed inputs,
all three public NIST 09 plates with parallel bores and the three CTC03
files with crossed bores. No additional 09 file remains. On PartUp 0.2.4
the first group passed twice at 1e-7, the second group passed all three
Q1/Q2 tests, and the third group is unsupported. Keep the missing
invalid-shell check separate from the successful repairs.

The [input contracts](../../upstream/suite/src/generate/files.rs)
accept the two held components of the incomplete assembly. Check every
station including the occurrence with no product. A placement alone
cannot supply a missing product. The held post adds 250π mm³ and
150π mm² to the 6000 mm³ block with area 2200 mm². The second fixture
requires a solid. Contract only a straight segment whose two distinct
vertices coincide exactly and whose vector magnitude is zero. Verify
both opposite uses and the original directed loops before simplifying
the planar boundaries. No material is added or removed. The third
fixture has a void clear of its enclosing shell. Dropping the void
would violate the contract.

For a plate, use the solid representation context to convert lengths to
millimetres. Project each horizontal loop into (x,−z), preserving
oriented curve sense. Check matched boundaries on both faces. Use a
single circle for a closed rim even when one face splits it in two.
Extrude the outside boundary to the upper plane. Subtract the 34
through openings, including four revolved countersinks, then cut the
two pockets to their actual floor planes. Validate opposite edge uses.
The CTC03 solids have several cylinder axes, so the single direction
construction does not apply.

Run `python3 -B observed/exchange/check.py observed/exchange/recovery audit recovery`.
The [independent integrals](../../diagnostics/nist/README.md#plate-check)
check dimensions separately from the NIST validity score.

## Engraved annulus on 0.2.4

[Selection](markings/selection.csv) · [Live](markings/pilot/live.csv) ·
[Replay](markings/pilot/outcomes.csv)

The AP242 FTC11 input has eight full circular boundaries in a single
closed meridian. The four toroidal supports give tangent minor arcs.
The two marks have 12 and 20 edges each. A few opening vertices lie
below the deck. Intersect the vertical supporting walls with the deck
plane at z = 0.43 instead. Each floor edge at z = 0.325 has a matching
opening edge in XY and shares a plane or coaxial cylinder with it.
The difference gives two 0.105 mm deep cuts.

Run `python3 -B diagnostics/nist/ring_mass.py` with the public NIST inputs.
Analytic integration gives 5135.041127747727 mm³ and 5473.624100075976 mm².
Quiddity measured 5135.041127747732 and 5473.6241000759765 on the PartUp
export. The public validation entry is empty. Only the original Q1/Q2
read and validity checks count. This is an adapter result.

The two 06 designs also need spherical and conical faces. The three
CTC01 designs need intersecting bore axes, and the 10 designs have
repeated blends beyond a single revolved profile. All eight remain
unsupported in both modes. No group qualified for expansion.

Run `python3 -B observed/exchange/check.py observed/exchange/markings audit markings`
to check the receipts.

## AP242 strip mesh

[Selection](strips/selection.csv) · [Live](strips/pilot/live.csv) ·
[Replay](strips/pilot/outcomes.csv) · [Transport audit and NIST attribution](../../diagnostics/nist/README.md#verified-strip-transport-on-partup-024)

The single tessellated FTC08 solid passed Q1/Q2 in both modes on
0.2.4. Keep its Base64 STL sibling next to the standalone program.
The eight analytic inputs remain unsupported. The STEP reader recognises
only this audited strip representation. It never tessellates curved
analytic inputs to obtain a validity pass.

## NIST coverage across pilots

[All 33 inputs](../../diagnostics/nist/runs.csv) · [Final selection](analytic_nist/selection.csv) ·
[Live](analytic_nist/pilot/live.csv) · [Replay](analytic_nist/pilot/outcomes.csv)

The final nine on 0.2.4 cover the three CTC04 and three CTC05 variants
plus the AP242 analytic FTC06, FTC08 and STC08 inputs. FTC08 repeats
the earlier analytic control. Its tessellated sibling is a distinct file.
All nine stopped in the reader before compilation, in both modes.

Across the five NIST pilot sets, all 33 unique files have live and
standalone records. Six translated and passed Q1/Q2. For 27 the
repository reader returned unsupported and replay reproduced that
response. These give no evidence about native PartUp STEP import.
Regenerate the table with `python3 -B diagnostics/nist/runs.py`.
It checks source identities, both reports, recorded read requests and
supplement credit, counting each input once.
