# Springcraft publication review

**Internal working figures.** The [case ledger](cases.csv) combines selected
runs on [several builds](releases.md). It cannot establish the score of
one PartUp release. The original judge accepted 3,786 of 5,217 requests
(72.57%). This includes 144 required refusals and five permitted refusals.
The other 3,637 passes carry Springcraft's 1e-7 result label. The checks
depend on the request. For example, NIST STEP cases test import and
validity, without comparing mass against another exporter's figures.

The columns after “All IDs” describe subsets of that same ledger.
Do not add them to the total. The 0.2.7 column includes only final
targeted retests and excludes the initial diagnostic regressions.
The [16 point-contact passes](../pilots/v027/point-contact/README.md) and [six box unions](../pilots/v027/translated/README.md) are in the main ledger on 0.2.7. They are separate from the 220 confirmation retests.
Partdown 3 probes have separate records and contribute no judge passes.
See the [positive controls](../pilots/v027/positive/README.md), [invalid dimensions](../pilots/v027/invalid/README.md), [curved profiles, shells and STEP fixtures](../pilots/v027/curved-refusals/README.md), [fillet limits](../pilots/v027/fillet-limits/README.md), [edge limits](../pilots/v027/limits/README.md), [other required refusals](../pilots/v027/rejections/README.md) and [compiler issue retests](../pilots/v027/confirm/README.md).

<!-- accounting -->
| Recorded result | All IDs | Priority overlap | 0.2.7 retest |
|---|---:|---:|---:|
| Pass at 1e-7 | 3637 | 15 | 44 |
| Required refusal passed | 144 | 0 | 136 |
| Permitted refusal passed | 5 | 0 | 5 |
| PartUp issue | 35 | 0 | 35 |
| Open evidence question (B) | 1396 | 6 | 0 |
| Total | 5217 | 21 | 220 |
<!-- end accounting -->

All 149 refusal passes have 0.2.7 evidence. The 136 required and five
permitted retests above are joined by eight required point-contact
refusals already recorded on that build. These checks cover refusal
handling only. They do not establish a single-build benchmark score.

## Which cases have evidence on 0.2.7?

The [release index](partup-0.2.7.csv) contains 242 distinct IDs, comprising
220 confirmed retests and 22 first recorded on that build. This selection
has 207 passes, including the 149 refusals above, and all 35 PartUp cases.
The other 3,579 passes rely on earlier builds. The 1,396 open language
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

All three issues were open when checked on 26 December 2026 UTC.
For [lofts-smooth-7592ff5c22a72263](../pilots/v027/confirm/README.md),
both readers failed Q7 but only Quiddity failed Q11. The shared headline
reason misses this difference. The release index compares checks by
clause and occurrence, including grade and verdict. OCCT remains a
second opinion. No mark was changed on the strength of that comparison.

## Outstanding reviews

* The [priority overlap register](../evidence/holds/lead-overlap.csv)
  identifies 21 IDs that appeared on an earlier research list. An ID
  match alone does not establish dependence. Preserve the 15 passing
  and six unresolved marks. The [evidence hold](../evidence/holds/RAVEN.md)
  applies pending Paul’s decision. An unexposed reviewer must independently
  establish provenance before citing that prioritisation or relying on the
  affected rationale. No other row gains publication clearance by exclusion.
* The [separate Partdown 3 placement hold](../HANDOVER.md#measurement-audit-and-separate-placement-hold-26-december-2026-utc)
  remains active. Keep fallback builds separate from judge outcomes.
* The [open evidence questions](evidence-gaps.md) require further evidence.
  None of the 1,396 B labels establishes a language prohibition. The
  [compiler issue retests](../pilots/v027/confirm/README.md) cover all 35
  existing PartUp cases. Preserve the recorded reader disagreement.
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
