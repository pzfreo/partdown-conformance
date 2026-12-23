# UpPart geometry results

[Current compiler](https://github.com/pzfreo/uppart/tree/798bbeef5cd384e81a19dcfa2c3d38d961540f5e) · [Previous run](../benchmark/v1/README.md) · [Current report](uppart.json.gz) · [Changes and remaining failures](changes.csv) · [Open Cascade checks](recovered-occt.csv)

We reran all 5,452 programs from the earlier snapshot. The inputs, expected answers, tolerances and STEP reader stayed the same. All 5,383 previously passing programs still passed. Of 2,067 original Springcraft IDs represented, 2,032 now pass every translated program. A translated program covers only the operations described in its Partdown file.

| Result | ee21417 | 798bbee |
|---|---:|---:|
| Positive STEP checks passed | 5,324 | 5,349 |
| Expected rejections | 59 | 59 |
| Total passed | 5,383 | 5,408 |
| Empty result | 31 | 26 |
| Failed fillets | 12 | 0 |
| Unsupported profiles | 14 | 6 |
| Point discrepancies | 7 | 7 |
| Unable to read mass properties | 5 | 5 |

## Why 25 more programs pass

- Five chains can now add new material after an intermediate cut or intersection leaves an empty body. The compiler still evaluates later tools and rejects empty final results.
- Twelve pairs of equal rounds can consume a small bevel. The new tangent arc must fit inside the original convex profile.
- Eight outlines split into two convex islands meeting at a vertex. The STEP files contain two solids sharing a line of contact. Their topology can differ from a kernel that represents this as one non-manifold solid.

A second reader, Open Cascade via cadquery-ocp 7.8.1.1.post1, found all 25 exports valid. It matched volume and area for the 20 profile cases and all 864 sampled points for the five chains. Four chains have 192 probes and one has 96. These are the actual probe counts, correcting the earlier description of 192 for every chain. Finite samples cannot prove the full boundary is correct.

## Remaining 44

Twenty-six Booleans return empty results at tiny scales. Six profiles have a circular hole tangent to an outside edge. The seven point discrepancies and five mass failures are still counted. [Earlier diagnostics](../benchmark/v1/occt.csv) indicated reader disagreement on 11 files and one invalid tangent cavity. The reader does not get a second try for scoring.

## Running the next comparison

Use the [manual workflow](https://github.com/pzfreo/partdown-conformance/actions/workflows/uppart.yml) with an UpPart revision. It records the resolved compiler commit and runs the kit’s reader on the same inputs, then compares the result to this report. Any previously passing program that stops passing fails the comparison, even when the aggregate score improves. The workflow publishes per-program results as artifacts. New or changed benchmark inputs need a separate baseline.

For a local run, extract the [kit](../benchmark/v1/partdown-benchmark-v1.zip) to kit/ and follow START-HERE.md to generate a fresh results.json with your chosen compiler. From the repository root run the following commands.

```sh
gzip -dc results/uppart.json.gz > previous.json
python3 tools/track_results.py kit/expanded/manifest.json previous.json kit/results.json changes.csv
```

To reproduce the published changes.csv use kit/shared/uppart-expanded.json as the previous report and the decompressed current report as the new one. To compare another producer, use the decompressed report as the baseline in the kit’s compare_exports.py command. Compare positive exports out of 5,393 and treat the 59 rejection cases separately.
