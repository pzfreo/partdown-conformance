# Partdown conformance

## PartUp 0.2.20 · full run

**4,425 of 5,217 Springcraft 3.1.1 cases passed (84.82%).** The full run
on 28 December 2026 gained 32 passes and lost 11 against the 0.2.19
post-replay baseline, for a net gain of **21 cases (+0.40 percentage points)**.
The [ledger](results/provisional.csv) includes a [focused rerun](PROVENANCE.md#cap-owners-and-whole-face-rerun)
of 23 shells and 12 whole-face offsets after correcting their selectors.
All 35 kept their marks. Both runs used Quiddity 0.7.5 and the unchanged
Springcraft judge.

| Verdict | 0.2.19 after replay | 0.2.20 full run |
| --- | ---: | ---: |
| Direct Partdown 2 passes | 1,691 | 1,707 |
| Direct Partdown 3 passes | 0 | 0 |
| Inferred Partdown 2 passes | 2,713 | 2,718 |
| **Total passes** | **4,404** | **4,425** |
| Unsupported | 772 | 764 |
| Failed | 39 | 24 |
| Timed out | 2 | 4 |

Of the passes, 4,228 met the 1e-7 geometry checks, 192 were required
refusals and five were allowed refusals. All 181 prior refusals held.

### Gains and regressions

* PartUp now refuses all 16 over-limit fillets as required
  ([#253](https://github.com/pzfreo/partup/issues/253)). The eight
  [crossed-cylinder fillets](PROVENANCE.md#variable-fillets-on-crossed-cylinders)
  passed with the new inferred Partdown 2 translation.
* Seven spheroids and `tangent-to-axis-f8e291e1f4a22a21` gained passes.
  All 15 STEP exports per case were byte-identical across releases.
* Four rod-root fillets and four hole-rim fillets in bowed walls, plus
  one equal-section holed loft, lost passes. On identical STEP files,
  Quiddity 0.7.3 returned finite volume and area and 0.7.5 returned
  `None`. [Quiddity #959](https://github.com/pzfreo/quiddity/issues/959#issuecomment-8164483846)
  lists the IDs, measurements and hashes. Three other equal-section lofts
  already failed and changed from 1e-3 at B17 to nonfinite volume at B3.
* Two additional twisted sweeps timed out during centroid measurement,
  `sweeps-twisted-15ca7d7c987644df` and `sweeps-twisted-a158abdd2ac83a75`.
  The two previous timeouts persisted.

The [public-source audit](evidence/operations.csv) covered 139,291 recorded
Partdown programs. Of the 764 unsupported cases, 754 lack an evidenced
translation. Ten track PartUp issues [#171](https://github.com/pzfreo/partup/issues/171)
(four), [#173](https://github.com/pzfreo/partup/issues/173) (four) and
[#99](https://github.com/pzfreo/partup/issues/99) (two).

### Independent review

OCCT 7.8.1 reviewed the recordings for all 28 failures and timeouts.
It returned nine passes, four failures, 14 timeouts and one replay crash.
On `sweeps-twisted-15ca7d7c987644df` the replay reached a STEP write
beyond the primary timeout. The judge classified that replay as a crash.
The readers differed on 24 marks and on the reasons for the other four.
The ledger keeps the original marks alongside the comparisons and 163
verified STEP hashes.

### Targeted retest before the full run

The [targeted ledger](https://github.com/pzfreo/partdown-conformance/blob/dd0a6a3fb3e317675173529e58c632e39a8b42e1/results/provisional.csv)
recorded 412 passes among 430 selected IDs. The bowed-wall regression
paused scoring until Paul authorised the full run. All 430 results
repeated, including all 27 empty Boolean passes.

| Selection | Cases | Passed on 0.2.19 | Passed on 0.2.20 |
| --- | ---: | ---: | ---: |
| Prior required and allowed refusals | 181 | 181 | 181 |
| Over-limit fillets ([#253](https://github.com/pzfreo/partup/issues/253)) | 16 | 0 | 16 |
| Other prior failures | 23 | 0 | 8 |
| Prior timeouts | 2 | 0 | 0 |
| Newly translated crossed fillets | 8 | 0 | 8 |
| Geometry controls, including 27 empty Boolean cases | 200 | 200 | 199 |
| **Total** | **430** | **381** | **412** |

The judge recorded 215 geometry passes at 1e-7, 192 required refusals,
five allowed refusals, 16 failures and two timeouts. All 27 empty Boolean
controls passed. The worker recognised the first diagnostic line while
retaining all additional lines. The [public-source audit](evidence/operations.csv)
checked 6,702 case files including siblings. Of the 412 passes, 224
used direct Partdown 2, 188 used inferred Partdown 2 and none used
Partdown 3. Ninety required-refusal cases included hints and 19 included
nearest-edge details. These groups can overlap.

### Reader reproducer

On this [bowed-wall fillet](suite/cases/fillet-rides-a-rod-root-in-a-bowed-wall-34617d97cd82c5a6/step-01.part),
`quiddity::kernel::read_step(&bytes).unwrap().solid_mass(0)` returned
volume 766.195536119126 mm³ and area 547.9077049965721 mm² with 0.7.3
and `None` with 0.7.5. See [the standalone Rust comparison](https://github.com/pzfreo/quiddity/issues/959).
This isolates a reader change. The accuracy of the earlier values remains open.

Reproduce the reader input without running the judge.

~~~sh
case_dir=suite/cases/fillet-rides-a-rod-root-in-a-bowed-wall-34617d97cd82c5a6
"$PARTUP" build "$case_dir/step-01.part" -o target/bowed.step
sha256sum target/bowed.step
# e588b775585e28663cda420cb2d5b892e102a604e53856219a8c3ac0c8cea2c1
~~~

## Historical baseline · PartUp 0.2.19

**4,404 of 5,217 Springcraft 3.1.1 cases passed (84.42%).** On 28 December
2026 the unchanged judge awarded 46 additional passes by required refusal
under [B18](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#L1266-L1301).
The [full run](https://github.com/pzfreo/partdown-conformance/blob/9b1d88b9d6d3b7c39b58759cc746fe65e09212d5/results/provisional.csv)
scored 4,358 (83.53%). The gain is 0.88 percentage points before rounding.
Only those 46 cases were rejudged. The other 5,171 verdicts carry forward
from the same [PartUp build](https://github.com/pzfreo/partup/tree/fa113d9a8fa95248ce3d1e7088039df974921efd).
The [0.2.19 ledger](https://github.com/pzfreo/partdown-conformance/blob/51bd2823af4e5392a339e3da338f9eb5779a1ecf/results/provisional.csv) counts each ID once.

| Verdict | Full run | Provisional |
| --- | ---: | ---: |
| Direct Partdown 2 passes | 1,688 | 1,691 |
| Direct Partdown 3 passes | 0 | 0 |
| Inferred Partdown 2 passes | 2,670 | 2,713 |
| **Total passes** | **4,358** | **4,404** |
| Unsupported | 818 | 772 |
| Failed | 39 | 39 |
| Timed out | 2 | 2 |

The original worker treated specific modelling errors as unavailable
operations. The updated worker recognised 38 invalid requests and eight
failed face moves. The [judge report](results/refusals19.json.gz) records
17 face offsets, eight drafts, eight moves, five variable fillets, five
two-distance chamfers and three self-crossing profiles. All 46 changed
from unsupported to required refusal. No case regressed in the selection.

Direct passes use publicly demonstrated forms. Inferred passes combine
publicly evidenced constructs or rely on inferred semantics. Of all passes,
4,223 met the 1e-7 geometry checks, 176 were required refusals and five
were allowed refusals. The replay changed no geometry or language mapping.

**Public-source audit passed.** All 37 commands and constructs found across
139,273 recorded Partdown files, including siblings and later requests,
have a public source in the [evidence table](evidence/operations.csv).
The audit found zero unsourced commands, forbidden two-solid calls or sketch
products. The 33 drill batches remain unsupported. The separate audit of
42,725 checked-in files also passed.

### Full run comparison with PartUp 0.2.15

Compared with the [0.2.15 ledger](https://github.com/pzfreo/partdown-conformance/blob/186ef902e1d2fc7cd4a226ad00e76a2cd8510ff1/results/provisional.csv),
the original 0.2.19 full run gained two passes and lost 17. The net change was −15 passes
(−0.29 percentage points). The same 818 IDs were unsupported on both builds.

* All 16 `fillet-over-limit` cases changed from required refusal to B18
  failure ([PartUp #253](https://github.com/pzfreo/partup/issues/253)). The [generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/hard.rs#L459-L466)
  requests two simultaneous right-angle rounds of radius *r* across width
  *w*. Each consumes *r* on the common side, so *w − 2r* is negative in
  every case. Both readers recorded acceptance. The recorded requests
  matched the checked-in edits byte for byte. All 16 also wrote STEP
  when built directly. Reproduce one with
  `"$PARTUP" build suite/cases/fillet-over-limit-bde624abdac35e2e/edit.part -o target/over.step`.
* `sweeps-twisted-a158abdd2ac83a75` and `sweeps-twisted-15ca7d7c987644df`
  went from timeout to 1e-7 passes. `sweeps-twisted-b9dd1be5123dbfad`
  lost a pass and `sweeps-twisted-45d01cd83ce270d5` timed out again.
  Both 0.2.19 timeouts occurred during centroid measurement of operand A.
  The previous [#206](https://github.com/pzfreo/partup/issues/206)
  concerned the reverse difference. These timings do not establish a compiler defect.

Quiddity 0.7.3 supplied all primary marks. On the same saved exports for
the 41 failures and timeouts, OCCT 7.8.1 recorded 15 passes, 19 failures
and 7 timeouts. Twenty marks differed. Five further cases had the same
mark with different reasons. Three loft unions failed B17 on Quiddity and
B3 on OCCT. Both sweep timeouts occurred on centroid with Quiddity and
volume with OCCT. The 0.2.19 ledger retains both readings and export hashes.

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
  covers the worker's additional requests.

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
module](worker/measure.rs) uses Quiddity 0.7.5 on that export alone.
The unmodified Springcraft 3.1.1 runner awards the verdicts.

The current run uses [PartUp 0.2.20](https://github.com/pzfreo/partup/tree/659b66d02d796f435bfa0bc09f3dcb47a0fa2a3c)
with default features (`cargo build --release --locked --bin partup`)
and the [worker at dd0a6a3fb](https://github.com/pzfreo/partdown-conformance/tree/dd0a6a3fb3e317675173529e58c632e39a8b42e1/worker).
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

### Reproduce the 0.2.20 targeted check

The worker stores all of PartUp’s stderr. Only the first line determines
refusal or empty Boolean handling. Source, operation, witness and binding
checks still apply. A later hint cannot turn an unknown error into a pass.

The [selection](results/preflight20.py) starts from the post-replay
0.2.19 ledger. It takes all 176 required and five allowed refusals, all
39 failures (including the 16 over-limit fillets), both timeouts, eight
[new crossed fillets](PROVENANCE.md#variable-fillets-on-crossed-cylinders)
and 200 geometry passes. Select the first ID per family in SHA-256 order
until 200 families are represented. Of those controls, 27 recorded empty
Booleans on 0.2.19.

~~~sh
git show 51bd2823a:results/provisional.csv > target/previous19.csv
python3 results/preflight20.py target/previous19.csv > target/preflight.ids
~~~

Sort these 430 IDs by the SHA-256 digest of each UTF-8 ID without the
newline. Distribute them round-robin to four workers and split each
worker’s IDs into batches of 60. Use the release flags above and the
`series` command below. Each batch gets a fresh calibration.
Pass the eight completed batch directories after the previous CSV to
`results/preflight20.py` to audit inputs and compare the pass results. After reviewing the
recorded misses with OCCT, use the following to merge only the selected
rows. The check exits nonzero on a changed pass even when recording
the results.

~~~sh
python3 results/preflight20.py --record target/previous19.csv target/r20/pre20-?-??
~~~

### Reproduce the 0.2.20 full run

Use all 5,217 IDs from `target/previous19.csv` above. Apply the same
SHA-256 ordering and four-way distribution to the complete set. Run 22
batches per worker using `series` with the release flags above. Use
`second-opinion` once on each batch containing failures or timeouts,
saving comparisons beside the original batch with an `-occt` suffix.
The following command audits the recordings and replaces the provisional
CSV. It uses the post-replay 0.2.19 ledger for comparison.

~~~sh
python3 results/public_syntax.py full target/previous19.csv 0.2.20 target/r20/full20-?-??
~~~

### Rejudge historical 0.2.19 saved outputs

Use [revision 51bd2823a](https://github.com/pzfreo/partdown-conformance/tree/51bd2823af4e5392a339e3da338f9eb5779a1ecf)
with Quiddity 0.7.3 for the following historical replay.

The targeted replay used the original 37 source batches under `target/r19`.
The `refusals19` rows identify each source batch in `replay_of`. Keep the
original relative paths because PartUp names the input in its diagnostics.
With the updated release binaries and saved archives, use a fresh output
directory and run

~~~sh
python3 -c 'import csv
for row in csv.DictReader(open("results/provisional.csv")):
    if row["run"] == "refusals19": print(row["id"])' > target/r19/refusals.ids
target/release/partdown-corpus rejudge target/r19/refusals.ids target/r19/recheck target/r19/full19-?-??
~~~

Unlike `run --replay`, `rejudge` reads the saved outputs without launching
PartUp. It matches case IDs to the original order, checks the newly emitted
programs against the saved inputs and uses the first selected batch’s
calibration recording. The 89 requests matched byte for byte, including
43 stock exports and 46 final diagnostics. The judge retained the original
1e-7 tolerance and 60-second limit. Times describe replay only.

### Reproduce the original 0.2.19 full run

Use one ID per line. The original batch is in `run` except for the
`refusals19` rows described above.
The four workers each ran a disjoint series of single-thread batches.
Sort by SHA-256 of each ID, distribute round-robin and group each worker’s
IDs in batches of 60. The judge sorts each batch by ID. Omit the example
replay command when scoring. Run the second reader only on recorded misses.

To audit and consolidate the completed batch directories, including their
original session files and any adjacent `-occt` comparisons, run the following
only when rebuilding the historical ledger. It replaces the provisional CSV.

~~~sh
git show 186ef902e:results/provisional.csv > target/previous.csv
python3 results/public_syntax.py full target/previous.csv 0.2.19 target/r19/full19-?-??
~~~

The prior ledger supplies the evidence categories and regression baseline.
The full check requires every ID exactly once with consistent kernel settings.
Every score comes from the new reports.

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
