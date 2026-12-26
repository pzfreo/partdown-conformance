# Assembly interference on 26 December 2026 UTC

All 30 Partdown 2 cases passed [B27](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3872-L3985)
at 1e-7 on PartUp 0.2.5 with Quiddity 0.7.3. We sorted IDs within
three groups of placed part counts (up to 15, 16–45 and over 45).
The first, middle (zero-based length divided by two) and last from
each gave [nine pilots](pilot.json) covering 228 pairs. The
[remaining 21](expansion.json) covered 670. Springcraft selects the
candidate pairs and judges both pair membership and measurements.

## How the worker measures each pair

The worker builds each of Springcraft's 1,922 placed operands from a
standalone file. It rejects invalid exports. For 436 pairs, the
[measurement routine](../../worker/measure.rs) bounds the clearance
using the STEP files alone. Along the unit vector between volume
centroids, the minimum projection of B minus the maximum projection
of A bounds every point-to-point distance from below. Quiddity gives
these extrema over the faces. The first trimmed surface hits along
the same line from each centroid towards the other give two actual
points. Their distance bounds clearance from above.

A nonnegative lower bound rules out positive common volume. When the
bounds agree, the worker returns the upper bound and zero volume.
Both comparisons allow 256 machine epsilons times the largest of one,
the absolute support coordinates and the centroid distance, capped
by refusing this route above one hundredth of the protocol tolerance.
The largest observed difference was below 4.3e-14 mm.

For the other 462 pairs the worker builds a standalone Partdown
intersection of the original operands. Only a valid STEP with positive
finite Quiddity volume establishes overlap and hence zero gap. An
empty or failed intersection leaves the query unresolved. This is
a limited clearance method. Separated solids whose closest points
lie off the centroid line can require a different measurement.
There were no misses. OCCT replay does not implement this query.

## Reproduce the independent repeat

With the pinned tools and PARTUP configured, use fresh output paths.

```sh
cargo build --release --locked --bins
for g in pilot116 round116; do
  target/release/partdown-corpus run results/$g/assembly/selection.ids target/check-$g --interference --cylinder
done
cargo run --release --locked --example assembly_audit -- target/check-pilot116 target/check-round116 >target/check-pairs.csv
cmp results/assembly-pairs.csv target/check-pairs.csv
```

The repeat grouped the same IDs by the original batches (3 and 27).
All [stock hashes](../../results/measurement-inputs.csv) and all
[pair records](../../results/assembly-pairs.csv) matched, including the
intersection program and STEP hashes. Pair indices start at zero.
The [intersection list](../../evidence/assembly-intersections.csv)
selects which standalone files to regenerate for publication. The
running worker chooses its measurement from the exports independently.
