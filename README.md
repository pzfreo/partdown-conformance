# Partdown Conformance

Use [PartUp](https://github.com/pzfreo/partup) through the `PARTUP` executable setting and `partup-driver`. See the [0.2.4 wheel and controls](diagnostics/release024/README.md) and [pinned 0.2.3 build](diagnostics/release023/README.md).

[Direct operation variants](observed/direct/README.md) exercise fillet, chamfer, shell, sketch offset and extrusion draft under the same Springcraft judge. See the [command inventory](observed/direct/catalog/variants.csv) for individual cases.

A shared set of Partdown 2 files for testing CAD compilers. Run any implementation against the same designs and check its STEP exports against independently calculated answers. No reference compiler is required.

Public Partdown files and the matching STEP files published with them may inform compiler and conformance work. Record links, commit, access date and licence under the [public evidence policy](CLEAN_ROOM.md#public-evidence). Keep private test results and our own ShapeKit runs out of language evidence. PartUp outputs are allowed for implementation checks against independently derived expectations. Record provenance for [public language evidence](evidence/discovery). Keep private comparisons isolated.

[Learn Partdown 2](PARTDOWN.md) with a drilled plate, a bevelled bushing and a worked example from the test suite.

[Compare another producer’s STEP exports](SHARED.md) against the same 387 inputs and an PartUp baseline. The shared input files do not use PartUp’s point selector.

[Run the standalone Springcraft suite](suite/README.md) with any Partdown compiler. Each [case](suite/cases) contains numbered, self-contained programs and an ordered request index. The runner uses Springcraft’s own judge. Only the driver needs to know how to call your compiler. See a [worked case](suite/cases/box-box-e228192c31259d78/index.json). The [earlier native PartUp replay](results/standalone) matched all 5,217 original outcomes and results. The suite contains 32,899 standalone files across 3,875 cases.

Start with [examples/](examples), the 387 shared programs rewritten using only rules observed in public Partdown designs. CI compares every file and the manifest with the [OBSERVED archive](evidence/README.md). The original [cases/](cases) remain frozen for historical comparisons.

[experimental/](experimental/README.md) holds the proposed PartUp syntax, separate examples and trial results. Those trials are excluded from standard Partdown scores.

The [original Springcraft judge](results/combined) passed **3,011 of 5,217 cases (57.72%)** with native PartUp and syntax observed in public designs. That includes 2,999 strict geometry passes and 12 permitted refusals. A full case can require several builds, measurements and transformations. The separate program scores below measure individual files.

These cumulative counts measure Partdown programs against the Springcraft judge. Some programs construct the requested geometry from several operations. The [upstream one-call rule](upstream/doc/contract.md#what-an-adapter-may-do) applies to official kernel comparisons.

Across separate runs, **4,470 distinct modelling IDs** have strict geometry passes. These comprise 2,999 from the full run, 1,459 [additional cases](observed/families/coverage/README.md) and [solid alternatives for all 12 permitted refusals](observed/formed/README.md). The runs used different compiler builds.

The full run retained all 2,793 prior passes and added 218, including all 180 wins from the first three [family trials](observed/families). The [case lookup](observed/families/coverage/cases.csv) lists all 5,217 published outcomes alongside the latest isolated recordings. [Follow-up tests](observed/families/coverage) have passed 1,459 additional cases at 1e-7 in isolation, including 1,412 previously unsupported cases, 14 refusals and 33 failures. The published full-run score is unchanged.

[Supplemental tests](observed/supplements.csv) cover 334 of the 428 published exclusions. The [STEP adapter](observed/exchange/README.md) passed 110 generated inputs, 14 handwritten fixtures and 20 fillet chain round trips at 1e-7. That brings the cumulative strict total to **4,614 of 5,217 (88.44%)** including adapter tests. [Native STEP import](evidence/discovery/edits/README.md) remains open in PartUp. Separately, [186 invalid inputs](observed/rejections/README.md) earned required-rejection passes. Four NIST files passed the separate Q1 and Q2 validity checks. The [remaining 94 exclusions](observed/open_supplements.csv) comprise 31 exchange and 63 rejection cases.

Run `python3 -B observed/position.py` to reconcile the 5,217 IDs under their respective judging rules and report how many open cases are needed for 95% and 100%.

## Individual program results

[PartUp 85ce4ef](https://github.com/pzfreo/partup/tree/85ce4ef50994bc92f1e9a5620a1ab2d2f37db845) passed **5,440 of 5,452 programs** on the [rebuilt inputs](results/expanded.tar.gz). All 5,393 positive programs exported STEP. The reader confirmed 5,381 of them. The compiler also rejected all 59 invalid inputs as expected. [Results and reproduction instructions](results/README.md) explain the 32 recoveries and compare the native SpringRep run.

The [language evidence split](evidence/README.md) separates programs that rely on observed Partdown rules from those that still need inferred behaviour. On these inputs PartUp 3077983 passed **5,452 of 5,452** using native Rust export, including 65 inferred originals. No Open Cascade installation is needed. The overlapping shared comparison passed **387 of 387** using observed rules. [Download the rewritten suites](evidence/programs.tar.gz) or [inspect the remaining cases](evidence/scores/unrewritten.csv).

The benchmark is evolving. [The v1 kit](benchmark/v1/README.md) preserves the earlier 5,383-pass run for comparison. Use the same inputs and reader for both producers. No ShapeKit result has been recorded.

## Who scores PartUp?

**Springcraft scores the live tests.** Suppose a design calls for a through hole. Springcraft knows the centre should be empty. PartUp writes a STEP file. Our adapter uses Quiddity to read that file and tell Springcraft whether the centre contains material. Springcraft compares the answer with its own calculation.

If the reader cannot answer, the check fails. The result alone cannot tell us whether the exporter made the wrong part or the reader struggled to measure it. [The diagnostic run](EDGES.md#checking-the-same-points-with-a-second-reader) keeps the same judge and changes only the point reader.

## Earlier Springcraft adapter

[The live adapter](ORIGINAL.md) runs Springcraft’s own judge on 4,848 original IDs. It builds Partdown with PartUp and measures the exported STEP with Quiddity. The judge can request repeat builds, swap the operands and move the parts. Results distinguish correct geometry, expected rejections, failed checks, refusals and unsupported operations.

[Earlier live PartUp results](RESULTS.md) and [every original ID](springcraft.csv) · 1,524 cases passed the strictest geometry tier, 73 passed by refusal and 21 failed. A further 558 were refused, 2,672 were unsupported and 369 were excluded.

[Investigation of the 21 failures](INVESTIGATION.md) · [Separate edge and Boolean trial](EDGES.md) — 947 strict passes across 965 previously unsupported IDs, including 124 already counted in the shared score.

## Frozen benchmark and experimental inventory

[Combined coverage](experimental/coverage.tsv) includes experimental proposals and maps all **5,217 Springcraft IDs** in brep-conformance 3.1.1, seed 1, to 10,934 programs. The [frozen inventory](coverage.tsv) maps 2,067 IDs to 5,452 files. The [supplement](experimental/README.md) fills the remaining 3,150 gaps with 5,482 files. A single ID can require multiple files and further live checks. These counts group IDs by upstream category, including invalid inputs in their original category.

| Source group | Frozen IDs | Supplement IDs | Source IDs |
|---|---:|---:|---:|
| Booleans | 1,460 | 34 | 1,494 |
| Constructions | 227 | 362 | 589 |
| Fillets | 161 | 1,187 | 1,348 |
| Modify | 94 | 678 | 772 |
| Queries | 60 | 299 | 359 |
| Chamfers | 42 | 378 | 420 |
| Engineering parts | 23 | 33 | 56 |
| STEP reading | 0 | 179 | 179 |
| **Total** | **2,067** | **3,150** | **5,217** |

Extract [the published programs](results/expanded.tar.gz) with `tar -xzf results/expanded.tar.gz` or download **partdown-expanded** from a successful [Actions run](https://github.com/pzfreo/partdown-conformance/actions/workflows/partdown-cases.yml) and extract it into `expanded/`. Alternatively, generate the programs locally with the pinned upstream checkout described below.

```sh
sh tools/generate.sh upstream expanded
cargo build --release --locked
python3 tools/check_partdown_cases.py expanded steps --report results.json --jobs 4
```

For the last command, supply a directory of STEP exports with the same stems as the input files. Add `--build --compiler partup` to create that directory using PartUp. Reports separate individual program results from source IDs passing all translated checks. See [how scoring works](SCORING.md) before comparing producers.

## Original intersection set

The first collection contains **387 intersections across 23 families**. Try [two overlapping boxes](cases/case-0000.part). Their common solid should measure 1 × 2 × 1 mm, with volume 2 mm³ and surface area 10 mm². Harder cases include almost tangent cylinders, very thin solids and large coordinate offsets.

## Check an implementation

Use Python 3.10+ and stable Rust with edition 2024 support. Build the independent Quiddity STEP reader once.

```sh
cargo build --release --locked
python3 tools/test_cases.py
```

Compile each file in [cases](cases) using your own tool. Keep the filename stem, for example `steps/case-0000.step`. Use a fresh directory for each producer. Grade the exports from the project root.

```sh
python3 tools/check_partdown_cases.py cases steps --report results.json
```

For PartUp, the runner can also create a new output directory and invoke the CLI for each input.

```sh
python3 tools/check_partdown_cases.py cases steps --build --compiler partup --report results-partup.json
```

The command exits nonzero on any failure. Missing files count against the total. The report records source IDs, expected and actual values, limits and diagnostic information. Keep compiler versions, corpus revision and command lines with any published results. An unsupported Partdown construct is useful evidence in its own right. Record it separately from geometry errors.

## What a pass means

For the original intersection collection, each export must contain at least one solid, with resolved faces, valid geometry and positive finite mass properties. The reader totals volume and surface area across solids. The [manifest](cases/manifest.json) specifies absolute limits in mm³ and mm². All 387 cases check volume and 301 also check area. These checks cannot prove identical placement or boundaries.

The original 387 cases translate the positive-volume box and cylinder intersections with known volumes in seed 1 of [Springcraft brep-conformance 3.1.1](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269). The translator preserves local axes and origins, offsets rectangle centres from box corners, and expresses intersection as an extrusion followed by a finite outside cut. The limits follow the B2 formulas at 10⁻⁷ mm using analytic operand properties. This is an independent Partdown benchmark. It covers one operation per selected case and cannot establish a full upstream kernel score.

One particularly small overlap, `rod-nodes-f2fd66a2d6a392cb`, lies within the upstream contact tolerance where an empty intersection is acceptable. Here an empty result cannot supply a solid STEP file, so it remains visible as a failed export.

## Reproduce the inputs

The checked-in files are ready to use. To regenerate them in a disposable checkout, run the following from this repository.

```sh
git clone https://github.com/springcraft-ai/brep-conformance upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
mkdir -p upstream/suite/examples
cp tools/partdown_cases.rs upstream/suite/examples/
cargo run --release --locked --manifest-path upstream/Cargo.toml -p brep-conformance --example partdown_cases -- regenerated
diff -ru cases regenerated
```

Original project code uses the [MIT licence](LICENSE). See [NOTICE](NOTICE) for the provenance of the translated cases and adapted STEP checks and [LICENSE-APACHE](LICENSE-APACHE) for their Apache 2.0 terms.
