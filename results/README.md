# UpPart geometry results

[UpPart 5c98060](https://github.com/pzfreo/uppart/tree/5c9806059b7855b6db8dfd73a29e10e717c68f52) passed **5,408 of 5,452 programs**. It passed every translated check for **2,032 of 2,067** Springcraft IDs represented here. One ID may produce several programs. The separate [full live judge results](../RESULTS.md) are historical.

[Rebuilt inputs](expanded.tar.gz) · [Full report](uppart.json.gz) · [Remaining failures](changes.csv) · [Checksums](SHA256SUMS) · [Previous run](https://github.com/pzfreo/partdown-conformance/tree/3092c8d1e859a0e59410f9befba909484be5f34e/results)

| Compiler and inputs | STEP checks passed | Expected rejections passed | Total passed |
|---|---:|---:|---:|
| 798bbee on original inputs | 5,349 | 59 | 5,408 |
| 5c98060 on original inputs | 4,112 | 59 | 4,171 |
| 5c98060 on rebuilt inputs | 5,349 | 59 | 5,408 |

## Why the inputs changed

[Public designs](https://github.com/pzfreo/uppart/blob/5c9806059b7855b6db8dfd73a29e10e717c68f52/docs/cut-from.md) established the direction of ordinary depth cuts. The generator needs a tool between local heights 0 and h. Starting at 0 and cutting inward reaches −h. The generator now emits `from:-h,depth:h` so the tool starts at +h and ends on the sketch. Intersections using `outside:true` retain their separate assumed convention. The benchmark cannot establish language semantics.

We reproduced the [v1 inputs](../benchmark/v1/README.md) byte for byte before changing the generator. Only 6,490 ordinary cut offsets in 1,733 programs changed. The other 3,719 programs, coverage table and manifest with expected answers and tolerances are byte-identical. Both new runs used the same Quiddity 0.7.3 reader. Every status and recorded actual measurement on rebuilt inputs matches the previous run. Diagnostic text differs in 91 entries.

All 44 outstanding cases remain in the score. There are 26 empty Boolean results at tiny scales, six unsupported tangent profiles, seven point discrepancies and five mass-property read failures. [Earlier reader diagnostics](../benchmark/v1/occt.csv) and [earlier recovery checks](recovered-occt.csv) are historical. No second reader overrides the score.

The separate 387-program intersection set passed 386 checks. Live smoke tests passed both IDs and all 108 B45 checks across 54 edge histories. The judge caught a deliberately incorrect subtraction in place of an intersection.

## Reproduce the comparison

Put the selected UpPart binary on PATH and use a fresh output directory. The [manual workflow](https://github.com/pzfreo/partdown-conformance/actions/workflows/uppart.yml) also runs this comparison and flags any lost pass.

```sh
(cd results && sha256sum -c SHA256SUMS)
tar -xzf results/expanded.tar.gz
gzip -dc results/uppart.json.gz > previous.json
cargo build --release --locked
python3 tools/check_partdown_cases.py expanded steps --build --compiler uppart --verifier target/release/partdown-measure --jobs 4 --report results.json
python3 tools/track_results.py expanded/manifest.json previous.json results.json changes.csv
```

The evaluator exits 1 after writing a report if any program fails. Continue with the comparison after that expected exit. To reproduce the published changes.csv use the previous run’s report as previous.json and this run’s report as results.json. To repeat the unchanged-input run substitute the v1 kit’s expanded directory and use a fresh STEP directory. For [other producers](../SHARED.md), use the same rebuilt files and score the 5,393 positive programs separately from the 59 rejection tests.
