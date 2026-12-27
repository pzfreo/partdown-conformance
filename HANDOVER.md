# Springcraft 3.1.1 · PartUp 0.2.12
Paul requested the latest release. Pin v0.2.12 until he names a successor.
PartUp ef222620047c1a018a37cc80d388e647e1e7d84e, Linux x86-64, default cargo build --release --locked --bin partup.
Executable SHA-256 773d90cf7931d6dcb36dabdaf41ea15cb9454bf79c6878acf14ea2bb8d7df0aa
Springcraft a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269.
Seed 1 including NIST. Quiddity 0.7.3. Unchanged judge, 60 s, 1e-7. No drill pilot.
Build with cargo build --locked --release --bins --features adapter-v2 for this run.
Boolean CLI SHA-256 139c1e92a2a3e5a943460c6b94a88437e194b78b7fa6ec9b7c7d1fa06e5cd6c9
Boolean worker SHA-256 b2196d4f5bbd85dd891fcc51520cad2918957b5797bec315c1be3f8996aed349
Sketch CLI SHA-256 992b15f41aec7a10b681f726c554c248d138466c68ad1b8b23ae6e7361d271f2
Sketch worker SHA-256 2a7274343dc5089ae8c37b6bced46f5535b9f53afc4f91c8d986fcee0c6a2f58
Use --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference.
Full compiler run at aa0cc9d05 complete. Do not repeat. Its marks are historical.
2,513 passes used two-solid extensions. Shape products add eight more distinct passes. Never count those recordings toward Partdown.
Use sibling imports, imported cuts and reimport combined stock before face selection.
See PROVENANCE.md and evidence/operations.csv. Audit with python3 results/public_syntax.py check suite/cases.
The checked-in default suite and the adapter-v2 release export have different coverage.
2,485 Boolean and arithmetic changes plus 88 additional IDs from judge requests, striped four ways.
Use & for sketch intersection. All 30 sketch cases rerun, superseding 19 of the first group.
Carry forward the other 2,633 cases on 0.2.12 only after scanning their recorded programs.
The original CSV is at 3ecb3f5a1. Exports are target/adapter/v2 and target/amp/new.
Rebuild with python3 results/public_syntax.py merge target/public/previous.csv target/adapter/v2 target/amp/new target/r12 target/public/run{0..3} target/amp/sketch
OCCT replays fail and timeout only. Never replace the primary mark.
Next release select all complete misses and the same sample from the CSV. Expand any broken families.
Compare translator exports with python3 results/release.py changed OLD NEW and check follow-up requests.
Provisional 2,167/5,217 on 0.2.12. 1,700 v2, 0 v3, 467 inferred. Zero extension-dependent passes.
Of 2,521 earlier passes using extensions, 317 recovered and 2,204 lost. Zero gains.
1,577 refused, 1,461 unsupported, 4 failed, 8 timed out. See results/provisional.csv.
#193 additive import, #194 missed cuts, #113 tangent cavities and #195 sibling limit overlap.
OCCT passed three centroid timeouts and timed out on four B15 failures. Three volume timeouts agreed.
One sweep has no STEP. Another replay crashed on an unrecorded second call. Both primary timeouts stand.
Both isolated sweeps built in under 20 s. No reproducible compiler timeout. Never substitute those exports.
The optional CLI gap control still fails on #194. Recheck after a compiler fix.
