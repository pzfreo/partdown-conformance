# Measuring curved sections by trimmed STEP ray hits

On 26 December 2026 UTC, all 17 Partdown 2 requests passed unchanged
[Springcraft B35](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3125-L3199)
using PartUp 0.2.5 and Quiddity 0.7.3. The [nine pilots](record.json)
took the first, middle and last sorted IDs for ordinary spheres (7),
oblique cylinders (6) and near-crest spheres (4). The full groups include
the [other eight](expansion.ids). Only the fresh runs grouped by historical
batch count toward the ledger.

| Batch | Cases | Earlier primary result |
|---|---:|---|
| [Pilot 116](../../results/pilot116/radial/record.json) | 1 | Empty sphere section |
| [Round 116](../../results/round116/radial/record.json) | 12 | Three cylinders off plane and nine pending |
| [Pilot 120](../../results/pilot120/radial/record.json) | 3 | Empty near-crest sections |
| [Round 120](../../results/round120/radial/record.json) | 1 | Pending |

The [historical comparisons](../../results/sections.md) retain both reader
marks. The worker reads only the STEP and the requested plane and chord
tolerance. It never reads expected lengths, input primitives or OCCT marks.

## What the worker measures

The [reader](../../worker/measure.rs) requires one valid solid. For a single
spherical face, the ray origin is the sphere centre projected onto the
plane. For a cylindrical face and two planar caps, the origin is the
intersection of the cylinder axis with the plane. Quiddity must bound the
two caps strictly on opposite sides. In both cases Quiddity must classify
the origin inside. These conditions restrict the measurement to one closed
convex section.

At each azimuth in the plane, Quiddity must return exactly one positive
finite trimmed crossing on the curved face. The worker reports that
hit at the returned distance and repeats the first point to close the
loop. No sample comes from a circle or ellipse formula. If the conditions
fail the worker uses the original Quiddity section function. The
[sampling records](sampling.json) show that all 17 used trimmed hits.

## Chord error

Let R be the exported surface radius. For a cylinder let c be the absolute
dot product of the unit axis and unit plane normal. The section has
semiaxes a = R/c and b = R. For a sphere set c = 1, with a = b ≤ R.
In principal coordinates, the eccentric angle u gives (a cos u, b sin u).
The polar angle θ has derivative ab/(a² cos² u + b² sin² u) with
respect to u, hence du/dθ ≤ 1/c. The second derivative of the position
with respect to u has norm at most a. The linear interpolation error
over one ray interval of width h is bounded by a(h/c)²/8 ≤ Rh²/(8c³).
This bounds the distance in both directions between each arc and chord.

The worker doubles the ray count from 128 until the bound is at most
one tenth of the requested 0.01 mm. These runs used 128 or 256 rays.
The largest bound was below 0.000980 mm. Springcraft separately verifies
closure, on-plane and boundary residuals, and length.

## Reproduction

Use fresh output directories with the pinned tools and PARTUP configured.

~~~sh
cargo build --release --locked --bins --example radial_audit
target/release/partdown-corpus run pilots/ray-sections/selection.ids target/check-rays --drawings --normals --closest --cylinder
for g in pilot116 round116 pilot120 round120; do
  target/release/partdown-corpus run results/$g/radial/selection.ids target/check-rays-$g --drawings --normals --closest --cylinder
done
target/release/examples/radial_audit target/check-rays-* >target/sampling.json
cmp pilots/ray-sections/sampling.json target/sampling.json
~~~

The audit verifies the [stock source and STEP hashes](../../results/measurement-inputs.csv)
and recalculates the error bound. The nine pilot settings matched the
corresponding fresh runs exactly.
