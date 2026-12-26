# Smooth circular lofts in a published Partdown 2 assembly

**26 December 2026 UTC.** This finding moves the 24 varying circular lofts
from B to [PartUp #114](https://github.com/pzfreo/partup/issues/114).
They still fail the original Q7 checks. No extra pass or new benchmark
run is claimed. No Partdown 3 result contributes to the decision.

## Matching the public source to the STEP

[Wing source](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/arka_kanat_iskeleti.part.txt#L311-L325)
and [assembly STEP](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/dragonfly-x4-montaj.step)
at TurkisiEngineering/turkisi-cad-hub commit
a292d275be81e9630649d639d7385da89f8040e5, 24 December 2026, accessed
26 December 2026 UTC. No applicable licence identified. Neither design
file is redistributed. Run `python3 evidence/discovery/loft/check.py`
online to read both in memory, verify their SHA-256 hashes and repeat
the following measurements independently of either compiler.

The plain list loft takes 14 parallel circular sections with varying
diameters and centres. In the rear wing product #222425, shell #266861
contains four faces on two underlying rational surfaces #229524 and
#229565. They have degree two around the circle and three along the span.
The circular direction comprises three 120° rational arcs. For each arc,
the endpoint weights are one and the middle weight is one half.

The [check](check.py) evaluates the cubic control rows at the reversed
fractional source stations. It verifies station positions, radii, chord
lengths and tangent intersections for all three arcs at every station.
The maximum residual on each surface is 7.11 × 10⁻¹⁵ mm rounded up.
The measurements refer to the underlying surfaces before trimming.
Each surface has ten simple internal span knots and positive weights
constant along each row. Cubic degree minus multiplicity one gives C²
continuity along the span. The span coordinate is strictly monotone.
There is no break into successive ruled segments at each input circle.

## How this changes the review

The [Springcraft contract](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L690-L699)
asks for a smooth solid through the given sections. Our 24 programs use
the same single list of parallel circles with varying centres and radii.
The evidence supports using that expression for these requests. Applying
the observed behaviour to shorter lists and different rigid frames is
an inference. The pair establishes neither a unique interpolation rule
nor a guarantee for arbitrary profiles. We do not require the publisher's
degree, knots or endpoint derivatives. We require the common tangent
plane independently demanded by Springcraft.

The [existing retest](../../../results/pilot44/README.md#normal-enabled-retest)
records Q7 failures on all 24 from both readers. At the 408 prescribed
points on 51 joins, both faces contain the point but have different
outward normals. The [reader comparison](../../../results/readers.md)
retains the one Q11 disagreement. Raw checks and tolerances are unchanged.

For a separate reproduction on [2e65acf4](../../../results/main2e65.md#binary),
use the two original programs in this directory. From the repository root run

~~~bash
set -eu
dir=evidence/discovery/loft
work=$(mktemp -d)
for shape in waist arch
do
  "$PARTUP" build "$dir/$shape.part" -o "$work/$shape.step"
  cargo run --locked --release --example loft_joins -- "$dir/$shape.part" "$work/$shape.step"
done
~~~

The [four-circle waist](waist.part) has [two normal jumps](waist.json)
of about 0.485. The [14-circle arch](arch.part) has [12 jumps](arch.json)
between 0.0563 and 0.0625. The arch matches the published section count
with independently chosen dimensions. All witness points lie within
1.5 × 10⁻¹⁴ mm of both faces.

## Other public designs

The separate [survey](survey.csv) records 418 distinct design blobs
from six repositories with source links, revision dates, access dates,
licences and selected call signatures. GitHub searches used Partdown,
Claude 3D Builds and part.txt with STEP. The sample includes files that
may have appeared in earlier reviews. It is neither exhaustive nor a
count of newly published designs. Each underscore means an unnamed
argument. List counts are lexical and may include nested commas.

* **Partdown 2, 341 files.** The [bird body](https://github.com/MGC-inc/article-claude-3d-builds-moving-automata/blob/2987393f3a7ab6fac61c8d1c9f309fb1989de00f/claude-3d-builds/bird/design/body.part.txt#L14-L17)
  and [neck](https://github.com/MGC-inc/article-claude-3d-builds-moving-automata/blob/2987393f3a7ab6fac61c8d1c9f309fb1989de00f/claude-3d-builds/bird/design/neck_shape.part.txt#L12-L15)
  use sew on nested point grids. [PartUp #115](https://github.com/pzfreo/partup/issues/115)
  records this form. No matching STEP was found for either. These calls
  supply neither loose STEP faces nor a sewing tolerance. All 28 sewing
  requests stay in B. The two offset calls operate on sketch regions.
  The 101 spline calls supply lists without a documented periodic
  control-point or knot convention. The 16 loft calls include one
  three-section fan blade with rectangular sections.
* **Partdown 3, 77 files.** One draft uses named faces, three shells
  open a face and one loft uses two sections. These observations leave
  the missing selection semantics and closed-shell behaviour unresolved.
  The hold on Partdown 3 placement research continues.
