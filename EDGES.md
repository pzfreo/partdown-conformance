# Testing nested Booleans and positional edges

[Case-by-case verdicts](edge-results.csv) · [How to run](ORIGINAL.md) · [Shared results](RESULTS.md)

We selected the 965 IDs that previously stopped at edge selection (809) or a compound right operand (156). Selection used the [previous index](https://github.com/pzfreo/partdown-conformance/blob/b96dd868dfb5d32550a74d2a454a70334871a300/springcraft.csv) before the new runs. No ID was removed.

| Observed result | IDs |
|---|---:|
| Passed with named Boolean operands alone | 124 |
| Additional passes with the PartUp extension enabled | 823 |
| Failed point classification with the extension enabled | 18 |
| Total | 965 |

**A fresh 965-case run on PartUp ee21417 and adapter e5a8d90 confirmed all 947 strict passes and the same 18 failures.** The first run with [PartUp 67b7b37](https://github.com/pzfreo/partup/tree/67b7b374c783b1c1406b3c257112bf198a5f4da4) and [adapter 1ba7135](https://github.com/pzfreo/partdown-conformance/tree/1ba7135850a3d12fa691fd18cead28aa43c80aeb) produced 918 passes, 15 failures, 29 unsupported cases and three refusals.

We reran [all 32 unsupported or refused cases](original/edge-followup.ids) with [PartUp ee21417](https://github.com/pzfreo/partup/tree/ee2141775528b86539a5d4f0cff24435e57bbf7a) and the updated adapter. We retained every earlier failure. Twenty shells after fillets, six engineering parts with operations after blends and three repeated edge selections passed. Three shells around inside corners reached the checks and failed. The CSV records both observations. The later full rerun reproduced the combined verdicts.

All 156 compound-operand cases passed with the extension enabled. Of these, 32 also needed edge selection. The other 124 are already included in the 1,524 strict passes of the shared run. Adding 947 to that score would double count those IDs. ShapeKit was not used.

## What changed

- For A − (B − C), the adapter builds B − C as a named operand and preserves the subtraction order. PartUp compiles the explicit operations into STEP.
- When existing selectors are insufficient, the extension run can request `fillet(edges(at:[[x,y,z]]),radius)` or the corresponding chamfer. PartUp resolves every point against the trimmed edges on the current body. Ambiguous and missing picks fail. Several witnesses on one edge select it once.
- A shell after a blend can reference a surviving cap of the original feature. A subsequent Boolean can use a named blend result.

All 18 remaining failures contain an ambiguous point classification in Quiddity. They affect 34 B15 checks and one Q10 check. A missing classification does not establish which component caused the ambiguity. No alternate reader result was substituted.

## What remains unsupported in the shared run

The 2,672 unsupported verdicts include 1,430 cases where no operation was recorded, 841 edge selection gaps, 227 unmapped profile segments, 123 blend-size gaps, 29 transforms and 22 other primitives. These are first obstacles. They do not show that a compiler rejected 2,672 source files. The optional trial deliberately uses the PartUp extension on the edge cases. It does not change what can be asked of another producer.

## Checking the same points with a second reader

[Springcraft’s side-by-side verdicts](original/point-comparison.csv) show 16 strict passes when Open Cascade answered the point queries. Two fillets with a corner radius equal to the round still failed. Near the blend, 3 and 4 of 4,096 samples disagreed, respectively, with one disagreement allowed. The cause remains unresolved. The primary run remains at 947 passes. Q11 on one case was unavailable in both runs.

The [18 cases](original/edge-ambiguous.ids) were selected before running Open Cascade. Springcraft supplies the shapes, samples, expected answers, tolerances and verdicts in both runs. PartUp builds the STEP files. In the diagnostic run, Open Cascade reads the exported file for every point classification, including points where the original reader could answer. Quiddity still measures the other properties. The adapter never chooses between answers. An unknown classification still fails.

The standard runner requires no Python CAD library. For the optional diagnostic, build as in [ORIGINAL.md](ORIGINAL.md) and use Python 3.12 in an isolated environment with PartUp on PATH. Run from the repository root. Replace `edge-run` with the directory from the 965-case run.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install cadquery-ocp==7.8.1.1.post1
python3 tools/test_occt_points.py partup
RUST_MIN_STACK=33554432 PARTUP_POINT_EDGES=1 PARTDOWN_OCCT_POINTS=1 \
  target/release/partdown-original partup original/edge-ambiguous.ids 3 points.json
python3 tools/compare_points.py edge-run/extended.json points.json > comparison-points.csv
```

The two reports carry different adapter names so the standard results script rejects a diagnostic run. The comparison checks the inventories, versions, case inputs and clause counts before displaying Springcraft’s verdicts side by side. The diagnostic only supports a single solid for point queries.
