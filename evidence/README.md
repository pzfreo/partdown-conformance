# Partdown benchmark with explicit placement evidence

[UpPart’s placement audit](https://github.com/pzfreo/uppart/blob/22bf393160ea47b9008a3b346d9239d9102eb5e6/docs/place.md) documents the public designs and dimensions that establish explicit orthonormal frames and finite linear operations. [The full rule register](https://github.com/pzfreo/uppart/blob/22bf393160ea47b9008a3b346d9239d9102eb5e6/docs/language-audit.md) records the remaining uncertainties. The compiler already agrees with these observations.

[Download all programs and manifests](programs.tar.gz) · [Scores](scores/summary.json) · [Remaining cases](scores/unrewritten.csv) · [Placement changes](scores/place-changes.csv) · [Geometry checks](scores/place-geometry.csv)

The programs are modified translations of the benchmark inputs described in the repository [NOTICE](../NOTICE). The original suites remain available.

| Corpus | OBSERVED passes | INFERRED passes | Total passes |
|---|---:|---:|---:|
| Expanded | 4,096 / 4,097 | 1,344 / 1,355 | 5,440 / 5,452 |
| Shared comparison | 387 / 387 | No remaining cases | 387 / 387 |

These sets overlap. Count the two collections separately. There are 4,059 rewritten expanded programs, 38 already observed and 1,355 unchanged originals in the inferred group. All 387 shared programs are rewritten.

## Changes

The translator still prefers principal-plane constructions. The new fallback handles explicit orthonormal placement for finite extrusions and ordinary finite cuts. For an intersection with a prism from 0 to h, it removes everything outside the footprint within that slab, everything below zero and everything above h. Oversized rectangles bound those cuts using the source lengths. On previously pocketed stock it trims the ends first to preserve thin webs. This uses neither finite outside semantics nor placed through cuts. No expected geometry enters the construction. The observations apply to the individual rules being composed. Different operations can produce the same tested shape, so retain the originals for testing syntax.

876 expanded and 67 shared programs moved into OBSERVED. All 943 were rebuilt and scored with the pinned reader. The remaining results were reused only after checking identical program bytes and reference entries. Every status agrees with the prior run. Both complete manifests are unchanged byte for byte.

The single observed failure is void-touching-skin-71580825a19fb56d--a-b. The reader reports solid 0 mass unavailable. Open Cascade reported identical volume and centroid for its original and rewritten STEP files. This diagnostic does not overrule the pinned score or establish the cause. Across all 876 expanded rewrites the largest relative volume change was 1.64e-7 or less and the largest centroid shift was below 1.87e-8 mm. These checks do not prove geometric identity.

The remaining 1,355 cases include 511 blocked first by placed revolutions and 499 by rotary cuts or intersections. Seven fail point checks and four fail STEP reading. scores/unrewritten.csv lists every original with its first blocker. scores/place-changes.csv lists the promotions. The original_dependencies column refers to the earlier grouped audit. See scores/all-programs.csv for statuses, hashes and source IDs. The compressed JSON files include measurements. Outputs in programs/ contain disjoint subset manifests and all source programs for each track.

## Inspect and reproduce

The inputs come from [partdown-conformance at daeb8ed](https://github.com/pzfreo/partdown-conformance/tree/daeb8edb1bc4e62251fef3cb6dd23bd75feb82c0). This covers cases/ and results/expanded.tar.gz, excluding archived releases and live generators. The archive SHA-256 is bef9f13357564fb6915d39613ed2d223d6385932101b739d4825e07016fe83a1.


Use Python 3.11+, the [UpPart binary built from 85ce4ef](https://github.com/pzfreo/uppart/tree/85ce4ef50994bc92f1e9a5620a1ab2d2f37db845) and partdown-measure built from the benchmark revision with its locked dependencies (Quiddity 0.7.3). Put the binaries on PATH. From this directory, with BENCH pointing to the pinned benchmark checkout, run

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
