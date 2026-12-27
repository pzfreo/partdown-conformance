# Partdown conformance

**PartUp 0.2.12 passed 4,371 of 5,217 Springcraft 3.1.1 cases (83.78%).**
This provisional result covers the full suite on one compiler build. Each
case counts once, including cases with no supported translation.

[Per-case results](results/provisional.csv) · [Operation coverage](evidence/operations.csv) · [Build and checksums](HANDOVER.md) · [Run a selection](#run-the-compiler-benchmark)

## Latest results

| Passed | Unsupported | Failed | Timed out | Total |
|---:|---:|---:|---:|---:|
| 4,371 | 837 | 8 | 1 | 5,217 |

PartUp compiled standalone Partdown programs. Quiddity 0.7.3 measured the
exported STEP files. Springcraft’s unchanged judge awarded 4,220 passes
at `1e-7`, 146 for required refusals and five for permitted refusals.
This compiler-and-reader benchmark awaits Springcraft review.

All passes used Partdown 2. The three reporting categories are mutually exclusive.

| Category | Passes |
|---|---:|
| Partdown 2 | 3,956 |
| Partdown 3 only | 0 |
| Inferred combinations using Partdown 2 | 415 |

The [public adapter](PROVENANCE.md#partdown-2-adapter-evidence) provided
syntax for 470 cases. We marked these inferred wherever the evidence left
selection, placement or geometric behaviour open. All 51 cases that
previously passed through Partdown 3 now pass through Partdown 2.
The 33 drill batches that would require separate cuts count as unsupported.

### Changes since 0.2.9

Compared with the [previous provisional results](https://github.com/pzfreo/partdown-conformance/blob/aa0cc9d0515eda2bf9014ae3c3422ba5d8b3d412/results/provisional.csv),
413 cases gained a pass and four lost one, a net gain of **409**.
The largest gains were face deletion (75), two-distance chamfers (68),
face offsets (66) and drafts (56).

Three losses came from a new self-intersection diagnostic that the worker
did not recognise. PartUp correctly rejected those profiles. One twisted
sweep exceeded the 60-second volume measurement limit after STEP export.

### What remains

| Cases | Finding |
|---:|---|
| 778 | No supported translation yet. See the `blocked` column in the [results](results/provisional.csv). |
| 46 | Invalid-input diagnostics need review before the worker can credit the refusals. |
| 16 | Reported to PartUp for [pocket fillets](https://github.com/pzfreo/partup/issues/171#issuecomment-8120736801) (4), [pocket chamfers](https://github.com/pzfreo/partup/issues/173#issuecomment-8120743984) (4), [loft STEP round trips](https://github.com/pzfreo/partup/issues/149#issuecomment-8120720875) (3), [elliptical face deletion](https://github.com/pzfreo/partup/issues/190) (3) and [selection across smooth seams](https://github.com/pzfreo/partup/issues/99#issuecomment-8120764213) (2). |
| 6 | Five turned spline chamfers had ambiguous point classifications and one twisted sweep timed out. |

Unsupported results alone cannot establish a language limit. The
[second reader](#second-opinion-on-recorded-misses) checked the eight
failures and one timeout. Its results are diagnostic only.

### Historical results

The [frozen 0.2.7 report](results/frozen/README.md) preserves the original
3,770 passes (72.26%). The [mixed-build results](results/README.md) and
[Partdown 3 pilots](pilots/v3/README.md) are separate historical records.
The [publication review](results/publication.md) and [evidence register](evidence/holds/RAVEN.md)
apply to the historical Partdown 3 comparison. The current score uses
independent Partdown 2 programs.

## What gets compiled

* Prefer the exact Partdown command. The [serializer](src/partdown.rs)
  writes the supplied frame, profiles, section order, parameters and point
  selectors. It does not solve for or generate the result of an edit.
* When a primitive constructor is absent, the only accepted replacement is
  [Springcraft's own stand_in](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs).
  The [runner](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs)
  allows box and cylinder inputs as extrusions, and sphere, cone and torus
  inputs as revolutions when those native constructors are absent.
  The primitive under test and direct invalid-constructor requests cannot
  use this exception. Springcraft can still supply a companion operand.
  Each index lists replacements per program.
  All cylinder operands now use [native tubes](evidence/discovery/syntax-audit/cylinders.md).
  This includes the [last ten pipe tees](evidence/discovery/syntax-audit/legacy-cylinder-inputs.ids).
  Endpoints and diameters preserve the solid. A tube has no parameter
  for rotation of the periodic seam about the axis. The previous
  extrusion results remain historical.
* A request for a solid offset, a face move, a two-sided split, a draft edit
  or a specialized blend needs that operation. No sketch adjustment, partition,
  multiple simpler edits, limit solid or replacement tool is accepted.
  Unsupported entries remain in the denominator.
  Seven [inward offsets](pilots/offset/README.md) use the original
  stock outline unchanged as the mask for the native side offset. Enable
  `--step-input` for the independent moved-stock and round-trip checks.
* The [exporter](src/corpus.rs) reads the pinned Springcraft inputs offline.
  It uses Springcraft's own moved operands, arc parameterization and STEP
  fixtures. Placement and unit conversion only translate input form.
  [Sewing indexes](pilots/sewing/README.md) preserve the requested joining tolerance separately from the opaque STEP file.
  No compiler feedback selects a different program. In a chain, each program
  replays the prior history before the requested operation.
* [build.py](build.py) stages files and calls the supplied executable. It never
  interprets STEP, translates geometry or assigns a verdict. STEP round trips
  pass the previous build's actual file unchanged to the next program.

## Build one program

With PARTUP set to the supplied executable, choose a new output directory.
No Rust installation is needed for a checked-in example.

~~~sh
python3 build.py fillet-rims-07f7419440703a54 edit.part target/rim
~~~

Or invoke a compiler on the [program](suite/cases/fillet-rims-07f7419440703a54/edit.part)
directly. The [box intersection](suite/cases/box-box-02fad487a9843fd9/intersection.part)
and [its index](suite/cases/box-box-02fad487a9843fd9/index.json) illustrate
the two Springcraft-provided operand substitutions. For external NIST inputs,
fetch the archive below first. The wrapper stages the exact file as input.step.

For a [rigid motion](results/pilot86/README.md#standalone-rigid-motions),
the wrapper first builds base.part and stages that exact STEP file for
moved.part. For example, to move a torus, run
`python3 build.py transforms-72f877f2ab21b64a moved.part target/motion`.

## Reproduce the inputs

Use a recent stable Rust toolchain, Git, Bash and Python 3. The pinned
Springcraft tree lives in the ignored upstream directory. Its fetch script
checks the source archive's SHA-256. The National Institute of Standards and
Technology is the source of the NIST inputs. See [terms](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/nist/NOTICE).

~~~sh
git clone https://github.com/springcraft-ai/brep-conformance.git upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
python3 upstream/nist/fetch.py
bash verify.sh
~~~

Verification regenerates the checked-in default corpus into a new directory, checks all files
byte for byte and runs serializer tests. The release build below enables additional translations. Verification does not run the benchmark.
If free filesystem entries are limited, use `VERIFY_IN_BATCHES=1 bash verify.sh`
to regenerate and compare the same inputs one case at a time. The check
compares every file byte, entry type and directory count in memory.
To regenerate just a selection into a fresh directory, use
`cargo run --locked --release -- export pilots/rigid/selection.ids target/inputs`.
The file lists one Springcraft ID per line.

## Run the compiler benchmark

Our goal is to publish a reproducible benchmark with Springcraft showing
both what Partdown can express and what PartUp builds correctly. The
[worker](worker/main.rs) lives in this repository. Each modelling request
produces a standalone Partdown 2 program and invokes the normal
`partup build input.part -o output.step` command. The [measurement
module](worker/measure.rs) uses Quiddity 0.7.3 on that export alone.
The unmodified Springcraft 3.1.1 runner awards the verdicts.

The full run used [PartUp 0.2.12](https://github.com/pzfreo/partup/tree/ef222620047c1a018a37cc80d388e647e1e7d84e)
and [conformance revision aa0cc9d05](https://github.com/pzfreo/partdown-conformance/tree/aa0cc9d0515eda2bf9014ae3c3422ba5d8b3d412).
After preparing the upstream tree and NIST inputs above, set `PARTUP`
to the absolute path of the compiler executable. Use the `adapter-v2`
feature and the release flags below. The example runs the nine cases in
`pilot.ids` and replays them in a second fresh directory.

~~~sh
"$PARTUP" --version
cargo build --release --locked --bins --features adapter-v2
flags=(--cylinder --normals --closest --curvature --step-input
       --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run pilot.ids target/record "${flags[@]}"
target/release/partdown-corpus run pilot.ids target/replay "${flags[@]}" --replay target/record
~~~

For a different selection, supply one case ID per line. The `run` column
in [the results CSV](results/provisional.csv) records the eight disjoint
selections used for 0.2.12. To regenerate the corresponding Partdown
programs for a selection, use
`cargo run --locked --release --features adapter-v2 -- export pilot.ids target/selected`.

The [13 standalone geometry controls](examples/adapter_v2.rs) all passed
on 0.2.12. They contribute no Springcraft points. Run them separately with
`cargo run --locked --release --example adapter_v2 -- target/controls`.

To run multiple selections in one process, send one JSON argument array
per line. Only the input catalogue is reused. Each selection gets its own
calibration, worker and report. Wait for `Selection complete.` and inspect
the pilot report before sending an expansion. The command stops on an
invalid request. This example uses the historical pilot flags.

~~~sh
printf '%s\n' '["run","pilot.ids","target/first"]' \
  '["run","results/pilot2/selection.ids","target/second"]' |
  target/release/partdown-corpus series
~~~

The [nine pilots](results/pilot/README.md) include three box pairs, three
rim fillets and three lofts. For other selections use one exact case ID per
line. The runner records the sorted order in order.ids. Each run writes a
new report.json with all original checks. A completed run can contain
failures or unsupported cases. Inspect the case outcomes.

* The checked-in programs cover primary calls. Springcraft also requests
  other operands, placements and checks. The worker uses the same source
  formatter on the actual requests. It receives no expected answers or IDs.
  Springcraft supplies its allowed constructor alternatives automatically.
  An unsupported shape, profile or edit gets no substitute.
* Each run separates calibration from the selected cases. In a normal
  uninterrupted session, session-1 contains one worker directory. Its
  zero-based case directories follow order.ids. Inside each, numbered calls
  preserve input.part, any required input.step, output.step when produced,
  stdout and stderr. A missing translation gets unsupported.txt.
  The judge enforces a 60-second call limit. A worker restart can separate
  a session into multiple directories. Replay checks that the worker configurations agree and that each
  recorded case index identifies exactly one folder.
* Replay checks the selection and each requested program against the
  archived bytes, recompiles the saved inputs in a new directory and
  compares every case outcome and result. It never uses a saved STEP
  result as the answer. Reproduce an individual operation by running
  PartUp on its saved input.part with the sibling input.step left in place.
* PartUp supports direct STEP imports. To enable read_step, pass
  `--step-input` on both runs. This passes the supplied file unchanged
  to Partdown's import command. There is no fallback STEP translator.
* Use `--normals` for round 66 and its replay. Quiddity measures the
  outward normal on the exported STEP, including incident faces at edges.
  A crease or an off-boundary point has no unique outward normal. The
  flag also activates optional normal checks in other families. Earlier
  selections omit it. For round 67 use both `--normals` and `--closest`
  to measure nearest points. Round 68 uses the same two flags. Add
  `--screw` for rounds 69–76. From round 77 also add `--sweep`.
  From round 85 add `--sweep-path`. Enable `--cylinder` for [round 89](results/pilot89/README.md).
  For rounds 93 and 94 add both `--cylinder` and `--curvature`.
  For [round 104](results/pilot104/README.md) use `--raw-profiles` to preserve
  the distinction between raw boundaries and region subtraction. The
  [mixed-selection check](pilots/profile-guard/README.md) also blocks the ten
  known outlying boundaries in ordinary region mode. Replay reads the profile
  setting from `version.txt` for calibration and the case session. Use the same
  `--raw-profiles` setting on both runs. A mismatch stops before any output
  directory is created. Replay also checks
  that the capability flags match the original report.
* Quiddity checks exported solids, volume, area, centroid, inertia, bounds,
  ray hits, [principal curvatures](results/pilot93/README.md) and point classification. The harness aggregates measurements
  across solids. For [missing pole integrals](pilots/pole-mass/README.md) it uses quadrature on Quiddity’s exported-face measurements. Only an explicit empty Boolean diagnostic can represent
  the empty set without an export. Parser limitations do not earn credit
  for invalid inputs. No compiler-specific CAD API is needed.

These are **Partdown compiler results with independent STEP measurement**.
Springcraft's [kernel contract](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/contract.md#what-an-adapter-may-do)
expects a kernel's own queries. Agree the publication category and measurement
method with Springcraft before making any official comparison. The judge
target is 1e-7 mm. The CLI uses default settings and does not declare its
internal tolerance.

## Second opinion on recorded misses

Quiddity is the primary reader. A separate, optional Open CASCADE
[measurement helper](worker/occt.cpp) reads the same exported STEP bytes.
It provides diagnostic evidence only. OCCT volume alone cannot decide
a 1e-7 result. Curved surfaces and very thin solids require particular
care. Keep both marks and establish an independent basis for attributing
a measuring fault. See the [review policy](AGENTS.md#independent-second-opinions).

On Linux install a C++17 compiler and the OCCT development headers and
libraries (Debian `libocct-data-exchange-dev` and its dependencies).
Tested with OCCT 7.8.1. Build the Rust binaries as above. For a recording
with failures, for example the [second expansion](results/round2/selection.ids),
use the original local archive and a fresh output directory.

~~~sh
bash build-occt.sh
target/release/partdown-corpus second-opinion target/recording target/second
~~~

The command requires a uniquely indexed Quiddity recording including
calibration, case order, judge report, inputs, diagnostics and exports.
A report alone cannot reproduce a measurement. It selects only raw
`fail` and `timeout` verdicts, rechecks the standalone source and any STEP input against
the requested operation, and reuses each saved output without launching
PartUp. It runs the pinned judge with its existing limits. The second
reader never creates, edits or re-exports test geometry. STEP loading uses
the standard OCCT reader defaults. No separate repair pass is requested.

* `report.json` contains the secondary judge report. The primary report
  remains in the original archive.
* `comparison.json` records both outcomes, result tiers, reasons, separate
  disagreement flags and measurements keyed by call. Each export includes
  its SHA-256 and both readers' [volume in mm³, area in mm²] pairs. Null
  means unavailable or unqueried. New recordings store each reader’s
  own returned measurements. Historical recordings can lack the primary
  values. Replay never repeats Quiddity inside the timed OCCT call.
  These hashes identify the measured bytes within this
  recording. New exports may include different timestamps.
  New comparisons include `clauses_differ` and `clause_differences`.
  Each difference gives the clause, one-based occurrence and both
  verdicts (ok and tier). A missing check is null. A skipped check
  retains its entry. The outcome and first reason can match even
  when a later check differs. See the [0.2.7 index](results/partup-0.2.7.csv).
* OCCT uses adaptive Gauss–Kronrod volume integration, adaptive surface
  integration, a relative integration target of 1e-10 and the original
  Springcraft distance tolerance for classifications and ray queries.
  Negative diagonal inertia is rejected. Internal numerical settings
  provide no guarantee of 1e-7 measurement accuracy.
* Run `cargo test --release --locked --features adapter-v2 --test cli -- --ignored` with PartUp
  and the OCCT helper available for analytic cylinder controls.

See [language evidence](evidence/README.md), [clean-room rules](CLEAN_ROOM.md)
and [handover](HANDOVER.md).
