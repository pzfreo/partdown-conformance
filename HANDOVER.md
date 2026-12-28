# Springcraft 3.1.1 · PartUp 0.2.20
Paul named 0.2.20. Pin until he names a successor. Paul authorised a full run after the preflight regression.
PartUp v0.2.20 commit 659b66d02d796f435bfa0bc09f3dcb47a0fa2a3c. Linux x86-64.
Default compiler features, cargo build --locked --release --bin partup. Rust 1.101.0.
Executable SHA-256 967d08247a822495a066f6c92b354213b2120ca8acea8a775aaf8cc4226b0d80
Full run conformance dd0a6a3fb3e317675173529e58c632e39a8b42e1. Springcraft a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269.
Seed 1 including NIST. Unchanged judge, 60 s, 1e-7. Quiddity 0.7.5.
Conformance build with cargo build --release --locked --bins --features adapter-v2.
CLI SHA-256 e3d67e81d0604436fe61456679e5d95a930126073aa58f70a56b35b4890d8e90
Worker SHA-256 fe3e6284db917f431fab9790646ba788a0c89bb620a258cb04ef184f07bc49a4
OCCT 7.8.1 helper SHA-256 27a95267e67f78e95f69c16dcbc369ddd041b587449a329c62424d893abca5c4
Use --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference.
Only partup build FILE -o OUTPUT.step. No extension flags or drill pilot.
Worker matches diagnostic line one only. Entire stderr kept. See worker/main.rs tests.
Prior ledger and 0.2.19 hashes at 51bd2823af4e5392a339e3da338f9eb5779a1ecf.
28 December 2026 full run complete. Provisional 4,425/5,217 (84.82%). All 430 preflight verdicts repeated.
32 gains and 11 losses against 4,404 (84.42%) on 0.2.19, including its 46 rejudged refusals.
4,228 geometry passes, 192 required refusals, five allowed. 764 unsupported, 24 failures, four timeouts.
1,707 direct v2, zero v3, 2,718 inferred v2. Audited 139,291 recorded Partdown programs.
All 181 prior refusals retained. 16 over-limit cases recovered (#253). Eight crossed fillets passed.
Seven spheroids and one tangent-to-axis gained passes with identical exports.
Eight bowed-wall fillets and one holed loft lost passes. Same STEP, Quiddity 0.7.3 solid_mass(0) returned values, 0.7.5 None.
See https://github.com/pzfreo/quiddity/issues/959 for standalone reproducer, measurements and hashes.
Three equal-section lofts still fail with changed reasons. Two more twisted sweeps timed out on centroid.
OCCT on all 28 misses gave nine passes, four failures, 14 timeouts and one replay crash.
24 marks and four further reasons differ. Verified 163 STEP hashes. Retain primary marks.
See README for ledger commands. Always compare against a single-build ledger.
Use python3 results/preflight20.py target/r20/previous.csv for the historical 430 IDs. It intentionally flags lost passes.
Sort by SHA-256 of UTF-8 ID, stripe four ways, split into chunks of 60. Use partdown-corpus series.
Eight pre20-L-BB and 88 full20-L-BB batches under target/r20. Preserve calibration, session-1, reports and order.ids.
Public language evidence in PROVENANCE.md and evidence/operations.csv. No changes to translation this run.
Whole-solid offsets (149) and height-grid slabs (121) still lack public syntax, see PartUp #257 and #258.
33 sequential drill batches remain excluded. See #259 for unequal closed rims and #264 for spline sweeps.
Public search and 0.2.20 controls in PROVENANCE.md#partup-0220-syntax-checks. No new mappings.
Indexed finishes (#260) and tube caps (#261) verified. Section spline (#264) still rejected on this pin.
Multi-grid sew (#115) still rejected. No loose STEP tolerance evidenced. Keep all primary marks.
See PROVENANCE.md#named-faces-and-offset-masks and tests/feature_faces.rs. Guide issue PartUp #270.
owners20 reran only 23 shells and 12 offsets with public selectors. All 35 kept 1e-7. See PROVENANCE.md#cap-owners-and-whole-face-rerun.
PartUp #273 covers off-edge picks. See PROVENANCE.md#can-inspect-resolve-springcraft-points for the 18-ID audit. No rescore.
