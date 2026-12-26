# Partdown conformance

> **Publication hold on the historical Partdown 3 comparison.** See the
> [RAVEN evidence register](evidence/holds/RAVEN.md) before citing language
> evidence. No benchmark marks have been changed by the audit.
> The [publication review](results/publication.md) identifies 21 overlapping IDs awaiting independent provenance review.

The scored suite uses Partdown 2. [Partdown 3 fallback pilots](pilots/v3/README.md)
are tracked separately where the Partdown 2 evidence leaves a gap.

The [case inventory](suite/inventory.csv) covers all **5,217 Springcraft 3.1.1 IDs**.
Each directory in [suite/cases](suite/cases) records the requested operation, any
standalone programs and any missing capability. **There is no full-run score yet.**
The previous percentage combined geometry reconstructions and results from
different releases. None of those results carry over.

| Case status | IDs |
|---|---:|
| Primary Partdown programs supplied | 3,821 |
| Partial translation awaiting evidence | 841 |
| No program supplied | 555 |
| Total | 5,217 |

All 43 [sections](results/sections.md), 30 [projections](results/projections.md),
28 [displays](pilots/displays/README.md) and
30 [assembly cases](pilots/assemblies/README.md) passed.

These are source counts. The 20,541 files include separate operands, Boolean
orders, changed placements and intermediate programs. A supplied program can
still fail, be declined by PartUp, or need unavailable measurements.
All 163 [STEP import retests](results/partup-025.md) passed on PartUp 0.2.5,
including 33 NIST files. The NIST checks cover import and solid validity.
Another 16 [STEP fixtures](results/pilot129/README.md) passed, including
two permitted refusals.

[Reviewed outcomes](results/README.md) follow the [case review rules](AGENTS.md#case-outcomes).
Of the [5,217 assessed cases](results/cases.csv), 3,786 passed review (72.57%), 35 have PartUp issues
([nine contact exports](pilots/cylinders/contact/README.md), [two crowned bars](pilots/cylinders/junctions/README.md) and [24 lofts](evidence/discovery/loft/README.md)),
and 1,396 have [insufficient evidence](evidence/discovery/syntax-audit/README.md).
[Point-contact polygons](pilots/v027/point-contact/README.md) account for 16 new passes on 0.2.7.
[Translated extrusion patterns](pilots/v027/translated/README.md) add six box unions on the same build.
The [PartUp 0.2.6 retest](pilots/main16b8/confirm/README.md) reproduced all 35 compiler issue verdicts. It covers only those cases.
The [symmetric parabola retests](pilots/parabolic/README.md) account for 21 passes.
The [post-release retest](results/main30aa.md) passed 87 of 94 prior issue IDs.
The [next build](results/main2e65.md) passed five more. Preserving
[shared arc centres](pilots/center/README.md) resolved the remaining
two from that selection.
The [last 13 measurement retests](pilots/residual/README.md) passed, leaving no pending reader investigations.
[Family counts](results/families.csv)
combine the latest evidence per ID across 0.2.4, 0.2.5, 0.2.7 and builds 30aa4c30, 2e65acf4 and 16b827ee. The [0.2.5 verification](results/partup-025.md)
covers 245 previous compiler issues. Rounds 34–135 add 2,672 new cases
on that release. [Placement retests](results/pilot118/README.md) added 40 passes.
[Standalone rigid motions](results/pilot86/README.md#standalone-rigid-motions) added 27 more.
All 30 [oblique splits](results/pilot70/README.md#split-in-plane-coordinates) passed with native split commands in plane coordinates.
The [two heat-set inserts](results/pilot133/README.md#opposite-knurl-winds) passed with opposite-handed axial sweeps.
The [32 mirror joins](results/pilot86/README.md) passed using Springcraft’s reflected operands.
The 24 [lofts with creased joins](results/pilot44/README.md#normal-enabled-retest) were
detected by the normal-enabled judge on retest.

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
  From round 105, enable [native cylinders](evidence/discovery/syntax-audit/cylinders.md#cylinder-operands-after-round-104)
  in new cylinder selections. Of the 878 archived cases migrated to
  direct tubes, 819 passed, 48 have stock only ([40 offsets](pilots/cylinders/stock/README.md) and [eight variable fillets](pilots/cylinders/fillets/README.md)), two exposed [fillet issues](pilots/cylinders/junctions/README.md) and nine exposed [contact export issues](pilots/cylinders/contact/README.md).
  The [remaining ten pipe tees](evidence/discovery/syntax-audit/legacy-cylinder-inputs.ids)
  use [Springcraft's extrusion](pilots/cylinders/fillets/README.md#why-the-pipe-tees-stay-separate)
  to carry the intentional rotation of each cylinder frame.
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

Verification regenerates the corpus into a new directory, checks all files
byte for byte and runs serializer tests. It does not run the benchmark.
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

After preparing the pinned upstream tree and NIST inputs above, set
`PARTUP` to the executable and use fresh run directories.

~~~sh
cargo build --release --locked --bins
cargo test --release --locked --test cli normal_cli_and_independent_reader -- --ignored
target/release/partdown-corpus run pilot.ids target/record
target/release/partdown-corpus run pilot.ids target/replay --replay target/record
~~~

To run multiple selections in one process, send one JSON argument array
per line. Only the input catalogue is reused. Each selection gets its own
calibration, worker and report. Wait for `Selection complete.` and inspect
the pilot report before sending an expansion. The command stops on an
invalid request. This example runs two previously reviewed pilot sets.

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
* PartUp 0.2.5 supports direct STEP imports. To enable read_step, pass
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
* Run `cargo test --release --locked --test cli -- --ignored` with PartUp
  and the OCCT helper available for analytic cylinder controls.

See [language evidence](evidence/README.md), [clean-room rules](CLEAN_ROOM.md)
and [handover](HANDOVER.md).
