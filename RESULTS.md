# Springcraft 3.1.1 · seed 1 · UpPart via Partdown and STEP

[Every case and its outcome](springcraft.csv) · [Method and reproduction](ORIGINAL.md) · [Partdown guide](PARTDOWN.md)

[UpPart a9b655a](https://github.com/pzfreo/uppart/tree/a9b655ac60c881618e289a1b4114a1035a7e7deb) with SpringRep 2.6.1, Quiddity 0.7.3 and the [adapter at 20ed587](https://github.com/pzfreo/partdown-conformance/tree/20ed5874c38e952d4ca99ff94e35a9ca122e09cb). This is a third-party test of the full path from Partdown to the measured STEP.

**1,400 cases passed at the strictest geometry tier.** All 1,479 B2 checks across 831 cases passed. All 1,209 B20 repeatability checks passed. The 54 pattern cases passed, including the 400-tool patterns. A deliberately incorrect subtraction in place of an intersection failed eight clauses, even though the exported STEP was readable.

## What changed

The adapter now preserves independent edge edits. All 108 B45 comparisons passed across the 54 previously failing cases, and 20 additional cases moved from unsupported to strict passes. No other case changed verdict.

[The investigation](INVESTIGATION.md) covers the 21 remaining failures and breaks down all 2,796 unsupported cases. Diagnostic replays using a second reader or measured cross-sections are separate from this score. The strict gate still fails.

Of 558 refusals, 527 reported that the Boolean removed all material. Empty results can be correct, but the adapter has no STEP solid to measure. A further 54 cases have a failed Q1 check inside a case judged unsupported. The clause table only counts records the runner emitted. Unavailable checks may be absent entirely.

## Original verdicts

Springcraft judged 4,848 IDs. Its pass count includes required and allowed refusals. The result table separates those from numerical passes. A case can fail the strict tolerance and meet a looser one.

| Category | Pass | Fail | Refused | Unsupported | Crash | Excluded |
|---|---:|---:|---:|---:|---:|---:|
| booleans | 828 | 11 | 497 | 158 | 0 | 0 |
| chamfers | 41 | 0 | 4 | 342 | 0 | 33 |
| constructions | 208 | 2 | 17 | 316 | 0 | 46 |
| fillets | 208 | 6 | 20 | 1042 | 0 | 72 |
| modify | 104 | 0 | 0 | 629 | 0 | 39 |
| parts | 24 | 0 | 0 | 32 | 0 | 0 |
| queries | 60 | 2 | 20 | 277 | 0 | 0 |
| step | 0 | 0 | 0 | 0 | 0 | 179 |
| Total | 1473 | 21 | 558 | 2796 | 0 | 369 |

| Selection | Pass | Fail | Refused | Unsupported | Crash |
|---|---:|---:|---:|---:|---:|
| Additional cases | 80 | 5 | 24 | 2672 | 0 |
| Existing collection | 1393 | 16 | 534 | 124 | 0 |

| Springcraft result | IDs |
|---|---:|
| 1e-7 | 1400 |
| fail | 21 |
| refused | 558 |
| refused-as-allowed | 14 |
| refused-as-required | 59 |
| unsupported | 2796 |

| Clause | Passed | Failed | Skipped |
|---|---:|---:|---:|
| B0 | 3028 | 0 | 0 |
| B1 | 9951 | 5 | 0 |
| B10 | 2858 | 0 | 0 |
| B11 | 3335 | 0 | 0 |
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
| B4 | 1880 | 2 | 0 |
| B41 | 328 | 0 | 0 |
| B43 | 124 | 12 | 0 |
| B44 | 265 | 0 | 0 |
| B45 | 108 | 0 | 0 |
| B5 | 1084 | 0 | 0 |
| B6 | 1209 | 0 | 0 |
| B7 | 2098 | 0 | 0 |
| B8 | 1209 | 0 | 0 |
| B9 | 1382 | 11 | 0 |
| Q1 | 0 | 54 | 0 |
| Total | 38077 | 99 | 0 |
