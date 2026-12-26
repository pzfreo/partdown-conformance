# PartUp 0.2.5 verification

> The [main-branch wheel](main30aa.md) supersedes the 29 remaining issue records from this tagged release check.

25 December 2026 UTC, Linux x86-64. [Tagged wheel job](https://github.com/pzfreo/partup/actions/runs/51856842261)
for v0.2.5, commit `f279baf0280cd3e0b63e70464f8a41581b638d0b`.
GitHub artifact 17876252852, partup-ubuntu-latest. Verified the ZIP
against GitHub's SHA-256 digest before installing the wheel in a clean
environment. The executable identifies itself as partup 0.2.5.

| File | SHA-256 |
|---|---|
| Artifact ZIP | `9b5e81cbf8accd5049305be126d0ab7035302206006fc69cfbf2e9f88bcb2605` |
| partup-0.2.5-py3-none-linux_x86_64.whl | `ecc64e39b7969b287feba0089cd9d5c68876194100aa37ff72163720d6c1fa90` |
| partup | `96f69010200043c337f431f5577ea856494b514a10c8134876761c5279b41bc4` |

## Reproduction

Follow the [build instructions](../README.md#run-the-compiler-benchmark)
and set PARTUP to the executable above. From a fresh output directory,
repeat the exact selections from the repository root.

~~~sh
for batch in pilot6 round6 pilot7 round7 pilot pilot4 pilot18 round1 round4b round18b round8
do
  case "$batch" in
    pilot6|round6|pilot7|round7) options=--step-input ;;
    *) options= ;;
  esac
  target/release/partdown-corpus run "results/$batch/retest/selection.ids" \
    "target/verify025/$batch" $options || exit 1
done
~~~

Except for round 8 described below, each batch has an original 0.2.4 record and a 0.2.5 report under
`retest/`. The original assessments are in `outcomes-0.2.4.csv`.
The current ledger takes only the repeated IDs from the newer run.
Quiddity 0.7.3 reads the PartUp exports. Springcraft 3.1.1 scores them.
All selections are disjoint here. No case contributes two scores.

## Results

All 245 former PartUp issue IDs were repeated. 216 passed and 29 still
reproduce the same refusals. This selection targets previously reported
issues and cannot estimate a benchmark score.

| Issue | Cases | PartUp 0.2.5 | Original judge records for this version |
|---|---:|---|---|
| [#80](https://github.com/pzfreo/partup/issues/80) Direct STEP input | 163 | All passed | [Pilot 6](pilot6/retest/record.json), [expansion](round6/retest/record.json), [pilot 7](pilot7/retest/record.json), [expansion](round7/retest/record.json) |
| [#20](https://github.com/pzfreo/partup/issues/20) Parallel loft planes | 30 | All passed | [Pilot](pilot/retest/record.json), [expansion](round1/retest/record.json) |
| [#95](https://github.com/pzfreo/partup/issues/95) Placed revolutions | 23 | All passed | [Pilot](pilot4/retest/record.json), [expansion](round4b/retest/record.json) |
| [#97](https://github.com/pzfreo/partup/issues/97) Shell opening | 24 | All refused | [Pilot](pilot18/retest/record.json), [expansion](round18b/retest/record.json) |
| [#96](https://github.com/pzfreo/partup/issues/96) Empty intermediate Boolean | 5 | All refused | [Repeated chains](round8/retest/record.json) |

The first two sets of nine pilots tested STEP. The third set covered three
lofts, three revolutions and three shell openings. The five known chain
regressions repeat the exact [earlier selection](round8/retest/selection.ids).
For that batch the earlier harness correction is preserved in
[record-0.2.4.json](round8/retest/record-0.2.4.json).

### What passed for STEP

* 33 NIST files passed Q1 and Q2. Each loaded and Quiddity reported zero
  checker issues on its exported geometry. These tests supply no reference
  volume or area.
* 110 fixed inputs passed B22 across the corpus, schema, revolved and
  tessellated families. See the reports for the original mass, checker and
  point tests on each ID.
* 20 fillet chains passed the write and read round trip including B1,
  B14 and B15. The input to call 0003 matched the PartUp export from
  call 0002 byte for byte.

For the 143 fixed inputs, the STEP and Partdown SHA-256 values in the
retest sources.csv files match the original manifests. Generated round
trip files have separate hashes for this build. No external importer
or geometry conversion was used.

### Placement checks

All 53 previously rejected loft or reversed revolution programs at call
0008 matched the original moved programs byte for byte. For all 23
partial turns the transverse centroid in the moved frame agrees with
the original component within 1e-7 mm. This covers both empty-intersection
cases whose original judge marks alone missed the sign error. The
[three pilot centroids](pilot4/retest/moved) and [20 remaining measurements](round4b/retest/moved)
come from Quiddity on that call's output.step. Use
`cargo run --release --locked --example inspect_export -- FILE` on the
export to print the centroid. The offline test projects each centroid
using the frame in the corresponding saved Partdown source.
