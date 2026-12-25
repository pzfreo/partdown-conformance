# Loft input order and smoothness

PartUp 0.2.5, Quiddity 0.7.3 and the original Springcraft 3.1.1 judge.
The [pilot](record.json) and [expansion](../round44/record.json) contain
44 raw passes. Twenty equal-section lofts pass review. The 24 varying
lofts lack an established smoothness control.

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
The current worker lacks the general normal query, so Q11 was skipped.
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

The diagnostic measures the available expression's output. It cannot
establish a language guarantee. These cases are Partdown expressivity
issues under the present evidence. Revisit if public evidence establishes
a smooth interpolation mode or specifies smoothness for ordinary lofts.
