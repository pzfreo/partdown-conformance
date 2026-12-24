# Testing UpPart with Springcraft’s own B-rep runner

The question is whether the exported STEP file describes the part requested. Springcraft supplies the cases, maths, tolerances and final verdicts. The adapter translates each geometry request into Partdown 2, invokes UpPart, then reads the exported file with Quiddity. SpringRep builds the geometry inside UpPart. Quiddity uses a separate implementation to measure it. This is a third-party run of the upstream tests, with no claim of certification or official leaderboard entry.

See the [published results](RESULTS.md), [case index](springcraft.csv) and [Partdown guide](PARTDOWN.md).

## Scope

The runner uses [brep-conformance 3.1.1](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269), seed 1. The [inventory](coverage.tsv) preserves every original ID. Selection is fixed before looking at outcomes.

| Group | IDs | Treatment |
|---|---:|---|
| Existing collection | 2,067 | 1,954 regular cases, 54 pattern cases and 59 tests of required rejection |
| Additional cases | 2,781 | All remaining generated cases outside the STEP category that do not require rejection. The runner can judge some cases even when the static translator has no single expected answer. |
| STEP input | 179 | Excluded. UpPart starts from Partdown. This includes 33 NIST files. |
| [Unmapped invalid inputs](original/unmapped-invalid.ids) | 190 | Excluded. An invalid shape can become valid during translation, or require an operation with no mapping. |

The invalid list contains seed-1 cases with the upstream `refuse` flag and a blank programs column. The 59 mapped cases run separately. They require a recognised invalid-input diagnostic with no STEP output. An unsupported operation, timeout or unrelated compiler error cannot earn a rejection pass.

## How it works

The [Rust adapter](original/src/main.rs) implements Springcraft’s Kernel interface. It calls the original generate::cases and run::run functions. The [worker](tools/live_build.py) receives geometry and operation parameters only. Expected values, case IDs and verdicts stay with the runner. Each build starts with no output file. The adapter reads each successful export before the next request can overwrite it.

The runner can request new builds with operands reversed, moved or repeated. It can inspect validity, volume, area, centroid, inertia, bounds, point membership and ray intersections. Each measurement uses the STEP that UpPart wrote. The runner decides which checks apply and how far each measurement may differ. Its strictest tier is 10⁻⁷ mm, with quantity-specific bounds. That tier does not guarantee every coordinate is accurate to 10⁻⁷ mm.

## Where the verdict comes from

The [upstream runner](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L5531) calls the [adapter](original/src/main.rs) as a kernel. It cannot call UpPart directly because UpPart accepts Partdown and emits a file. For example, [Springcraft compares point membership](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1765) with its own model. Its [point request](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L272) goes through the adapter to the STEP reader. There is one verdict per case in each run. The [standalone collection](SCORING.md) has a separate, smaller set of checks for comparing exported files.

## Nested operands and the separate point-selector trial

For the point-selector trial with current UpPart, build the compiler with `--features experimental`. The default compiler rejects coordinate picks. See [experimental](experimental/README.md) for the separate trial suite.

A compound right operand such as `A − (B − C)` is now expressed with named sweep tools and explicit solid operations. The adapter preserves operand order when generating those names. The shared run disables the positional edge extension even if the calling environment enables it. The separate [export comparison](SHARED.md) uses the unchanged static collections.

The [965 trial IDs](original/edge-boolean.ids) were selected from [the previous case index](https://github.com/pzfreo/partdown-conformance/blob/b96dd868dfb5d32550a74d2a454a70334871a300/springcraft.csv) before running the new code. They comprise 809 edge-selection gaps and 156 compound-right-operand gaps. The trial uses the same compiler, STEP reader and upstream checks. When existing selectors cannot express a blend it can also issue `edges(at:[[x,y,z], ...])`. This is an UpPart extension. It selects physical edges of the current body using world-space positions. Multiple points on one edge select it once. Selection is checked before applying each operation. A failed compile is never retried with different geometry.

After the full run below, the following command creates a new trial directory with raw JSON, a log and the paired CSV. See [trial versions and results](EDGES.md). Add `--followup` with a new output directory to exercise only the 32 follow-up cases. The 965 IDs overlap the main run. Never add the two pass counts together.

```sh
python3 tools/edge_trials.py original-results edge-results --jobs 7
```

## Reading the results

- The tests cover the translation, compiler, STEP export and independent reader together. A failure needs investigation before assigning it to a component. A passing case covers only the checks actually performed.
- Transformations use placed Partdown geometry. Some edge edits use equivalent profiles. Immutable operands test the adapter’s retained inputs. For B28 the batch and one-at-a-time requests each build a fresh final file. Both use sequential Partdown features. Intermediate features in the incremental pattern are accumulated until the runner asks to measure the result. This tests the final geometry and gives no independent comparison of two kernel algorithms.
- A valid empty intersection can leave no solid to export. The adapter reports the refusal. It never invents an empty STEP or substitutes a calculated volume.
- UpPart has no STEP import here. Springcraft’s separate STEP round-trip check, mesh, topology and other unavailable APIs remain untested. See each JSON report’s unsupported list. A skipped check earns no measurement. The upstream judge can still pass the case.
- A pass by required or permitted refusal is reported separately from geometric success. A failure at the strict tier stays a failure even if the result meets a looser tier.

## Reproduce

From the repository root on Linux with stable Rust and Python 3.11+, use fresh checkout directories.

```sh
git clone https://github.com/springcraft-ai/brep-conformance upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
git clone https://github.com/pzfreo/uppart compiler
git -C compiler checkout --detach 5c9806059b7855b6db8dfd73a29e10e717c68f52
cargo build --locked --release --manifest-path compiler/Cargo.toml --bin uppart
CARGO_TARGET_DIR="$PWD/target" cargo build --locked --release --manifest-path original/Cargo.toml
export PATH="$PWD/compiler/target/release:$PATH"
python3 tools/test_original.py uppart
python3 tools/original.py smoke-results --smoke
python3 tools/original.py original-results --jobs 7
```

The regression test requires all [54 edge cases](original/edge-regression.ids) to pass the strictest tier with both B45 checks present. B45 compares reversed selections and one edge at a time with the original blend. The adapter retains the edge history for equal-size edits of distinct vertical corners or opposite circular rims. Every intermediate request compiles a fresh file. The final Partdown design uses the accumulated corners or rims in one sketch or selector. This exercises the adapter’s translation of the sequence. It cannot establish that SpringRep’s native in-memory editing behaves the same way.

The control first runs `box-box-02fad487a9843fd9` normally. A temporary wrapper then removes the outside-cut option, changing intersection into subtraction while still exporting a readable solid. The test requires the original runner to fail the altered geometry.

The full command requires a new output directory. It exits 1 after writing reports if any selected case did not pass. Raw JSON retains Springcraft’s checks, limits, outcomes and reasons. The CSV indexes every ID, including exclusions. To rebuild the tables from existing JSON, use `python3 tools/original.py original-results --summarize`. The command checks the suite version, tolerance and exact membership of each group.

The [GitHub workflow](https://github.com/pzfreo/partdown-conformance/actions/workflows/springcraft.yml) runs the control and smoke test on relevant changes. Run it manually with **full** selected for all 4,848 IDs. It uploads reports even when the strict gate fails.
