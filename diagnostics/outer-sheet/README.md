# Outer spindle reader diagnostic

This is a measurement experiment for the nine [round 39 programs](../../observed/families/coverage/round39).
It has no scoring path. It uses the same driver, UpPart binary, Springcraft
judge, points and tolerances. Only a private build under target changes
the ray intersection code of Haecceity, the geometry reader underneath
Quiddity. No dependency pin, cached crate, STEP file or acceptance rule changes.

## Geometry

Take an outer spindle with major radius M and tube radius r > M.
Write ρ = hypot(x,y) in the local frame. Squaring the torus equation
to find polynomial roots also admits the unwanted second factor

    ((ρ−M)² + z² − r²) ((ρ+M)² + z² − r²) = 0.

An analytic STEP face selecting the outer sheet uses the first factor.
At a candidate hit compare the distances to the two generating circles.
Reject the candidate only when it is nearer the excluded sheet. A common
axis root stays. The reader already checks sheet selection when loading
the face in step.rs, but the polynomial in geom.rs can still return both
sheets. This diagnostic concerns imported analytic outer sheets only.
It does not validate changes to general native surfaces or classify an
UpPart defect.

For the first round 39 cylinder the retained flat radius M is
0.00044314184272842283 mm. At z=r/2 relative to the centre, a ray
from the axis along (0.6,0.8,0) has one positive exit at
M+√3 r/2. The other candidate √3 r/2−M lies inside the solid.
The [analytic control](../../original/examples/rim.rs) also checks
4,096 points in the bounding box independently of Springcraft scoring.

## Reproduce

Use the [pinned environment](../../observed/families/healing/README.md)
with the original Cargo dependencies already fetched. From the repository root run

```sh
python3 diagnostics/outer-sheet/build.py
"$UPPART" build observed/families/coverage/round39/cases/fillet-rim-takes-the-whole-end-6d7dd2370451c697/02-fillet.part -o target/cap39.step
cargo run --release --locked --manifest-path original/Cargo.toml --features observed --example rim -- target/cap39.step
target/outer-sheet/build/release/examples/rim target/cap39.step
python3 -B diagnostics/outer-sheet/check.py > target/outer39.csv
```

The offline build verifies the crate SHA-256 from original/Cargo.lock.
[Haecceity 0.7.3](https://github.com/pzfreo/quiddity/tree/9560a340fb0f10f02105d82a583f545da4dca1d3/crates/haecceity)
is Apache-2.0. Its licence and notices stay in the extracted copy.

## Results

| Check | Pinned reader | Diagnostic reader |
|---|---:|---:|
| Positive ray hits | 2 | 1 |
| Disagreements in control | 865 | 0 |
| Ambiguous control points | 234 | 0 |
| Strict passes among nine | 0 | 9 |

[Diagnostic results](round39.csv) include all three rounded polygon rims,
all three cylinder ends and all three shells. All nine failed B15 in
the [pinned run](../../observed/families/coverage/round39/outcomes.csv).
The corrected hit is 3.8377803025749198 mm. These nine do not count
towards either the published result or the pinned isolated total.

## Matched follow-up

[Three offsets, three apples and three turned blends](matched.csv)
were each replayed with both readers, using the same saved programs
and the same pinned driver. The pinned reader repeated nine failures.
The diagnostic reader passed eight. On the near-equal room, both
reported 304 missing Q11 ray answers. The two groups of nine now
account for 17 diagnostic passes and no change in credited cases.

```sh
python3 -B diagnostics/outer-sheet/matched.py > target/matched.csv
```

After three confirmed controls per family, the [remaining four apples
and one polygon rim](expanded.csv) all failed with the pinned build and
passed with the diagnostic reader. Across all three files 22 distinct
cases passed in the diagnostic build only. The near-equal room is the
sole unchanged failure. To reproduce the five additional controls run

```sh
python3 -B diagnostics/outer-sheet/matched.py --expand > target/matched-more.csv
```

## Round 48

Run `python3 -B diagnostics/outer-sheet/check.py --round 48` to
reproduce [the nine reader diagnostics](round48.csv). Compare with
[the pinned verdicts](../../observed/families/coverage/round48/outcomes.csv).
Spindles 2e50 and 4c01 pass only under the diagnostic reader. The former
already appeared in matched.csv, giving 23 distinct diagnostic-only
recoveries overall. Spindle 6246 passes both ways. The three thin
clearances, the full horn and both partial horns are unchanged.

## Later independent constructions

[Round 67](../../observed/families/coverage/README.md#partdown-2-round-67)
cleared 13 of the 23 IDs with new programs and the unmodified 0.7.3
reader. Those new passes are counted once. The numbers above describe
the original diagnostic and its unchanged input files. No patched
reader output is counted as a pass.
