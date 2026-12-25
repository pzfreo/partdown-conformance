# Partdown STEP comparison v1

Use Python 3.11 or later and stable Rust with Cargo. Extract to a fresh directory. Run the commands from that directory. The first build needs access to the locked crates.

1. Verify the files with `sha256sum -c SHA256SUMS` on Linux or `shasum -a 256 -c SHA256SUMS` on macOS.
2. Give the producer only the 5,452 unchanged expanded/*.part files. Export to a fresh folder named shape-steps, with matching filenames ending in .step and units in mm. Keep the exact producer version and build log separately. Do not provide the manifest or baseline to the producer.
3. Replace VERSION below with the release used. Use a new results folder each time.

```sh
cargo build --release --locked
python3 tools/compare_exports.py expanded shared/partup-expanded.json shape-steps comparison --producer "ShapeKit VERSION" --jobs 4
```

Read comparison/comparison.csv and comparison/candidate.json. Exit code 1 is expected for incomplete or failing results, including unobserved rejection tests. A crash without reports is an execution error. The CSV baseline is PartUp ee2141775528b86539a5d4f0cff24435e57bbf7a. The candidate column is the other producer. See SCORING.md for the checks.

Count positive programs with candidate status pass out of 5,393. Missing outputs remain in that denominator. PartUp passed 5,324. Report the 59 reject programs separately. Their manifest entries have reject=true. An absent export is unobserved and a STEP from an invalid program is accepted-invalid. Only explicit rejection evidence can establish a correct refusal. PartUp passed 59 with recorded diagnostics. The archive contains no ShapeKit results.

To reproduce the PartUp run with the pinned compiler on PATH, use a fresh output directory.

```sh
python3 tools/check_partdown_cases.py expanded steps --build --compiler partup --report results.json --jobs 4
```

The [benchmark repository](https://github.com/pzfreo/partdown-conformance/tree/main/benchmark/v1) documents the failure investigation. The adapter and scoring scripts in this kit are frozen. Compare both producers with this same version.
