# Springcraft 3.1.1 · PartUp 0.2.14
Paul named 0.2.14. Pin it until he names a successor. No new full-suite run.
PartUp 99730bbf8c6582e8722b20e01cba9f0f4ea74ce1, Linux x86-64, cargo build --release --locked --bin partup.
Executable SHA-256 b72180cdcab4d610217ca5408eb1d66a85c240193e2ad2802363562b79da8d51
Conformance 233795abb7d688eed469d81f19394525a1b10828, Springcraft a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269.
Seed 1 with NIST. Quiddity 0.7.3. Unchanged judge, 60 s, 1e-7. No drill pilot.
Build with cargo build --locked --release --bins --features adapter-v2.
CLI SHA-256 0dc247af08b7604ebae386b5c44286d37f6a051a4d8968ec1eb2f018affd9444
Worker SHA-256 8f9a8d578335ba41b456cd80b4120a5f42ca1acf6b56d9c6f72fb184b99ae853
Use --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference.
Use sibling imports and cuts, reimport combined stock before face selection, use & for sketch intersection.
Exclude two-solid calls and sketch products. See PROVENANCE.md and evidence/operations.csv.
Complete release check, 2,272 previous misses and 200 controls from separate families.
Kept 107 still-passing controls and filled 93 vacancies by SHA-256 of ID. All 200 passed. No expansion.
Order controls then misses by SHA-256 within each group. Stripe four ways, then chunks of 40.
64 complete single-worker reports in target/r14. Discarded incomplete attempts. Never count a case twice.
Previous CSV at 233795abb. Rebuild with the command below from the repository root.
python3 results/public_syntax.py release target/r14/previous.csv 0.2.14 target/r14/check14-?-??
Provisional 2,385/2,472 on 0.2.14 only. 160 v2, 0 v3, 2,225 inferred v2. Gained 2,185, lost zero in sample.
63 unsupported, 22 fail, 2 timeout. Keep the other 2,745 records on 0.2.12 and never publish a mixed score.
OCCT checked all 24 failures/timeouts once. 8 passed, 5 failed, 11 timed out. Retain the primary marks.
Lower priority OCCT replays ran alongside primary checks. Three loft failures differ in reason, one timeout in call.
Open PartUp issues by affected ID count are #199 (5), #198 (2), #200 (2).
Existing closed threads with remaining symptoms include #171 (4), #173 (4), #149 (3) and #99 (2).
Review 46 unsupported invalid-input diagnostics separately. Preserve the original judge and tolerances.
For the next release run the selector with the current CSV and version, omitting batch directories.
Expand any broken control to its family. For translator changes compare both primary files and later requests.
Follow-up from 7acbb8996. See PROVENANCE.md for the axis scaling check. Same PartUp and flags.
Export transform-limits IDs sorted by ID before and after. All 16 gained moved.part. Base files unchanged.
Run first 3 as scale14-sample and next 13 as scale14-rest. All 32 recorded programs matched exports.
Follow-up CLI SHA-256 05c46e8cfa74c3d1d1571e52ab09147e338fdc6227d6fc6aec34a5db70d728df
Follow-up worker SHA-256 6287fbbe5d44a138e86ad2663a404ef57b7a04f08853045d5ad5e411c3cfa85d
15 new inferred v2 passes. Quiddity failed classification on transform-limits-fe30f5a3c74b43ae. OCCT passed once.
0.2.14 provisional 2400/2488 tested (160 v2, 0 v3, 2240 inferred). 2729 records remain on 0.2.12.
850 outstanding, 762 blocked plus 88 tested. Updated PartUp #115 on sew diagnostics. No loose STEP claim.
