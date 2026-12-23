# Partdown benchmark with profile and finishing evidence

[UpPart’s rotary review](https://github.com/pzfreo/uppart/blob/10d21c845a86775e3e835f1bd774bd4d63599164/docs/rotary.md) documents the public design evidence for full turns on explicit frames, ordered addition, subtraction and rotary intersection. See also the [placement review](https://github.com/pzfreo/uppart/blob/10d21c845a86775e3e835f1bd774bd4d63599164/docs/place.md) and [rule register](https://github.com/pzfreo/uppart/blob/10d21c845a86775e3e835f1bd774bd4d63599164/docs/language-audit.md). The compiler already implemented these operations.

[Programs and manifests](programs.tar.gz) · [Scores](scores/summary.json) · [Remaining cases](scores/unrewritten.csv) · [Rotary changes](scores/rotary-changes.csv) · [Geometry comparison](scores/rotary-geometry.csv) · [Failure diagnostics](scores/rotary-occt.csv)

The programs are modified translations of the benchmark inputs described in the repository [NOTICE](../NOTICE). The original suites remain available.

| Corpus | OBSERVED passes | INFERRED passes | Total passes |
|---|---:|---:|---:|
| Expanded | 5,376 / 5,387 | 65 / 65 | 5,441 / 5,452 |
| Shared comparison | 387 / 387 | No remaining cases | 387 / 387 |

These collections overlap. Count them separately. Expanded includes 5,349 rewritten programs, 38 already observed and 65 unchanged inferred originals. All shared programs are rewritten.

## Finishing and profiles since 1ef1d03

The [finishing review](https://github.com/pzfreo/uppart/blob/10d21c845a86775e3e835f1bd774bd4d63599164/docs/finishing.md) supports the paired outer rims and fillet radius used in 68 translations. R048a lets the sprocket retain absolute lines and through arcs. One right-angle recess uses the tangent triangle minus the circular segment to fill a concave corner.

Eight outlines become two independent extrusions at their shared sharp vertex. For 23 rotary pairs we keep the guard against merging a pinched or disconnected section and sweep each simple meridian separately. These translations compose R066 and R079a. They do not establish a general self-contact or multiple-island rule.

All [101 promotions](scores/finish-changes.csv) were rebuilt and passed the pinned scorer. Unchanged results were reused after checking identical program bytes and reference entries. No statuses changed. Both complete manifests remain identical. In the [Open Cascade comparison](scores/finish-geometry.csv), the maximum relative volume change was below 1.18e−14 and the maximum centroid shift below 4.75e−14 mm.

The 65 inferred originals comprise 59 required rejections, three placed partial revolutions and three shells on perforated stock. The 11 observed failures described below remain outstanding.

## Previous rotary review at 1ef1d03

The translator still prefers principal planes. If that requires a common meridian or loses an oblique placement, it can now use separate full turns about local y. The dish establishes the local axis. The bearing, valve, fan and cover designs independently establish how the swept volume acts on stock. Combining these observations retains the frame, axis offset and operation of each rotary tool. An arc followed by its closing chord needs only the through-point arc under R047. The existing frame and path closure thresholds are unchanged.

The earlier prism construction still removes the footprint complement inside the slab and trims both ends with finite cuts. That construction avoids unestablished finite linear outside combinations. The translator uses source dimensions alone. The original_dependencies column retains the previous grouped rules to allow comparison with the [placement changes](scores/place-changes.csv) and [earlier geometry checks](scores/place-geometry.csv).

Of 1,010 targeted programs, 508 of 511 placed revolutions and all 499 rotary Booleans moved to OBSERVED. Three placed partial turns remain inferred. Two related public designs suggest a sign conflict. Another 122 spherical operations without a common principal axis, 50 rotary operations after prismatic stock and 10 later revolutions use the same rules. At that stage the other blockers were 71 finishing cases, 59 rejection policies, 23 contact or disconnected meridian cases and 10 profile cases.

### Rotary verification

We rebuilt and rescored all 1,189 promotions. For the rest we verified identical program bytes and reference entries before reusing prior scores. Both full manifests match the originals byte for byte. One status changed from b7cfdfe. All 11 remaining failures fall in OBSERVED. The evidence split measures rule coverage separately from geometry correctness.

For random-chains-0e59080274b93a96--intersection the original missed eight of 192 probes and the rewrite passed all 192. Three fresh runs of each reproduced these counts. The translation uses the observed profile construction and replaces the final finite outside intersection with ordinary cuts. Open Cascade volumes differ by less than 4e−14 mm³. This result does not isolate which change affected point classification.

Open Cascade (OCP 7.8.1.1) compared original and translated STEP files for all promotions. The largest absolute volume change was below 2.01e−8 mm³ and the largest centroid shift below 1.28e−9 mm. These diagnostics do not prove geometric identity. For lemons-and-apples-14d3f9eb32553577--intersection the relative volume change is 36% because Open Cascade reports both volumes near 1e−23 mm³. The cap is 0.0001 mm high. At height h from the tip the circular arc gives radius √(9 + 8h − h²) − 3. Integrating π times its square gives about 1.862e−12 mm³. The pinned reader reports approximately that volume for both files. The next largest relative change in the Open Cascade comparison is below 7.11e−10.

The pinned reader reports point failures on six random-chain programs and reports unavailable mass for four lemons-and-apples solids and one void-touching-skin solid. In a separate run of [the existing diagnostic](../diagnostics/expanded.py) on translated STEP for all 12 baseline failures, Open Cascade validated the seven chains and matched all 1,344 probes. It validated the four rotary solids and matched their volumes. It reported the touching cavity invalid despite a matching volume. None of these diagnostics changes a score.

## Inspect and reproduce

The inputs come from [partdown-conformance at daeb8ed](https://github.com/pzfreo/partdown-conformance/tree/daeb8edb1bc4e62251fef3cb6dd23bd75feb82c0). This covers cases/ and results/expanded.tar.gz, excluding archived releases and live generators. The archive SHA-256 is bef9f13357564fb6915d39613ed2d223d6385932101b739d4825e07016fe83a1.


Use Python 3.11+, the [UpPart binary built from 22bf393](https://github.com/pzfreo/uppart/tree/22bf393160ea47b9008a3b346d9239d9102eb5e6) and partdown-measure built from the benchmark revision with its locked dependencies (Quiddity 0.7.3). Put the binaries on PATH. From this directory, with BENCH pointing to the pinned benchmark checkout, run

```sh
sha256sum -c SHA256SUMS
tar -xzf programs.tar.gz
python3 tools/test_rewrite.py -v
mkdir inputs
cp -R "$BENCH/cases" inputs/cases
tar -xzf "$BENCH/results/expanded.tar.gz" -C inputs
python3 tools/split.py inputs regenerated
diff -qr programs regenerated
python3 tools/score.py regenerated new-scores --jobs 4
```

The scorer calls the bundled upstream check function with a fresh temporary STEP directory for every program. It checks that the two subsets exhaust each original manifest and that each entry equals its original. Use fresh output directories.


For the optional Open Cascade comparison, install cadquery-ocp 7.8.1.1.post1 and run the following from this directory after extracting the inputs and programs. For this finishing review add `--changes scores/finish-changes.csv`. The script writes diagnostics to standard output and never reads a reference manifest.

```sh
python3 tools/compare_rotary.py inputs/expanded programs/expanded/observed > comparison.csv
```
