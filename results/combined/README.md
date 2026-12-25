# Native UpPart with the combined family translations

Springcraft 3.1.1, seed 1, awarded **3,011 of 5,217 cases (57.72%)**. The [live recording](live/outcomes.csv) contains 2,999 strict 1e-7 passes, 12 permitted refusals, 35 failures, 14 uncredited refusals, 1,729 unsupported cases and 428 exclusions. No crashes or timeouts occurred. The exclusions remain 249 rejection-policy tests and 179 STEP cases. Every ID counts in the denominator.

## Standalone verification

[Replay outcomes](outcomes.csv) · [Run metadata](run.json) · [Recorded tree at 1ed126c4](https://github.com/pzfreo/partdown-conformance/tree/1ed126c44a69d42a28d915d6a48e4c5e58ec2fe1/suite/cases)

All 5,217 outcomes and result tiers agreed without the translator. The only CSV differences are the reasons on two refused plates, [7cd8e9f7eda8c6f8](../../suite/cases/fillet-plate-all-edges-at-half-thickness-7cd8e9f7eda8c6f8) and [c858ebce045e9074](../../suite/cases/fillet-plate-all-edges-at-half-thickness-c858ebce045e9074). On the moved build the live adapter labels a self-crossing region invalid. The standalone driver reports the raw compiler error as a refusal. Both identify the same crossing at the same coordinates. The two CSV files preserve the original wording.

## What changed

The [original recording](../../observed/reports/outcomes.csv) had 2,793 passes. All retained their original result tier. See the [outcome table and all 238 changed IDs](changes.txt).

1. [Translation alone](translation-only.csv) reached 3,003 on the previous native compiler (62762f6). The original rules run first. Only a translation gap invokes the earlier [family rules](../../observed/combined.py). All 180 distinct pilot wins reproduced. The same rules passed 30 other cases. Of the 230 newly evaluated cases, 210 passed strictly, 12 failed and eight were refused.
2. [UpPart ec626ea](https://github.com/pzfreo/partup/commit/ec626ea0733bd74c05dd694f780d33728f906f50) preserves an empty cut when a large box strictly encloses the stock. This recovered two far-from-origin cases and one scaled case. Five more passes came from intersecting a rectangle with a wall-tangent bore by cutting the exterior and bore separately. Those eight were the only outcome changes between the two full recordings.

The 218 gains comprise 129 fillet, 73 modification, eight chamfer, five construction and three Boolean passes. All used native Rust without Open CASCADE or experimental syntax. The original checks, expected answers and tolerances are unchanged. No wins from the [separate nine trials](../../observed/families/sections) are counted. The new [public loft evidence](https://github.com/pzfreo/partup/blob/ec626ea/docs/loft-evidence.md) establishes a list of named sections. Interpolation between curved sections remains an implementation choice.

## Outstanding diagnostics

Ten new tight-chain failures report four creases at Q11. One kinked arc fails B1 validation. Eight plates rounded at half thickness were refused after movement. The [remaining offset example](../../suite/cases/offset-past-holes-e6f7afc6cf60f80f) fails B15 with an ambiguous STEP point. Set PARTDOWN_TRACE_AMBIGUITY=1 for diagnostics. At height 5.01816 the point lies 0.40037 from the bore axis. The nearest original material is approximately hypot(1.02780 − 0.40037, 5.01816 − 4.01601) = 1.18236 away, less than the offset 1.83709. Inspect the exported cap and native point classification before assigning the cause. Preserve the failed check.

## Reproduction

Follow the [suite instructions](../../suite/README.md). The [raw recording metadata](live/run.json) describes the compiler executable and a fresh, unversioned output directory. The 32,899 numbered files include 398 outside the historical archive. The [additional checksums](../../suite/additions.sha256) pin their bytes and paths. Five superseded intersections and three calibration programs remain in the old archive. All 62 renumbered files retained identical bytes. The historical [standalone results](../standalone) remain available.
