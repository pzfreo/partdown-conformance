# Sphere and cylinder intersection classification

**Retest** — [Both intersections passed](../../pilots/membership/README.md) with signed distances from Quiddity STEP faces. The original reports follow.

Quiddity 0.7.3 reports the wrong side at all ten B9 witness points saved
for two sphere and rod intersections. OCCT 7.8.1 and the analytic
containment test agree with Springcraft on every witness. The original
failures remain in the ledger pending a successful primary run.

| Case | B9 mismatches | Quiddity misses on separate grid | OCCT misses on separate grid |
|---|---:|---:|---:|
| [35dc7ca3082505ce](probes/ball-beside-rod-35dc7ca3082505ce.json) | 2,332 / 4,096 | 1,352 / 3,302 | 0 / 3,302 |
| [aac6c3c7be12ce8f](../round40/probes/ball-beside-rod-aac6c3c7be12ce8f.json) | 2,132 / 4,096 | 1,352 / 3,299 | 0 / 3,299 |

Each file contains the first five unexcused B9 disagreements from its
original report. The SHA-256 matches both calls 0004 and 0014 in the
[pilot](comparison.json) or [expansion](../round40/comparison.json).
The STEP files have spherical and cylindrical faces. Both readers report
zero shape checker issues. Neither volume reading determines the result.

## Reproduce

Use the [0.2.5 wheel](../partup-025.md) and build the optional reader
with `bash build-occt.sh`. From the repository root run

~~~sh
id=ball-beside-rod-35dc7ca3082505ce
work=$(mktemp -d)
"$PARTUP" build "suite/cases/$id/intersection.part" -o "$work/output.step"
cargo run --release --locked --example classification_probe -- \
  results/pilot40/record.json "$id" "$work/output.step"
~~~

For the second case substitute its ID and results/round40/record.json.
The [diagnostic](../../examples/classification_probe.rs) queries the
two readers on the same bytes. The first five Springcraft witnesses
are reported separately from a Cartesian grid about the ball.
The grid skips points within 0.01 mm of either input surface or end
plane. None of these exclusions apply to the judge or its witnesses.

For a point p the sphere condition is ‖p−centre‖ < 2. Project p minus
the cylinder base onto its orthonormal frame to obtain x, y, z. The
cylinder condition is x²+y² < 9 and 0 < z < the recorded height (approximately 10 mm). Both must hold. The
[offline test](../../tests/results.rs) checks these conditions using
the dimensions in each record, verifies separation from the boundaries,
and compares the two readings with each saved witness.

Two further B9 cases in this selection involve small clearances inside
a box. Quiddity returned an ambiguous classification and OCCT passed
both. The sphere calculation does not apply to these cases.

The [annulus replay](../chain-points.md) independently checks both box cases.
