# Springcraft 3.1.1 · release work
PartUp 0.2.9 only until Paul names another release. Linux x86-64, default features, cargo build --release --locked.
Commit faf429f934e9eb31b754502378f3c8036a895d45
Executable SHA-256 e009f9d5babd4ea5831d47f2c18e804052572f01de37ba2d00e4cf0241c56381
Upstream a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269, seed 1, NIST included, Quiddity 0.7.3.
Frozen 0.2.7 remains 3,770/5,217. Keep that archive intact.
Provisional loop 4 · 3962 passes (3911 v2, 0 v3, 51 inferred), 27 fail, 1 refused, 1227 unsupported.
See results/provisional.csv for each build and evidence/operations.csv for the operation review.
Paul cleared phone #180 and closed-shell placement. Count closed shells as inferred.
All other exclusions in AGENTS.md continue. Never enable --pilot-batch-drill.
Use python3 results/release.py for the release subset. 200 IDs span 200 of 327 passing families.
Run expand RUN_DIR for additional family IDs. The 199 complete frozen misses include 147 previous follow-ups.
Use cargo build --release --locked --bins --features inferred for the v2+3 worker and exporter.
Default features preserve the frozen v2 serializer. Export into a fresh directory for byte comparisons.
Run python3 results/release.py changed OLD_DIR NEW_DIR for a translator change.
Use --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference.
For incremental runs use one thread to preserve failure-only OCCT replay.
Merge judge directories oldest first with python3 results/release.py merge INFERRED_IDS RUN_DIR ...
OCCT diagnoses failures only. Its marks never replace Quiddity results.
Loop 1 added 37 shells and 6 two-distance chamfers. See #99 and #109 for point selectors.
Loop 2 measured empty-intersection polyhedral gaps and trimmed revolution membership. Six gap and two B15 gains.
Loop 3 assigned wall-first rim setbacks to the correct sides using cap-first syntax. Eight additional passes.
Loop 4 matched located refusal diagnostics with or without the kernel prefix. All 154 affected checks passed.
