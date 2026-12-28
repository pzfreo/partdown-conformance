# Springcraft 3.1.1 · PartUp 0.2.20
Paul named 0.2.20. Pin until he names a successor. Full run conditional on no regression.
PartUp v0.2.20 commit 659b66d02d796f435bfa0bc09f3dcb47a0fa2a3c. Linux x86-64.
Default compiler features, cargo build --locked --release --bin partup. Rust 1.101.0.
Executable SHA-256 967d08247a822495a066f6c92b354213b2120ca8acea8a775aaf8cc4226b0d80
Conformance at this revision. Springcraft a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269.
Seed 1 including NIST. Unchanged judge, 60 s, 1e-7. Quiddity 0.7.5.
Conformance build with cargo build --release --locked --bins --features adapter-v2.
CLI SHA-256 e3d67e81d0604436fe61456679e5d95a930126073aa58f70a56b35b4890d8e90
Worker SHA-256 fe3e6284db917f431fab9790646ba788a0c89bb620a258cb04ef184f07bc49a4
OCCT 7.8.1 helper SHA-256 27a95267e67f78e95f69c16dcbc369ddd041b587449a329c62424d893abca5c4
Use --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference.
Only partup build FILE -o OUTPUT.step. No extension flags or drill pilot.
Worker matches diagnostic line one only. Entire stderr kept. See worker/main.rs tests.
Prior ledger and 0.2.19 hashes at 51bd2823af4e5392a339e3da338f9eb5779a1ecf.
Last same-build provisional 4,404/5,217 (84.42%) includes 46 rejudged refusals.
28 December 2026 targeted check complete. No full run. Regression condition triggered.
Use python3 results/preflight20.py target/r20/previous.csv for the exact 430 IDs.
Sort by SHA-256 of UTF-8 ID, stripe four ways, split into chunks of 60. Use partdown-corpus series.
Eight pre20-L-BB batches under target/r20. Preserve calibration, session-1, reports and order.ids.
All 181 prior refusals retained. All 16 over-limit cases recovered (#253). All eight crossed fillets passed.
Seven spheroids and one tangent-to-axis gained passes with identical exports.
199/200 geometry controls retained including 27 empty Boolean cases. Audited 6,702 Partdown files.
412 passed (224 direct v2, zero v3, 188 inferred v2), 16 failed, two timed out. 32 gains, one loss. Do not publish a mixed-build score.
fillet-rides-a-rod-root-in-a-bowed-wall-34617d97cd82c5a6 lost B1 mass. See README for reproducer.
Same final STEP. Quiddity 0.7.3 returned mass. 0.7.5 solid_mass(0) returned None. Do not switch marks.
Three equal-section lofts still fail with changed reasons. Two twisted sweeps still time out.
OCCT on all 18 misses gave seven passes, three failures and eight timeouts. 16 marks and two further reasons differ.
113 STEP hashes verified. OCCT timed out on the bowed-wall fillet volume.
Review the reader regression before full scoring. The preflight check intentionally exits nonzero on lost passes.
Ledger command in README. Filter by build. 4,787 untouched rows retain 0.2.19 results.
Public language evidence in PROVENANCE.md and evidence/operations.csv. No changes to translation this run.
Whole-solid offsets (149) and height-grid slabs (121) still lack public syntax, see PartUp #257 and #258.
33 sequential drill batches remain excluded. See #259 for unequal closed rims and #264 for spline sweeps.
