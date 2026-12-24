# Experimental UpPart syntax

These trials explore proposals for feedback to Anthropic. Keep them separate from [examples using observed Partdown syntax](../examples). The [four small examples](examples) are copies from the trial archive and require an UpPart build with `--features experimental`. The STEP file belongs beside its reader example. The independent adapter retains its own Cargo feature named `supplement`.

| Proposal | Modelling need |
| --- | --- |
| `edges(at:…)` | Select an edge on the current solid by a point after earlier edits |
| `directEdit` | Apply an offset or transformation to an existing solid |
| `precisionSweep` | Specify exact profile geometry and a path, such as a spring |
| `readStep` | Import or sew a local STEP file |

The archive keeps the 851 basic controls with their experimental groups. No case here is promoted to the main examples by passing a geometry check.

## The 3,150 additional Springcraft IDs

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
(cd experimental && sha256sum -c SHA256SUMS)
mkdir /tmp/extra
tar -xzf experimental/programs.tar.gz -C /tmp/extra
python3 -B experimental/audit.py /tmp/extra /tmp/extra.tsv
diff -u experimental/coverage.tsv /tmp/extra.tsv
python3 -B experimental/test_inputs.py /tmp/extra
```

Use [Springcraft 3.1.1](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269) at the revision below. The public NIST test inputs are from the National Institute of Standards and Technology, MBE PMI Validation and Conformance Testing Project. See upstream/nist/NOTICE for the terms and sources. The upstream fetcher verifies the archive SHA-256. The restoration step also verifies each input digest.

```sh
git clone https://github.com/springcraft-ai/brep-conformance.git upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
python3 upstream/nist/fetch.py
python3 experimental/nist.py /tmp/extra
cargo build --release --locked --manifest-path ../uppart/Cargo.toml --features experimental --bin uppart
compiler="$PWD/../uppart/target/release/uppart"
python3 experimental/check.py /tmp/extra /tmp/builds.csv --compiler "$compiler" --build-only --timeout 600
```

The file checker records export, failure, timeout or process error. Omit --build-only and supply --verifier target/release/partdown-measure to also read positive STEP exports. A missing STEP is never by itself evidence of correct refusal. There is no STEP solid for the empty set.

## Run the original judge

```sh
cargo build --locked --release --manifest-path original/Cargo.toml --features supplement
python3 -B experimental/judge.py /tmp/extra /tmp/extra-results --compiler "$compiler" --jobs 4
```

The optional adapter identifies itself as uppart-experimental. It takes only IDs from the inventory. The unmodified upstream runner issues requests to the worker, which builds fresh Partdown histories. These need not be byte-identical to the static programs. The worker never receives expected solids, scores or probes for construction. The judge checks the resulting geometry using contract 3.1.1 at 1e-7. It records each cohort in JSON, including failures, crashes, refusals, unsupported operations and permitted refusals. See outcomes.csv for individual results. The default adapter continues to use the earlier capability list.

Quiddity reads the exported STEP for mass, validity, classification and rays. The additional queries use SpringRep 2.6.1 on exported STEP. Sections explicitly repeat their first vertex as required by the protocol. Empty intersections and subtractions require an explicit empty-result diagnostic at the last operation. For an unscoped named combination the preceding history must also export. Only an ordinary diagnostic exit without an output may indicate invalid input or topology refusal. Crashes, missing outputs, timeouts and unrelated errors are never accepted as rejections. The protocol distinguishes invalid inputs and kernel failures. B18 accepts both kinds of refusal and excludes unsupported requests. The adapter uses no Open CASCADE.

## Regenerate

```sh
mkdir -p upstream/suite/examples
cp experimental/requests.rs upstream/suite/examples/
cargo run --release --locked --manifest-path upstream/Cargo.toml -p brep-conformance --example requests > /tmp/requests.jsonl
python3 -B experimental/generate.py /tmp/requests.jsonl /tmp/regenerated-extra
diff -qr /tmp/extra /tmp/regenerated-extra
```

The exporter uses seed 1, excludes answer solids from edits, carries STEP stimuli as supplied by the suite, and serializes query points without their expected responses. Source attribution and license for the Springcraft inputs are in [LICENSE-Springcraft](LICENSE-Springcraft). Use experimental/package.sh on a verified generated directory to rebuild the supplementary archive. The frozen inventory, expected answers, verifier and tolerances stay unchanged.

## Reports

The original Springcraft judge passed **3,078 of 3,150 additional IDs (97.71%)** using native UpPart 0fb61a7 and the experimental adapter. It recorded 68 failures and 4 refusals from compiler timeouts. Of the failures, 39 report ambiguous STEP points. No requests were unsupported and none crashed. The passes include 2,883 at 1e-7, 190 required rejections and 5 permitted refusals.

[All outcomes](reports/outcomes.csv) and [remaining issues](reports/issues.csv) come from the original runner JSON files in reports/. Each completed cohort replaces its exploratory run in full. The 2,067 frozen IDs have a separate program score. A combined live pass rate would require judging them again with this adapter.

| Live cohort | Passed | Total |
| --- | ---: | ---: |
| booleans | 23 | 34 |
| chamfers | 330 | 345 |
| constructions | 311 | 316 |
| fillets | 1,095 | 1,115 |
| modify | 594 | 612 |
| nist | 33 | 33 |
| parts | 33 | 33 |
| query-input | 297 | 299 |
| reader | 151 | 152 |
| rejection | 190 | 190 |
| step | 20 | 20 |
| validation | 1 | 1 |
| **Total** | **3,078** | **3,150** |

The engineering parts rerun preserved grouped tools following edits. The fillet rerun translated a union with a transformed copy of the same source using affine_join. Other edited right operands remain unsupported. Cases are grouped by request type here, so the fillet row excludes invalid inputs counted under rejection.

[Standalone builds](reports/builds.csv.gz) cover all 5,482 files. Of these, 5,156 exported STEP, 117 reported an empty Boolean result and 209 produced other diagnostics. The latter include 190 invalid requests, 17 modelling inputs, one reader and one validation input. The build-only check allowed 600 seconds per file and had no timeouts. The live worker retains its 60-second limit. Neither an export nor a diagnostic determines a live verdict on its own.

After extraction, verify the file inventory and recompute the individual outcomes.

```sh
python3 -B experimental/report.py /tmp/extra experimental/reports /tmp/outcomes.csv
diff -u experimental/reports/outcomes.csv /tmp/outcomes.csv
```
