# Partdown 3 fallback pilots

Partdown 2 remains the first choice. These [27 CLI probes](outcomes.csv) have no
Springcraft marks. Twelve overlap the original 891. The 15 others extend
the investigation to different sections. Do not add them to Partdown 2
counts. Compare by Springcraft ID and language version.

| Family | Eligible two-distance requests | Version 3 probes | STEP produced |
|---|---:|---:|---:|
| chamfer-uneven | 30 | 3 | 0 |
| chamfer-two-elliptic-drum | 10 | 3 | 0 |
| chamfer-half-cylinder-straight-distances | 3 | 3 | 0 |

The [version 2 review](../../evidence/solid-edit-gaps.md) leaves the second
distance and reference face unresolved. In version 3 the [public plate](https://github.com/thanhtranarch/T3LabLite/blob/8afdacca6aec28e3fdde9dec5240a9f07ec7e65d/lite_guard/fixtures/3d_builds/more/plate.part.txt#L7)
names both distances and an along face (25 December 2026, GPL-3.0).
The [grille](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/hvac/units-3d/out_grille.part.txt#L22)
selects an edge by position. The same commit includes examples of
[ellipse dimensions](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/design/furniture-3d/desk_top.part.txt#L16)
and [arcs through a point](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/design/furniture-3d/chair_back.part.txt#L10)
(25 December 2026, licence unidentified). The [abdomen](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/abdomen.part.txt#L34)
uses a point on a named body to select a face for colour (25 December
2026, MIT). All accessed 25 December 2026 UTC. The commit links pin
source observations. No matching STEP establishes the distance order
or that the selectors compose in this call.

The [protocol](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L436-L446)
requires d1 along the supplied face. The candidate passes that face and
orders the pair as [d1, d2]. On a straight-sided prism the triangular
area removed is d1 × d2 × sin(interior angle) / 2. Swapping the distances
preserves volume, so volume alone cannot validate the order. Check the
contact positions as well. The [control](control/plate.part) distinguishes
the two conventions by top dimensions and volume as explained in
[PartUp #99](https://github.com/pzfreo/partup/issues/99).

PartUp 0.2.5 rejected all nine chamfers at line 7 with expected "run_on".
The control using only named faces gave expected ")" at line 5.
Keep the composition provisional pending compiler support and independent
confirmation. Do not expand the other 34 requests yet.

~~~sh
cargo run --release --locked --example pilots_v3 -- target/v3
diff -ru pilots/v3/chamfers target/v3/chamfers
diff -ru pilots/v3/shells target/v3/shells
for file in target/v3/*/*.part pilots/v3/control/*.part
do
  "$PARTUP" build "$file" -o "target/v3/$(basename "$file" .part).step"
done
~~~

## Closed shells

| Family | Requests | Version 3 probes | STEP produced |
|---|---:|---:|---:|
| ball-shells | 4 | 3 | 0 |
| cone-shells-closed | 4 | 3 | 0 |
| frustum-shells-closed | 6 | 3 | 0 |

The [version 2 reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/drilling.md)
(25 December 2026, Apache-2.0) specifies an opening. All 20 shell calls
in the version 2 argument review supply one. The [version 3 egg](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/egg.part.txt#L7)
(25 December 2026, MIT) uses wall alone before later cuts. See also
[an XZ arc](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/plumbing/pexgol-3d/elbow_male_20.part.txt#L8)
(25 December 2026, licence unidentified). Accessed 25 December 2026 UTC.

The generator preserves the original profile, with XZ shorthand for
the explicit frame whose local axes are +X and +Z. The local Y axis
is world Z. The requested thickness is positive and the opening list
is empty. Springcraft requires inward thickness. The public egg's
direction remains unconfirmed. PartUp 0.2.5 rejected all nine calls
at 7:18 with expected "open". See [PartUp #100](https://github.com/pzfreo/partup/issues/100)
and the [sphere control](control/ball.part). An inward millimetre on
a sphere of radius 5 mm gives a cavity of radius 4 mm, volume of
material 244π/3 mm³ and area 164π mm². Verify both radii before
expansion. The other 23 missing closed shells involve different stocks.

## Preview after 0.2.5

The [release notes in the repository](https://github.com/pzfreo/partup/blob/de126d200b919e148648ec82ab6e59f0f071a851/README.md)
and linked guide below are pinned to the same commit, dated and accessed
26 December 2026 UTC, Apache-2.0. They describe PartUp's intended behaviour.
The archived 0.2.5 results above still stand.

* The [two-distance guide](https://github.com/pzfreo/partup/blob/de126d200b919e148648ec82ab6e59f0f071a851/docs/guide/partdown-3/index.md#two-distance-chamfers)
  pairs a point-selected edge with a named cap. On the 20 × 14 × 9 mm
  block a 1 mm cap setback on all sides leaves 18 × 12 mm at the top.
  The 4 mm wall setback leaves 5 mm of straight wall. Check both dimensions
  because volume alone cannot distinguish the ordering on a straight edge.
  The guide explicitly leaves the order open to independent confirmation.
  A point-selected reference face in place of the named cap still needs a test.
* The [closed-shell guide](https://github.com/pzfreo/partup/blob/de126d200b919e148648ec82ab6e59f0f071a851/docs/guide/partdown-3/index.md#closed-shells)
  assumes an inward wall. On the 12 × 10 × 8 mm box, a 1 mm wall should
  preserve the outside dimensions and leave a 10 × 8 × 6 mm cavity.
  That gives 480 mm³ of material. Verify the cavity as well as the volume.

Neither preview establishes a universal prohibition in version 2 or supplies
an independent dimensional reference for version 3. Keep these probes separate
from reviewed cases until verified.

## Draft on existing faces

The [published hood](../../evidence/discovery/placements/README.md) establishes
named faces, neutral height and tilt sense. The abdomen above uses face
selection for colour. Using that selector for draft remains a hypothesis.
[Named control](control/draft.part) and [nine candidates](drafts) all
stop at the draft operation on PartUp 0.2.5 before argument checking.
Run `"$PARTUP" build pilots/v3/control/draft.part -o /tmp/taper.step`.
The three families are drafts, closing-drafts and draft-inside-its-limit,
first, middle and last sorted IDs each. All 64 requests share a +Z pull
from z = 0. Keep all 64 in the Partdown 2 evidence queue. Track the
named example separately in [PartUp #109](https://github.com/pzfreo/partup/issues/109).
