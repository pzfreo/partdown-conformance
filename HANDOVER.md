# Springcraft 3.1.1 · release work
PartUp 0.2.9 only until Paul names another release. Linux x86-64, default features, cargo build --release --locked.
Commit faf429f934e9eb31b754502378f3c8036a895d45
Executable SHA-256 e009f9d5babd4ea5831d47f2c18e804052572f01de37ba2d00e4cf0241c56381
Upstream a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269, seed 1, NIST included, Quiddity 0.7.3.
Frozen 0.2.7 remains 3,770/5,217. Keep that archive intact.
Single full run on 0.2.9 · 3,960/5,217 (3,909 v2, 0 v3-only, 51 inferred), 27 fail, 1 refused, 1,227 unsupported, 2 timeout.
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
Full run completed once with four workers. Do not repeat. See full_outcome and full_result in the CSV.
Report SHA-256 c850457d0e389d488b74d7b67eee765dd3e7a2ce3bcc0d78185ddd2cd5ae3d9c
Worker SHA-256 f390a673e1977ba0f0424772235327a0feb029946c07e1b7e482269e9f079e56
CLI harness SHA-256 7b259b74b3e018dcb2fad15ea106fd3eb8f519aef863a55ef4e7a4a51d7f4627
Open PartUp issues by missing cases: #114 (24), #113 (6), #171 and #173 (4 each), #174 and #178 (3 each), #169 (1).
Closed issues still relevant on 0.2.9: #99 (82), #109 (64), #170 (10), #149 (3). All eleven updated.
Loop 5 parallelised long spline quadrature without reordering sums. Four affected cases passed at 1e-7.
All 22 prior completed mass readings matched exactly. Both full-run timeouts recovered in parallelrun.
Worker SHA-256 d9a98293b2844ee63b192ae95e7b27eb46b2410a3f61d9f021a1be65a18bf585
Provisional 3,962/5,217 (3,911 v2, 0 v3-only, 51 inferred). +192 vs frozen, no losses. Do not publish as full.
Loop 6 tested only the 470 changed v2 programs on 0.2.9. All unsupported before export. No score change.
Use --features adapter-v2 for these probes. See PROVENANCE.md and evidence/operations.csv for inference.
The inferred build uses v3 for 197 alternatives (51 passes). The other 273 now have v2 programs.
After merge run python3 results/release.py adapter target/adapter/changed.ids target/adapter/{smoke6,extra6,rest6}
The adapter columns retain the v2 diagnostics. 778 still blocked on syntax. No new issues filed.
PARTUP=/path/to/partup cargo run --release --locked --example adapter_v2 -- NEW_DIR
Three baseline controls pass and ten feature controls reject on 0.2.9. These do not score.
Adapter worker SHA-256 d99eb7c425f4765fbce04d515a465aeadd4cc710eb7c993de51f08ca2256a146
Adapter CLI SHA-256 3ed20fed5e1eb9eb3232e4e9d08a46468441bc2c2c88a7b9727140a4fe6f3271
