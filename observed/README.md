# Original Springcraft cases using observed Partdown syntax

The unit of comparison here is one original **Springcraft brep-conformance 3.1.1** case, seed 1. A single case can request a series of different builds, transformations, measurements and comparisons. A case gets one verdict from the [upstream runner](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs). The [frozen evidence suite](../evidence/README.md) separately measures individual programs. The shared examples overlap those programs.

For new compiler comparisons use the [standalone suite](../suite). It records each request during the live run. The source archive and reconstructed links below are retained for historical comparison.

## Current results

See the [combined recording](../results/combined) for the full rerun after the first three pilots. The [sections trial](families/sections) remains separate. For an exact reproduction of the earlier translation below use conformance commit 33f6b78b.

## Historical results

**2,793 of 5,217 original cases passed (53.54%).** Of those, 2,781 passed at the strictest geometry tier of 1e-7. The other 12 were fillets at a limit where the original judge accepts refusal. A further 26 failed checks, 11 were refused without credit, 1,959 were unsupported and 428 were excluded. No crashes occurred. This measures the adapter and native compiler at that revision. It does not establish an upper bound on Partdown.

The [family pilot](families) tested three examples from each of 38 groups. Four groups advanced to broader testing and passed 117 of 118 cases. These pilot results are separate from the published score.

The [three largest families](families/largest) yielded 13 additional strict passes across 188 pilot attempts. Only joined solid edges passed all three initial samples.

The [edge and conic pilot](families/rims) added 50 distinct strict passes in isolation. Partial selections passed 48/96 and curved edges passed 2/3. The published score is unchanged.

| Original group | Passed | Failed | Refused | Unsupported | Excluded | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Booleans | 1,446 | 13 | 1 | 34 | 0 | 1,494 |
| Constructions | 146 | 1 | 6 | 342 | 94 | 589 |
| Fillets | 323 | 10 | 4 | 936 | 75 | 1,348 |
| Modifications | 359 | 0 | 0 | 366 | 47 | 772 |
| Queries | 357 | 2 | 0 | 0 | 0 | 359 |
| Chamfers | 139 | 0 | 0 | 248 | 33 | 420 |
| Engineering parts | 23 | 0 | 0 | 33 | 0 | 56 |
| STEP | 0 | 0 | 0 | 0 | 179 | 179 |
| **Total** | **2,793** | **26** | **11** | **1,959** | **428** | **5,217** |

Of the 2,067 IDs represented in the frozen benchmark, 1,855 passed the full test. Of the other 3,150 IDs, **938 passed**. These include 297 queries, 300 modifications, 240 fillets and 101 chamfers. All 30 plane splits and all 56 box drafts passed.

