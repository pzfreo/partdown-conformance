# Testing nested Booleans and positional edges

[Case-by-case verdicts](edge-results.csv) · [How to run](ORIGINAL.md) · [Shared results](RESULTS.md)

We selected the 965 IDs that previously stopped at edge selection (809) or a compound right operand (156). Selection used the [previous index](https://github.com/pzfreo/partdown-conformance/blob/b96dd868dfb5d32550a74d2a454a70334871a300/springcraft.csv) before the new runs. No ID was removed.

| Observed result | IDs |
|---|---:|
| Passed with named Boolean operands alone | 124 |
| Additional passes with the UpPart extension enabled | 823 |
| Failed point classification with the extension enabled | 18 |
| Total | 965 |

**947 IDs passed at the strictest tier across two runs.** The first run with [UpPart 67b7b37](https://github.com/pzfreo/uppart/tree/67b7b374c783b1c1406b3c257112bf198a5f4da4) and [adapter 1ba7135](https://github.com/pzfreo/partdown-conformance/tree/1ba7135850a3d12fa691fd18cead28aa43c80aeb) produced 918 passes, 15 failures, 29 unsupported cases and three refusals.

We reran [all 32 unsupported or refused cases](original/edge-followup.ids) with [UpPart ee21417](https://github.com/pzfreo/uppart/tree/ee2141775528b86539a5d4f0cff24435e57bbf7a) and the updated adapter. We retained every earlier failure. Twenty shells after fillets, six engineering parts with operations after blends and three repeated edge selections passed. Three shells around inside corners reached the checks and failed. The CSV records both observations. The figures combine two stages. A single run on the final revision has yet to be recorded.

All 156 compound-operand cases passed with the extension enabled. Of these, 32 also needed edge selection. The other 124 are already included in the 1,524 strict passes of the shared run. Adding 947 to that score would double count those IDs. ShapeKit was not used.

## What changed

- For A − (B − C), the adapter builds B − C as a named operand and preserves the subtraction order. UpPart compiles the explicit operations into STEP.
- When existing selectors are insufficient, the extension run can request `fillet(edges(at:[[x,y,z]]),radius)` or the corresponding chamfer. UpPart resolves every point against the trimmed edges on the current body. Ambiguous and missing picks fail. Several witnesses on one edge select it once.
- A shell after a blend can reference a surviving cap of the original feature. A subsequent Boolean can use a named blend result.

All 18 remaining failures contain an ambiguous point classification in Quiddity. They affect 34 B15 checks and one Q10 check. A missing classification does not establish which component caused the ambiguity. No alternate reader result was substituted.

## What remains unsupported in the shared run

The 2,672 unsupported verdicts include 1,430 cases where no operation was recorded, 841 edge selection gaps, 227 unmapped profile segments, 123 blend-size gaps, 29 transforms and 22 other primitives. These are first obstacles. They do not show that a compiler rejected 2,672 source files. The optional trial deliberately uses the UpPart extension on the edge cases. It does not change what can be asked of another producer.
