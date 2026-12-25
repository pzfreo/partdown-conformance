# Springcraft 3.1.1 · seed 1 · UpPart via Partdown and STEP

[Every case and its outcome](springcraft.csv) · [Method and reproduction](ORIGINAL.md) · [Partdown guide](PARTDOWN.md)

The shared run began with [UpPart 67b7b37](https://github.com/pzfreo/partup/tree/67b7b374c783b1c1406b3c257112bf198a5f4da4) with SpringRep 2.6.1, Quiddity 0.7.3 and the [adapter at 1ba7135](https://github.com/pzfreo/partdown-conformance/tree/1ba7135850a3d12fa691fd18cead28aa43c80aeb). This is a third-party test of the full path from Partdown to the measured STEP.
The patterns and rejection batches spanned the rebuild to [UpPart ee21417](https://github.com/pzfreo/partup/tree/ee2141775528b86539a5d4f0cff24435e57bbf7a). The change affects duplicate point selectors, which the shared run disables.

**1,524 cases passed at the strictest geometry tier.** All 1,479 B2 checks across 831 cases passed. All 1,209 B20 repeatability checks passed. The 54 pattern cases passed, including the 400-tool patterns. A deliberately incorrect subtraction in place of an intersection failed eight clauses, even though the exported STEP was readable.

## What changed

Named Boolean operands moved 124 cases from unsupported to strict passes. No other case changed verdict against [the preceding baseline](https://github.com/pzfreo/partdown-conformance/blob/b96dd868dfb5d32550a74d2a454a70334871a300/springcraft.csv). The original collection of 2,067 IDs now has zero unsupported verdicts. The 2,672 unsupported cases are all in the additional group.

The [21 failures](INVESTIGATION.md) remain in the score. The [positional edge trial](EDGES.md) is separate. Its outcomes do not replace any verdict below. The full run still fails the strict gate.

Of 558 refusals, 528 reported that the Boolean removed all material. A case can fail multiple checks. A further 54 cases have a failed Q1 check inside a case judged unsupported. The clause table only counts records the runner emitted. Unavailable checks may be absent entirely.

## Original verdicts

Springcraft judged 4,848 IDs. Its pass count includes required and allowed refusals. The result table separates those from numerical passes. A case can fail the strict tolerance and meet a looser one.

| Category | Pass | Fail | Refused | Unsupported | Crash | Excluded |
|---|---:|---:|---:|---:|---:|---:|
| booleans | 952 | 11 | 497 | 34 | 0 | 0 |
| chamfers | 41 | 0 | 4 | 342 | 0 | 33 |
| constructions | 208 | 2 | 17 | 316 | 0 | 46 |
| fillets | 208 | 6 | 20 | 1042 | 0 | 72 |
| modify | 104 | 0 | 0 | 629 | 0 | 39 |
| parts | 24 | 0 | 0 | 32 | 0 | 0 |
| queries | 60 | 2 | 20 | 277 | 0 | 0 |
| step | 0 | 0 | 0 | 0 | 0 | 179 |
| Total | 1597 | 21 | 558 | 2672 | 0 | 369 |

| Selection | Pass | Fail | Refused | Unsupported | Crash |
|---|---:|---:|---:|---:|---:|
| Additional cases | 80 | 5 | 24 | 2672 | 0 |
| Existing collection | 1517 | 16 | 534 | 0 | 0 |

| Springcraft result | IDs |
|---|---:|
| 1e-7 | 1524 |
| fail | 21 |
| refused | 558 |
| refused-as-allowed | 14 |
| refused-as-required | 59 |
| unsupported | 2672 |

| Clause | Passed | Failed | Skipped |
|---|---:|---:|---:|
| B0 | 3028 | 0 | 0 |
| B1 | 10196 | 5 | 0 |
| B10 | 2858 | 0 | 0 |
| B11 | 3414 | 0 | 0 |
| B12 | 2418 | 0 | 0 |
| B14 | 459 | 0 | 0 |
| B15 | 634 | 11 | 0 |
| B16 | 522 | 0 | 0 |
| B18 | 73 | 0 | 0 |
| B2 | 1479 | 0 | 0 |
| B20 | 1209 | 0 | 0 |
| B25 | 94 | 0 | 0 |
| B26 | 953 | 2 | 0 |
| B28 | 108 | 0 | 0 |
| B29 | 32 | 0 | 0 |
| B3 | 1207 | 2 | 0 |
| B33 | 30 | 0 | 0 |
| B4 | 2038 | 2 | 0 |
| B41 | 328 | 0 | 0 |
| B43 | 124 | 12 | 0 |
| B44 | 265 | 0 | 0 |
| B45 | 108 | 0 | 0 |
| B5 | 1209 | 0 | 0 |
| B6 | 1209 | 0 | 0 |
| B7 | 2098 | 0 | 0 |
| B8 | 1209 | 0 | 0 |
| B9 | 1382 | 11 | 0 |
| Q1 | 0 | 54 | 0 |
| Total | 38684 | 99 | 0 |