The latest run added 182 passes over the [2,611 baseline](https://github.com/pzfreo/partdown-conformance/tree/a59263a/observed). All came from the previously unmapped group, which rose from 756 to 938 passes (29.78%). The gains comprise 125 fillets, 37 modifications and 20 chamfers. Of these, 181 met the strict geometry checks and one was a permitted refusal. No pass was lost. Each new pass has an exact source match for the starting solid and every edit in the original pose. There are 85 one-edit cases and 97 two-edit cases.

Eight previously unsupported fillets with nearly equal corner and rim radii now reach the compiler without passing. Four were refused during construction and four failed on ambiguous STEP point classification. The four exact-equality cases in that family passed.

The remaining 48 Boolean cases include 30 unsupported conic profiles, four unsupported thread runouts, 13 failed checks and one refusal.

The [387 shared examples](../examples) each test one intersection. All passed that check, and 386 passed the entire original case. For [case-0345](../examples/case-0345.part) Springcraft also reversed the operands. The reversed construction failed validation because an edge was approximately 1.125e-7 mm off its surface. Keep the refusal in the original score.

The [raw judge report](reports/judge.json.gz) covers 4,789 IDs. [All 5,217 outcomes](reports/outcomes.csv) include the exclusions. The archive contains 31,245 distinct programs. We matched at least one source to 3,827 IDs, including every passing case. For 1,034 of those IDs the available files cover only a portion of a test or the test did not pass. No points are awarded for file presence.

## Scope

The language basis is UpPart's [audit of 326 public design files](https://github.com/pzfreo/partup/blob/62762f6/docs/language-audit.md). OBSERVED describes support in these designs. Authorship of every file by Claude is unverified, and this is an independently derived subset without an official Anthropic grammar. Neither another Partdown compiler nor its outputs supply language rules.

The worker receives only modelling requests. It converts the requests to sketch and sweep parameters, rewrites the history and applies the [evidence validator](../evidence/tools/split.py) before every compilation. The only Partdown programs passed to the compiler are the validated results. The compiler uses default features. Coordinate edge picks, direct edits, control geometry commands and STEP imports are disabled. The [experimental trial](../experimental/README.md) has its own inputs and score.

- Each plane split uses a finite cut in an orthonormal frame (R030a, R031a, R069). The normal points toward retained material. The cutter covers the stock using its dimensions and distance from the plane origin. Each half is built independently.
- The intersection with a finite extrusion clips the ends and subtracts the complement of the profile. The sketch uses ordinary region operations (R034, R053) and inward cuts with explicit starts (R070). A hollow box cutter can be partitioned into six slabs.
- For a compound tool, the adapter first tries to preserve the construction order. When a union or intersection would require a separate name for the tool, the compound shape can be built first. Both operand orders are requested and compiled independently, though they can produce identical programs.
- To subtract a compound tool from a primitive, start with a cube containing the primitive. Replay the tool's history in order, cutting away each addition and adding back each cut. An intersection adds back the outside of its operand. Six slabs cover the outside of a box. For a cylinder, cone, sphere or torus, revolve a rectangular section with the operand's section removed. These bounds come from the input dimensions and frames. The result agrees with the complement inside the primitive, so intersect it with the primitive to discard everything else.
- Drafted box sides use inclined planar cuts. Primitive shells subtract an inner solid. Frustum wall thickness is measured perpendicular to the sloped side. A circular rim can be treated as a vertex in an axial sketch. Lines and through-point arcs define the section before a full revolution (R031b, R047, R078, R079a). A bevel specified by two distances can be drawn in a prism's footprint.
- A straight side of an orthogonal prism moves by shifting its line in the local sketch. The wall can close a rectangular recess or meet the next step. A circular through-hole moves by translating its axis. Offsetting its inside face outward reduces the cutter radius. Each bore is cut separately, so overlapping holes can merge.
- A drilled plate can be rebuilt with a revolved cutter for each through-hole. A straight bevel or a tangent quarter circle widens the selected end of the cutter. On a turned part, the selected circular edge identifies a corner of the axial section. The observed forms are lines, three-point arcs, region operations and full revolutions (R034, R047, R048a, R053, R078, R079a).
- For a box with four rounded upright corners, the inner section has corner radius equal to the outer radius less the wall thickness, ending at a sharp corner when the wall consumes the round. A cylinder expands by adding quarter circles between its enlarged barrel and offset caps. Two successive positive offsets add because the sum of two balls is a ball with the combined radius.
- Two boxes sharing a complete face form one prism. To round parallel edges after a mirror join, take a section perpendicular to them. On a polygonal prism a bevel replaces a vertex with two selectable endpoints. Successive independent rounds need enough space for both tangent points on each connecting edge. On a turned part the same construction applies to right angles in its meridian.
- A convex prism with every face inset is clipped by the shifted lines of its section and by the two shifted caps. The inset distance is measured perpendicular to each original face, including angled walls.
- A convex footprint of equal circular rounds joined by tangent lines has a smaller polygon connecting the arc centres. A sweep of that polygon fills the middle. Straight sweeps along its sides and full revolutions at its vertices complete a rounded rim. The adapter verifies the straight sections meet the arcs tangentially and the selected point lies on the rim. When the two radii are equal the arc ends on the revolution axis. A larger rim round needs a different construction. Near equality the remaining flat section is retained at its requested width.
- For an L made of two boxes, the union of two rounded arms leaves the inside seam sharp. This translation requires every convex edge to be selected and the concave edge to be unselected. Expanding an L by a uniform positive radius also distributes over its arms. The construction uses ordinary placed sketches, arcs, extrusions and full revolutions under the existing evidence checks.
- The adapter can reconstruct a new history from the request, including earlier source parameters. A pass demonstrates a way to model the requested result. It does not establish that Partdown has a native operation with the upstream name.
- Native Quiddity reads the exported STEP for mass, topology checks, rays and point classification. Additional queries such as distance and section use SpringRep on the exported STEP. These are measurement services outside the Partdown language. No Open CASCADE, reader voting or tolerance adjustments are used. Empty results require an explicit last-cut diagnostic.

The selection comes from [coverage.tsv](../coverage.tsv) and [unmapped-invalid.ids](../original/unmapped-invalid.ids), independent of scores. The 249 required rejections lack an observed language contract for invalid input. The 179 STEP cases need an external reader or exchange path. All 428 stay in the denominator with zero credit. An unsupported request is a gap in this adapter, which may still admit a future translation. A failed check can arise from translation, compilation or readback.

## Reproduce

Use sibling checkouts of this repository and [UpPart 62762f6](https://github.com/pzfreo/partup/tree/62762f6). From the conformance root, use the pinned upstream revision and a new output directory. The observed feature belongs to the judge adapter. Keep UpPart on its defaults.

```sh
git clone https://github.com/springcraft-ai/brep-conformance.git upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
cargo build --release --locked --manifest-path ../uppart/Cargo.toml --bin uppart
cargo build --release --locked --manifest-path original/Cargo.toml --features observed
python3 -B observed/test_worker.py
python3 -B observed/run.py /tmp/observed-run --jobs 4
mkdir -p upstream/suite/examples
cp experimental/requests.rs upstream/suite/examples/
cargo run --release --locked --manifest-path upstream/Cargo.toml -p brep-conformance --example requests > /tmp/observed-requests.jsonl
python3 -B observed/report.py /tmp/observed-reports /tmp/live.csv --pack /tmp/observed-run --requests /tmp/observed-requests.jsonl
```

The input directory contains one file per distinct source text, including calibration and intermediate requests. The upstream judge never receives a locally computed verdict. Reports preserve the original JSON including timings. The input archive contains ordinary .part files named by SHA-256 digest. Counts of distinct programs do not enter the score.

### Look up a test

Find the ID in [outcomes.csv](reports/outcomes.csv). The shared_example column links the 387 historical intersection examples to full test verdicts. The inventory column identifies cases where the frozen benchmark had no input. The matched_roles column counts [links to actual source files](reports/matches.csv). Extract [inputs.tar.gz](reports/inputs.tar.gz) to open a file by name.

The indexer reuses the public request exporter in experimental/requests.rs, which emits Springcraft stimuli without Partdown syntax. It translates the initial operand, edits, paired operations or query models and links only exact byte matches in the captured archive. It never uses the expected solid for edits. This is a lookup by content, not an execution trace. A match can cover only a starting operand, and one file can serve several requests. Additional poses, calibration requests and repeat operations can have no index entry. Only the original verdict determines whether the full case passed.

## Audit the saved run

```sh
(cd observed/reports && sha256sum -c SHA256SUMS)
python3 -B observed/report.py observed/reports /tmp/live-audit.csv
diff -u observed/reports/outcomes.csv /tmp/live-audit.csv
```
