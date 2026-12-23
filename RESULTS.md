# Springcraft 3.1.1 · seed 1 · UpPart via Partdown and STEP

[Every case and its outcome](springcraft.csv) · [Method and reproduction](ORIGINAL.md) · [Partdown guide](PARTDOWN.md)

[UpPart a9b655a](https://github.com/pzfreo/uppart/tree/a9b655ac60c881618e289a1b4114a1035a7e7deb) with SpringRep 2.6.1, Quiddity 0.7.3 and the [adapter at 713b16e](https://github.com/pzfreo/partdown-conformance/tree/713b16e34bca4abded72cac8dcb0b207f8757bea). This is a third-party test of the full path from Partdown to the measured STEP.

**1,326 cases passed at the strictest geometry tier.** All 1,479 B2 checks across 831 cases passed. All 1,209 B20 repeatability checks passed. The 54 pattern cases passed, including the 400-tool patterns. A deliberately incorrect subtraction in place of an intersection failed eight clauses, even though the exported STEP was readable.

## What needs work

- Of 558 refusals, 527 reported that the Boolean removed all material. An empty result can be correct. Without a STEP solid, the adapter cannot verify that result.
- Of 75 failures, 54 were B45. The adapter cannot yet reselect edges for successive fillets or chamfers on a modified body. Springcraft counts those as failures. The other 21 first reported point classification or limit checks (17), missing mass properties (3), or ray crossings (1). These need investigation across the translator, compiler and reader.
- Another 54 cases have a failed Q1 check inside a case that Springcraft classed as unsupported. This explains part of the difference between failed checks and failed cases. One case can have several checks.
- The clause table counts only records the judge emitted. An unavailable capability can prevent a check from appearing at all. The full run did not pass the strict gate.

## Original verdicts

Springcraft judged 4,848 IDs. Its pass count includes required and allowed refusals. The result table separates those from numerical passes. A case can fail the strict tolerance and meet a looser one.

| Category | Pass | Fail | Refused | Unsupported | Crash | Excluded |
|---|---:|---:|---:|---:|---:|---:|
| booleans | 828 | 11 | 497 | 158 | 0 | 0 |
| chamfers | 13 | 28 | 4 | 342 | 0 | 33 |
| constructions | 208 | 2 | 17 | 316 | 0 | 46 |
| fillets | 162 | 32 | 20 | 1062 | 0 | 72 |
| modify | 104 | 0 | 0 | 629 | 0 | 39 |
| parts | 24 | 0 | 0 | 32 | 0 | 0 |
| queries | 60 | 2 | 20 | 277 | 0 | 0 |
| step | 0 | 0 | 0 | 0 | 0 | 179 |
| Total | 1399 | 75 | 558 | 2816 | 0 | 369 |

| Selection | Pass | Fail | Refused | Unsupported | Crash |
|---|---:|---:|---:|---:|---:|
| Additional cases | 60 | 5 | 24 | 2692 | 0 |
| Existing collection | 1339 | 70 | 534 | 124 | 0 |

| Springcraft result | IDs |
|---|---:|
| 1e-7 | 1326 |
| fail | 75 |
| refused | 558 |
| refused-as-allowed | 14 |
| refused-as-required | 59 |
| unsupported | 2816 |

| Clause | Passed | Failed | Skipped |
|---|---:|---:|---:|
| B0 | 3028 | 0 | 0 |
| B1 | 9931 | 5 | 0 |
| B10 | 2858 | 0 | 0 |
| B11 | 3335 | 0 | 0 |
| B12 | 2418 | 0 | 0 |
| B14 | 439 | 0 | 0 |
| B15 | 594 | 11 | 0 |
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
| B45 | 0 | 54 | 0 |
| B5 | 1084 | 0 | 0 |
| B6 | 1209 | 0 | 0 |
| B7 | 2098 | 0 | 0 |
| B8 | 1209 | 0 | 0 |
| B9 | 1382 | 11 | 0 |
| Q1 | 0 | 54 | 0 |
| Total | 37889 | 153 | 0 |
