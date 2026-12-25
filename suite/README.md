# Standalone Springcraft cases

[Direct operation variants](../observed/direct/README.md) exercise fillet, chamfer, shell, sketch offset and extrusion draft under the same Springcraft judge. See the [command inventory](../observed/direct/coverage.csv) for individual cases.

Open [one box test](cases/box-box-e228192c31259d78/index.json). You can compile its [difference](cases/box-box-e228192c31259d78/06-difference.part) directly. It includes both operands and the entire construction. To get a verdict for the case, run the original judge. It also checks the reverse cut, intersection, union and further modelling requests.

Across the 5,217 folders the recorder saw 48,562 requests, including 14,274 repeats. There are **32,899 files in 3,875 cases** containing 31,635 distinct programs. Another 1,389 distinct requests within cases have unsupported reasons. See the [combined report](../results/combined) for results and differences from the previous recording.

## Replay

Use Linux, Python 3.11 or newer and stable Rust. From the repository root, check out Springcraft once and build the judge bridge. The observed feature selects the same kernel capabilities as the live run. Replay needs no translator, public designs, archived STEP exports or reference compiler.

```sh
git clone https://github.com/springcraft-ai/brep-conformance.git upstream
git -C upstream checkout a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
cargo build --release --locked --manifest-path original/Cargo.toml --features observed
python3 suite/run.py --suite suite --driver 'my-driver' --out my-results
python3 suite/compare.py results/combined/live/outcomes.csv my-results/outcomes.csv
```

For PartUp use the default features. The following commands assume a sibling checkout.

```sh
git -C ../partup checkout ec626ea0733bd74c05dd694f780d33728f906f50
bash tools/build_partup.sh ../partup
export PARTUP="$PWD/../partup/target/release/partup"
python3 suite/run.py --suite suite --driver original/target/release/partup-driver --out partup-results
python3 suite/compare.py results/combined/live/outcomes.csv partup-results/outcomes.csv
```

Repeat the same command to resume. The runner replaces the CSV atomically after each completed batch. Interrupted batches run again. Use a new output directory if the configuration, suite revision or files change. Four independent processes run by default. Use `--jobs 1` for a serial run. Each process gives Springcraft one thread. A failed build stays with its case. A native process abort triggers smaller batches to isolate the affected ID.

## Driver contract

The runner splits the quoted command into arguments without a shell. It appends the absolute path to the input and a fresh STEP output path. The driver exits zero and prints exactly one JSON line. Send logs to stderr.

| Response | Meaning |
| --- | --- |
| `{"step":true}` | The requested STEP file was written. |
| `{"empty":true}` | The operation succeeded with no material left. |
| `{"refused":"message"}` | The compiler declined the construction. |
| `{"crash":"message"}` | The compiler or driver broke. |

Only a STEP response may leave a file. A nonzero exit or malformed response is a crash. The driver process group has a 60-second deadline per invocation, adjustable with `--timeout`. The [PartUp driver](drivers/partup.rs) recognises the exact final-cut empty diagnostic only for the same three operations as the live worker. All geometry checks still belong to Springcraft.

Use `--compiler-version 'name and revision'` to identify a compiler explicitly. Otherwise the runner asks the driver for `--version` and reports an unavailable version as unreported. The metadata also includes the driver executable digest, suite revision and input digest, seed, tolerance, Springcraft and Quiddity versions. Both STEP readers share the dependency pinned in [Cargo.toml](../Cargo.toml).

## Files and results

[Inventory](inventory.csv) covers all 5,217 original IDs. Each folder has an index, even for excluded cases and cases that Springcraft can reject before asking for a build. The 428 exclusions keep their original reasons. The 179 STEP fixtures and 249 cases requiring an unverified rejection policy receive no credit.

The recorder logs each modelling request before compilation and writes the ordered index on the case reset. Repeated identical requests reuse one file within that case. The key is lowercase SHA-256 over UTF-8 JSON with sorted object keys and compact separators. STEP text becomes `"<step>"` before hashing. The operation name is the primitive kind, edit action or operation. An untranslated request has an unsupported reason. A request absent from the index returns `unsupported: no program recorded`. There is no translation fallback. The separate calibration session contributes no files or verdicts. Calibration timings are unavailable for this replay.

In the isolated follow-up trials a step may also name a `tool`.
Keep that sibling Partdown 2 source beside the entry in `file`.
Compile the entry directly. It loads the cutter with `use` and
`cut(import: …)`. Each case folder is self-contained. Replay checks
the tool filename against the SHA-256 of its contents and rejects
missing files and symlinks. For nested cuts, keep every sibling in
the same directory. Replay follows the generated imports recursively
and checks each referenced filename and digest. The [placement controls](../diagnostics/attached-cutter/)
give independent constructions. The published recording has no such
dependencies.

Springcraft runs its original seed-1 checks at 1e-7. The CSV has one row per ID with category, outcome, original result and reason. A pass can be a strict geometry pass or a refusal permitted by Springcraft at a limit. Compare by ID with `compare.py`. Rows of the table are the first run and columns the second. It lists every changed or missing ID and exits nonzero if outcomes differ. The [historical reports](../observed/reports) remain available.

## Record again

Only maintainers refreshing the files need the observed translator. The combined translator tries the original rules first and calls the earlier family translators only for unsupported requests. Leave PARTDOWN_FAMILY_PILOT and PARTDOWN_SECTIONS_TRIAL unset. Keep experimental features off. Use fresh output directories.

```sh
python3 suite/capture.py --suite /tmp/new-suite --compiler "$PARTUP" --out /tmp/live
diff -qr suite/cases /tmp/new-suite/cases
python3 suite/compare.py results/combined/live/outcomes.csv /tmp/live/outcomes.csv
python3 suite/audit.py
python3 suite/test_suite.py
```

The bridge sends the judge's actual corpus order to the worker. At the end of each batch the runner checks the reset receipt against the ordered judge report. The audit checks every program against the historical archive or the exact paths and hashes in [additions.sha256](additions.sha256). CI checks the full list of changes from the historical run and requires identical verdicts and result tiers for the combined recording and replay. No source matching is needed to choose which document belongs to a request.

### Multiple sibling cutters

For an isolated operation with two distinct imported tools, the first
file is listed under `tool` and the remainder in `additional_tools`.
Keep each in the entry program's directory. Replay checks every
filename against the SHA-256 digest of the corresponding file and
requires a unique import in the entry program. Missing, altered,
duplicate or symlinked cutters invalidate the archive. The original
single-tool format remains unchanged.
