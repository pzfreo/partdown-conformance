# Springcraft review of batch operations

**Review question.** Does one additive Partdown 2 repeat over the
supplied translations qualify as the pattern operation for B28 when
the comparison arm uses separate binary unions? The current ledger
counts 21 passes under that interpretation. Confirm before publication.

Springcraft 3.1.1 [defines a pattern as a union of translated copies](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#union_all)
and [requires one call for the operation](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/contract.md#what-an-adapter-may-do).
The [judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3998-L4091) checks the batch
result against the closed form, then compares volume with a second,
sequential evaluation. These checks exercise different paths.

* Six [box patterns](../pilots/v027/translated/README.md) and 15
  [cylinder patterns](../pilots/v027/tube-repeat/README.md) contain
  490 operands in total, 3 to 120 per request. In a representative
  cylinder case the [batch program](../suite/cases/patterns-1428821e314c8245/all.part)
  uses one repeat for 24 placements. The [comparison program](../suite/cases/patterns-1428821e314c8245/each.part)
  uses 23 binary unions. Both paths run through the ordinary CLI.
  All 21 passed B1 and both B28 checks on PartUp 0.2.7 and Quiddity 0.7.3.
* The 33 [batch differences](../evidence/discovery/syntax-audit/batch-inputs.csv)
  contain 2,919 cylinder tools, 9 to 400 per target. For example,
  [dense-holes-0334f53557e905e8](../suite/cases/dense-holes-0334f53557e905e8/index.json)
  needs one operation on 100 tools. The [API](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#difference_all)
  specifies equality of results with sequential cuts. Repeating those
  cuts on both arms would lose the independent batch check. A union
  followed by a binary difference would compose two operations.
  The [additional public repeats](../evidence/discovery/dec26/turntable.md)
  operate on profiles. All 33 remain B with no compiler verdict.

Recheck source hashes, judge marks, operation counts and tool dimensions
offline from the repository root. The final two commands report request
count, operand count, minimum and maximum batch size.

~~~bash
set -euo pipefail
node pilots/v027/translated/check.mjs
node pilots/v027/tube-repeat/check.mjs
cargo run -q --locked --release --example batch_inputs | cmp - evidence/discovery/syntax-audit/batch-inputs.csv
stats() {
  awk -F, -v col="$1" 'FNR>1 { n++; total+=$col; if(n==1||$col<lo)lo=$col; if($col>hi)hi=$col } END {print n,total,lo,hi}' "${@:2}"
}
stats 2 pilots/v027/{translated,tube-repeat}/calls.csv
stats 4 evidence/discovery/syntax-audit/batch-inputs.csv
~~~
