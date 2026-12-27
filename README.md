# Partdown conformance

## Public evidence follow-up on PartUp 0.2.14

**15 new passes from 16 changed cases.** The [public design and STEP
checks](PROVENANCE.md#axis-scaling-and-remaining-operations) support different
scale factors along the three axes. The translator now applies them in a
single placed import. All 15 passes are inferred Partdown 2 at 1e-7.
Quiddity could not classify a point in the remaining case. OCCT passed
the same exports. The primary failure stands.

Across the two targeted checks on 0.2.14, **2,400 of 2,488 tested IDs passed**
provisionally (160 v2, 0 v3, 2,240 inferred). The ledger retains 2,729
earlier marks on 0.2.12. No full-suite score is claimed.

Of 850 outstanding IDs, 88 have programs (63 unsupported, 23 failed,
2 timed out). The other 762 need [operation evidence](evidence/operations.csv).
The largest gaps are rounded offsets of solid stock (149), slab height
grids with an independent floor (121), and per-edge fillet radii or chamfer
distances in one operation (66).

## PartUp 0.2.14 release check

**2,385 of 2,472 selected Springcraft cases passed.** All 200 passing
controls held and 2,185 of 2,272 previous non-passes now pass. This targeted
check covers the cases with complete programs and a fixed sample of passes.
It provides no new full-suite score.

| Selected cases | Count |
| --- | ---: |
| Partdown 2 passes | 160 |
| Partdown 3 passes | 0 |
| Inferred Partdown 2 passes | 2,225 |
| Unsupported | 63 |
| Failed | 22 |
| Timed out | 2 |

Of the passes, 2,368 met the 1e-7 checks and 17 were refusals Springcraft
requires or allows. The [case ledger](results/provisional.csv) identifies
the build and batch for each ID. Filter `run` by the `check14-` prefix for this release check.
The later scale checks use the `scale14-` prefix. The historical
`extensions_before_audit` field describes the original compiler run only.
No counted program uses two-solid `union`, `difference`, `intersection` or
sketch products with `*`.

Of the 2,190 complete cases previously affected by [additive imports](https://github.com/pzfreo/partup/issues/193),
2,169 passed. Of the 320 affected by [missed cuts](https://github.com/pzfreo/partup/issues/194),
316 passed. These groups overlap. Both [dependency limit cases](https://github.com/pzfreo/partup/issues/195)
and all nine [tangent cavities](https://github.com/pzfreo/partup/issues/113) passed.
The remaining issues include [elliptical fillets](https://github.com/pzfreo/partup/issues/198),
[empty sibling results](https://github.com/pzfreo/partup/issues/199) and
[coincident spheroid exports](https://github.com/pzfreo/partup/issues/200).

Quiddity supplied the primary marks. On the 24 failures and timeouts,
OCCT passed eight, failed five and timed out on eleven. The two readers
failed the same three loft cases for different reasons. One sweep timed
out at different volume queries. OCCT ran at lower scheduling priority
alongside the main check, so its timeouts cannot establish a compiler fault.
The primary marks stand.

The [previous syntax audit](https://github.com/pzfreo/partdown-conformance/tree/233795abb7d688eed469d81f19394525a1b10828)
explains why the extension-dependent compiler total was withdrawn.

## What gets compiled

* Sketch intersection uses [`&`](PROVENANCE.md#sketch-intersection).
  Numeric multiplication remains valid in coordinate calculations.
* A two-solid operation writes the tool to a sibling Partdown file. Addition
  uses `import("b.part")`, subtraction uses `cut(import: "b.part")` and
  intersection uses `cut(import: "b.part", outside: true)`. Before a face
  pick on combined stock, the translator imports that stock as a named
  feature. The [source notes](PROVENANCE.md#public-boolean-syntax) explain
  which combinations are inferred.
* The serializer checks calls against the [public sources](evidence/operations.csv).
  Run `python3 results/public_syntax.py check suite/cases` to audit the
  checked-in programs and their sibling files. The results check also
  covers the worker's additional requests and carried passes.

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
directly. The [box intersection](suite/cases/box-box-02fad487a9843fd9/intersection.part), [second operand](suite/cases/box-box-02fad487a9843fd9/intersection-b.part)
and [index](suite/cases/box-box-02fad487a9843fd9/index.json) illustrate
the two Springcraft-provided operand substitutions. For external NIST inputs,
fetch the archive below first. The wrapper stages the exact file as input.step.

For a [rigid motion](results/pilot86/README.md#standalone-rigid-motions),
the wrapper first builds base.part and stages that exact STEP file for
moved.part. For example, to move a torus, run
`python3 build.py transforms-72f877f2ab21b64a moved.part target/motion`.

## Reproduce the inputs

Use a recent stable Rust toolchain, Git, tar, Bash and Python 3.
Historical report tests extract the [original inputs](https://github.com/pzfreo/partdown-conformance/tree/f7e8575b501358c859123085b009c525f8675165/suite)
from Git and require that commit locally. The pinned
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
produces a Partdown 2 program with any required siblings and invokes the normal
`partup build input.part -o output.step` command. The [measurement
module](worker/measure.rs) uses Quiddity 0.7.3 on that export alone.
The unmodified Springcraft 3.1.1 runner awards the verdicts.

This check used [PartUp 0.2.14](https://github.com/pzfreo/partup/tree/99730bbf8c6582e8722b20e01cba9f0f4ea74ce1)
and [conformance revision 233795abb](https://github.com/pzfreo/partdown-conformance/tree/233795abb7d688eed469d81f19394525a1b10828).
The [handover](HANDOVER.md) records the executable hashes.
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
in [the results CSV](results/provisional.csv) identifies the source of each mark.
The `check14-` batches contain the release check. To reproduce its ID list,
save the previous ledger and run the selector from the repository root.

~~~sh
git show 233795abb:results/provisional.csv > target/previous.csv
python3 results/public_syntax.py release target/previous.csv 0.2.14 > target/selected.ids
~~~

To regenerate the corresponding Partdown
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
  preserve input.part, its siblings, any required input.step, output.step when produced,
  stdout and stderr. A missing translation gets unsupported.txt.
  The judge enforces a 60-second call limit. A worker restart can separate
  a session into multiple directories. Replay checks that the worker configurations agree and that each
  recorded case index identifies exactly one folder.
* Replay checks the selection and each requested program against the
  archived bytes, recompiles the saved inputs in a new directory and
  compares every case outcome and result. It never uses a saved STEP
  result as the answer. Reproduce an individual operation by running
  PartUp on its saved input.part with all sibling files left in place.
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
`fail` and `timeout` verdicts with saved exports. A timeout before the first
export has no secondary mark. Replay rechecks the Partdown files and any STEP input against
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
