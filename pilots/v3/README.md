# Partdown 3 fallback pilots

Partdown 2 remains the first choice. These [nine CLI probes](outcomes.csv) have no
Springcraft marks. Three overlap the original 891. The six others extend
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

PartUp 0.2.5 rejected all nine at line 7 with expected "run_on".
The control using only named faces gave expected ")" at line 5.
Keep the composition provisional pending compiler support and independent
confirmation. Do not expand the other 34 requests yet.

~~~sh
cargo run --release --locked --example chamfers_v3 -- target/v3
diff -ru pilots/v3/chamfers target/v3
for file in target/v3/*.part pilots/v3/control/plate.part
do
  "$PARTUP" build "$file" -o "target/v3/$(basename "$file" .part).step"
done
~~~
