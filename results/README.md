# UpPart geometry results

[UpPart 85ce4ef](https://github.com/pzfreo/uppart/tree/85ce4ef50994bc92f1e9a5620a1ab2d2f37db845) passed **5,440 of 5,452 programs**. It exported all 5,393 positive inputs, passed 5,381 STEP checks and correctly rejected 59 invalid programs. **2,061 of 2,067 source IDs** passed every translated check. Inputs, tolerances, expected results and Quiddity 0.7.3 stayed fixed. All 5,408 previous passes held.

[Inputs](expanded.tar.gz) · [Full report](uppart.json.gz) · [Changes and remaining failures](changes.csv) · [Native and STEP comparison](comparison.csv) · [Checksums](SHA256SUMS) · [Previous run and cut migration](https://github.com/pzfreo/partdown-conformance/tree/a421c1ac21ebee286f43fa2ffb8866404eddb9e4/results)

## How can SpringRep pass when UpPart reports an empty result?

The native Springcraft judge can ask a kernel for the volume of an empty result. Our file test asks for a STEP solid with positive mass. A kernel can meet the first requirement without producing a file that meets the second.

We ran Springcraft 3.1.1 seed 1 with the SpringRep 2.6.1 adapter across the seven affected families. All 145 IDs passed at the strictest tier, including the 35 behind the previous 44 failures. Native operation volumes for **all 26** missing exports were zero. The [suite’s tolerance band](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L216-L226) extends to ten times 1e-7 mm. The [key test](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/hair.rs#L13-L36) explicitly permits either outcome for its first four shifts.

For example, a 4 mm wide key inserted 3 mm deep and shifted 1e-7 mm overlaps the pocket wall by 1.2e-6 mm³. SpringRep reported zero and passed. UpPart now preserves the thin solid and the live judge also passes that ID. The [working-scale retry](https://github.com/pzfreo/uppart/blob/85ce4ef50994bc92f1e9a5620a1ab2d2f37db845/docs/compatibility.md#very-thin-boolean-results) recovered 19 box differences, six pocket intersections and one rod intersection. Separating a tangent circle from its perimeter recovered another six programs. Other CAD readers may merge sub-tolerance features or reject non-manifold contacts.

## Remaining 12 programs

Seven programs disagree on point classification. The reader cannot measure four trimmed surfaces of revolution and one planar face touching an internal cavity. A separate Open Cascade diagnostic on these 12 files matched all 1,344 point samples and all five requested volumes. It flagged the cavity solid as invalid. These diagnostics do not change scores. The CSV records the native volume only for the 26 previously empty operations. Point-only programs have no expected mass.

The targeted **live** UpPart rerun of the 35 IDs recorded 30 strict passes, one refusal and four failures. The live judge can request additional operations, swapped operands and transformations. Several programs can share a single source verdict. The [full live results](../RESULTS.md) remain historical.

To reproduce the native comparison, use the [registered adapter](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/kernels.json#L94-L105) and run the following with the suite and adapter binaries on PATH. To repeat the targeted UpPart run, first [build the live adapter](../ORIGINAL.md) and put UpPart on PATH.

```sh
brep-conformance --adapter springrep-adapter --skip-nist --seed 1 --family key-in-pocket,rod-nodes,near-coincident-boxes,void-touching-skin,lemons-and-apples,random-chains,touching-curved-profiles --out native.json
tail -n +2 results/comparison.csv | cut -d, -f1 | sed 's/--.*//' | sort -u > affected.ids
target/release/partdown-original uppart affected.ids 2 live.json
```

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
