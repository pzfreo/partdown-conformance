# Historical Springcraft case reviews

The [0.2.20 full run](../README.md#partup-0220--full-run)
and [frozen judge report](frozen/README.md) supersede the mixed-build
figures below. Keep the historical case index for comparison. See also
the [previous summary](frozen/mixed-history.md).

## Before the frozen sweep

[All eight crowned bars](../pilots/main1ce7/README.md) passed on 1ce74656, including both earlier PartUp #135 refusals.

[15 cylinder rings](../pilots/v027/tube-repeat/README.md) and [six box patterns](../pilots/v027/translated/README.md) passed B28 with one additive repeat and the independent sequential route.

See the [publication review](publication.md) for the split between measured passes and accepted refusals, targeted retests and outstanding provenance reviews.

**All 5,217 cases assessed across 445 families.** All cases passed in
301 families. Rebuild the [family table](families.csv) with
`cargo run --locked --release --example status >results/families.csv`.
The [case index](cases.csv) joins each inventory row to its latest
judge record, worker release and review evidence. Paths start in
this directory. The primary language is the target even if there was
no program. A translation gap is the first obstacle in the inventory.
The last four fields come directly from the inventory. The v3 probe
column records the [latest separate diagnostic](../pilots/v3/README.md#latest-per-case-evidence)
for 32 IDs, including five additional closed shells. The original
[27 attempts](../pilots/v3/outcomes.csv) remain available.
A diagnostic never replaces a judge mark. Rebuild the historical index
with the inventory from the same revision.

~~~sh
gzip -dc results/frozen/inventory.csv.gz >target/frozen-inventory.csv
cargo run --locked --release --example case_index -- target/frozen-inventory.csv >results/cases.csv
~~~

These targeted runs span multiple builds. The [0.2.7 index](partup-0.2.7.csv) links each confirmed case to its reports, including separate reader marks where available.
The [release breakdown](releases.md) separates initial runs from retests,
shows raw and reviewed totals per family, and lists overlapping Partdown 3
probes by their own compiler version. Regenerate it after the case index
with `cargo run --locked --release --example release_review >results/releases.md`.

| Reviewed outcome | Cases | Evidence |
|---|---:|---|
| Pass | 3,803 | Original checks including required and permitted refusals |
| PartUp issue | 33 | [9 tangent exports](../pilots/cylinders/contact/README.md) and [24 loft joins](../evidence/discovery/loft/README.md) |
| A - Documented language limit | 0 | Requires affirmative evidence excluding the operation |
| B - No public evidence either way | 1,381 | [Case groups and missing semantics](../evidence/discovery/syntax-audit/README.md) |
| C - Translator gap | 0 | [99 profile or constructor gaps resolved](../evidence/discovery/syntax-audit/README.md#distinguishing-evidence-from-coverage). After [16 single-bend](pilot77/README.md) and [five terminal sweep translations](pilot81/README.md), the final 15 incomplete translations were reviewed as B. |
| Harness measurement pending | 0 | [All 2,023 input programs built](measurements.md) |
| Under review | 0 | [Boundary measurement retests](../pilots/residual/README.md) |

### Public evidence gaps

The [family breakdown](evidence-families.md) groups open cases by the first obstacle and lists all 141 affected families. Rebuild with `cargo run --locked --release --example evidence_gaps -- --families >results/evidence-families.md`.

The [source breakdown](evidence-gaps.md) partitions the 1,381 open evidence
questions across 141 families. There are 540 cases without a program and
841 with only part of the request. All 16 previously open complete programs
passed the [point-contact review](../pilots/v027/point-contact/README.md).
Rebuild with `cargo run --locked --release --example evidence_gaps >results/evidence-gaps.md`.

The [single-radius review](../pilots/one-radius/README.md) checks 225 edge-finish requests. All four one-chain fillet_radii cases passed on 16b827ee.
The [one-wall review](../pilots/one-wall/README.md) adds four passes for setbacks where no three named edges meet.
The [closed-rim review](../pilots/closed-rim/README.md) adds six passes for exactly equal radii on cylinder rims.
The [conic shoulder audit](../pilots/conic-shoulders/README.md) rules out ordinary circular fillets for all 27 conic requests.
The [0.2.7 pilot](../pilots/v027/README.md) restored 45 skipped checks in the worker. The [26 confirmations](../pilots/v027/confirm/README.md) complete the retest. All 35 PartUp issue cases retained their verdicts.

The [inward closure review](../pilots/offset/closing/README.md) adds five passes where a raised face meets the adjoining shelf.
The [face offset audit](../pilots/offset/audit.md) accounts for all 95 requests, including the 83 still open.

### Pending diagnostics

All 13 remaining measurement retests passed at 1e-7. The
[reproduction guide](../pilots/residual/README.md) links the archived
box and cap measurements, ray crossings and timeouts to the new controls.
The original reader marks remain in each group's comparison file.

The [current OCCT comparisons](readers.md) show both readers failed
the same 24 lofts awaiting language evidence. One loft has a different
check verdict. Rebuild this table
after the case index with `cargo run --locked --release --example reader_review >results/readers.md`.

### Compiler issue history

[PartUp #113](https://github.com/pzfreo/partup/issues/113) covers six differences and three unions. The [two previous
arc diagnostics](main2e65.md) used a three-point representation.
The [centre form](../pilots/center/README.md) preserves the shared
circle and both cases now pass B18. [PartUp #112](https://github.com/pzfreo/partup/issues/112)
remains independently reproducible with three-point arcs.

A, B and C describe reviewed requests. The inventory's `unsupported`
column records the first serializer obstacle. A missing program alone assigns no label. Raw Springcraft
verdicts remain archived for both the original and repeated selections.

The latest raw marks are 3,803 passes, 24 failures, zero timeouts, 1,387 unsupported
and three refused. [PartUp 0.2.5](partup-025.md) passed 216 of the 245
previous compiler issue cases, including all STEP imports, parallel lofts
and placed revolutions in those selections. Rounds 34–135 add 2,672 cases on 0.2.5.
The [normal-enabled retest](pilot44/README.md#normal-enabled-retest) of
30 cases supersedes 24 original passes with Q7 failures and confirms six
equal-section passes. The [published wing](../evidence/discovery/loft/README.md) supports smooth interpolation for this section type. All 24 remain raw failures under [PartUp #114](https://github.com/pzfreo/partup/issues/114).
The [placement retests](pilot118/README.md) added 40 passes across two families.
All [32 standalone mirror joins](pilot86/README.md) also passed.
All [28 displays](../pilots/displays/README.md) passed B42.
The [clipped profiles](../pilots/clipped/README.md) add six groove fillet passes and six verified stocks awaiting face deletion.
The [axis crossing retests](../pilots/axis/README.md) add two required refusals on elliptical profiles.
The [pole measurements](../pilots/pole-mass/README.md) resolved 13 previous mass failures.
[Direct point measurements](../pilots/pole-points/README.md) and inertia checks resolved nine more.
[Spindle surface measurements](../pilots/spindle/README.md) resolved 17 point classification failures.
[Oriented membership checks](../pilots/membership/README.md) resolved the remaining nine point classification failures.
The [tight-chain retests](pilot24/README.md) confirmed 26 passes on 0.2.5.
The [post-release build](main30aa.md) supersedes 94 tagged assessments, adding 87 passes.
The [next build](main2e65.md) resolved five terminal sweeps.
All [110 direct cylinder pairs](../pilots/cylinders/README.md) passed on
2e65acf4, retaining their previous verdicts with native tube inputs.
The [90 further cylinder retests](../pilots/cylinders/limits/README.md) retained their passes.
The [61 contact retests](../pilots/cylinders/contact/README.md) passed 52 and exposed nine export issues.
The [60 joints](../pilots/cylinders/joints/README.md) and [50 bores](../pilots/cylinders/bores/README.md) retained their passes.
The [55 range cases](../pilots/cylinders/ranges/README.md) and [36 profile cases](../pilots/cylinders/profiles/README.md) also retained their passes.
The [32 seam, separation and cylinder-end cases](../pilots/cylinders/seams/README.md) retained their passes.
The [46 Boolean chains](../pilots/cylinders/chains/README.md) retained their passes. The [40 offset stocks](../pilots/cylinders/stock/README.md) remain B.
The [crossed-cylinder checks](../pilots/cylinders/fillets/README.md) confirmed 12 passes and eight stock-only cases. Three pipe-tee probes are separate.
All [40 drilled rim cases](../pilots/cylinders/rims/README.md) passed again with native tubes.
All [38 cylinder crossings](../pilots/cylinders/crossings/README.md) retained their passes across stacked boxes, helices and sweeps.
All [53 companion rods](../pilots/cylinders/rods/README.md) passed in lofts, revolutions and sphere intersections.
All [26 cylinder end treatments](../pilots/cylinders/ends/README.md) passed with direct tubes and unchanged rim selections.
All [25 cylinder queries](../pilots/cylinders/queries/README.md) passed across 388 closest points and 90 normal probes.
All [18 boundary, bounds and self-Boolean cases](../pilots/cylinders/bounds/README.md) passed with native tubes.
All [15 recut, clearance and touching-profile cases](../pilots/cylinders/clearance/README.md) retained passes.
The [20 junction cases](../pilots/cylinders/junctions/README.md) produced 18 passes and two compiler issues under [PartUp #135](https://github.com/pzfreo/partup/issues/135).
All [ten native horn crossings and tangent cavities](../pilots/cylinders/voids/README.md) retained their passes. [Four fitted pins](../pilots/cylinders/voids/README.md#exact-circular-trims) passed after correcting a measurement fault. The original reader disagreement is archived.
All [29 off-axis fillet and random chain retests](../pilots/cylinders/mixed/README.md) retained their passes. Ten pipe tees retain Springcraft's frame-preserving alternative.
The 1,678 earlier IDs outside these retests retain
their 0.2.4 assessments. This is a mixed-version ledger.

The original selections use [the pilot toolchain](pilot/README.md).
Both releases use the original Springcraft 3.1.1 judge. The [run instructions](../README.md#run-the-compiler-benchmark)
apply to each selection. Run from the repository root. For example,

~~~sh
target/release/partdown-corpus run results/round1/selection.ids target/repeat-round1
cargo test --locked --release --test results -- --nocapture
~~~

The second command checks the saved records offline. It verifies unique
membership against the 5,217 IDs, selection order, raw verdicts, evidence
paths and the geometry of the rejected loft planes. Each directory contains
the first judge report in record.json and current assessments in
outcomes.csv. Where present, retest/record.json supersedes the original
raw marks for the IDs listed in retest/selection.ids. A blank outcome means review is still in progress. This
preserves cases where Springcraft could not complete a check without
presuming the cause. Timings are incidental and vary across machines.

| Selection | Scope | Cases |
|---|---|---:|
| [Pilot](../pilot.ids) | Box pairs, rim fillets and lofts | 9 |
| [Expansion 1](round1/selection.ids) | All remaining cases from the first pilot's families | 111 |
| [Pilot 2](pilot2/selection.ids) | Nearly coincident boxes, scaled solids and separated solids | 9 |
| [Expansion 2](round2/selection.ids) | All remaining cases from the second pilot's families | 111 |
| [Pilot 3](pilot3/selection.ids) | Coaxial cylinders, sphere pairs and nearly touching spheres | 9 |
| [Expansion 3](round3/selection.ids) | All remaining cases from the third pilot's families | 111 |
| [Pilot 4](pilot4/selection.ids) | Crossing cylinders, extrusions and revolutions | 9 |
| [Expansion 4](round4/selection.ids) and [4b](round4b/selection.ids) | Remaining extrusions and crossing cylinders, then revolutions | 74 + 37 |
| [Pilot 5](pilot5/selection.ids) and [expansion](round5/selection.ids) | Circle contact, inscribed solids and line contact | 9 + 87 |
| [Pilot 6](pilot6/selection.ids) and [expansion](round6/selection.ids) | STEP corpus, NIST and STEP schemas | 9 + 84 |
| [Pilot 7](pilot7/selection.ids) and [expansion](round7/selection.ids) | STEP revolved, tessellated and round trips after fillets | 9 + 61 |
| [Pilot 8](pilot8/selection.ids) and [expansion](round8/selection.ids) | Cones touching, random chains, seams and poles | 9 + 98 |
| [Pilot 9](pilot9/selection.ids) and [expansion](round9/selection.ids) | Parallel cylinders, sphere halfspaces and shaved spheres | 9 + 81 |
| [Pilot 10](pilot10/selection.ids) and [expansion](round10/selection.ids) | Flush pockets, hole rims and self Booleans | 9 + 81 |
| [Pilot 11](pilot11/selection.ids) and [expansion](round11/selection.ids) | Chamfered prisms, chamfered rims and filleted prisms | 9 + 81 |
| [Pilot 12](pilot12/selection.ids) and [expansion](round12/selection.ids) | Thin solids, voids and touching boxes | 9 + 81 |
| [Pilot 13](pilot13/selection.ids) and [expansion](round13/selection.ids) | Cone against box, cone against coaxial cylinder, nearly equal coaxial solids | 9 + 81 |
| [Pilot 14](pilot14/selection.ids) and [expansion](round14/selection.ids) | Periodic spline prisms, low degrees and rational conics | 9 + 72 |
| [Pilot 15](pilot15/selection.ids) and [expansion](round15/selection.ids) | Far from origin, nearly tangent crossings and sphere pole cuts | 9 + 75 |
| [Pilot 16](pilot16/selection.ids) and [expansion](round16/selection.ids) | Boundary classification, bounding boxes and stacked boxes | 9 + 71 |
| [Pilot 17](pilot17/selection.ids) and [expansion](round17/selection.ids) | Solid and face offsets, unequal chamfers | 9 + 81 |
| [Pilot 18](pilot18/selection.ids), [fillets](round18/selection.ids) and [shells](round18b/selection.ids) | Rounded prisms, fillet chains and opening a rounded extrusion | 9 + 42 + 21 |
| [Pilot 19](pilot19/selection.ids) and [expansion](round19/selection.ids) | Half-thickness plates, slight kinks and extreme angles | 9 + 75 |
| [Pilot 20](pilot20/selection.ids) and [expansion](round20/selection.ids) | Torus half-space, cone apex and touching spheres | 9 + 51 |
| [Pilot 21](pilot21/selection.ids) and [expansion](round21/selection.ids) | Drilled plates, flush bores and islands | 9 + 51 |
| [Pilot 22](pilot22/selection.ids) and [expansion](round22/selection.ids) | Combined calls, top loops after corners and chamfer edges | 9 + 51 |
| [Pilot 23](pilot23/selection.ids) and [expansion](round23/selection.ids) | Cuts through fillets, adjacent chamfers and L-shaped unions | 9 + 51 |
| [Pilot 24](pilot24/selection.ids) and [expansion](round24/selection.ids) | [Mixed corners, tight fillet chains and rounded boxes](pilot24/README.md) | 9 + 51 |
| [Pilot 25](pilot25/selection.ids) and [expansion](round25/selection.ids) | Steinmetz intersections, near intersections and sphere clusters | 9 + 55 |
| [Pilot 26](pilot26/selection.ids) and [expansion](round26/selection.ids) | Opened L prisms, pattern rims and limiting fillet radii | 9 + 51 |
| [Pilot 27](pilot27/selection.ids) and [expansion](round27/selection.ids) | [Conic, face and G2 blends](../evidence/blend-gaps.md#round-27) | 9 + 63 |
| [Pilot 28](pilot28/selection.ids) and [expansion](round28/selection.ids) | Touching curved profiles, keys in pockets and clearances | 9 + 27 |
| [Pilot 29](pilot29/selection.ids) and [expansion](round29/selection.ids) | [Setbacks, G2 setbacks and full rounds](../evidence/blend-gaps.md#round-29) | 9 + 51 |
| [Pilot 30](pilot30/selection.ids) and [expansion](round30/selection.ids) | [Variable radius on straight, vanishing and curved edges](../evidence/blend-gaps.md#round-30) | 9 + 27 |
| [Pilot 31](pilot31/selection.ids) and [expansion](round31/selection.ids) | [Invalid edits, invalid sizes and over-limit fillets](pilot31/README.md) | 9 + 37 |
| [Pilot 32](pilot32/selection.ids) and [expansion](round32/selection.ids) | Fillets along outer, turned and inner rims | 9 + 27 |
| [Pilot 33](pilot33/selection.ids) and [expansion](round33/selection.ids) | Post on ball, rod nodes and restarted extrusions | 9 + 39 |
| [Pilot 34](pilot34/selection.ids) and [expansion](round34/selection.ids) | Earlier rounds on prism, short side and turned stock | 9 + 27 |
| [Pilot 35](pilot35/selection.ids) and [expansion](round35/selection.ids) | Mixed sharp corners, pocket floor loop and rounded top chamfer | 9 + 27 |
| [Pilot 36](pilot36/selection.ids) and [expansion](round36/selection.ids) | Fillet and chamfer on cut rims, turned inner rim | 9 + 23 |
| [Pilot 37](pilot37/selection.ids) and [expansion](round37/selection.ids) | Swallowed face, equal corner radius and complete end rounding | 9 + 24 |
| [Pilot 38](pilot38/selection.ids) and [expansion](round38/selection.ids) | Curved solid, vanishing fillet and rolled rim | 9 + 27 |
| [Pilot 39](pilot39/selection.ids) and [expansion](round39/selection.ids) | Parallel torus cuts, near breakout and shared apex | 9 + 30 |
| [Pilot 40](pilot40/selection.ids) and [expansion](round40/selection.ids) | Ball beside rod, box clearance and nearly touching rods | 9 + 21 |
| [Pilot 41](pilot41/selection.ids) and [expansion](round41/selection.ids) | Turned rims, slight corners and two calls at a sharp corner | 9 + 15 |
| [Pilot 42](pilot42/selection.ids) and [expansion](round42/selection.ids) | Pocket rim, drafted pocket floor and narrow chamfer | 9 + 15 |
| [Pilot 43](pilot43/selection.ids) and [expansion](round43/selection.ids) | Lone eave, crease of earlier rounds and crowned bar | 9 + 15 |
| [Pilot 44](pilot44/selection.ids) and [expansion](round44/selection.ids) | Equal, holed and varying loft sections | 9 + 35 |
| [Pilot 45](pilot45/selection.ids) and [expansion](round45/selection.ids) | Bicubic slabs and height limits | 9 + 43 |
| [Pilot 46](pilot46/selection.ids) and [expansion](round46/selection.ids) | Offsets past holes, on L prisms and after a cut | 9 + 51 |
| [Pilot 47](pilot47/selection.ids) and [expansion](round47/selection.ids) | Face offsets at closure and shrinking chamfered boxes | 9 + 41 |
| [Pilot 48](pilot48/selection.ids) and [expansion](round48/selection.ids) | Drafts, closing drafts and inside-limit drafts | 9 + 47 |
| [Pilot 49](pilot49/selection.ids) and [expansion](round49/selection.ids) | Moving faces and both sides of the movement limit | 9 + 31 |
| [Pilot 50](pilot50/selection.ids) and [expansion](round50/selection.ids) | Deleting faces, bosses and root rounds | 9 + 23 |
| [Pilot 51](pilot51/selection.ids) and [expansion](round51/selection.ids) | Repeated offsets, polyhedra and cones at the apex | 9 + 26 |
| [Pilot 52](pilot52/selection.ids) and [expansion](round52/selection.ids) | Beyond-limit drafts and moving faces near holes or curves | 9 + 13 |
| [Pilot 53](pilot53/selection.ids) and [expansion](round53/selection.ids) | Torus offsets and round roots | 9 + 5 |
| [Pilot 54](pilot54/selection.ids) and [expansion](round54/selection.ids) | Offsets past root rounds and at cone roots | 9 + 1 |
| [Pilot 55](pilot55/selection.ids) and [expansion](round55/selection.ids) | Deleting inside rounds, rim rounds and rim bevels | 9 + 1 |
| [Pilot 56](pilot56/selection.ids) | Deleting bore rounds, grooves and countersinks | 9 |
| [Pilot 57](pilot57/selection.ids) | Deleting dome, hemisphere and foot rounds | 9 |
| [Pilot 58](pilot58/selection.ids) and [expansion](round58/selection.ids) | Edge finishes ending on curved spline faces | 9 + 13 |
| [Pilot 59](pilot59/selection.ids) and [expansion](round59/selection.ids) | Spline faces and edges of slab tops | 9 + 5 |
| [Pilot 60](pilot60/selection.ids) and [expansion](round60/selection.ids) | Bosses and holes on slabs, repeated knots | 9 + 5 |
| [Pilot 61](pilot61/selection.ids) and [expansion](round61/selection.ids) | Cuts across knots and repeated-knot chamfers | 9 + 2 |
| [Pilot 62](pilot62/selection.ids) and [expansion](round62/selection.ids) | Flipping convexity and rounding spline prism rims | 9 + 2 |
| [Pilot 63](pilot63/selection.ids) and [expansion](round63/selection.ids) | Turned spline rims and prism chamfers | 9 + 11 |
| [Pilot 64](pilot64/selection.ids) and [expansion](round64/selection.ids) | Intersecting splines and sharp corners | 9 + 13 |
| [Pilot 65](pilot65/selection.ids) and [expansion](round65/selection.ids) | Loft caps and sharp spline wall corners | 9 + 6 |
| [Pilot 66](pilot66/README.md) and [expansion](round66/selection.ids) | Surface normals, long chains and revolved arcs | 9 + 67 |
| [Pilot 67](pilot67/README.md) and [expansion](round67/selection.ids) | Nearest points on placed solids, in holes and beyond cone tips | 9 + 37 |
| [Pilot 68](pilot68/README.md) and [expansion](round68/selection.ids) | Positional edges on posts, notches and lenses | 9 + 17 |
| [Pilot 69](pilot69/README.md) and [expansion](round69/selection.ids) | Helical sweeps, curved lofts and partial turns | 9 + 32 |
| [Pilot 70](pilot70/README.md) and [expansion](round70/selection.ids) | Post chamfers, polyhedron edges and oblique splits | 9 + 38 |
| [Pilot 71](pilot71/README.md) and [expansion](round71/selection.ids) | Elliptical turns and prism rims | 9 + 8 |
| [Pilot 72](pilot72/README.md) and [expansion](round72/selection.ids) | Elliptical feet, bores and curvature limits | 9 + 2 |
| [Pilot 73](pilot73/selection.ids) and [expansion](round73/selection.ids) | Square hole in ball, crossing and valley rounds | 9 + 13 |
| [Pilot 74](pilot74/README.md) and [expansion](round74/selection.ids) | Off-axis pairs, changing convexity and pipe tees | 9 + 17 |
| [Pilot 75](pilot75/selection.ids) and [expansion](round75/selection.ids) | Hole mouths and drafted rims | 9 + 9 |
| [Pilot 76](pilot76/selection.ids) and [expansion](round76/selection.ids) | Valley walls, leaning cylinders and bores | 9 + 9 |
| [Pilot 77](pilot77/README.md) and [expansion](round77/selection.ids) | Single-bend sweeps and bend limits | 9 + 7 |
| [Pilot 78](pilot78/README.md) and [expansion](round78/selection.ids) | Shells after fillets, multiple openings and steps | 9 + 28 |
| [Pilot 79](pilot79/README.md) and [expansion](round79/selection.ids) | Shell limits and inside corners | 9 + 13 |
| [Pilot 80](pilot80/README.md) and [expansion](round80/selection.ids) | Excessive fillets and reversed loft sections | 9 + 15 |
| [Pilot 81](pilot81/README.md) and [expansion](round81/selection.ids) | Tori and terminal sweeps | 9 + 12 |
| [Pilot 82](pilot82/README.md) and [expansion](round82/selection.ids) | Point contact and tangent cavities | 9 + 16 |
| [Pilot 83](pilot83/README.md) and [expansion](round83/selection.ids) | Frustum shells and repeated bores | 9 + 9 |
| [Pilot 84](pilot84/README.md) and [expansion](round84/selection.ids) | Box crossings, repeated holes and shaft clearances | 9 + 9 |
| [Pilot 85](pilot85/README.md) and [expansion](round85/selection.ids) | Unequal bends, spline paths and twisted sweeps | 9 + 42 |
| [Pilot 86](pilot86/README.md) and [expansion](round86/selection.ids) | Transforms, stretches and mirror joins | 9 + 93 |
| [Pilot 87](pilot87/README.md) and [expansion](round87/selection.ids) | Direct boxes, cones and tori | 9 + 27 |
| [Pilot 88](pilot88/README.md) and [expansion](round88/selection.ids) | Batch Booleans and spheres | 9 + 57 |
| [Pilot 89](pilot89/README.md) and [expansion](round89/selection.ids) | Cylinders and invalid dimensions | 9 + 18 |
| [Pilot 90](pilot90/README.md) and [expansion](round90/selection.ids) | Spheroids and cap finishes | 9 + 27 |
| [Pilot 91](pilot91/README.md) and [expansion](round91/selection.ids) | Invalid boxes, spheres and cones | 9 + 6 |
| [Pilot 92](pilot92/README.md) and [expansion](round92/selection.ids) | Sharp corners, top loops and drafted L sections | 9 + 9 |
| [Pilot 93](pilot93/README.md) and [expansion](round93/selection.ids) | Curvature on boxes, cylinders and bores | 9 + 6 |
| [Pilot 94](pilot94/README.md) and [expansion](round94/selection.ids) | Curvature on cones, spheres and ring tori | 9 + 6 |
| [Pilot 95](pilot95/README.md) and [expansion](round95/selection.ids) | Eaves and leaning walls | 9 + 3 |
| [Pilot 96](pilot96/README.md) and [expansion](round96/selection.ids) | Inner corners and tight pocket floors | 9 + 3 |
| [Pilot 97](pilot97/README.md) and [expansion](round97/selection.ids) | Knife edges and cusps | 9 + 3 |
| [Pilot 98](pilot98/README.md) and [expansion](round98/selection.ids) | Interacting rounds | 9 + 5 |
| [Pilot 99](pilot99/README.md) and [expansion](round99/selection.ids) | Tight turns and wider crease rounds | 9 + 3 |
| [Pilot 100](pilot100/README.md) and [expansion](round100/selection.ids) | Sphere pairs and tangent continuation | 9 + 3 |
| [Pilot 101](pilot101/README.md) and [expansion](round101/selection.ids) | Stepped shells and conical openings | 9 + 3 |
| [Pilot 102](pilot102/README.md) and [expansion](round102/selection.ids) | Repeated edge picks, excessive fillets and shallow intersections | 9 + 1 |
| [Pilot 103](pilot103/README.md) and [expansion](round103/selection.ids) | Invalid constructions, edge picks and self-crossings | 9 + 20 |
| [Pilot 104](pilot104/README.md) and [expansion](round104/selection.ids) | Invalid inputs awaiting language evidence | 9 + 18 |
| [Pilot 105](pilot105/README.md) and [expansion](round105/selection.ids) | Posts, bore rims and sloping cuts | 9 + 5 |
| [Pilot 106](pilot106/README.md) and [expansion](round106/selection.ids) | Crowned bars and vanishing holes | 9 + 3 |
| [Pilot 107](pilot107/README.md) | Leaning walls and tangent decks | 9 |
| [Pilot 108](pilot108/README.md) and [expansion](round108/selection.ids) | Full-width chamfers and excessive rounds | 9 + 1 |
| [Pilot 109](pilot109/README.md) | Rod roots, hole rims and tilted holes | 9 |
| [Pilot 110](pilot110/README.md) and [expansion](round110/selection.ids) | Constant post rounds, sloping rims and open shells | 9 + 18 |
| [Pilot 111](pilot111/README.md) and [expansion](round111/selection.ids) | Per-edge radii, periodic outlines and closed shells | 9 + 12 |
| [Pilot 112](pilot112/README.md) and [expansion](round112/selection.ids) | Surface intersections and half cylinders | 9 + 6 |
| [Pilot 113](pilot113/README.md) and [expansion](round113/selection.ids) | Unequal setbacks and noncircular profile requirements | 9 + 5 |
| [Pilot 114](pilot114/README.md) and [expansion](round114/selection.ids) | Equal setbacks on curved surfaces | 9 + 2 |
| [Pilot 115](pilot115/README.md) and [expansion](round115/selection.ids) | Two distances on each curved junction | 9 + 2 |
| [Pilot 116](pilot116/README.md) and [expansion](round116/selection.ids) | Assembly interference, projections and planar sections | 9 + 81 |
| [Pilot 117](pilot117/README.md) and [expansion](round117/selection.ids) | Display data, sewing and face thickening | 9 + 67 |
| [Pilot 118](pilot118/README.md) and [expansion](round118/selection.ids) | Transforms at limits and in chains | 9 + 47 |
| [Pilot 119](pilot119/README.md) and [expansion](round119/selection.ids) | Distinct sizes at shared corners | 9 + 43 |
| [Pilot 120](pilot120/README.md) and [expansion](round120/selection.ids) | Sections on a face, through an axis and near a crest | 9 + 4 |
| [Pilot 121](pilot121/README.md) and [expansion](round121/selection.ids) | Closing deleted faces, invalid edits and bore walls | 9 + 51 |
| [Pilot 122](pilot122/README.md) and [expansion](round122/selection.ids) | Variable fillets on closed chains and post finishes | 9 + 15 |
| [Pilot 123](pilot123/README.md) and [expansion](round123/selection.ids) | Conic profiles before a fillet | 9 + 9 |
| [Pilot 124](pilot124/README.md) and [expansion](round124/selection.ids) | Sealed balls, cones and frustums | 9 + 5 |
| [Pilot 125](pilot125/README.md) and [expansion](round125/selection.ids) | Two-distance bevels on curved faces | 9 + 13 |
| [Pilot 126](pilot126/README.md) and [expansion](round126/selection.ids) | Puck cavities and paraboloid tips | 9 + 7 |
| [Pilot 127](pilot127/README.md) and [expansion](round127/selection.ids) | Curved sweep caps and axis tangency | 9 + 8 |
| [Pilot 128](pilot128/README.md) and [expansion](round128/selection.ids) | Ring intersections, axis crossings and square holes | 9 + 9 |
| [Pilot 129](pilot129/README.md) and [expansion](round129/selection.ids) | STEP fixtures, finishing and sewing | 9 + 11 |
| [Pilot 130](pilot130/README.md) and [expansion](round130/selection.ids) | Crowns, leaning and turned walls and ring intersections | 9 + 5 |
| [Pilot 131](pilot131/README.md) and [expansion](round131/selection.ids) | Brackets, housings and structural sections | 9 + 5 |
| [Pilot 132](pilot132/README.md) and [expansion](round132/selection.ids) | Machined parts, molded parts and shafts | 9 + 5 |
| [Pilot 133](pilot133/README.md) and [expansion](round133/selection.ids) | Gears, drive components and inserts | 9 + 4 |
| [Pilot 134](pilot134/README.md) and [expansion](round134/selection.ids) | Hex screws, socket screws and nuts | 9 + 1 |
| [Pilot 135](pilot135/README.md) and [expansion](round135/selection.ids) | Springs, washers, a threaded rod and thread runouts | 9 + 1 |

Round 44 corrected a [loop-order translation error](pilot44/README.md).
All eight holed sections passed after correction. Rounds 45–65 document
[missing operations](../evidence/operation-gaps.md). For rounds 56 and 57
the nine pilots already exhaust their three families.

Rounds 19–32 add 794 cases. Of these, 580 passed at 1e-7, 43 passed
by required refusal and three by permitted refusal. The 32 half-thickness
plate cases all produced measurable fillets. The other 168 requests
need additional blend controls. The [original round 31 pilot](pilot31/before-correction/record.json)
is retained separately from its corrected repeat and counted only once.

Each pilot takes sorted IDs at zero-based positions 0, floor(n/2) and n−1
per family. The first pilot also has an independent replay. Expansions
exclude their pilots.

## Moved loft rejection on 0.2.4

All 30 loft requests failed at the moved operand before the intersection.
See [the compiler diagnostic and public evidence](pilot/README.md#why-the-three-lofts-remain-open)
and [PartUp #20](https://github.com/pzfreo/partup/issues/20). Each rejected
program is saved under its case ID in [pilot](pilot/lofts) or
[expansion 1](round1/lofts). To reproduce one directly,

~~~sh
"$PARTUP" build results/round1/lofts/lofts-05d47bf6e2a44598.part -o target/loft.step
~~~

Both sketches specify the same normal and local X axis. Their origins
differ by a strictly positive multiple of that normal. For all 30 files
the absolute errors in the squared lengths from one and the dot products
from zero were at most 8.89e-16. Parallel distinct section planes therefore
satisfy the requirement cited in the rejection. This establishes a PartUp
issue independently of STEP measurement.

## Original 0.2.4 results for the first nine families

| Family | Pass at 1e-7 | PartUp issue | Under review |
|---|---:|---:|---:|
| Box pairs | 60 | 0 | 0 |
| Rim fillets | 30 | 0 | 0 |
| Lofts | 0 | 30 | 0 |
| Nearly coincident boxes | 38 | 0 | 2 |
| Scaled solids | 40 | 0 | 0 |
| Separated solids | 40 | 0 | 0 |
| Coaxial cylinders | 40 | 0 | 0 |
| Sphere pairs | 40 | 0 | 0 |
| Nearly touching spheres | 40 | 0 | 0 |
| Total | 328 | 30 | 2 |

No expressivity issue was established in these nine families. The other
4,857 cases were outside these selections.

### Two box measurement failures

For [606d4cb2c19f1ee5](../suite/cases/near-coincident-boxes-606d4cb2c19f1ee5/reverse-difference.part)
and [e35f8199cf77a812](../suite/cases/near-coincident-boxes-e35f8199cf77a812/reverse-difference.part)
Springcraft failed B1 on the reverse difference. The [original report](round2/record.json)
records unavailable volume and area and two checker issues per case.
Reproduce with the round2 selection. Calls 0007 in zero-based cases 00012
and 00032 match the linked programs byte for byte. PartUp exported two
closed shells per file. Each declares a linear uncertainty of 1e-7 mm.
Both inputs rotate the box about its centre by roughly 10⁻⁹ radians.
The [oriented loop measurements](round2/boxes.md) give positive signed
volumes for all six shells. Quiddity returned no mass for three reverse
shells. Preserve both original failures pending a reader retest.

### Second opinion on the same box exports

The [paired measurements](round2/comparison.json) and
[OCCT report](round2/occt.json) retain both marks. The original Quiddity
report failed both cases at B1 on B minus A. OCCT 7.8.1 with adaptive
Gauss–Kronrod integration also failed both at B1, on A minus B. The two
readers disagree about which operation can be measured.

| ID suffix | Operation | Quiddity volume, mm³ | OCCT volume, mm³ |
|---|---|---:|---:|
| 606d4cb2c19f1ee5 | A minus B | 1.11557e-8 | unavailable |
| 606d4cb2c19f1ee5 | B minus A | unavailable | 2.83996e-9 |
| e35f8199cf77a812 | A minus B | 2.76029e-7 | unavailable |
| e35f8199cf77a812 | B minus A | unavailable | 7.26372e-8 |

The [initial adaptive Gauss control](round2/initial-gauss/comparison.json)
gave a pass for the first case and a failure for the second. It missed
the original analytic cylinder transverse inertia of 21π by about
1.25e-7 mm⁵. The current integration passes that control. For the second
box, even the current OCCT reverse difference has a negative inertia
diagonal, impossible for positive unit density. The helper refuses its
moments. No mark has been upgraded. Combining one direction from each
reader would conceal the disagreement.

## Moved revolutions on 0.2.4

The [centroid argument](pilot4/README.md) applies to all 23 partial
revolutions. All 17 full turns passed. Quiddity's measured transverse
centroid changed sign under rigid placement in all 23 partial turns.
The [remaining 20 operands and centroids](round4b/moved) supplement
the first three pilots. The offline check covers every one.

Springcraft missed two reversals because both intersections were empty.
For revolutions-31f50c04e9e64412 the centroid component flips from
+3.351625 to −3.351625 mm. For revolutions-afea45e01d7dabc0 it flips
from +1.655728 to −1.655728 mm. Both retain their original raw pass.
The [review](round4b/outcomes-0.2.4.csv) records the demonstrated compiler issue.

The [secondary report](round4b/occt.json) and [comparison](round4b/comparison.json)
retain the 18 raw misses in this expansion. OCCT matched 16 marks. On
revolutions-9b3903b267085bc3 and revolutions-ce80c112c5912ffc the
secondary moved intersection timed out at 60 seconds. These are reader
timeouts. The independent centroid evidence predates the intersection.
All 237 paired measurements have matching STEP hashes. An interrupted
call without a complete measurement pair is absent from the export list.

## STEP input and round trips on 0.2.4

Use `--step-input` on both record and replay for rounds 6 and 7. Every
one of the 163 calls returned `expected sibling .part file: input.step`.
The [published tray](../evidence/discovery/edits/README.md#direct-step-import)
establishes sibling STEP import. The CLI stopped before measuring imported
geometry. No downstream reader or substitute geometry was involved.

The [first pilot](pilot6/sources.csv) and [expansion](round6/sources.csv)
cover 33 original NIST inputs and 60 other Springcraft inputs.
The [second pilot](pilot7/sources.csv) and [expansion](round7/sources.csv)
cover 50 further fixtures and 20 round trips. In every case the program
and staged STEP matched the source bytes. For each round trip call 0003
received exactly the export from call 0002. The first two builds succeeded.
The manifests identify each file by SHA-256. Offline tests recheck the
143 fixed input hashes and all program hashes. Generated exports may
carry different timestamps on a new run.

## Random chains

Of 40 chains, 34 pass. Five expose [an empty intermediate](round8/retest/README.md).
Use the [five-case repeat](round8/retest/record.json) for those IDs only.
Their original marks in [the initial report](round8/record.json) reflect
a retired harness guard. The outcome table uses the later marks.

For random-chains-0e59080274b93a96 Quiddity could not classify a sample
point for B9. [OCCT passed at 1e-7](round8/comparison.json) on the same
exports. The [direct replay](chain-points.md) confirms 74 unknowns and
123 wrong sides. Keep the original mark pending a primary reader retest.

## Source coverage and measurements in rounds 12–18

The [profile review](../evidence/profile-gaps.md) and
[solid edit review](../evidence/solid-edit-gaps.md) document why 171
requests remain unsupported. The original judge reports retain the
requested parameters. For the edits Springcraft detects the missing
capability before submitting stock. For profiles the serializer declines
operand A. Other operands can compile independently. No compiler failure
is attributed to unavailable syntax.

Round 16 adds 60 standalone stock files. For the 30 B33 bounding boxes
and 30 B41 boundary classifications Springcraft builds operand A and
asks a measurement question about that solid. PartUp produces the STEP
and Quiddity answers the query. These passes test the compiler and reader
together. They do not demonstrate in-language query operations. All 60
stock programs matched the compiled requests byte for byte.

Rounds 12, 13, 15 and 16 passed in full. Round 18 passed all 48 fillet
requests. All 24 [rounded shell openings](pilot18/README.md) were refused.
There were no raw failures requiring a secondary reader in these rounds.


## Point classification in rounds 34–43

Of 314 cases, 299 passed at 1e-7. All 1,139 primary programs matched
their compiled inputs. Quiddity failed 15 cases. OCCT repeated all 15
on the same saved files, with 159 paired export hashes checked. It
passed seven and failed eight with different reasons. All 15 remain
under review. The raw counts above use only Quiddity.

| Cases | Quiddity failures | OCCT passes among those failures | Paired reports |
|---|---:|---:|---|
| Fillet on earlier turned round | 1 | 1 | [B15 replay](chain-points.md) |
| Equal corner radius | 4 | 2 | [B15 replay](pilot37/README.md) |
| Nearly complete end rounding | 6 | 0 | [Cylinder control](pilot37/README.md) |
| Ball beside rod | 2 | 2 | [Intersection control](pilot40/README.md) |
| Clear inside box | 2 | 2 | [B9 annulus replay](chain-points.md) |

The controls show why a secondary mark alone cannot establish a pass.
For the cylinder ends each reader made errors on different points. For
the two ball and rod intersections all ten original B9 witnesses support
the secondary reading. No original result or tolerance was changed.
