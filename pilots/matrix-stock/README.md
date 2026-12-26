# Partdown 2 stock before a matrix edit

26 December 2026 UTC. All 46 previously missing starting programs built on
[PartUp 57c7ebded](../fix160/README.md#reproduction) and Quiddity 0.7.3
measured one valid solid each. No matrix was applied. All 46 original
Springcraft verdicts stay unsupported. No ID from the provisional drilling
batch or the hold register is included.

[Springcraft B25](../../upstream/suite/src/run.rs#L2552-L2576) and
[B32](../../upstream/suite/src/run.rs#L2684-L2715) call construct on A
before applying the matrix when the operation is available. An unsupported
operation can skip construction in the judge. These standalone diagnostics
test the starting stock independently. See an example [program](../../suite/cases/stretches-08c66242e3215599/base.part)
and [original matrix](../../suite/cases/stretches-08c66242e3215599/index.json).
Cylinders use native tubes. Other primitives use the exact extrusion or
revolution from [Springcraft](../../upstream/protocol/src/model.rs#L605).

| Matrix request | Pilot | Expansion |
|---|---:|---:|
| General affine stretch | 3 | 27 |
| Within similarity limit | 3 | 5 |
| Past similarity limit | 3 | 5 |

The [pilot](pilot.json) takes the first, middle and last ID per group in
frozen order. [Remaining measurements](remaining.json) cover the rest.
The [generator](../../upstream/suite/src/generate/limits.rs#L681-L709)
scales row zero by an additional factor 1+e. Its norm divided by the
second row norm thus identifies the two groups at |e| above or below
1e−8. The exact matrix in every index is checked against the frozen record.

For the linear block M, all 46 values of |det M| differ from 1 by more
than 0.016. Eleven determinants are negative. A rigid import placement
preserves volume, so it cannot perform these edits. Even within the
similarity limit the uniform scale matters. Do not normalize the matrix
or pre-transform the primitive. The missing matrix syntax remains B.

The [offline check](check.mjs) uses the original dimensions for volume,
surface area and centroid. For a conical frustum of height h and end
radii b and a, integrate the area π(b+(a−b)z/h)² and its first moment
to obtain centroid height h(b²+2ab+3a²)/(4(b²+ab+a²)). The slant height
is hypot(h,b−a). Transform the expected centroid using the input frame
only. Absolute residuals in mm³, mm² and each coordinate in mm are
below 1e−7. These are diagnostic checks outside the judge.

From the repository root, check the recorded files with the first
command. To reproduce the measurements use the pinned PARTUP and a
fresh output directory. STEP timestamps may change hashes.

~~~bash
set -eu
d=pilots/matrix-stock
node "$d/check.mjs"
out=$(mktemp -d)
for batch in pilot remaining; do
  bash "$d/run.sh" "$batch" "$out/$batch" > "$out/$batch.json"
done
~~~

## Direct transform requests

The [other 13 B25 requests](../../results/pilot86/README.md#standalone-rigid-motions)
also retain their supplied matrices in the case indexes. Previously the
exporter wrote the stock but lost the matrix when placement failed. The
[offline register](../../results/frozen/unsupported/register.mjs) compares
all twelve entries with the frozen request for each of the 59 pending
matrix edits. Run `node results/frozen/unsupported/progress.mjs --csv`.

For the 13 similarities, five determinants are −1 to rounding and the
other eight differ from +1 by at least 0.104. For instance the
[reflected cone](../../suite/cases/transforms-06d58d41a471945c/index.json)
has determinant −1 and the [scaled cylinder](../../suite/cases/transforms-151e0f0fb5f1902e/index.json)
has determinant 1.104501575927652. A proper placement has determinant
+1. [B25](../../upstream/suite/src/run.rs#L2552-L2576) directly calls
transform on the existing solid. Springcraft's reflected primitive
fallback for mirror joins does not apply. These 13 remain pending.
