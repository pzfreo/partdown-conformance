# Partdown STEP benchmark v1

[Download the frozen kit](partdown-benchmark-v1.zip) · [All 69 non-passes](failures.csv) · [Independent checks on 12 exports](occt.csv)

**UpPart passed 5,383 of 5,452 programs (98.73%).** The [compiler revision](https://github.com/pzfreo/partup/tree/ee2141775528b86539a5d4f0cff24435e57bbf7a) built 5,336 STEP files. Of the 5,393 positive programs, 5,324 passed. All 59 negative programs were rejected with recognised diagnostics. For a comparison using only STEP files use **5,324 / 5,393** as UpPart’s baseline.

An export-only control re-read all 5,336 STEP files and reproduced all 5,324 passes, seven point discrepancies and five read failures. It recorded the 57 missing positive files and the 59 unobserved rejections separately.

The fixed inputs translate operations from 2,067 Springcraft 3.1.1 source cases, seed 1. UpPart passed every translated program for 2,007 source IDs. A source case may have additional tests outside this collection. These figures describe the independent Partdown benchmark. The separate 965-case trial and the 387-intersection collection overlap with these results. Do not add their totals.

Every verdict and recorded measurement matched the [earlier baseline](https://github.com/pzfreo/partup/tree/a9b655ac60c881618e289a1b4114a1035a7e7deb). Repeating the 69 non-passes reproduced all 69. The full baseline JSON in the kit includes per-program measurements, diagnostics with local path prefixes removed and reference values.

## What failed

| Programs | Evidence |
|---:|---|
| 26 | UpPart reported empty results for 19 almost coincident box operations, six keys in nearly matching pockets and one rod intersection. The expected volumes are positive but very small. The rod reference is about 1.92 × 10⁻¹⁴ mm³, well below its allowed volume error. Requiring a positive solid at that scale merits review for v2. |
| 5 | A chain stops when an intermediate Boolean empties the body, before the final union. Building just the last operand matched all 192 samples in each case. This suggests a limitation in handling empty intermediate results. We retained the original programs and failures. |
| 12 | A large fillet consumes a tiny face. The translated polygon asks for neighbouring corner radii that UpPart says cannot fit. This translation may require a different construction to express the intended result. |
| 14 | UpPart rejected self-touching profiles. Six are direct constructions, four fillets and four chamfers. |
| 7 | The primary reader disagreed with expected point membership. Open Cascade validated the exported solids and matched all 1,344 sample points. |
| 4 | The primary reader could not determine mass properties for four lemon-and-apple operations. Open Cascade validated the solids and confirmed the expected volumes. |
| 1 | A cavity touches the outside along a line. Open Cascade confirmed the volume but reported an unorientable face and a self-intersecting wire. See the [SpringRep reproducer](../../INVESTIGATION.md#reproducing-the-invalid-tangent-cavity). |

Quiddity 0.7.3 reads the files for scoring. Open Cascade via cadquery-ocp 7.8.1.1.post1 provided a second opinion on the 12 exported files that failed checks. All 12 retain their original verdicts. To repeat that investigation, run `python3 diagnostics/expanded.py results.json steps` in the repository with that optional dependency installed. Matching measured properties or samples cannot prove that two solids are identical.

## Comparing ShapeKit

No ShapeKit output was used to select inputs, set limits or establish the baseline. Give the producer only the unchanged `.part` files under `expanded/`. Keep the same filename stems, export in millimetres to an empty directory as `<stem>.step`, and retain the version and diagnostic log. Keep failed exports absent. Follow START-HERE.md in the kit. Use the frozen reader for both producers. Report the 59 rejection tests separately when judging existing exports. A missing STEP file alone cannot prove rejection.

The kit freezes the sources, manifest, tolerances, scoring code, Cargo lockfile and UpPart baseline. Check the archive against SHA256SUMS and use the commit permalink for citations. Any change to a test, the reader or the scoring rules requires a new version for comparisons.
