# Existing solids, 26 December 2026 UTC

All links checked on that date. The earlier [path screen](../dec25/readme-search.csv)
had indexed the robot designs but missed the draft edit and its STEP evidence.

## Partdown 2 placement

The [rail import](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/rail-wire-clip/source/rail.part#L10)
uses an offset and two frame axes (25 December 2026, [MIT](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/LICENSE),
SHA256 4ecbdebbef67e540a05ea8f9afde0168441d31235e806f161870ccbf623e1f45).
The [Arclet display](https://github.com/ostapyrih/Arclet-Hardware/blob/6dbb575d8764189f21dd10626367af93492a816a/consoles/h1/s3/case/source/display.part#L9)
corroborates the form (23 December 2026, CC BY-SA 4.0 per root LICENSE,
SHA256 490bb20ef093fa00df72f54ac7c598c31013e16413185b1cd8b2dee72cb02617).
Neither placement relies on a paired STEP. No design copied here.

The [published import reference](https://github.com/pzfreo/partup/blob/f279baf0280cd3e0b63e70464f8a41581b638d0b/docs/guide/partdown-2/reference/imports.md#L103-L118)
(25 December 2026, Apache-2.0) describes the source frame. For frame
matrix F and origin o, local coordinates are q = Fᵀ(p − o). Thus for
Springcraft's q = Rp + t, supply F = Rᵀ and o = −Rᵀt. The first and
third rows of R give the x and z axes. This requires a proper rotation.
It offers no scaling, shear or reflection. Each call consumes the exact
previous STEP export, fulfilling the [existing-solid contract](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L630-L640).

Original control, run from this directory in a fresh working directory
for the exports with PartUp 0.2.5.

~~~sh
work=$(mktemp -d)
mkdir "$work/go" "$work/back"
cp placed.part "$work/go/"
cp back.part "$work/back/"
"$PARTUP" build stock.part -o "$work/go/input.step"
"$PARTUP" build "$work/go/placed.part" -o "$work/back/input.step"
"$PARTUP" build "$work/back/back.part" -o "$work/restored.step"
~~~

The 8 × 4 × 9 box has volume 288 and area 280. Its centroid (6,3,7.5)
moves to (5.5,−5,8) and returns. Quiddity confirmed all three stages.
The wrong frame convention would give (14,2.5,8) at the middle stage.
These are implementation checks only. See the [chain retests](../../../results/pilot118/README.md).

## Partdown 3 draft

The [hood source](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/two-wheel-bot/v1/source/hood.part#L7-L17)
and [published STEP](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/two-wheel-bot/v1/step/hood.step)
share the rail commit, date and MIT licence. SHA256 in that order

* f7466536b231ee421710e5f558827f855b0ded41d78cf7e481cd9d7ea50ba07d
* 41eb7f3b44e196dcbc0172358325bec395e80e7d45b03ec0c767b658ec8f4f8e

Run `cargo run --locked --release --example hood -- /path/to/hood.step`
from the repository root to reproduce [four plane measurements](planes.csv).
Hood #7122 uses millimetres. Outer faces #6289 and #6309 have normals
(±0.992546151641322, 0, 0.12186934340514748) through (±55, 0, 26).
Thus x = ±(55 − (z − 26) tan 7°). The ends lean inward with increasing z
and retain the original width at the neutral plane. Inner faces #5873
and #5810 are offset by 3.6 mm along the normal.

This establishes editing named end faces. The [seed generators](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L118-L164)
and regression test confirm +Z and z = 0 throughout the 64 requests.
Other pulls are irrelevant here. Selection of the requested walls by
point remains unverified for draft. See [the separate probes](../../../pilots/v3/README.md)
and [PartUp #109](https://github.com/pzfreo/partup/issues/109).
