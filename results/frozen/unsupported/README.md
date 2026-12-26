# The 1,395 unsupported verdicts

These counts refer to the frozen 1ce74656 run. The [offline check](check.mjs)
joins its original judge results to the generated input inventory by ID.
It does not run the compiler or award marks.

* 540 requests have no standalone program.
* 841 have partial programs, often only the starting stock.
* Six inscribed cuts have complete programs. PartUp declined the final
  export at a non-manifold contact. See [#113](https://github.com/pzfreo/partup/issues/113).
* Eight oversized plate fillets have complete programs. A located modelling
  diagnostic fell through to the worker's unsupported fallback.

The first two groups need translation or evidence review. A missing
translation alone does not establish a Partdown restriction.

## Eight B18 diagnostics

[Archived messages](diagnostics.txt) preserve the input SHA-256 and
location after removing the temporary directory prefix. All eight hits
on the diagnostic in the full recording matched the checked-in edit
files exactly. The report also records the same diagnostic under B18.

Each plate supplies points on both horizontal edges of the same side.
The top and bottom rounds need r each along the wall. The thickness
is 6 mm, while r is 3.00002 or 3.0001 mm. The required depth exceeds
the available material. Springcraft [refusals](../../../upstream/doc/api.md#refusals)
accept failed or invalid on such a request.

The frozen worker returned failed for the unlocated kernel message but
unsupported when PartUp supplied the file, line and column. The proposed
worker change checks the exact message and verifies the location of the
final fillet binding. It never consults a case ID, expected result or
dimension to decide that message. The judge still determines whether
a failure earns any credit. No frozen score has been changed.

Run from the root with the pinned upstream checkout.

~~~bash
node results/frozen/unsupported/check.mjs
cargo test --locked --release --bin partup-springcraft
~~~

## Targeted judge results · 26 December 2026 UTC

The [eight selected IDs](b18.ids) all passed B18 by required refusal
in the [separate judge report](b18.json.gz). The worker at 45edcf050
includes the diagnostic correction in 6e95a943b. The frozen report
remains unchanged. Of its 1,395 unsupported IDs, eight have new passes,
six have a tracked PartUp export issue and 1,381 await a translation
or evidence decision. No other case was selected for this run.

The compiler and upstream commit are pinned in [run.sh](../run.sh).
The eight final program hashes from the new recording matched the original
[diagnostic list](diagnostics.txt). The offline check below verifies the
judge configuration, original operands and feature, clause and verdict
for each selected ID. No STEP is expected for an invalid edit.

To reproduce just this selection from the repository root with the pinned
executable and a fresh output directory, use the following commands.

~~~bash
set -eu
d=results/frozen/unsupported
test "$(git -C upstream rev-parse HEAD)" = a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
echo "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba  $PARTUP" | sha256sum -c -
cargo build --release --locked --bins
target/release/partdown-corpus run "$d/b18.ids" target/b18-followup \
  --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
node "$d/check.mjs" target/b18-followup/report.json
~~~

Omit the path after check.mjs to check the archived report offline.

## Current follow-up by ID

Generate the register from the repository root, offline.

~~~bash
node results/frozen/unsupported/progress.mjs --csv > /tmp/frozen-gaps.csv
awk -F, '$5=="pending evidence" {print $7}' /tmp/frozen-gaps.csv | sort | uniq -c | sort -rn
awk -F, '$5=="miss" && $7~/PartUp #178/ {print $1}' /tmp/frozen-gaps.csv
~~~

Each original unsupported ID occurs once. The follow-up column records
the separate result or translation state. The final column names the first
open requirement or a diagnostic lead. A reduced case on a PartUp issue
does not establish the cause of every related miss. For example, the
[three #178 misses](../../../pilots/fix167/README.md) remained unchanged
when #167 fixed two isolated controls.

| Disposition | IDs | Interpretation |
|---|---:|---|
| pass | 115 | Verified follow-up on current source |
| miss | 33 | Six #113 contacts and 27 [spline misses](../../../pilots/fix160/README.md), including two reader faults |
| changed source | 2 | Earlier pass, source changed since, no rerun |
| provisional | 33 | [Drill batches](../../../pilots/batch-drill/README.md) excluded from standard passes |
| hold | 43 | 37 moved shells and six IDs overlapping the evidence hold |
| pending evidence | 1,169 | Remaining incomplete translations. No conclusion about language impossibility |

The last three rows partition the 1,245 incomplete standard translations.
The register uses the original B25 matrices to distinguish five reflections
from eight scaled placements. A proper rigid placement has determinant
+1. It also joins the separate audits of [slabs](../../../evidence/discovery/dec26/slabs/README.md),
[sweep paths](../../../evidence/discovery/dec26/sweeps/README.md),
[profiles](../../../evidence/profile-audit/README.md), [invalid boundaries](../../../evidence/discovery/dec26/arcs/README.md)
and [draft walls](../../../pilots/v3/draft-closure/README.md).
The only Partdown 3 references here are draft controls and held shell diagnostics.

## Which pending cases have tested inputs?

Run the following offline from the repository root. The second command
requires the current CSV from the first.

~~~bash
node results/frozen/unsupported/progress.mjs --csv > /tmp/frozen-gaps.csv
node results/frozen/unsupported/stocks.mjs /tmp/frozen-gaps.csv
~~~

Among 1,169 pending evidence cases, **994 have one partial program**
with a matching source hash and recorded STEP export. Build records
span multiple PartUp versions. These are input checks only. The first
untranslated operation remains open in each case.

| Starting input | Cases | Records |
|---|---:|---|
| Fillet or chamfer | 348 | [286 bases](../../../pilots/finish-stock/README.md), [39 junctions](../../../pilots/junction-stock/README.md), [23 spline stocks](../../../pilots/fix160/references/README.md) |
| Offset or draft | 287 | [40 cylinder stocks](../../../pilots/cylinders/stock/README.md), 247 pending from [250 other stocks](../../../pilots/offset/stocks/README.md) |
| Face deletion, move or thickening | 170 | [Face selections](../../../pilots/face-stock/README.md) |
| Second operand only | 130 | [Companions](../../../pilots/companions/README.md) |
| Matrix edit | 59 | [46 matrices](../../../pilots/matrix-stock/README.md) and [13 failed placements](../../pilot86/README.md#standalone-rigid-motions) |

The **175 without programs** include 88 missing slabs, 28 loose STEP
sewing inputs, 19 direct invalid primitives, 12 rational conics, 11
controlled sweep paths, ten raw boundary lists, three multi-turn arcs,
two periodic quintics and two Gn curves. Counts are by first missing
operation, so adding one construct may expose a subsequent edit.
For example, the 28 [sewing inputs](../../../pilots/sewing/README.md)
already contain opaque fixtures and the original tolerances. An external
STEP healing command would bypass the requested Partdown operation.
