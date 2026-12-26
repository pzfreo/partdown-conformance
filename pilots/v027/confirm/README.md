# PartUp 0.2.7 confirmation of all 35 issue cases

26 December 2026 UTC. The [nine pilots](../README.md) and [26 further
requests](../../main16b8/confirm/selection.ids) exhaust the IDs classified
as PartUp issues in results/cases.csv. Each retained its earlier Springcraft
3.1.1 seed 1 verdict at 1e-7. No new defect or ledger change follows.

| Cases | Result | Existing issue |
|---|---|---|
| 6 inscribed differences and 3 line-contact unions | The nine requested exports were declined. The judge recorded six unsupported and three refused. | [#113](https://github.com/pzfreo/partup/issues/113) |
| 24 smooth lofts | Both readers failed Q7 on every loft. | [#114](https://github.com/pzfreo/partup/issues/114) |
| 2 crowned bars | The third fillet remained unsupported. Its message now includes line 11, column 3. | [#135](https://github.com/pzfreo/partup/issues/135) |

[Quiddity](record.json) and [OCCT](occt.json) judged the same loft
exports. The [comparison](comparison.json) retains their reasons and
hashes. The [35-row table](outcomes.csv) includes the pilot. No final
STEP existed for the eleven declined calls.

On lofts-smooth-7592ff5c22a72263 both readers found zero creases.
Quiddity left 44 of 1,632 samples unanswered and failed Q11. OCCT answered
every sample and passed Q11. Both failed Q7. Ten other lofts failed Q11
under both readers. The [independent join measurements](../../../results/pilot44/outline.csv)
were reproduced byte for byte across 408 outline points. Each lies at
a join where adjacent faces have different normals. The Q11 disagreement
does not settle the Q7 failure.

The [earlier call manifest](../../main16b8/confirm/manifest.csv) matched
all 448 case calls, including hashes of 406 STEP exports. Every one of
104 primary Partdown sources matched the CLI input. All 33 reached B17
checks passed. The [earlier analysis](../../main16b8/confirm/README.md)
explains the source and STEP checks.

## Reproduction

Run the first two lines offline from the repository root. To repeat the
builds use the [pinned 0.2.7 pilot instructions](../README.md#reproduce)
first, retaining the same shell variables, recordings and OCCT helper.

~~~bash
set -euo pipefail
node pilots/v027/check.mjs --outcomes | cmp - pilots/v027/confirm/outcomes.csv
"$cli" run "$d/confirm/selection.ids" "$w/confirm" --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
bash "$d/audit.sh" "$w/confirm" confirm | cmp - "$d/confirm/sources.csv"
node "$d/replay.mjs" "$w" --v027 | cmp - "$d/confirm/manifest.csv"
"$cli" second-opinion "$w/confirm" "$w/confirm-reader"
cargo run --locked --release --example loft_outline -- "$w/pilot" "$w/confirm" | cmp - results/pilot44/outline.csv
~~~

## Clause comparison replay, 26 December 2026 UTC

Replayed the three pilot lofts and 21 additional lofts through OCCT
using the archived PartUp 0.2.7 exports. The [check](compare.mjs)
matched the previous per-case comparison fields, including all 288
export hashes and paired measurements. The new comparison fields identify
one differing verdict, Q11 on lofts-smooth-7592ff5c22a72263. Both
readers still fail Q7. The [release index](../../../results/partup-0.2.7.csv)
reports that discrepancy from the original judge reports. The archived
JSON files remain unchanged.

After the replay commands above, compare both output directories.

~~~bash
node pilots/v027/confirm/compare.mjs "$w/reader" "$w/confirm-reader"
~~~
