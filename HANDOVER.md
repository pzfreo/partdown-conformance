# Springcraft 3.1.1 · PartUp 0.2.12
Paul requested the latest release. Pin v0.2.12 until he names a successor.
PartUp ef222620047c1a018a37cc80d388e647e1e7d84e, Linux x86-64, default cargo build --release --locked --bin partup.
Executable SHA-256 773d90cf7931d6dcb36dabdaf41ea15cb9454bf79c6878acf14ea2bb8d7df0aa
Conformance aa0cc9d0515eda2bf9014ae3c3422ba5d8b3d412, upstream a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269.
Seed 1 including NIST. Quiddity 0.7.3. Unchanged judge, 60 s, 1e-7. No drill pilot.
Build with cargo build --locked --release --bins --features adapter-v2 for this run.
CLI SHA-256 3ed20fed5e1eb9eb3232e4e9d08a46468441bc2c2c88a7b9727140a4fe6f3271
Worker SHA-256 d99eb7c425f4765fbce04d515a465aeadd4cc710eb7c993de51f08ca2256a146
Use --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference.
Full 0.2.12 run complete. Do not repeat. One primary mark per ID across eight disjoint single-worker reports.
In target/r12 the test shards cover 477 complete misses, 200 fixed passes and 51 previous v3 passes.
All 251 prior passes held. The rest shards cover the other 4,489. Source CSV order striped four ways per set.
SHA-256 of target/r12/reports.sha256 is 9a0d79d5f5b3dc166ff31d77a38f130f09d4b1a1faa72aa76869b285e8800b07
Rebuild ledger with python3 results/release.py release12 target/r12/previous.csv target/r12/{test,rest}{0..3}
Previous CSV is results/provisional.csv at aa0cc9d05. Historical release.py modes are for 0.2.9.
Provisional 4,371/5,217 (3,956 v2, 0 v3-only, 415 inferred v2). 837 unsupported, 8 fail, 1 timeout.
Compared with 3,962 on 0.2.9 provisional, 413 gained and 4 lost. Frozen 0.2.7 remains 3,770.
All 13 standalone examples/adapter_v2.rs controls passed outside the score.
All 470 adapter cases use v2. See PROVENANCE.md and evidence/operations.csv. 778 still lack mappings.
PartUp #171 and #173 cover four pocket cases each, #149 and #190 three each, #99 two seam picks.
Only #190 newly filed. Added evidence to the other four closed threads. Seam behaviour inferred.
Five turned spline chamfers have ambiguous B15 classifications. OCCT timed out on their volumes.
One twisted sweep timed out in both readers during volume measurement after STEP export. OCCT never replaces primary marks.
Review 46 unrecognised B18 diagnostics including three lost profile rejections. Keep the judge unchanged.
Next release select all complete misses and the same sample from the CSV. Expand any broken families.
Compare translator exports with python3 results/release.py changed OLD NEW. Rerun affected cases only.
