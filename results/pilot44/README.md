# Loft input order and smoothness

PartUp 0.2.5, Quiddity 0.7.3 and the original Springcraft 3.1.1 judge.
The [pilot](record.json) and [expansion](../round44/record.json) contain
44 raw passes. Twenty equal-section lofts pass review. The 24 varying
lofts are [PartUp #114](https://github.com/pzfreo/partup/issues/114) after
[checking the published assembly](../../evidence/discovery/loft/README.md).

## Holed sections

[Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bends.rs#L156-L180)
reverses the loop list in alternate sections. Its clockwise circles
represent holes. The first serializer always used the first loop as
the outer region. The [original pilot](before-correction/record.json)
therefore subtracted a square from an enclosed circle in three cases.
The archived inputs reproduce the empty sketches. This was a
translation error.

The corrected documents keep the original sketch definitions and
hole order. They subtract each clockwise circle from the outer wire.
All eight holed lofts pass B0. For height H, a side-24 square with one
radius-6 hole has volume H(576 − 36π). With two radius-3 holes it has
volume H(576 − 18π). The offline test checks the measured volumes.
The other twelve equal-section lofts also passed B0.

## Smoothness through interior circles

The public [wing spar](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/arka_kanat_iskeleti.part.txt#L325)
and [clock column](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/grandfather-clocks/models/amsterdam/column_left.part.txt#L73)
use section lists. Commits a292d275be81e9630649d639d7385da89f8040e5 and
a29a621f4312fe811a10ee62d654877bd1e1c343, accessed 2026-12-24 UTC, no
root licence identified in either repository. The [source review](../../evidence/discovery/README.md#loft-sweep-and-edge-selection-follow-up)
found no explicit interpolation setting. These observations establish
list syntax. They leave the continuity of adjacent patches unspecified.

[Springcraft requires a smooth loft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L690-L699).
The original run omitted normal queries and skipped Q11. The [retest](#normal-enabled-retest) runs both Q7 and Q11.
The [pilot](joins) and [expansion](../round44/joins) record a separate
read-only Quiddity diagnostic. For each shared edge of adjacent freeform
patches, the [probe](../../examples/loft_joins.rs) samples the exported
edge and checks the point on both faces to 1e-7 mm. It records the
largest observed change between the two outward unit normals. A smooth
regular join requires a common tangent plane and consistent normals.
The changes at the 51 joins range from 0.1208 to 1.4054 in Euclidean
norm. Every one of the 24 varying lofts has a crease.

Reproduce on one input with the [pinned executable](../partup-025.md).

~~~sh
id=lofts-smooth-004bc7d5e961a7e4
src=suite/cases/$id/loft.part
work=$(mktemp -d)
"$PARTUP" build "$src" -o "$work/output.step"
cargo run --release --locked --example loft_joins -- "$src" "$work/output.step"
~~~

The diagnostic alone cannot establish a language guarantee. The original
review kept B until the matching published STEP provided independent
evidence for a smooth side through varying parallel circles.

## Normal-enabled retest

On 26 December 2026 UTC the same nine [pilots](retest/record.json)
ran with `--normals`. All six equal-section controls passed at 1e-7.
All three varying lofts failed Q7, as did the remaining [21 varying
lofts](../round44/retest/record.json). The current index uses these
30 results. The original judge reports and [pilot](outcomes-before-normals.csv)
and [expansion](../round44/outcomes-before-normals.csv) rows remain available.

[Q7](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L4292-L4307)
counts a missing normal as an outline point off the boundary. A point
at a crease has no unique normal. To distinguish these explanations,
the [diagnostic](../../examples/loft_outline.rs) takes Springcraft's
[original eight points per interior circle](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9378-L9387)
and locates each on a closed STEP edge shared by two faces. It asks
Quiddity for the two surface positions and outward normals at that
point. The [measurements](outline.csv) cover all 408 points on 51 joins.
Every point lies within 5.62 × 10⁻¹⁵ mm of the edge and 7.45 × 10⁻¹⁵ mm
of both surfaces. Normal differences range from 0.000627 to 1.406.
Each exceeds 1e-7. The STEP hashes match the original join diagnostics.

[OCCT pilot](retest/occt.json) and [expansion](../round44/retest/occt.json)
recorded the same 24 Q7 failures. Both readers' Q11 scans found creases
on the same ten cases. On lofts-smooth-7592ff5c22a72263 both scans
reported zero creases. Quiddity had 44 unanswered points out of 1,632
and failed Q11. OCCT answered them all and passed Q11. This difference
is recorded in the [reader table](../readers.md) even though the first
failure is identical. See the [pilot hashes](retest/comparison.json)
and [expansion hashes](../round44/retest/comparison.json).

Quiddity failed Q11 on 11 of the 24 varying lofts. The remaining 13
passed that ray scan despite the creases at known outline points.
For example, lofts-smooth-7d080fa605be67fe had zero creases reported
by 1,632 rays, yet its 24 outline points each have two normals with a
difference of at least 0.159. The paired STEP evidence changes the review of these 24 IDs only. Their raw marks and both sets of measurements remain unchanged.

Reproduce from the repository root with PartUp 0.2.5, Quiddity 0.7.3,
OCCT 7.8.1 and the checked-in judge revision.

~~~sh
cargo build --locked --release --bins
bash build-occt.sh
work=$(mktemp -d)
for group in pilot44 round44
do
  target/release/partdown-corpus run "results/$group/retest/selection.ids" \
    "$work/$group" --normals
  target/release/partdown-corpus second-opinion "$work/$group" "$work/$group-occt"
done
cargo run --locked --release --example loft_outline -- \
  "$work/pilot44" "$work/round44" >"$work/outline.csv"
cmp results/pilot44/outline.csv "$work/outline.csv"
~~~
