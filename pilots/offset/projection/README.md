# Three outward side offsets using the original path

26 December 2026 UTC. All three [selected requests](selection.ids)
passed the [Springcraft 3.1.1 judge](report.json.gz) at 1e-7 on
[PartUp ad2bf54](../../fix167/README.md) with Quiddity 0.7.3.
The [34 CLI calls](sources.csv) include moved and STEP round-trip checks.
The frozen score and provisional drills are unchanged.

## Why the projection covers the whole side

The [Partdown 2 drilling guide](https://github.com/pzfreo/partup/blob/eae07193d950b8868ce1119e7965829ed9295e7c/docs/guide/partdown-2/reference/drilling.md#raise-or-recess-part-of-a-side)
(PartUp, Apache-2.0, committed and accessed 26 December 2026 UTC) specifies
an independent coordinate plane and positive projection unless reversed.
In the extrusion frame the original XY sketch misses an added strip.
Repeat its exact path on a perpendicular plane in the same document.
One native offset uses the supplied witness and signed distance.
No auxiliary solid, new outline, Boolean or result dimensions are needed.

Each path contains the rectangle [0,w] × [0,t] below its first horizontal
return. The entire layer projects onto the same rectangle as the selected
wall because the projection is parallel to the displacement. The adjacent
walls are perpendicular. These inequalities use unrounded input values
in the translator. Table dimensions are rounded in mm.

| Input | Mask direction | Projected wall extent | Available strip |
|---|---|---|---|
| [Low shelf](../../../suite/cases/closing-offsets-e8557c4ac60c6bec/edit-local.part) | XZ toward +Y | [4.647,7.834] × [0,3.740] | 7.834 × 3.768 |
| [L recess](../../../suite/cases/offset-faces-8f7d6644e3b68d91/edit.part) | YZ toward +X | [2.527,8.314] × [0,1.133] | 9.340 × 2.527 |
| [Box](../../../suite/cases/offset-faces-e4ff5587adc414dd/edit.part) | XZ toward +Y | [0,3.918] × [0,4.429] | 3.918 × 6.166 |

The shelf uses the [existing frame handoff](../closing/README.md).
The remaining eight low shelves and one L wall exceed the depth of this
strip. The [slot check](slots.mjs) rules out all ten unchanged slot masks
in these coordinate planes. XY excludes the added material. On XZ every
depth exceeds the slot floor, leaving part of the interval between
the two walls uncovered. On YZ two wall heights exceed the mask width
and the other eight wall intervals overlap its notch. Run
`node pilots/offset/projection/slots.mjs` from the root. The unit test rejects even a one-ULP depth
overrun and a changed selector.

## Reproduction

With PARTUP pointing at the pinned CLI, from the repository root use a
fresh output path for the targeted judge. For offline verification alone,
run the last command.

~~~bash
cargo build --locked --release --bins
target/release/partdown-corpus run pilots/offset/projection/selection.ids "$OUT" \
  --cylinder --normals --closest --curvature --step-input --screw --sweep \
  --sweep-path --drawings --interference
node results/frozen/unsupported/progress.mjs
~~~
