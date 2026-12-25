# Comparing STEP exports from Partdown compilers

The same designs can be built on separate machines. The comparison uses the same expected geometry and independent reader for both producers. No ShapeKit result has been recorded. This workflow starts from existing STEP files, so it requires no access to a compiler’s implementation.

Follow [CLEAN_ROOM.md](CLEAN_ROOM.md). The shared test measures candidate files against independently calculated answers. Run private producer comparisons in a dedicated validation session. Keep private comparison files, results and logs out of development and mathematical test workspaces. Transfer the standalone tools, frozen reader and independent inputs to the validation workspace.

## The 387-case run

1. Give the second producer the unchanged files in `cases/`. Keep each filename stem. For example, export `case-0000.part` to `second-steps/case-0000.step`.
2. Use a fresh output directory. Leave failed exports absent. Keep the producer version and its diagnostic log.
3. From this repository build the reader with stable Rust, then run the comparison with Python 3.11 or newer. Replace the producer label with the actual name and release.

```sh
cargo build --release --locked
python3 tools/compare_exports.py cases shared/partup.json second-steps comparison --producer "ShapeKit VERSION"
```

Open `comparison/comparison.csv` to find each design, outcomes and measured volume and area. `comparison/candidate.json` includes the expected values and tolerances. Output directories must be new. The command exits 1 after writing the report if any candidate program did not pass. Missing exports are recorded separately. An entirely empty or wrongly named directory is rejected.

The reference run used [PartUp 67b7b37](https://github.com/pzfreo/partup/tree/67b7b374c783b1c1406b3c257112bf198a5f4da4) without point selectors. It passed 386 of 387. Case 0365 gave an empty intersection and no STEP solid. A second read of those files reproduced all 386 passes and recorded one missing output. The benchmark compares each export against analytical checks. Agreement between producers alone cannot establish correctness.

The following command generates your own baseline with the same compiler interface.

```sh
python3 tools/check_partdown_cases.py cases baseline-steps --build --compiler partup --report baseline.json --jobs 4
```

Then replace `shared/partup.json` with `baseline.json` in the comparison command. Use the same snapshot for both runs. The comparator checks each manifest entry against the baseline.

## Larger collection

Use the [rebuilt programs and matching report](results/README.md) together. Score 5,393 positive programs separately from the 59 invalid inputs.

```sh
(cd results && sha256sum -c SHA256SUMS)
tar -xzf results/expanded.tar.gz
gzip -dc results/partup.json.gz > previous.json
python3 tools/compare_exports.py expanded previous.json second-expanded expanded-comparison --producer "ShapeKit VERSION"
```

For the frozen comparison use [v1](benchmark/v1/README.md), with PartUp ee21417. Follow START-HERE.md in that archive.

The earlier, unversioned comparison bundle comes from the earlier [PartUp a9b655a](https://github.com/pzfreo/partup/tree/a9b655ac60c881618e289a1b4114a1035a7e7deb) run. It passed 5,383 programs including the rejections. A missing file alone cannot establish correct rejection. Report negative inputs separately as unobserved unless supported by diagnostics. Never add the two collections together.

## Publication

These are independent Partdown translation results. The live Springcraft adapter and the optional PartUp point-selector experiment have separate scores. Springcraft’s [adapter contract](https://github.com/springcraft-ai/brep-conformance/blob/main/doc/contract.md#what-an-adapter-may-do) requires direct calls to the kernel, with specific exceptions. Its [registry rules](https://github.com/springcraft-ai/brep-conformance/blob/main/doc/process.md#the-registry) reserve proprietary kernel registration to the owner. An independent comparison in this repository does not register either compiler.
