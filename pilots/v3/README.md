# Partdown 3 fallback pilots

Partdown 2 remains the first choice. The original [27 CLI probes](outcomes.csv) have no
Springcraft marks. Twelve of those overlap the original 891. The 15 others extend
the investigation to different sections. Do not add them to Partdown 2
counts. Compare by Springcraft ID and language version.

[23 further original-stock shells](closed-stock/README.md) on 1ce74656 complete the 37 closed-shell diagnostics. Moved-stock placement remains on hold.

## Latest per-case evidence

The [case index](../../results/cases.csv) now shows one Partdown 3
diagnostic for each of 32 IDs. The [release table](../../results/releases.md#latest-partdown-3-diagnostics)
uses the diagnostic build 0.2.5+2e65acf4 independently of the primary
worker. The original 27 attempts and their diagnostic positions remain
in outcomes.csv. All 27 were retried and the shell check expanded by five.

| Operation | Original IDs | Additional IDs | Latest observation |
|---|---:|---:|---|
| Closed shell | 9 | 5 | [14 measured shells](shells-2e65.csv) on canonical stock |
| Unequal chamfer | 9 | 0 | [9 rejected face groups](chamfers-2e65.csv) |
| Draft | 9 | 0 | [9 rejected face selectors](drafts-2e65.csv) |

The shell probes leave the moved-stock check outstanding. The other
two groups test unconfirmed selector combinations. These observations
give no PartUp defect verdict or Springcraft pass. The separate controls
on 0.2.7 do not carry Springcraft IDs.

## Initial chamfer pilots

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

## Unequal chamfer recheck on 26 December 2026 UTC

The [2e65acf4 CLI](../../results/main2e65.md) accepts the [named plate](control/plate.part).
Quiddity measured volume 4084. Insetting the rectangle by 2 over height
3 removes 3 × (42 × 2 − 4 × 2²/3) = 236 from 4320. Reversing the
distances would remove 228. This verifies how this build reads the pair.
Independent public evidence for the order remains open. All [nine
rechecks](chamfers-2e65.csv) stop at the point-based face argument with
“expected face group”. Keep these compiler diagnostics separate from
the original probes and primary marks.

## Closed shell dimensions on 26 December 2026 UTC

On [2e65acf4](../../results/main2e65.md) all nine [shell probes](shells)
and the [five remaining requests](remaining/shells) in the same three
families produced a single valid solid with an inward cavity.
The [14 measurements and SHA-256 hashes](shells-2e65.csv) record
Quiddity 0.7.3 on the original stock coordinates. These are independent
checks of PartUp behaviour. The original judge also requests a fresh
edit on moved stock. That operation awaits [independent review](../../HANDOVER.md#prompt-for-an-independent-partdown-3-placement-review).
The primary ledger still records 14 Partdown 2 evidence gaps. Its v3
probe field preserves the original 0.2.5 attempts.

The MIT [egg source](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/egg.part.txt#L5-L10)
(committed 25 December 2026, rechecked 26 December UTC) gives additional
evidence for the author's intent. The reinforcement uses a 0.9 mm inset
within a wall of 1.8 mm. At y=86 the radius of the source arc is
√(135²−86²)−81 ≈ 23.0625 mm. The reinforcement reaches 21.8922 mm,
inside the stock and outside the predicted cavity radius 20.7165 mm.
An outward wall would leave the reinforcement detached. This supports
the inward interpretation. The [published assembly](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/model/dance-spider-robot.step)
at the same MIT revision has no isolated matching egg measurement.
The argument concerns design intent only.

For spheres subtract the volume of radius R−t and add its area.
For a frustum write r(z)=a−sz with s=(a−b)/H. An inward normal
distance t reduces r at fixed z by t√(1+s²). The cavity begins at
z=t and ends at H−t for these frustums. For a pointed cone it ends
where the reduced radius vanishes. For end radii u,v separated by h,
volume is πh(u²+uv+v²)/3 and total area is
π[u²+v²+(u+v)√(h²+(u−v)²)]. Subtract cavity volume and add cavity area.

The [diagnostic](../../examples/shell_dimensions.rs) checks both mass
properties to absolute error below 1e-7. It projects 116 predicted points
onto trimmed surfaces with error below 1e-10 mm. With the classifier's
1e-6 mm boundary band, a probe exactly 1e-6 mm from a sphere returned
On. The diagnostic therefore checks On at each projected location and
material and void at one tenth of the thickness to either side of the
predicted location. All 348 classifications agree. No Springcraft
witness or tolerance changes.

Run from the repository root with PARTUP pointing to the pinned CLI.

~~~sh
set -e
out=$(mktemp -d target/shells.XXXXXXXX)
for src in pilots/v3/shells/*.part pilots/v3/remaining/shells/*.part
do
  "$PARTUP" build "$src" -o "$out/$(basename "$src" .part).step"
done
for group in pilot124 round124
do
  cargo run --quiet --release --locked --example shell_dimensions -- "$out" "$group" >"$out/$group.csv"
done
cat "$out/pilot124.csv"
tail -n +2 "$out/round124.csv"
~~~

## Draft recheck on 26 December 2026 UTC

[Named-cap closure controls](draft-closure/README.md) on 1ce74656
verified both retained tops and closing ridges. The 104 requested
wall witnesses across 64 IDs all lie off the supplied extrusion caps.

The [2e65acf4 CLI](../../results/main2e65.md) builds the [named cap
control](control/draft.part). For z from −10 to 10 its expected width
is 24−2(z−2)tan(7°). The end coordinates have magnitude 13.47341473
at the bottom and 11.01772351 at the top, as observed in STEP.
The integrated volume is 280(24+4tan(7°)) ≈ 6857.518708211253 mm³.
Quiddity 0.7.3 found one valid solid with that volume. The [nine
point-based selectors](drafts-2e65.csv) all failed at the face argument.
The published hood supports named caps. A colour selector alone does
not establish a general draft target. Preserve all original marks.

## Named-cap experiments on 0.2.7

[Two nine-control rounds](cap-controls/README.md) distinguish cap and
side setbacks on blocks, circles and ellipses. Twelve measured results
agree with the first distance on the named cap. The six other controls
separate ambiguous edge points from an unsupported face selector
combination. These are additional original controls outside the 27 probes.
