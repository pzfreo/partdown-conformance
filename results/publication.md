# Historical mixed-build publication review

See the [frozen sweep](frozen/README.md) for the current result.

**Internal working figures.** The [case ledger](cases.csv) combines selected
runs on [several builds](releases.md). It cannot establish the score of
one PartUp release. The original judge accepted 3,803 of 5,217 requests
(72.90%). This includes 144 required refusals and five permitted refusals.
The other 3,654 passes carry Springcraft's 1e-7 result label. The checks
depend on the request. For example, NIST STEP cases test import and
validity, without comparing mass against another exporter's figures.

The columns after “All IDs” describe subsets of that same ledger.
Do not add them to the total. The 0.2.7 column includes only final
targeted retests and excludes the initial diagnostic regressions.
The rows use the latest ledger verdict. Two of the 46 measured passes
in that column were unsupported on the tag and passed on [main 1ce74656](../pilots/main1ce7/README.md).
The [16 point-contact passes](../pilots/v027/point-contact/README.md), [15 cylinder rings](../pilots/v027/tube-repeat/README.md) and [six box unions](../pilots/v027/translated/README.md) are in the main ledger on 0.2.7. They are separate from the 220 confirmation retests.
Partdown 3 probes have separate records and contribute no judge passes.
See the [positive controls](../pilots/v027/positive/README.md), [invalid dimensions](../pilots/v027/invalid/README.md), [curved profiles, shells and STEP fixtures](../pilots/v027/curved-refusals/README.md), [fillet limits](../pilots/v027/fillet-limits/README.md), [edge limits](../pilots/v027/limits/README.md), [other required refusals](../pilots/v027/rejections/README.md) and [compiler issue retests](../pilots/v027/confirm/README.md).

<!-- accounting -->
| Recorded result | All IDs | Priority overlap | 0.2.7 retest |
|---|---:|---:|---:|
| Pass at 1e-7 | 3654 | 15 | 46 |
| Required refusal passed | 144 | 0 | 136 |
| Permitted refusal passed | 5 | 0 | 5 |
| PartUp issue | 33 | 0 | 33 |
| Open evidence question (B) | 1381 | 6 | 0 |
| Total | 5217 | 21 | 220 |
<!-- end accounting -->

All 149 refusal passes have 0.2.7 evidence. The 136 required and five
permitted retests above are joined by eight required point-contact
refusals already recorded on that build. These checks cover refusal
handling only. They do not establish a single-build benchmark score.

## Which cases have evidence on 0.2.7?

The [release index](partup-0.2.7.csv) contains 257 distinct IDs, comprising
220 confirmed retests and 37 first recorded on that build. This selection
has 222 passes, including the 149 refusals above, and all 35 PartUp cases.
Of the other passes, 3,573 rely on earlier builds and eight on 1ce74656. The 1,381 open language
questions remain outside this selection. These counts describe the
available records. The selection deliberately includes every confirmed
compiler issue and is unsuitable for estimating a release pass rate.

Paths in the release index start at the repository root. Search the
linked report by ID. The Quiddity and OCCT result fields retain the
Springcraft result labels. Empty failed-clause lists alone do not imply
success. For example, a build may stop before a measurement. The index
points to the original judge record as well as the release report.

| PartUp issue | IDs | Evidence on 0.2.7 |
|---|---:|---|
| [#113](https://github.com/pzfreo/partup/issues/113) | 9 | Six inscribed cuts were unsupported and three [line-contact unions](https://github.com/pzfreo/partup/issues/113#issuecomment-8087244416) were refused. No final STEP for OCCT. |
| [#114](https://github.com/pzfreo/partup/issues/114) | 24 | Both readers failed Q7 on every loft. The 0.2.7 records add a passing B17 STEP round trip to each earlier ledger record. |
| [#135](https://github.com/pzfreo/partup/issues/135) | 2 | PartUp declined the third fillet on each crowned bar. No final STEP for OCCT. |

On 26 December 2026 UTC #135 closed. All eight crowned bars passed on
[main 1ce74656](../pilots/main1ce7/README.md). The tagged release still
has the two original unsupported results. Issues #113 and #114 remain open.
For [lofts-smooth-7592ff5c22a72263](../pilots/v027/confirm/README.md),
both readers failed Q7 but only Quiddity failed Q11. The shared headline
reason misses this difference. The release index compares checks by
clause and occurrence, including grade and verdict. OCCT remains a
second opinion. No mark was changed on the strength of that comparison.

## Outstanding reviews

* Confirm the [B28 pattern interpretation](batch-review.md) for 21 passes.
  Keep the separate 33 multi-tool differences open.

* The [priority overlap register](../evidence/holds/lead-overlap.csv)
  identifies 21 IDs that appeared on an earlier research list. An ID
  match alone does not establish dependence. Preserve the 15 passing
  and six unresolved marks. The [evidence hold](../evidence/holds/RAVEN.md)
  applies pending Paul’s decision. An unexposed reviewer must independently
  establish provenance before citing that prioritisation or relying on the
  affected rationale. No other row gains publication clearance by exclusion.
* [Partdown 3 probes](../pilots/v3/README.md#latest-per-case-evidence)
  overlap 32 unresolved IDs. Fourteen canonical shells have measurements.
  Eighteen proposed face selections failed to build. None changes the score.
* The [separate Partdown 3 placement hold](../HANDOVER.md#measurement-audit-and-separate-placement-hold-26-december-2026-utc)
  remains active. Keep fallback builds separate from judge outcomes.
* The [open evidence questions](evidence-gaps.md) require further evidence.
  None of the 1,381 B labels establishes a language prohibition. The
  [compiler issue retests](../pilots/v027/confirm/README.md) cover the 35
  original PartUp cases, of which 33 remain open. Preserve the recorded reader disagreement.
* Agree the benchmark category and use of external STEP measurements with
  Springcraft before making an official comparison. A single-release score
  would require a separately authorised run with a pinned CLI and reader.

## Offline reproduction

The [accounting program](../examples/publication.rs) joins the case index
to the original judge records. It uses the overlap register only as a set
of IDs for administrative review. It neither runs cases nor selects them
for testing. It verifies each retest against its original inputs and mark.
Run from the repository root.

~~~bash
set -euo pipefail
cargo run --quiet --locked --release --example publication -- --cases | cmp - results/partup-0.2.7.csv
cargo run --quiet --locked --release --example publication | cmp - <(sed -n '/^<!-- accounting -->$/,/^<!-- end accounting -->$/p' results/publication.md | sed '1d;$d')
~~~
