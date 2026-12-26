# Isolating the six 60-second timeouts

> All six timeouts passed on [retest](../pilots/residual/README.md). The traces below document the original measurements.

The original reports record four [fillet](round74/record.json) and two
[128-turn sweep](round85/record.json) timeouts in Quiddity's volume call.
All six programs had produced a STEP file. The [stage traces](reader-stages.json)
are read-only diagnostics from those files. They neither award a pass
nor establish a PartUp issue.

## Fillets

The [round 74 secondary report](round74/comparison.json) stops inside
the fillet call. The worker at that revision ran
both readers during replay before recording the paired properties
(see `git show f614b886b:worker/main.rs`, lines 349–365). The call name
alone cannot identify the slow operation.

For each of the four final STEP files both readers finished loading in
under one second and reported no validity issues. Both timed out on
the isolated mass query. Thus even without a second reader inside
the call or time spent loading, these measurements hit the limit.
The OCCT mass call computes inertia as well as volume and area, so
these timings cannot identify which integral dominates. The original
four paired timeouts stand.

| Case suffix | Call | Faces | STEP bytes | Quiddity validity | OCCT validity |
|---|---|---:|---:|---|---|
| 1ccdd89578ac67a8 | 0004 | 6 | 1675410 | No issues | No issues |
| ac9a13ee05b00474 | 0004 | 5 | 1761236 | No issues | No issues |
| d54ddf467bfb49d3 | 0004 | 5 | 1762884 | No issues | No issues |
| e69078ebd1845206 | 0004 | 6 | 1710201 | No issues | No issues |

## Twisted sweeps

[Round 85](round85/comparison.json) records two OCCT timeouts on the
check request. The helper reads a file lazily on its first query.
The diagnostic sends a load acknowledgement before requesting either
validity or mass so those stages can be distinguished.

Quiddity loaded the two STEP files in 3.306–3.710 seconds across the
four runs. Validity checks reported no issues. Both isolated mass calls
expired after loading. OCCT failed to complete loading within 60 seconds
on all four attempts. Neither validity nor mass ran in those OCCT
processes. Loading includes STEP parsing and transfer to the reader.
These traces do not separate those two costs.

The [independent knot measurements](round85/sweep-knots.json) check
both STEP surfaces against the original input frame. The angular
parameter runs from 0 to 256π. At angle θ the requested disc centre is
(1.5 cos θ, 1.5 sin θ) and the height is 10θ/(256π). A lateral point
must be 0.5 mm from that centre in the transverse plane. The exact
requested volume follows from the constant disc area, 10π/4 mm³.

Each side face uses a rational B-spline of degrees seven and two with
positive weights. Interior knot multiplicities equal the corresponding
degree. Both ends have multiplicity degree plus one. At a knot in both
directions exactly one tensor basis function has value one, so its
control point is the point of the surface there. The
[probe](../examples/sweep_knots.rs) reads those coordinates directly.
It checks every seventh row and every second column, including both
ends of the seam. Each export has 174,708 control references, 2,774
angular knots and five section knots. The maximum axial and radial
residuals over 27,740 positions were below 8 × 10⁻¹⁵ mm. These tests
cannot certify the intervening spans, the trims or the integrated volume.

## Reproduction

Run from the repository root with the archived recordings. Use the
[recovered index](pilot74/README.md) for round 74 because the first
worker reused local indices. The [script](reader-stages.sh) requires
`recovered74`, `second74`, `exp85` and `secondexp85` below its argument.
It checks case order, exact standalone inputs and the corresponding
secondary exports before invoking any reader. Round 74 call 0004
hashes come directly from the archived STEP files because the original
comparison stopped before those hashes were written. The round 85
hashes also match the original paired measurements.

~~~sh
bash build-occt.sh
cargo build --release --locked --example reader_stage
JOBS=4 bash results/reader-stages.sh target/cli025 >target/reader-stages.json
cargo run --release --locked --example sweep_knots -- \
  target/cli025/exp85/session-1/*/00037/0001/output.step \
  target/cli025/exp85/session-1/*/00040/0001/output.step >target/sweep-knots.json
diff -u results/round85/sweep-knots.json target/sweep-knots.json
~~~

The [probe](../examples/reader_stage.rs) starts a fresh process for
each file, reader and requested operation. It times STEP loading and
one subsequent query separately, stopping at 60 seconds for either.
If loading expires, the query never runs. Times are wall milliseconds
rounded down, so zero means less than one millisecond. The recorded
run used four concurrent processes on four CPU equivalents. Use the
default single process to reduce contention. Timing varies across
machines. These separate budgets apply only to diagnosis. No benchmark
deadlines or tolerances changed.
