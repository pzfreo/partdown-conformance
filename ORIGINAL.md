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
git -C compiler checkout --detach a9b655ac60c881618e289a1b4114a1035a7e7deb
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
