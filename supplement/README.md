# The 3,150 additional Springcraft IDs

[coverage.tsv](coverage.tsv) joins all **5,217 original IDs** to files. Paths in frozen rows refer to [expanded.tar.gz](../results/expanded.tar.gz). Paths in supplementary rows refer to [programs.tar.gz](programs.tar.gz). The frozen archive has 5,452 files for 2,067 IDs. This supplement adds 5,482 files for 3,150 IDs. No IDs overlap. The separate shared 387 overlap the frozen collection. The first column is the upstream key. The last column lists one or more paths separated by commas.

File coverage is 5,217/5,217. This is not a conformance score. UpPart 0fb61a7 parsed all 5,482 additional files. Some operations fail at build time, some tests require refusal and some require measurement of the generated outputs. The upstream runner may also request additional probes, transforms, round trips or Boolean combinations. Use the live judge for those checks.

| Role in the supplement | IDs | Scope |
| --- | ---: | --- |
| operation | 2,475 | Construction, Boolean, edit or history requests, including 20 STEP exchanges |
| query-input | 299 | Source models with query parameters or assembly placements in index.json |
| rejection | 190 | Invalid requests, checked separately |
| reader | 185 | STEP dependencies and import or sewing commands, including 33 NIST files |
| validation | 1 | The reader may refuse or identify an invalid solid |
| **Total** | **3,150** | |

The directories identify the most specialized command used in each program. There are 851 basic, 914 point-edges, 924 direct, 2,606 precision and 187 exchange files. A case can span directories. 408 IDs use only basic translation, including 292 sets of query operands. Basic translation does not confer OBSERVED status. Point witnesses, directEdit, precisionSweep and readStep are experimental [UpPart extensions](https://github.com/pzfreo/uppart/blob/0fb61a7/docs/compatibility.md#experimental-modelling-commands). No programs in this supplement are added to the language evidence or the frozen score.

## Inspect and check

Run from the conformance root. Use a fresh directory for each generated output. The archive omits the external NIST dependencies. The first audit works offline.

```sh
(cd supplement && sha256sum -c SHA256SUMS)
mkdir /tmp/extra
tar -xzf supplement/programs.tar.gz -C /tmp/extra
python3 -B supplement/audit.py /tmp/extra /tmp/extra.tsv
diff -u supplement/coverage.tsv /tmp/extra.tsv
python3 -B supplement/test_inputs.py /tmp/extra
```

Use [Springcraft 3.1.1](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269) at the revision below. The public NIST test inputs are from the National Institute of Standards and Technology, MBE PMI Validation and Conformance Testing Project. See upstream/nist/NOTICE for the terms and sources. The upstream fetcher verifies the archive SHA-256. The restoration step also verifies each input digest.

```sh
git clone https://github.com/springcraft-ai/brep-conformance.git upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
python3 upstream/nist/fetch.py
python3 supplement/nist.py /tmp/extra
cargo build --release --locked --manifest-path ../uppart/Cargo.toml --bin uppart
compiler="$PWD/../uppart/target/release/uppart"
python3 supplement/check.py /tmp/extra /tmp/builds.csv --compiler "$compiler" --build-only
```

The file checker records export, failure, timeout or process error. Omit --build-only and supply --verifier target/release/partdown-measure to also read positive STEP exports. A missing STEP is never by itself evidence of correct refusal. There is no STEP solid for the empty set.

## Run the original judge

```sh
cargo build --locked --release --manifest-path original/Cargo.toml --features supplement
python3 -B supplement/judge.py /tmp/extra /tmp/extra-results --compiler "$compiler" --jobs 4
```

The optional adapter identifies itself as uppart-experimental. It takes only IDs from the inventory. The unmodified upstream runner issues requests to the worker, which builds fresh Partdown histories. These need not be byte-identical to the static programs. The worker never receives expected solids, scores or probes for construction. The judge checks the resulting geometry using contract 3.1.1 at 1e-7. It records each cohort in JSON, including failures, crashes, refusals, unsupported operations and permitted refusals. See outcomes.csv for individual results. The default adapter continues to use the earlier capability list.

Quiddity reads the exported STEP for mass, validity, classification and rays. The additional queries use SpringRep 2.6.1 on exported STEP. Sections explicitly repeat their first vertex as required by the protocol. Empty intersections and subtractions require an explicit empty-result diagnostic at the last operation. For an unscoped named combination the preceding history must also export. Only an ordinary diagnostic exit without an output may indicate invalid input or topology refusal. Crashes, missing outputs, timeouts and unrelated errors are never accepted as rejections. The protocol distinguishes invalid inputs and kernel failures. B18 accepts both kinds of refusal and excludes unsupported requests. The adapter uses no Open CASCADE.

## Regenerate

```sh
mkdir -p upstream/suite/examples
cp supplement/requests.rs upstream/suite/examples/
cargo run --release --locked --manifest-path upstream/Cargo.toml -p brep-conformance --example requests > /tmp/requests.jsonl
python3 -B supplement/generate.py /tmp/requests.jsonl /tmp/regenerated-extra
diff -qr /tmp/extra /tmp/regenerated-extra
```

The exporter uses seed 1, excludes answer solids from edits, carries STEP stimuli as supplied by the suite, and serializes query points without their expected responses. Source attribution and license for the Springcraft inputs are in [LICENSE-Springcraft](LICENSE-Springcraft). Use supplement/package.sh on a verified generated directory to rebuild the supplementary archive. The frozen inventory, expected answers, verifier and tolerances stay unchanged.

## Reports

[Individual outcomes](reports/outcomes.csv) distinguish completed cohorts from unscored IDs. The compressed JSON files in reports/ are the original runner output, including errors and timings. UpPart 0fb61a7 passed 190/190 rejection tests, 297/299 query cases, 20/20 exchange chains and 1/1 validation. The two failed clearance cases report ambiguous STEP classification on thin annular intersections. A completed cohort supersedes its exploratory run in full. No scores are inferred from file presence.

The NIST and engineering part cohorts each passed 33/33. The latter was rerun after preserving grouped tools following an edit. To verify the complete cohort membership, contract and published outcomes, run the following after extraction.

```sh
python3 -B supplement/report.py /tmp/extra supplement/reports /tmp/outcomes.csv
diff -u supplement/reports/outcomes.csv /tmp/outcomes.csv
```
