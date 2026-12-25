# Partdown conformance handover

## Session boundary

Read [AGENTS.md](AGENTS.md) and [CLEAN_ROOM.md](CLEAN_ROOM.md) first. This checkout supports independent mathematical conformance. Choose one role per fresh session. Keep private comparisons and locally produced ShapeKit exports isolated. Public Partdown designs and accompanying published STEP may inform language behaviour under the provenance rules in CLEAN_ROOM.md. PartUp outputs are permitted. Never resume technical work here from an exposed conversation. Use only independently sourced evidence and controls. Record milestones in this handover without reference-derived details.

[Feedback procedure](CLEAN_ROOM.md#what-may-cross-back) — For private tester feedback accept only the approved general question. Establish the rule independently before designing a test. Send only independently reproduced defects and their basis to PartUp.

## Public evidence policy update

Public Partdown files and the matching STEP files published with them may inform compiler and conformance work. Record links, commit, access date and licence under the [public evidence policy](CLEAN_ROOM.md#public-evidence). Keep private test results and our own ShapeKit runs out of language evidence. PartUp outputs are allowed for implementation checks against independently derived expectations.

This merge incorporates the public evidence record from f7662f76 and the owner's clarification about locally run ShapeKit. The snapshot includes round 88 and the PartUp rename. Round 89 was completed separately after the push.

## Resume here

[All 33 NIST files](diagnostics/nist/runs.csv) now have live and replay
records. The [last nine](observed/exchange/analytic_nist/selection.csv)
include eight previously untested files and the analytic FTC08 control.
All nine stopped in the conformance reader. Across the 33 there are six
Q1/Q2 passes and 27 unsupported translations. No native STEP import was
tested in these pilots. No change to the score.

[PartUp #94](https://github.com/pzfreo/partup/issues/94) records the
[independent sketch union controls](diagnostics/ellipse-union/README.md).
On 0.2.4 a circle joined to a rectangle gives the derived 90 + 6π volume.
The identical disk specified as an ellipse fails. Moving the revolution
axis outside the noncircular union leaves the same unsupported diagnostic.
No change to credit. Recheck alongside #86 when a newer binary is available.

[Cam verification](diagnostics/drive/README.md#round-103-verification) checked all 16 segments. Both gear unions timed out, and the three reversed prism Booleans were refused in both modes. At 21:06 UTC the helical standalone runs and three timed prism pilots were still executing. The through-102 offline case and expansion ledgers matched exactly. Local helper target/finish106 is already waiting for target/r106 and target/r103 to finish before checking and regenerating the ledgers. Inspect target/finish106.log before restarting any work. Finalize the registered selections, counts, documentation and integration commit when both raw archives are through audit.

[Gripper gear checks](evidence/discovery/hoses/gears.md) account for 840 tooth vertices across three public Partdown 3 solids. [PartUp #93](https://github.com/pzfreo/partup/issues/93) records the measured internal angular difference. No changes to Partdown 2 eligibility. All 21 strict IDs from completed paired results after round 102 are disjoint from each other and from earlier wins (cam, 14 rims and six poles). Hold both long sweeps out of that subtotal awaiting replay.

[PartUp #92](https://github.com/pzfreo/partup/issues/92) now has a published Partdown 2 bicubic cut with 75 interpolated samples, centripetal parameters and not-a-knot boundaries. [Grid comparison](diagnostics/curve-inventory/README.md#interpolation-grids) checks all 79 doubly curved inputs. No direct pole conversion matches. PartUp 0.2.4 rejects even a flat literal surface cut. These results support the language investigation without changing the score. The three reversed placements were refused live in round 106.

[Public assembly register](evidence/discovery/hoses/README.md) records nine Partdown 3 machine snapshots and an updated Partdown 2 console. Three exported spline hoses and a helical spring support [PartUp #90](https://github.com/pzfreo/partup/issues/90) and [#91](https://github.com/pzfreo/partup/issues/91). Both checkers passed on publisher data. No Partdown 2 score change from these sources.

[Pole expansion](observed/families/coverage/extend106/outcomes.csv) added all three remaining cuts in both modes. Together the six poles passed at 1e-7 with maximum placement error 5.11 × 10⁻¹⁵ mm. Preserve these separately until rounds 103 and 106 complete. The two long sweep replays started at 20:52 UTC. The latest fully reconciled total remains 4,808 through round 102.

[Paraboloid pole](diagnostics/pole/README.md) verified the first spline interval by an independent derivative solve. Maximum station error 3.41 × 10⁻¹⁴ mm and maximum placed residual 5.11 × 10⁻¹⁵ mm. Round 106 pole pilots recovered all three round 80 refusals live and standalone. The other three pole IDs are running in target/x106. Reverse placement and timed prisms are the remaining six pilots in target/r106. The two twisted sweeps in target/r103/Helicalsweeps passed live but the helical gear timed out. Replay is pending. All remain separate from the reconciled ledger through 102. No full run or further push.

[All 14 turned spline rims](diagnostics/extended/README.md#standalone-results-on-024) now have strict passes in both modes. Round 105 was 9/9 plus 2/2 in expansion, joining the three lower fillets in round 104. Input-only regeneration and independent geometric checks covered all 20 records including the six tapered refusals. One tapered retry from round 90, no repeated wins. Raw records archived separately while the round 103 helical group runs. Do not add these to the through-102 count twice.

An independent padded first-interval control now gives a parabolic pole without the window in PartUp #55. Full unplaced stock measured 804.2477193189902 mm³ (256π) and small standalone tips matched 4πh² at the three cut heights. Check real placed stock and Boolean paths in the next nine.

[Drafted spline controls](diagnostics/placed-draft/README.md#spline-side-on-partup-024) identify a possible construction for unequal wall setbacks. [PartUp #89](https://github.com/pzfreo/partup/issues/89) records the collinear spline refusal, two equivalent line successes and the genuinely curved controls. No new Springcraft IDs were run or credited for this check.

[PartUp #88](https://github.com/pzfreo/partup/issues/88) reproduces two edit failures on an original split parabolic wall. Both unedited volumes agree with the integral to within 3 × 10⁻¹¹ mm³. The matching single cutter admits both edits. See [checks](diagnostics/extended/README.md#splitting-a-parabolic-wall). In round 105 both ordered and equal chamfer groups now pass all four cases apiece live and standalone. The second witnesses were independently verified on the plate or halfway along the matching cubic. Raised fillets are three strict live with replay pending. Count these only after ledger integration.

[Round 102](observed/families/coverage/README.md#partdown-2-round-102) added one strict common-interval intersection on 0.2.4. Retain the standalone timeout for b7f34ce861a18637 despite the live pass. The cumulative position is **4,808/5,217 (92.16%)**, with 4,615 strict passes, 187 required refusals and six NIST validity results. Open counts are 318 modelling, 29 exchange and 62 rejection. Published results remain unchanged.

Round 103 is still running the two twisted sweep measurements. Round 104 finished with three strict turned fillets and six refused tapered edits in both modes. Round 105 has six strict chamfer pilots in both modes and a strict fourth equal-setback result. The final ordered setback and raised fillets are in progress. Keep these separate pending ledger reconciliation.

[Turned rim controls](diagnostics/extended/README.md#raised-rings-and-chamfers) preserve three direct refusals and the exact contact alternative. [PartUp #87](https://github.com/pzfreo/partup/issues/87) has an independent reproduction. All three lower fillets and all three equal-setback pilots passed live and standalone at 1e-7 on 0.2.4. The three tapered fillets were refused in both modes. The remaining equal-setback case is in expansion. These are provisional results for rounds 104–105 pending the complete ledgers. The reconciled count remains 4,807 of 5,217.

[Extended spline control](diagnostics/extended/README.md) verifies a construction for the ten-span curve shared by **25** previously unresolved loft and turned-rim IDs. The complete ring and tapered stock integrals agree with PartUp exports within 1e-8 mm³. The three direct turned fillets were refused in both modes. Keep their programs separate from the contact construction on the same IDs. The plate cam passed both modes and two common-interval spline pairs passed live. Until the complete batch audits land, keep these provisional and the ledger at 4,807. The [push workflow](https://github.com/pzfreo/partdown-conformance/actions/runs/51841058105) passed for e1acd5721. No further push.

[Winding checks](observed/rejections/README.md#winding-and-meridian-checks-on-partup-024) added one required rejection on 0.2.4. Two ellipse combinations and six explicit crossing diagnostics remain unsupported. [PartUp #86](https://github.com/pzfreo/partup/issues/86) requests a precise invalid-input category. Across builds **4,807/5,217 (92.14%)** includes 4,614 strict, 187 required refusals and six NIST validity passes. Remaining are 319 modelling, 29 exchange and 62 rejection IDs. The plate cam passed live only so far. Keep rounds 102 and 103 provisional.

Pushed 52 commits to origin/main and verified e1acd5721 on 25 December 2026 UTC. Subsequent work is local. [FTC08 strips](diagnostics/nist/README.md#verified-strip-transport-on-partup-024) passed live and standalone on 0.2.4 with all 3,368 oriented triangles preserved in binary32. Eight analytic inputs remain unsupported. [27 NIST blockers](diagnostics/nist/surfaces.csv) now have individual face inventories. Across builds **4,806/5,217 (92.12%)** includes 4,614 strict, 186 required refusals and six validity results. Remaining are 319 modelling, 29 exchange and 63 rejection IDs. Rounds 102–103 are separate pending runs.

[Three public Partdown 3 pairs](evidence/discovery/version3-pairs.csv) now have a reproducible dimensional check. [PartUp #85](https://github.com/pzfreo/partup/issues/85) covers the flange, grid, stroke and slot findings. [#84 follow-up](https://github.com/pzfreo/partup/issues/84#issuecomment-8075248631) checks the phase of the flute set. The Partdown 2 position is unchanged.

[Engraved annulus](observed/exchange/README.md#engraved-annulus-on-024) adds one NIST Q1/Q2 result on 0.2.4. Eight other pilots remain unsupported. Across builds **4,805/5,217 (92.10%)** includes 4,614 strict geometry, 186 required refusals and five validity results. Open are 319 modelling, 30 exchange and 63 rejection IDs. Rounds 102 and 103 are provisional. Keep reporting new public language findings for either version to PartUp with pinned links, dates, licences and limits. [Partdown 2 evidence #83](https://github.com/pzfreo/partup/issues/83) and [Partdown 3 evidence #84](https://github.com/pzfreo/partup/issues/84) are separate. No full run, CI or push.

[Tilted expansion](observed/families/coverage/extend96/outcomes.csv) verified six more strict passes on PartUp 0.2.3. All seven passed on replay. Preserve the live union timeout for 5655066fbe0e0416. The cumulative position across builds is **4,614 strict geometry, 186 required rejections and four NIST validity results**. This leaves 319 modelling, 31 exchange and 63 rejection cases. The published score remains 3,011/5,217.

Rounds 102 and 103 remain provisional in target/r102 and target/r103. The latter covers three drive plates, three helical sweeps and three sharp spline lenses. Its cam control integral gives 5660.255761354492 mm³. The standalone export gave 5660.2557613545 mm³. Check both logs before starting more modelling trials. No full benchmark, CI or push.
[Evening evidence check](evidence/discovery/dec25/README.md#evening-check-2026-12-25-utc) added no public Partdown 2 examples. All 78 fountain design headers were version 3. [PartUp #76](diagnostics/rotated-rims/README.md) reproduced on the latest tagged 0.2.4 binary. The issue is closed and needs verification on a later build. The three rotated copies in round 102 failed live. No new credit.

[STEP recovery](observed/exchange/README.md#held-geometry-collapsed-edges-and-machined-plates) on PartUp 0.2.4 added two strict fixtures and three separate NIST validity passes. All three plate boundary integrals matched standalone export measures. Retain the [STC09 metadata difference](diagnostics/nist/README.md#plate-check). The external void and three crossed-bore solids remain unsupported. Across builds, **4,608 strict, 186 required refusals and four NIST validity passes** give 4,798/5,217 (91.97%). Open counts are 325 modelling, 31 exchange and 63 rejection. No full benchmark, CI or push.

[Shared-edge tests](observed/rejections/joints/selection.csv) added eight required refusals on 0.2.4. The three crossed arcs remain unsupported. [Position audit](observed/position.py) now counts 4,606 strict geometry passes, 186 required refusals and one NIST validity result across builds. Together 4,793/5,217 (91.87%). The 424 open IDs comprise 309 evidence gaps, 87 translation gaps, 21 infrastructure cases and seven blocked by compiler defects. No full benchmark, CI or push.

Correction to the earlier supplement audit below. The [fixture definitions](upstream/suite/src/generate/files.rs) explicitly allow the held components of an incomplete assembly and require recovery of the box with a collapsed edge. Both are translation work. The external void still needs invalid-input handling. The exchange adapter tests remain distinct from native STEP support.

[Counterclockwise expansion](observed/families/coverage/extend97/outcomes.csv) verified five more strict passes in both modes. The sixth had a distance calculation refusal. Across builds, **4,606 strict geometry passes** comprise 2,999 full-run passes, 12 solid alternatives, 1,453 isolated passes and 142 STEP adapter results. Separately there are 178 required refusals and one NIST validity pass. At that milestone the remaining 432 cases comprised 325 modelling, 36 exchange and 71 rejection cases.

[Round 101](observed/families/coverage/README.md#partdown-2-round-101) added three strict upright fillets on PartUp 0.2.4. Six horizontal mitres timed out in both modes. Strict results across builds now total **4,601 of 5,217** including 142 STEP adapter cases. Keep 178 required refusals and one NIST validity pass separate. The open set comprises 330 modelling IDs, 36 exchange and 71 rejection cases. No full run, CI or push.
[FTC08 inventory](diagnostics/nist/README.md) recovers one closed triangle mesh. Binary STL preserves the six printed decimal places but moves the vertices slightly. No conformance credit from the input analysis.

[Open supplement audit](observed/open_supplements.csv) covers all 107 uncredited exclusions. Of these, 73 need translation work and 31 need stronger evidence. The other three need native STEP input (PartUp #80) before malformed data can reach the compiler. Regenerate with `python3 -B observed/open_supplements.py` after updating supplements.csv. All 11 rejection and four exchange series passed offline audit. No additional benchmark IDs were run.

[Component pilots](observed/exchange/components/selection.csv) added two strict adapter results and one NIST Q1/Q2 result in both modes. Preserve the original result field in the archive and keep that NIST pass separate in the supplement ledger. No change to native STEP status. Ten reader tests passed, including deliberately moved and broken occurrences. The hyperbolic prism needs an exact nonpolynomial representation.

[Contact limits](observed/rejections/contacts/selection.csv) added 14 B18 passes. All four short pitches, five three-edge bevels and five two-contact bevels passed live and standalone. Independent positive controls measured 36π and 69 mm³ to displayed precision.

[Round 100](observed/families/coverage/README.md#partdown-2-round-100) verified all six remaining upright spline chamfers, including four unequal setbacks. The other three trials exposed a curved boss chamfer refusal. [PartUp #82](diagnostics/projected/chamfer-seam/README.md) independently reproduces a direct upright chamfer refusal. Through round 100, 4,598 strict geometry, one NIST validity pass and 178 required rejections leave 333 modelling, 36 exchange and 71 rejection cases open.

[Plane trials](observed/rejections/planes/selection.csv) added 16 required rejections using the common loft frame and the original draft angles. Crossed polygon outlines remain unsupported. [Round 99](observed/families/coverage/README.md#partdown-2-round-99) finished eight double-knot roof and four sloped rim cases. The 33 NIST public inputs were verified locally and use Q1/Q2. Keep them separate.

**Provisional work outside those totals.** Round 102 runs in target/r102 with rotated copies, periodic rims and common axial intervals. The common interval group reuses a refusal from target/x97 verified in both modes. Require strict live and standalone results before expansion. [PartUp #81](diagnostics/imported-faces/README.md) isolates feature-pair selection after a sibling cut.

[PartUp 0.2.4](diagnostics/release024/README.md) installed in a separate environment from the verified tagged Linux wheel. STEP import, wall exceptions, bounded solid offsets, closed splines and spline windows remain rejected. The 100, 101 and 128 turn sketch sweeps each yielded a single valid solid within 2 × 10⁻¹⁰ mm³ of Nπ/16. This verifies the requested #72 examples. The separate wire coil limit remains 100. Keep existing trials on their original binary. The [fillet limit round](observed/rejections/fillets/selection.csv) passed all nine plus all 18 additional cases live and standalone on 0.2.4. No changes to the judge.

[Public edit review](evidence/discovery/edits/README.md) independently confirms Partdown 2 STEP import. The [PartUp guide](evidence/discovery/partup-reference.md) describes a subset. Version 0.2.3 rejects even its own sibling STEP. [Issue 80](https://github.com/pzfreo/partup/issues/80) includes a control, minimal input and geometry expectations. Retest native STEP separately when supported. Shell exceptions and bounded solid offsets remain open in #50 and #53. No geometry credit from language probes.

[Supplement ledger](observed/supplements.csv) resolves 321 of 428 exclusions. [B22](observed/exchange/README.md) covers 110 generated inputs, 12 handwritten fixtures and 20 fillet chains through a fresh adapter read. [B18](observed/rejections/README.md) covers 15 dimensions, 13 boxes and meridians, 26 oversized edits, 20 size and selector errors, 27 fillet limits, 13 profile limits, 18 face displacements, 11 rolling limits, four bends, one curved meridian, eight draft angles, eight loft reversals, four short pitches and ten excessive chamfers. Every case passed live and standalone. The 178 required rejections are separate from 4,456 modelling + 142 exchange = 4,598 strict passes. Remaining exclusions are 36 exchange and 71 rejections.

Regenerate with `python3 -B observed/supplements.py`. The rolling and fold archives passed their audits, alongside ten diagnostic tests and 14 suite tests. The [round 93 expansion](observed/families/coverage/extend93/outcomes.csv) added 18 strict passes from 20 live and standalone. All 40 operand reconstructions checked independently. One union timed out twice and one was refused twice. Published combined run unchanged. No full benchmark, CI or push.

[Exclusion audit](observed/families/exclusions.csv) reconciles 428 IDs against the full suite, combined results, family inventory and earlier adapter. Of 249 rejection cases, 59 had a previous mapping and 190 did not. The original ledger leaves these uncredited. See the supplemental ledger above. The 179 STEP cases comprise 106 solid imports, 33 external NIST files, 20 meshes and 20 round trips. Preserve all in the denominator.

## Earlier results through round 95

[Round 95](observed/families/coverage/README.md#partdown-2-round-95) has three boss fillet timeouts and six refusals in both modes. The three pocket fillets share the [PartUp #79](diagnostics/projected/pocket/README.md) corner failure. The boss chamfer diagnostic needs a smaller control. No new credit or expansions. The 379 open cases now include 290 evidence gaps, 61 translations, 16 infrastructure cases and 12 compiler blockers. The round 93 expansion is still in progress.
[Contained sweep supplement](diagnostics/release023/contained/README.md) complete. Seven pilot passes plus one expansion pass duplicate earlier wins. Both 128-turn cases timed out live and standalone. The partial records and all successful controls passed the offline audit.

[Round 94](observed/families/coverage/README.md#partdown-2-round-94) added four strict direct fillet passes. Three convex seams hit the contact diagnostic and two moved rims timed out. Live and standalone agreed for all nine. Across records **4,410 distinct strict IDs** comprise 2,999 full-run passes, 12 solid alternatives and 1,399 isolated wins. Published score unchanged at 3,011/5,217. The 379 open modelling cases include 290 evidence gaps, 67 translations, 13 infrastructure cases and nine compiler blockers. There are 428 separate exclusions.

Excluded pending reconciliation. Eight of 20 cases in the round 93 expansion in target/x93 have passed both ways. No full benchmark, CI or push.
[PartUp #78](diagnostics/projected/seam/README.md) independently reproduces a vertical fillet contact crossing a smooth cubic join. The original small radius and unfilleted controls build. The 0.25 mm radius fails with the same diagnostic as three convex seam pilots. No conformance credit from the controls.

[Round 93](observed/families/coverage/README.md#partdown-2-round-93) added seven strict wins. The moved intersection b7f34ce861a18637 passed only on replay. Retain the live timeout. Difference e208828cf6a3dadf was refused in both modes. Across runs 4,406 distinct IDs now have strict passes, including 1,395 isolated wins. The published score remains 3,011/5,217. The 383 open modelling cases comprise 290 evidence gaps, 76 translations, 11 infrastructure cases and six compiler blockers.

[Round 92](observed/families/coverage/README.md#partdown-2-round-92) verified 8/9 projected prism pairs at 1e-7 on PartUp 0.2.3 live and standalone. The ten-span union 5047af56fefb81d4 remains open. The projection and polynomial continuation method supersedes the blanket cubic evidence gap for straight extrusions. Sixteen [edits](diagnostics/projected/edits.csv) still need two unequal distances.

**4,399 distinct strict IDs** across records comprise 2,999 full-run passes, 12 solid alternatives and 1,388 isolated wins. The published score remains 3,011/5,217. Of 390 open modelling cases, 290 need evidence, 84 need translation, ten need infrastructure work and six have independently reproduced compiler blockers. The 428 exclusions are separate. No full benchmark, CI or push.

The optional `--jobs` argument to rims.py splits disjoint IDs between original judge processes and leaves the 60-second limit intact. Each new recording saves live.csv before standalone replay.

[PartUp #77](diagnostics/projected/rim/README.md) isolates a chamfer failure on two adjacent projected cubic spans. Each span alone builds. The original eight-span fillet control passed its independent volume check.

[Projected cubic strips](diagnostics/projected/README.md) give exact geometric candidates for 60 prism pairs. The nine unextended pilots have eight live passes and one union refusal on 0.2.3. The 18 operand checks recovered the curves within 1.71 × 10⁻¹² mm. Await replay before changing credit. The next three groups use 1–2, 3–4 or 5–8 continued spans across both operands. [Frozen screen](diagnostics/projected/screen.csv).

[PartUp #76](diagnostics/rotated-rims/README.md) isolates three failures of a rotated elliptical cut on 0.2.3. The larger rotation passes the independent volume calculation. The original example establishes a compiler problem with small rotations. Whether the same cause affects cubic Booleans is unknown.

Nested Partdown cutters now record their dependencies beside each case. Replay verifies child digests and rejects missing or symlinked children. All 13 transport tests passed. Two original projected cubic controls match the calculated volumes. The nine projected-prism pilots and separate contained-sweep controls are in progress. No pilot credit yet.

[Public robot-arm evidence](evidence/discovery/dec25/README.md#public-robot-designs) verified thread-only bore geometry and circular selection. Filed PartUp #73 for recessed drilling, #74 for circular selection and #75 for rounding. Added evidence to #44 and #32. Indexed side orientation remains uncertain. These checks do not change Springcraft credit.

[Small-radius unit slopes](observed/families/coverage/README.md#round-87-with-a-small-sphere-and-unit-slopes) verified one existing strict case in nine on 0.2.3. Five lacked STEP mass and three were refused in both modes. No expansion or new credit.

[Single-command fillets and unabridged offsets](diagnostics/release023/README.md#six-edge-fillets-and-disappearing-edges) passed all nine pilots and 17 additions on PartUp 0.2.3 at 1e-7 live and standalone. These 26 stronger tests reuse strict IDs. The offline check covers all six selectors, inset planes and both pentagon offsets per case.

[PartUp 0.2.3](diagnostics/release023/README.md) installed from the official tagged wheel. Its digest matches the pinned binary branch. Independent controls for #68, #69 and #70 match the derived volumes. #55 and #71 remain open. [Round 91](observed/families/coverage/README.md#partdown-2-round-91) verified all ten elliptic drums with drafted caps and two more unequal corners at 1e-7 live and standalone. Only 4aff8497372797ce remains in the latter family. The [public update](evidence/discovery/dec25/README.md#public-github-update-at-1611-utc) found only version 3 sources.

**4,391 distinct strict passes across records** include 2,999 from the combined run, 12 solid alternatives and 1,380 isolated wins. The published score remains 3,011/5,217. The [398 open modelling IDs](observed/families/coverage/open.csv) comprise 382 needing evidence, ten infrastructure problems and six compiler defects. The other 428 exclusions are separate. No new combined run, CI or push.

[PartUp #72](https://github.com/pzfreo/partup/issues/72) requests removal of the 100-turn ceiling. [Original example and derivation](diagnostics/transverse-helix/limit.md). The two 128-turn cases already use two 64-turn halves. Retest a single sweep with a supplied fix, preserving the 60-second timeout.

Compiler-session prompt

> In pzfreo/partup, address issue #72. Remove the fixed 100-turn ceiling for valid helix sweeps while retaining geometric validation and safe resource checks. Verify 100, 101 and 128 turns using the independent example and volume Nπ/16 mm³ from the issue. Add regression tests including invalid inputs. Publish a commit-pinned Linux x86-64 pip wheel with its SHA-256 and return the install command. Leave the conformance repository and judge unchanged.

[Intermediate junction](observed/families/coverage/README.md#round-87-alternative-with-an-intermediate-junction) verified e26ccf30be882c99 live and standalone, reaching 17/20 unequal corners. Across records **4,379 distinct strict passes** include 1,368 isolated wins. The 410 open modelling IDs comprise 392 needing evidence, 12 infrastructure problems and six compiler defects. The [section analysis](diagnostics/curve-inventory/sections.md) rules out the four-point interpolation shortcut for generalized blends, the cubic ridges and the variable drum's spiral. The crossed cylinders require a separate changing contact law.

[Smaller spherical junction](observed/families/coverage/README.md#round-87-alternative-with-a-smaller-junction) added three distinct strict passes on PartUp 0.2.2 live and standalone. Of 20 unequal corners 16 have passed. The four remaining ones lack STEP mass in this alternative. Two older successes failed here and retain their previous credit. Across records **4,378 strict IDs** include 1,367 isolated wins. Of 411 modelling gaps 392 need evidence, 13 infrastructure work and six compiler fixes. The combined 3,011 and 428 exclusions remain unchanged.

[Height-field audit](diagnostics/curve-inventory/README.md#oblique-rulings-and-rotary-sweeps) rules out any open ruled or constant screw-motion patch on all 333 cells of 79 doubly curved inputs. The remaining eight ridges have one translation direction. This is an offline constructor audit with no credit.

[Round 90](observed/families/coverage/README.md#partdown-2-round-90) on the 0.2.2 wheel completed all three remaining spline revolutions in both modes. The [four-point construction and exact span tests](diagnostics/cubic-spans/README.md) cover all 136 periodic cubic IDs. The other 133 each have a certified obstruction to this particular interpolation method. Independent segments bypass single-command closure on the regular octagons. PartUp #71 remains separate. No compiler update or new CI run.

**4,375 distinct strict passes across records** comprise 2,999 original solids, the 12 formed alternatives and 1,364 isolated passes. The published combined result is 3,011/5,217. Of 414 modelling gaps, 392 need language evidence, 16 have measurement or runtime blockers and six have compiler defects. The 428 exclusions remain separate. Recheck [PartUp #70](https://github.com/pzfreo/partup/issues/70) with a supplied build later than 0.2.2 before retrying inward ellipse parallels.

Synced origin/main and pushed b1cb656a through round 88 with permission for CI. The [corpus](https://github.com/pzfreo/partdown-conformance/actions/runs/51807316171) and [Springcraft smoke](https://github.com/pzfreo/partdown-conformance/actions/runs/51807316097) checks passed. The [standalone replay](https://github.com/pzfreo/partdown-conformance/actions/runs/51807316113) matched all 5,217 published outcomes and passed the edge and section checks. All three workflows passed on 25 December 2026 UTC. Round 89 remains local.

[Round 89](observed/families/coverage/README.md#partdown-2-round-89) verified the ball, cone and lens in both modes on 0.2.2 under B36, completing all 27 sewing cases. The [audit](observed/families/coverage/expansions89.csv) and formed ledger give **4,372 distinct strict passes across records** (2,999 combined solids, 12 formed alternatives, 1,361 isolated). The published combined score remains 3,011/5,217. The [417 modelling gaps](observed/families/coverage/open.csv) comprise 395 needing evidence, 16 infrastructure problems and six compiler defects. Another 428 are excluded. The [LPG scale](evidence/discovery/dec25/README.md#lpg-scale-follow-up) is version 3 only.

The other six cases timed out live. Replay recorded five timeouts and one unsupported result for sweep 45d01cd83ce270d5. Both helical space cutters timed out in live and standalone mode. The public motion constructors supplied three additional programs for incomplete moved traces. The moved box exported and both intersections timed out independently. No diagnostic credit.

PartUp is now the project name throughout the maintained suite. Use `PARTUP`, `PARTUP_POINT_EDGES`, `partup` and `partup-driver`. The [wheel setup](diagnostics/release022/README.md) exposes the new command for the old 0.2.2 package. Preserve literal package and pinned tool names and raw historical run metadata. The renamed baselines retain the same bytes. Only the compiler column heading changed in results/comparison.csv. Frozen archives remain unchanged.

The compiler repository was renamed to [pzfreo/partup](https://github.com/pzfreo/partup). Use it for new issues. Verified [#71](https://github.com/pzfreo/partup/issues/71) and the exact SHA-256 of the 0.2.2 wheel at the new URL. Preserve the wheel metadata and the original build pins. The three workflow checkout targets now use the new repository name. The subsequent push exercised those targets.

The [length bounds](diagnostics/closed-spline/README.md#why-extra-through-points-do-not-repair-133-ids-under-this-model) rule out even additional samples on 133 IDs under one regular chord-length cubic interpolator. Exact rational checks establish a minimum incompatible length gap of 0.049177369923 mm. Separate local curve commands remain unproved.

[PartUp #71](https://github.com/pzfreo/partup/issues/71) asks for single-spline closure or a precise diagnostic. The [chord audit](diagnostics/closed-spline/README.md) found 133 of 136 cubic IDs have unequal knot-sample distances. Three tangent-to-axis IDs have equal distances but no established periodic closure convention. No pilot credit. The helical port controls now include swept elliptical relief in both hands.

[0.2.2 pattern checks](diagnostics/release022/README.md#imported-patterns-and-earlier-limits) verify fixes to #59 and #62. A new [helical slot](diagnostics/helical-ports/README.md) verifies the volume and area of one and four imported cuts. This supersedes the 0.2.1 warning for the tested version. Try spinning one tooth space on an axial blank. The 100-turn limit is explicit (#57). The spline window remains blocked (#55).

The [specialized command audit](observed/direct/special/README.md#geometry-only-fillets) reconciles the request digests and identifies the 26 remaining geometry-only IDs. Twenty require changing radii and six use elliptical arcs. Thirteen other specialized IDs already contain ordinary fillets. The catalogue totals exclude both groups.

[Round 88](observed/families/coverage/README.md#partdown-2-round-88) verified all 24 planar sewing requests under B36 on 0.2.2. The translator fits the loose STEP loops to a common prism within the requested tolerance. No new command is claimed. Nine pilots and 15 additions passed live and standalone. Three curved sewing requests remain. **4,369 strict IDs across records** include 2,999 original solids, the 12 formed alternatives and 1,358 isolated wins (1,311 unsupported, 14 refusals and 33 failures). The combined run remains 3,011. Remaining modelling gaps total 420 (418 unsupported and two failures) plus 428 exclusions.

[Formed alternatives](observed/formed/README.md) now give all 12 combined B18 refusals separate strict solids. The ten half-thickness plates passed live and replay on 0.2.2 after nine pilots and one expansion. Two earlier direct tests already passed on 0.2.1. The cross-record total is **4,345 strict IDs** with no change in published outcomes or remaining gaps.

[Complementary tools](observed/direct/followup/README.md) verified all three remaining multi-edge post feet with real fillets. The spindle and inside-corner retries still fail B15. The direct catalogue has 1,574 strict IDs of 1,602, 25 failures and three allowed refusals. Geometry coverage is unchanged.

[Round 87](observed/families/coverage/README.md#partdown-2-round-87)
verified two more strict unequal corners. Both modes agreed on the remaining five missing mass failures, one refusal and one timeout. Thirteen of 20 unequal corners now pass.
Combined remains **3,011/5,217**. The **1,334 isolated wins** comprise
1,287 unsupported, 14 refusals and 33 failures. Remaining gaps are
442 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,345 distinct IDs** have credit including 12 permitted refusals in the combined run. Of the 444 remaining modelling gaps, 422 lack language evidence, 16 have infrastructure problems and six have compiler blockers.

[Turned bevels](observed/direct/special/README.md#turned-bevels) verified ten more direct variants. One cap lacked STEP mass. The [catalogue](observed/direct/catalog/variants.csv) now covers 1,601 IDs with 1,571 strict, 25 failed, two refused and three B18 permitted refusals. This includes reductions using a larger blank. The five ordinary operation names and all previously translated selected-face offsets and chamfers have been tried. [PartUp #70](https://github.com/pzfreo/partup/issues/70) records both independently tested [ellipse limitations](diagnostics/oval-parallel/README.md) that prevent the drafted-wall route to the ten elliptic drums. The absence of a demonstrated two-distance command remains a separate evidence gap.

[Planar bevels](observed/direct/special/README.md#planar-bevels) verified 53 direct variants across two modes on 0.2.2. Twenty are successive chamfers and 33 use a chamfered blank with a finite outside trim. The separate catalogue now has 1,561 strict IDs of 1,590.

[Junctions](observed/direct/special/README.md#three-way-corners-and-post-feet) added 29 direct passes. Both refusals were multi-edge feet. Across all variants, 1,508 of 1,537 IDs pass strictly. [PartUp #69](https://github.com/pzfreo/partup/issues/69) documents a separate six-edge refusal. The partial constructions retain the original geometry score.

[Selected face offsets](observed/direct/special/README.md#selected-face-offsets) passed 78 of 78 in both modes, including all 60 expansion cases. With the specialized fillet cases the catalogue now has 1,479 strict IDs of 1,506. No new geometry credit.

[Standalone variants](observed/direct/catalog/variants.csv) now cover every missing command in the five ordinary operation types. Across releases there are 1,359 strict IDs, 24 failures and three B18 permitted refusals. [Specialized fillet reductions](observed/direct/special/README.md) added 42 strict direct versions in both modes. No duplicate geometry credit. Rebuild the inventory with `python3 -B observed/direct/catalog.py`. [PartUp #68](https://github.com/pzfreo/partup/issues/68) records a disappearing diagonal in a negative offset. Next investigate specialized face offsets using the independently verified support planes.

[Direct relief](observed/direct/v022/README.md) passed nine strict cases including all eight drafted pockets. Two groove trials failed B15. The three literal zero operations produced B18 permitted refusals in both modes. Strict wins are 1,353 of 1,377 distinct direct trials, with nine still untried. Record specialized request reductions separately.

[Round 86](observed/families/coverage/README.md#partdown-2-round-86)
added five strict unequal corners on 0.2.2. All three expansion cases lacked STEP mass. Eleven of 20 unequal corners now pass and all have been attempted.
Combined remains **3,011/5,217**. The **1,332 isolated wins** comprise
1,285 unsupported, 14 refusals and 33 failures. Remaining gaps are
444 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,343 distinct IDs** have credit including 12 permitted refusals. Of the 446 remaining modelling gaps, 422 lack language evidence, 18 have infrastructure problems and six have compiler blockers.

[Direct limits](observed/direct/v022/README.md) added 11 strict direct variants in 15 attempts. All nine remaining turned profiles passed both fillets. Across releases 1,344 of 1,364 direct IDs pass and 22 are still untried. Four B15 ambiguities remain in this round. Geometry credit is unchanged.

The [public design refresh](evidence/discovery/dec25/README.md#search-update-at-1355-utc) verified a new version 3 bushing against its published STEP. Equal chamfer setbacks reproduce its volume. Keep the version 2 command inventory unchanged.

[Additional direct trials](observed/direct/v022/README.md) on 0.2.2 verified 14 of 23 IDs. All seven opening cases and four disappearing roots passed. The nine B15 failures remain visible. Across releases 1,333 of 1,349 unique direct cases have strict passes, with 37 IDs still missing a trial. No additional geometry credit.

Use [PartUp 0.2.2](diagnostics/release022/README.md), supplied build
7d12454cb62d1c1c8df58aae1028d05ea97ebbe1. In this workspace run
`source /workspace/scratch/activate-022`. The pinned wheel SHA-256 matched.
Nested cutters (#61) and placed drafts (#63) now pass the original
controls. All 16 drafted taper cases passed both modes. Keep the 0.2.2
results separate from the baseline. Placed loft, proximity shell,
arc loss, reflected shoulder, missing mass and the groove classification
control still reproduce. [PartUp #67](https://github.com/pzfreo/partup/issues/67)
reports an incorrect normal thickness on a circular loft, independently
reproduced on both releases.

[Direct variants](observed/direct/README.md) on 0.2.1 reached
**1,319/1,335** strict passes across 46 rounds. The 18 retries all passed
using transverse shelf openings or turned frustums. Original draft
and proximity outcomes remain archived. No duplicate geometry credit.
Run `python3 -B observed/direct/summary.py` for the offline inventory.
51 IDs still have at least one untried operation. Next look at adjacent
box openings, closed-limit fillets and the two remaining spindle offsets.
Use a separate record for further 0.2.2 pilots. The
[groove control](diagnostics/groove-classify/README.md) isolates the
reader disagreement at radius 7.27 and z = 6.03.

[Round 85](observed/families/coverage/README.md#partdown-2-round-85)
verified two more unequal corners. The [single shoulder diagnostic](diagnostics/loft-mass/README.md) isolates missing face mass similar to Quiddity #790. Six of 20 unequal corners now pass. Twelve need further reader investigation and two remain untried.
Combined remains **3,011/5,217**. The **1,327 isolated wins** comprise
1,280 unsupported, 14 refusals and 33 failures. Remaining gaps are
449 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,338 distinct IDs** have credit including 12 permitted refusals. 451 modelling gaps remain.

[Direct variants](observed/direct/README.md) on 0.2.1 now have **804/823** strict passes in both modes. All 13 inner-corner and half-cylinder treatments passed. Of 30 additional fillet trials, 29 passed and a2592faf1b3bca98 failed B15. No duplicate geometry credit.


[Round 84](observed/families/coverage/README.md#partdown-2-round-84)
verified four unequal-radius corners across two independently replayed nine-case trials. Both complete outcome files remain archived. Neither construction qualified for expansion.
Combined remains **3,011/5,217**. The **1,325 isolated wins** comprise
1,278 unsupported, 14 refusals and 33 failures. Remaining gaps are
451 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,336 distinct IDs** have credit including 12 permitted refusals. 453 modelling gaps remain.

[PartUp #66](https://github.com/pzfreo/partup/issues/66) records a
[reflected loft shoulder](diagnostics/loft-reflection/issue.md)
whose parameter loop fails for one orientation. The recorder and
replay now verify two case-local sibling cutters independently.
All 12 transport tests passed. The [changing-radius control](diagnostics/unequal-rounds/README.md) gives the geometry and baseline volume.

[Direct variants](observed/direct/README.md) on 0.2.1 now have **762/780** strict passes in both modes. All 36 curved-edge variants and 34 of 35 limit trials passed. A tiny remaining cap at b88486fc29762cee returned ambiguous B15. No duplicate geometry credit.


[Round 83](observed/families/coverage/README.md#partdown-2-round-83)
closed all 20 ordinary circular setbacks with an independent tangent patch. All nine pilots and 11 additional IDs passed at 1e-7 live and on standalone replay.
Combined remains **3,011/5,217**. The **1,321 isolated wins** comprise
1,274 unsupported, 14 refusals and 33 failures. Remaining gaps are
455 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,332 distinct IDs** have credit including 12 permitted refusals. There are 457 remaining modelling gaps.

[Direct variants](observed/direct/README.md) on PartUp 0.2.1 cover
**823 distinct IDs**. All 19 nine-case rounds and their qualified
expansions are archived with **804 strict passes**, 14 refusals
and five B15 failures. The [command inventory](observed/direct/coverage.csv)
counts 60 IDs under two commands. No duplicate geometry credit.
All 56 drafts and all 20 successive offsets passed. The first
root-offset run disagreed over refusal labels. The direct recorder
now distinguishes refusal of a complete program from missing
translation. The same nine IDs then agreed in both modes. All
11 transport tests passed.

* [PartUp #63](https://github.com/pzfreo/partup/issues/63) covers
  [placed draft](diagnostics/placed-draft/README.md). Use the Partdown 2
  extrusion argument on XY with inverse attachments in moved frames.
* [PartUp #64](https://github.com/pzfreo/partup/issues/64) blocks
  nine [stepped openings](diagnostics/shell-face/README.md). A tenth
  refusal on a tilted box needs evidence about the right selector.
* [PartUp #65](https://github.com/pzfreo/partup/issues/65) covers
  four [disappearing arcs](diagnostics/arc-offset/README.md).
  Two spindle offsets, one closed bore, a rounded corner and a nearly vanished cap fail B15.
* Next recheck affected triples on a new binary. Keep standard
  [controls](diagnostics/direct-operations/README.md) separate from
  Springcraft. Use check.py for offline audits and standalone replay.

[Round 82](observed/families/coverage/README.md#partdown-2-round-82)
returned no passes. The 128-turn split 45d01cd83ce270d5 timed out live and lacked a moved request on replay. Both reports are preserved as provisional.
Combined remains **3,011/5,217**. The **1,301 isolated wins** comprise
1,254 unsupported, 14 refusals and 33 failures. Remaining gaps are
475 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,312 distinct IDs** have credit. No change to the combined result.

[PartUp #62](https://github.com/pzfreo/partup/issues/62) reproduces a wrong solid for [spun imported cuts](diagnostics/spun-import/issue.md) on 0.2.1. The original four explicit cuts give 384 mm³. The spun cutter leaves 420 mm³. Do not apply the spin shortcut to imported tooth spaces.

[Printer evidence](evidence/discovery/dec25/README.md#printer-assemblies-at-1152-utc) adds 64 public version 2 files without paired STEP. The [independent gear control](diagnostics/release021/README.md#gear-outline) has planar flanks. Retain the explicit elliptic patches.

[Round 81](observed/families/coverage/README.md#partdown-2-round-81)
closed all 24 smooth lofts on PartUp 0.2.1. The 9 pilots and 15 expansion cases passed at 1e-7 in both modes. All 77 cutter programs also passed the station audit.
Combined remains **3,011/5,217**. The **1,301 isolated wins** comprise
1,254 unsupported, 14 refusals and 33 failures. Remaining gaps are
475 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,312 distinct IDs** have credit including 12 permitted refusals. Of 477 open modelling IDs, 462 need evidence, eight have compiler blockers, five need infrastructure work and two need translation. Prioritize the two helical gears with the placed crown and mirrored array controls. The 128-turn split exceeded 60 seconds on 0.2.0. The 101-turn diagnostic remains blocked on 0.2.1.


The [flat skin check](diagnostics/release021/README.md) now returns the predicted volume and area. A curved grid is explicitly refused. The spline window and 101-turn controls remain blocked.

[Round 80](observed/families/coverage/README.md#partdown-2-round-80)
added four strict passes on 0.2.0. All three external spur gears and the internal gear passed. The two meshing unions timed out and three tips were refused in both modes.
Combined remains **3,011/5,217**. The **1,277 isolated wins** comprise
1,230 unsupported, 14 refusals and 33 failures. Remaining gaps are
499 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,288 distinct IDs** have credit including 12 permitted refusals. Use 0.2.1 from round 81. The [release checks](diagnostics/release021/README.md) confirm the quarter turn and spun cut fixes and an opposing helical array. The seam split and nested import still fail. Next try three lofts each with three, four and five stations.

[PartUp 0.2.1 controls](diagnostics/release021/README.md) verified the three groove volumes for #18. A placed transverse elliptic patch also builds. Revisit both helical gears after the loft pilots. Round 80 stays on 0.2.0. The [new switch designs](evidence/discovery/dec25/README.md#search-update-at-1127-utc) use Partdown 3.

The 40-tooth wheel passed in both modes, completing all three external spur gears. Both meshing pairs are pending replay. [PartUp #61](https://github.com/pzfreo/partup/issues/61) records the [nested cutter diagnostic](diagnostics/nested-cutter/issue.md). A [rounded cavity control](diagnostics/loft/README.md#rounded-transitions-between-stations) suggests a route to smooth lofts. It interpolates the given circles on untouched spans and fillets only intervening seams.

[PartUp #60](https://github.com/pzfreo/partup/issues/60) documents a capacity boundary with [independent rectangular rails](diagnostics/history-bound/issue.md). 512 pads build, 513 are rejected. In the same nine round 80 pilots the pinion, internal gear and lightened gear have strict results in both modes. Repeating the same [cutter](diagnostics/spun-cut/notch.part) at different [placements](diagnostics/spun-cut/slots.part) gave the predicted 408 mm³. The spur wheel passed live with this reduction and is replaying. No provisional additions to the ledger.

The [curve inventory](diagnostics/curve-inventory/README.md) checks 260 open IDs offline. It separates 138 periodic profiles, 35 nonplanar paths, 79 height nets curved in both parameters and eight extruded double-knot cubic ridges. No diagnostic credit. Round 80 is in progress with six gear IDs and three tips. The pinion passed live, awaiting replay.

[Round 79](observed/families/coverage/README.md#partdown-2-round-79)
added eight strict passes in both modes. Six transverse disks through 64 turns and both heat-set inserts passed. The 128-turn pilot and the helical gear have no credit.
Combined remains **3,011/5,217**. The **1,273 isolated wins** comprise
1,226 unsupported, 14 refusals and 33 failures. Remaining gaps are
503 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records **4,284 distinct IDs** have credit including 12 permitted refusals. Next investigate spur gears, mating and internal teeth and three different paraboloid tip heights.

[11:00 UTC public recheck](evidence/discovery/dec25/README.md#recheck-at-1100-utc) found no new or changed design or STEP paths in 53 accessible repositories. One earlier workshop returned 404. Kelva permits Apache-2.0 or MIT. The pinned #59 report now links to the dual licence.

The [affine symmetry diagnostic](diagnostics/affine-axes/README.md) checked every remaining affine ID. None of the eight spheres or eight tori can be represented by a single revolution. This is an offline geometric result only.

[PartUp #59](https://github.com/pzfreo/partup/issues/59) reproduces rejection of a repeated loft cut. The [additive control](diagnostics/spun-cut/README.md) repeats obliquely clipped ellipse segments correctly. Both dense 64-turn IDs passed live and await replay. Gear flank weights in all eight first operands lie between 0 and 1. Investigate clipped elliptic segments repeated at the tooth pitch.

[All 14 unequal curved joints](diagnostics/skew-setbacks/README.md) require varying ruling lengths. No independent setbacks were found in 205 public chamfer calls. Reclassified as insufficient language evidence without changing outcomes. The fourth moderate twist passed both ways. Dense checks continue.

A split 128-turn pilot reached the existing 60 s compiler timeout in both modes. The live adapter classified this as refused while replay reported timeout. The observed worker now sends the established timeout status. No thresholds changed. The split operand took 132.8 s outside the judge. No credit.

[Round 78](observed/families/coverage/README.md#partdown-2-round-78)
added 15 strict live and standalone passes on 0.2.0. All 12 bowed wall inputs passed, and both directions from the bisector avoid the [angle ambiguity](evidence/discovery/dec25/README.md#partial-revolution-direction) for three parabolic turns. Single-direction results are excluded. The original clipping route exposed [PartUp #56](https://github.com/pzfreo/partup/issues/56).
Combined remains **3,011/5,217**. The **1,265 isolated wins** comprise
1,218 unsupported, 14 refusals and 33 failures. Remaining gaps are
511 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,276 distinct IDs have credit including 12 permitted refusals. Of 513 modelling gaps, 496 need language evidence, 14 need translations and three need measurement work. Investigate transverse twist with helical tools next.

[Round 77](observed/families/coverage/README.md#partdown-2-round-77)
added nine strict passes live and standalone on 0.2.0 with [symmetric quadratic spans](diagnostics/quadratic-path). This uses the three-point interpolation property measured in the original controls. Six hyperbolic profiles remain open. [PartUp #55](https://github.com/pzfreo/partup/issues/55) records the independent spline window failure.
Combined remains **3,011/5,217**. The **1,250 isolated wins** comprise
1,203 unsupported, 14 refusals and 33 failures. Remaining gaps are
526 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,261 distinct IDs have credit including 12 permitted refusals. Of 528 modelling gaps, 511 need language evidence, 14 need translations and three need measurement work. Next try the parabolic wall and axis contacts.

[Round 76](observed/families/coverage/README.md#partdown-2-round-76)
and [round 75](observed/families/coverage/README.md#partdown-2-round-75) added 19 strict passes on 0.2.0. Both triangular helices, all four thread runouts, all seven affine cones and all six elliptic conic fillets passed live and standalone. Three hyperbolic pilots were unsupported. All 18 hyperbolic shoulders remain open.
Combined remains **3,011/5,217**. The **1,241 isolated wins** comprise
1,194 unsupported, 14 refusals and 33 failures. Remaining gaps are
535 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,252 distinct IDs have credit including 12 permitted refusals. Of 537 modelling gaps, 520 need language evidence, 14 need translations and three need measurement work. Next test symmetric quadratic spans with three-point paths. No general spline interpolation rule established.

[Round 74](observed/families/coverage/README.md#partdown-2-round-74)
and [round 73](observed/families/coverage/README.md#partdown-2-round-73) added 47 strict passes with the 0.2.0 wheel. All 28 circular or rectangular helices and 19 homothetic lofts passed live and on standalone replay. Keep each main file with its case-local Partdown tool. See [attachment controls](diagnostics/attached-cutter) for the placement proof.
Combined remains **3,011/5,217**. The **1,222 isolated wins** comprise
1,175 unsupported, 14 refusals and 33 failures. Remaining gaps are
554 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,233 distinct IDs have credit including 12 permitted refusals. Of 556 modelling gaps, 526 need language evidence, 20 need translations, seven have compiler blockers and three have measurement issues. Try the remaining polygonal screws, trimmed threads and affine cones next.

[Round 72](observed/families/coverage/README.md#partdown-2-round-72)
added ten strict passes with the 0.2.0 wheel. All nine pilots and the last leaning room passed live and standalone.
Combined remains **3,011/5,217**. The **1,175 isolated wins** comprise
1,128 unsupported, 14 refusals and 33 failures. Remaining gaps are
601 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,186 distinct IDs have credit including 12 permitted refusals. [PartUp #30](https://github.com/pzfreo/partup/issues/30) records the independent [ellipse and polygon reproduction](diagnostics/ellipse-window/issue.md). No score from that control. Review placement evidence for lofts and helical cuts next.

[Round 71](observed/families/coverage/README.md#partdown-2-round-71)
added nine strict passes on 0.2.0, live and on replay. The elliptical closure and two post junction triples exhaust their groups.
Combined remains **3,011/5,217**. The **1,165 isolated wins** comprise
1,118 unsupported, 14 refusals and 33 failures. Remaining gaps are
611 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,176 IDs have credit including 12 permitted refusals. The junctions use mutual trimming, leaving #16 open independently. Next investigate the smaller upright rounds on earlier cylindrical rounds.
[Round 70](observed/families/coverage/README.md#partdown-2-round-70)
added nine strict passes with the 0.2.0 wheel. All six adjoining paths and three elliptical horns passed live and on replay. No eligible sibling remains.
Combined remains **3,011/5,217**. The **1,156 isolated wins** comprise
1,109 unsupported, 14 refusals and 33 failures. Remaining gaps are
620 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,167 IDs have credit including 12 permitted refusals. An offline conic inventory found three more true ellipses among face deletions. Next test these and the two triples of post and hole junctions.

[Round 69](observed/families/coverage/README.md#partdown-2-round-69)
added six strict passes on 0.2.0. All 23 former diagnostic spindle recoveries now pass on the pinned reader. Both partial horns also passed.
Combined remains **3,011/5,217**. The **1,147 isolated wins** comprise
1,100 unsupported, 14 refusals and 33 failures. Remaining gaps are
629 unsupported, 0 uncredited refusals and 2 failures, plus 428 exclusions.
Across records 4,158 distinct IDs have credit including 12 permitted refusals. The [sleeve diagnostic](diagnostics/thin-tube/README.md) isolates two of three measurement gaps. The third is the B15 linked ring chamfer.

[Round 68](observed/families/coverage/README.md#partdown-2-round-68)
added eight strict passes on 0.2.0. Seven pilots and the remaining polygon passed live and standalone. Three of the original 23 reader controls remain open.
Combined remains **3,011/5,217**. The **1,141 isolated wins** comprise
1,095 unsupported, 14 refusals and 32 failures. Remaining gaps are
634 unsupported, 0 uncredited refusals and 3 failures, plus 428 exclusions.
Across records 4,152 distinct IDs have credit including 12 permitted refusals. Six measurement cases remain. The [public rescan](evidence/discovery/dec25/README.md) found no further independent evidence in the two pedestal leads.

[Round 67](observed/families/coverage/README.md#partdown-2-round-67)
added 13 strict passes on 0.2.0. All nine pilots and four apple expansions passed live and on replay with the original reader. Ten of the 23 earlier diagnostic recoveries still need independent solutions.
Combined remains **3,011/5,217**. The **1,133 isolated wins** comprise
1,092 unsupported, 14 refusals and 27 failures. Remaining gaps are
637 unsupported, 0 uncredited refusals and 8 failures, plus 428 exclusions.
Across records 4,144 distinct IDs pass including 12 permitted refusals. Of 645 modelling gaps in 85 generators, 548 need evidence, 14 translations, 14 measurement investigation and 69 have compiler blockers. Next apply the clipped disk construction to rounded polygon corners and inside-corner shells, then test equal ellipse diameters on thin annuli and the horn.

[Horn-ray diagnosis](diagnostics/horn-ray/README.md) — B26 counts a torus exit 0.114109067 mm inside the cylinder. The inner STEP loop winds −1 at this hit, confirming the trim excludes it. Recheck trimmed_hits on a newer reader. No score change.

[Round 66](observed/families/coverage/README.md#partdown-2-round-66)
added eight strict passes on 0.2.0. Seven of nine pilots and the last cap chamfer passed live and on replay. All 24 spheroid Booleans and all 12 cap treatments now pass. The horn still has B26 and the ring chamfer reproduced [PartUp #27](https://github.com/pzfreo/partup/issues/27).
Combined remains **3,011/5,217**. The **1,120 isolated wins** comprise
1,089 unsupported, 14 refusals and 17 failures. Remaining gaps are
640 unsupported, 0 uncredited refusals and 18 failures, plus 428 exclusions.
Across records 4,131 distinct IDs pass including 12 permitted refusals. Of 658 modelling gaps in 88 generators, 548 need evidence, 14 translations, 27 measurement investigation and 69 have compiler blockers. Next isolate the B26 horn ray, check the current artifact branch and investigate the remaining reader classifications. The six leaning-wall selections meet at common vertices, so separate one-edge fillets need independent justification.

[Round 65](observed/families/coverage/README.md#partdown-2-round-65)
added 21 strict passes on 0.2.0. Every pilot and expansion passed live and on replay. The reflected meridian and explicit tangent cut clear all touching pairs, spheroids with boxes and cap fillets.
Combined remains **3,011/5,217**. The **1,112 isolated wins** comprise
1,081 unsupported, 14 refusals and 17 failures. Remaining gaps are
648 unsupported, 0 uncredited refusals and 18 failures, plus 428 exclusions.
Across records 4,123 distinct IDs pass including 12 permitted refusals. Of 666 modelling gaps in 91 generators, 548 need evidence, 15 translations, 35 measurement investigation and 68 have compiler blockers. Next test the reflected meridian on the remaining complete turns, cap chamfers and perpendicular rings.

[Round 64](observed/families/coverage/README.md#partdown-2-round-64)
added ten strict wins on 0.2.0. Seven of nine pilots and three of three qualified expansions passed live and standalone. All six grooves and four circular tools on sloped blocks now pass. Two unequal-axis caps lack mass.
Combined remains **3,011/5,217**. The **1,091 isolated wins** comprise
1,060 unsupported, 14 refusals and 17 failures. Remaining gaps are
669 unsupported, 0 uncredited refusals and 18 failures, plus 428 exclusions.
Across records 4,102 distinct IDs pass including 12 permitted refusals. Of 687 modelling gaps in 92 generators, 548 need evidence, 28 translations, 43 measurement investigation and 68 have compiler blockers. Next investigate the remaining three cap fillets and exact reflected half-ellipse constructions for touching and boxed spheroids.

[Round 63](observed/families/coverage/README.md#partdown-2-round-63)
added three strict wins on 0.2.0 with a circular cap arc and a separate revolved groove cut. All 72 requests have standalone files. No triple qualified.
Combined remains **3,011/5,217**. The **1,081 isolated wins** comprise
1,050 unsupported, 14 refusals and 17 failures. Remaining gaps are
679 unsupported, 0 uncredited refusals and 18 failures, plus 428 exclusions.
Across records 4,092 distinct IDs pass including 12 permitted refusals. Of 697 modelling gaps, 552 need evidence, 35 translations, 42 measurement investigation and 68 have compiler blockers. Filed [PartUp #26](https://github.com/pzfreo/partup/issues/26) with an independent ellipse subtraction control. Next investigate unequal cap finishes, sloped circular intersections and exact groove tangency.

[Round 62](observed/families/coverage/README.md#partdown-2-round-62)
added one strict coincident spheroid on the [0.2.0 wheel](diagnostics/v020/README.md). All nine standalone replays agreed. Eight B1 failures prevent expansion.
Combined remains **3,011/5,217**. The **1,078 isolated wins** comprise
1,047 unsupported, 14 refusals and 17 failures. Remaining gaps are
682 unsupported, 0 uncredited refusals and 18 failures, plus 428 exclusions.
Across records 4,089 distinct IDs pass including 12 permitted refusals. Of 700 modelling gaps in 93 generators, 570 need evidence, 25 translations, 37 measurement investigation and 68 have compiler blockers. The five independent oval controls reproduce missing face mass in four placements. Investigate the reader and check for a later binary covering #15–19.

The [exact translation pair](diagnostics/v020/README.md#exact-translation-pair-for-quiddity-073) isolates reader sensitivity with identical topology and integer coordinates. Related open [Quiddity #790](https://github.com/pzfreo/quiddity/issues/790) covers the missing pole mass symptom. Recheck this pair with a new reader alongside #915. No score change.

[README search](evidence/discovery/dec25/README.md#readme-search-and-verified-through-cut-chamfers) added 173 Partdown 2 paths and 34 STEP paths to the survey. The tray supports [PartUp #25](https://github.com/pzfreo/partup/issues/25), reproduced with an original bore and a working feature-pair control. Three wire covers confirm combined edge selections for #16. No change to scores.

## Previous wheel milestones

[Round 61](observed/families/coverage/README.md#partdown-2-round-61)
added two strict passes for nearly coincident boxes on c310fa9. All nine outcomes repeated on standalone replay. No triple qualified.
Combined remains **3,011/5,217**. The **1,077 isolated wins** comprise
1,046 unsupported, 14 refusals and 17 failures. Remaining gaps are
683 unsupported, 0 uncredited refusals and 18 failures, plus 428 exclusions.
Across records 4,088 distinct IDs pass including 12 permitted refusals. Of 701 modelling gaps in 93 generators, 570 need evidence, 15 translations, 29 measurement work and 87 had a blocked compiler route at this checkpoint.

[Additional public designs](evidence/discovery/dec25/README.md#additional-public-designs-and-two-matching-exports) support [PartUp #24](https://github.com/pzfreo/partup/issues/24). The [0.2.0 controls](diagnostics/v020/README.md) reopen the 19 spheroids under #14. Next test prolate and oblate stock against boxes and other spheroids. The frozen binary still fails #15–19 despite upstream closures.

The [14 unequal chamfers](diagnostics/unequal/README.md) have a 2:1 ratio and skew contact lines. Parallel and homothetic rulings failed the numerical screen. No scores changed. Filed [PartUp #22](https://github.com/pzfreo/partup/issues/22) with an [independent pair](diagnostics/ring-seam/issue.md) where a remote change of meridian switches a root fillet between refusal and success. Repeated with fresh output paths. Build success alone leaves geometry unverified.

[Round 60](observed/families/coverage/README.md#partdown-2-round-60)
added seven strict passes on c310fa9. Six pilot wins and the final crowned bar replayed at 1e-7. The three perpendicular ring cases remain uncredited. All 93 requests have standalone files.
Combined remains **3,011/5,217**. The **1,075 isolated wins** comprise
1,046 unsupported, 14 refusals and 15 failures. Remaining gaps are
683 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across records 4,086 distinct IDs pass including 12 permitted refusals. Of 703 modelling gaps in 94 generators, 570 need evidence, 15 translations, 31 measurement work and 87 have a blocked compiler route.

[PartUp #21](https://github.com/pzfreo/partup/issues/21) reproduces the run_on parser rejection for chamfers and fillets. Added a subtractive loft control to [#20](https://github.com/pzfreo/partup/issues/20). All 19 remaining two-section lofts need moved intersections. The direct route requires placed planes. Ten unequal elliptic drum chamfers lack an exact offset construction. Next investigate the other 14 unequal treatments, the ring refusal and reader ambiguities.

The [expansion audit](observed/families/coverage/expansions60.csv) now covers 180 triples. The historical --through 52 report reproduces byte for byte.

[Round 59](observed/families/coverage/README.md#partdown-2-round-59)
added 10 strict passes with c310fa9. Two cylinder triples and four expansion cases passed live and on replay. Three stretched cone pilots were refused in both modes.
Combined remains **3,011/5,217**. The **1,068 isolated wins** comprise
1,039 unsupported, 14 refusals and 15 failures. Remaining gaps are
690 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across records 4,079 distinct IDs pass including 12 permitted refusals. Of 710 modelling gaps in 96 generators, 579 need evidence, 32 translations, 31 measurement work and 68 compiler fixes.

[PartUp #20](https://github.com/pzfreo/partup/issues/20) blocks the placed loft route for seven affine cones. See the [original example](diagnostics/placed-loft/issue.md). Check moving two-section lofts and grouped edge operations next.

[Round 58](observed/families/coverage/README.md#partdown-2-round-58)
added 11 strict passes with 94 standalone programs on c310fa9. All nine pilots and both expansion cases passed live and on replay at 1e-7.
Combined remains **3,011/5,217**. The **1,058 isolated wins** comprise
1,029 unsupported, 14 refusals and 15 failures. Remaining gaps are
700 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across records 4,069 distinct IDs pass including 12 permitted refusals. Of 720 modelling gaps in 96 generators, 596 need evidence, 32 translations, 31 measurement work and 61 compiler fixes.

The 40 other slabs fail the linearity screen in both directions. [PartUp #19](https://github.com/pzfreo/partup/issues/19#issuecomment-8061146709) has a narrower midpoint control. Keep two-call drafted angles separate. Investigate affine maps of cylinders and cones, multi-edge selections and unequal setbacks next.

The 08:31 UTC [GitHub refresh](evidence/discovery/dec25/README.md#0831-utc-refresh) found no further matching files across 49 tracked repositories and four new leads.

[Round 57](observed/families/coverage/README.md#partdown-2-round-57)
and round 56 added 30 strict passes on c310fa9 across 18 pilots and 12 expansion cases. All 198 programs replayed at 1e-7.
Combined remains **3,011/5,217**. The **1,047 isolated wins** comprise
1,018 unsupported, 14 refusals and 15 failures. Remaining gaps are
711 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across records 4,058 distinct IDs pass including 12 permitted refusals. Of 731 modelling gaps in 98 generators, 596 need evidence, 43 translations, 31 measurement work and 61 compiler fixes.

Filed [PartUp #19](https://github.com/pzfreo/partup/issues/19) with an [original control](diagnostics/saddle/issue.md) for a straight chamfer crossing a change of convexity. No scoring credit. Next check bilinear slabs and drafted angles.

[Round 55](observed/families/coverage/README.md#partdown-2-round-55)
added 19 strict passes on c310fa9. All nine pilots and ten expansion cases passed live and on replay. The three tangent transition groups are complete.
Combined remains **3,011/5,217**. The **1,017 isolated wins** comprise
988 unsupported, 14 refusals and 15 failures. Remaining gaps are
741 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across records 4,028 distinct IDs pass including 12 permitted refusals. Of 761 open modelling IDs in 108 generators, 596 need evidence, 73 need translations, 31 need measurement investigation and 61 have blocked compiler routes.

[PartUp #18](https://github.com/pzfreo/partup/issues/18) reproduces the rejection of placed helical cuts even when the section coincides with xz(0). This is a route blocker for 30 helices and four thread runouts. #14 closed upstream, but the supplied wheel still fails its controls. Keep the next wheel checks separate from scoring.

Next investigate rounds riding a rod root or hole rim. The selection point lies on the original stock edge away from the tool. Keep the bowed-wall spline cases separate.

[Round 54](observed/families/coverage/README.md#partdown-2-round-54)
added 11 strict passes on c310fa9. All nine pilots and both expansion cases passed live and on replay at 1e-7. All 44 requests have files.
Combined remains **3,011/5,217**. The **998 isolated wins** comprise
969 unsupported, 14 refusals and 15 failures. Remaining gaps are
760 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
The combined and isolated records now cover 4,009 distinct passing cases including 12 permitted refusals. The 780 unresolved modelling IDs in 111 generators comprise 630 evidence gaps, 92 missing translations, 31 measurement investigations and 27 compiler blockers.

The [25 December public evidence survey](evidence/discovery/dec25/README.md) covers 49 repositories. Filed [PartUp #16](https://github.com/pzfreo/partup/issues/16) for adding edge selections and [#17](https://github.com/pzfreo/partup/issues/17) for 3D grids in skin. The first blocks the direct route for six three-witness fillets. The second leaves curved interpolation unresolved. No STEP file was attributed to those forms. Keep version 3 examples separate.

Continue across rounds autonomously. Prioritize independent public evidence for spline or surface construction and test the remaining single-witness nested edges. Keep the two ring union B15 failures open. Recheck the three-edge controls on a newer supplied wheel before scoring leaning-wall treatments.

[Round 53](observed/families/coverage/README.md#partdown-2-round-53)
added 15 strict passes on c310fa9. Eight of nine pilots and seven of eight expansion cases passed live and on standalone replay. Both failures were B15 ambiguities on a union of two perpendicular rings. All 68 requests have standalone programs.
Combined remains **3,011/5,217**. The **987 isolated wins** comprise
958 unsupported, 14 refusals and 15 failures. Remaining gaps are
771 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across records, 3,998 distinct IDs pass including 12 permitted refusals. The 791 open modelling IDs in 112 generators comprise 630 evidence gaps, 109 missing translations, 31 measurement investigations and 21 compiler blockers. The 23 diagnostic reader recoveries remain uncredited.

[Expansion audit](observed/families/coverage/expansions52.md) covered 156 triples through round 52. Of 110 successful triples, 91 had direct additions. All 112 then-open cases sharing a generator with a successful triple were reviewed. The three [horn retries](diagnostics/horn-placements/README.md) reproduced the previous outcomes. Filed [PartUp #15](https://github.com/pzfreo/partup/issues/15) for the partial cuts. The full horn B26 discrepancy remains unassigned.

[Round 52](observed/families/coverage/README.md#partdown-2-round-52)
closed all 16 cases across elliptical rim chamfers and elliptical foot and hole fillets and chamfers. All nine pilots and seven expansion cases passed live and on standalone replay at 1e-7 with c310fa9. All 88 requests have programs. No new PartUp defect was observed.
Combined remains **3,011/5,217**. The **972 isolated wins** comprise
943 unsupported, 14 refusals and 15 failures. Remaining gaps are
786 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Across the combined and isolated records, 3,983 distinct IDs pass, including 12 permitted refusals. The 806 open modelling cases span 112 generators. Of these, 630 need language evidence, 128 need translations, 29 need measurement work and 19 remain blocked on the half-ellipse route in PartUp #14. The 23 diagnostic reader recoveries remain uncredited.

[Round 51](observed/families/coverage/README.md#partdown-2-round-51)
closed all three families. Nine pilots and five expansion cases passed at 1e-7 live and on standalone replay with c310fa9.
Combined remains **3,011/5,217**. The **956 isolated wins** comprise
927 unsupported, 14 refusals and 15 failures. Remaining gaps are
802 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
The ledger records 3,967 distinct passing IDs across the combined and isolated results, including 12 permitted refusals. The 822 modelling gaps in 115 generators comprise 630 evidence gaps, 144 translations, 29 measurement investigations and 19 compiler blockers. The 23 diagnostic-only reader results remain uncredited.

The archived pocket tests include both sphere subtractions for Q4.
The initial pilot skipped the second cut and was superseded by a
complete live recording and replay. All 114 requests have files.
No new compiler defect was established in round 51.

[Round 50](observed/families/coverage/README.md#partdown-2-round-50)
closed all 20 pipe tee, leaning cylinder foot and slant-cut rim cases on c310fa9. All passed live and on standalone replay at 1e-7.
Combined remains **3,011/5,217**. The **942 isolated wins** comprise
913 unsupported, 14 refusals and 15 failures. Remaining gaps are
816 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
There are 836 open modelling IDs across 118 generators. The latest breakdown is 630 evidence gaps, 158 missing translations, 29 measurement investigations and 19 spheroids blocked on the half-ellipse route. The isolated records now span two compiler builds. The 23 diagnostic-only reader recoveries remain uncredited.

Keep the published near syntax
distinct from experimental selectors. Repeat archived horn cuts in
a separate axis-contact group. No full benchmark has been run on
the new wheel.

Filed [PartUp #14](https://github.com/pzfreo/partup/issues/14).
[Ellipse subtraction and intersection](diagnostics/ellipse-band/README.md)
still need support on c310fa9. The washer and half-section fail while
the circular washer and single ellipse controls build.

The [c310fa9 wheel](diagnostics/c310/README.md) builds all nine original
controls for PartUp #5–13. Each gave a single valid solid with volume
within 1e-10 mm³ of the analytic calculation. The checksum was measured
locally. Controls carry no benchmark credit. Prior combined and isolated
verdicts stay pinned to their original compiler. Round 50 starts a
separate series with the published near selector.

## Before the new wheel

Filed [Quiddity #915](https://github.com/pzfreo/quiddity/issues/915) for the extra inner-sheet ray hit on imported outer spindle faces in 0.7.3. Revalidate the 23 [diagnostic-only recoveries](diagnostics/outer-sheet/README.md) when a versioned fix is available. No score change.

[Round 49](observed/families/coverage/README.md#partdown-2-round-49)
verified all eight adjacent-edge cases, including both expansion cases. Both near-coincident box differences and the room retained their failures.
Combined remains **3,011/5,217**. The **922 isolated wins** comprise
893 unsupported, 14 refusals and 15 failures. Remaining gaps are
836 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
The [remaining work by geometry](observed/families/coverage/README.md#remaining-partdown-2-work) accounts for all 856 modelling gaps across 121 generators. The 136 remaining translations are edge treatments. A new wheel or additional public evidence is the next dependency. Keep the 23 diagnostic-only reader recoveries outside the score.

Across the two records 3,933 distinct IDs have a pass, including the
12 allowed refusals. This is not a combined run. All 38 historical
families have been surveyed. Keep this Partdown 2 archive separate
from experimental selectors and Partdown 3.

Filed [PartUp #13](https://github.com/pzfreo/partup/issues/13) with
[the original horn and controls](diagnostics/horn/issue.md). Both partial
horn cuts refuse. The full horn builds but fails B26. See the
[round 48 diagnostic](diagnostics/outer-sheet/README.md#round-48).

Filed [PartUp #12](https://github.com/pzfreo/partup/issues/12) for
[extrusion sides meeting cut walls](diagnostics/side-wall/issue.md).
The sharp slot builds, but selecting its two convex vertical lips
fails before geometry. The public witness is a different part.
No score change from this diagnostic.

Filed [PartUp #11](https://github.com/pzfreo/partup/issues/11) for
[edges near a point](diagnostics/near/issue.md). The public Partdown 2
spelling fails on the midpoint of a single straight edge. Retest the
original coupon before trying partial joins. The drafted L also needs
the concave upright and the two cap loops to meet correctly. For draft
angle β the two inward corner planes intersect parallel to
(−tan β, −tan β, 1). A round about this axis cuts a horizontal plane
in an ellipse for nonzero draft. A vertical circular corner substitution
would change the rolling path. No new case credit.

Filed [PartUp #10](https://github.com/pzfreo/partup/issues/10) for the
[unary edge selector](diagnostics/all-edges/issue.md). The sharp block
builds and the public form fails to parse. No score change.
[Joint compiler prompt for issues 5–13](diagnostics/compiler-session.txt)
and [separate reader prompt](diagnostics/outer-sheet/reader-prompt.txt)
are ready for independent sessions. On a new wheel first test the
ellipse coupon and the pocket and feature-pair controls.

## Previous checkpoints

[Round 48](observed/families/coverage/README.md#partdown-2-round-48)
verified one more offset spindle at 1e-7. The eight remaining pilots failed or refused.
Combined remains **3,011/5,217**. The **914 isolated wins** comprise
885 unsupported, 14 refusals and 15 failures. Remaining gaps are
844 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
The open ledger has 864 modelling cases in 122 generators. Of these, 630 need language evidence, 144 still need translations, 61 have routes blocked by compiler defects and 29 need measurement investigation. The separate reader diagnostic now clears 23 distinct cases without credit.

[Round 47](observed/families/coverage/README.md#partdown-2-round-47)
verified three adjoining sweeps at 1e-7, one per group. Six need reverse cuts through both bends.
Combined remains **3,011/5,217**. The **913 isolated wins** comprise
884 unsupported, 14 refusals and 15 failures. Remaining gaps are
845 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Next test the singular horns, offset spindles and thin internal clearances.

[Round 46](observed/families/coverage/README.md#partdown-2-round-46)
expanded to the final crossing. All ten turns passed, including the two sequential box constructions.
Combined remains **3,011/5,217**. The **910 isolated wins** comprise
881 unsupported, 14 refusals and 15 failures. Remaining gaps are
848 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
The [open ledger](observed/families/coverage/open.csv) reconciles
868 unresolved modelling IDs in 122 generators. The primary blockers
are 633 language evidence gaps, 149 translations, 59 routes blocked
by reproduced compiler defects and 27 infrastructure investigations.
The 22 reader-only recoveries remain uncredited. The classification
describes the next obstacle, with no guarantee that a single fix
will close an ID. Earlier milestones and next steps below are historical.

[Round 46](observed/families/coverage/README.md#partdown-2-round-46)
confirmed nine strict passes for two tangent runs crossing an earlier round. Both sequential box cases pass.
Combined remains **3,011/5,217**. The **909 isolated wins** comprise
880 unsupported, 14 refusals and 15 failures. Remaining gaps are
849 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Expand the same trim to the remaining single upright.

[Round 45](observed/families/coverage/README.md#partdown-2-round-45)
expanded to all ten remaining tight chains. All passed at 1e-7 live and on replay. The one combined win plus 19 strict isolated wins cover this generator.
Combined remains **3,011/5,217**. The **900 isolated wins** comprise
871 unsupported, 14 refusals and 15 failures. Remaining gaps are
858 unsupported, 0 uncredited refusals and 20 failures, plus 428 exclusions.
Investigate two tangent runs crossing one tighter corner by trimming a longer rim.

[Round 45](observed/families/coverage/README.md#partdown-2-round-45)
added nine strict passes across three sizes of tight chains. All nine repeated with the outside volume check.
Combined remains **3,011/5,217**. The **890 isolated wins** comprise
868 unsupported, 14 refusals and 8 failures. Remaining gaps are
861 unsupported, 0 uncredited refusals and 27 failures, plus 428 exclusions.
Expand to all ten remaining tight chains.

Filed [PartUp #9](https://github.com/pzfreo/partup/issues/9) for the
[blind pocket floor and walls selector](diagnostics/pocket-rim/issue.md).
The sharp pocket builds. The documented selector is rejected.
See the [compiler prompt](diagnostics/pocket-rim/compiler-prompt.txt).
No credit. Keep this case separate from the successful end-rim
selector on a positive extrusion.

[Round 44](observed/families/coverage/README.md#partdown-2-round-44)
expanded to six remaining rim cases. Two more passed live and on replay, clearing the final prior refusal. Four B15 ambiguities remain.
Combined remains **3,011/5,217**. The **881 isolated wins** comprise
862 unsupported, 14 refusals and 5 failures. Remaining gaps are
867 unsupported, no refusals and 30 failures, plus 428 exclusions.
Next apply placed top rims to the tight chains, grouped by the number of turns.

[Round 44](observed/families/coverage/README.md#partdown-2-round-44)
confirmed nine strict replayed passes. Explicit spherical subtractions also passed Q4 on the three tight loops.
Combined remains **3,011/5,217**. The **879 isolated wins** comprise
861 unsupported, 13 refusals and 5 failures. Remaining gaps are
868 unsupported, one refusal and 30 failures, plus 428 exclusions.
Expand the upper rims to the remaining five polygons and one tight loop.

[Round 43](observed/families/coverage/README.md#partdown-2-round-43)
added five strict replayed passes for all three hex heads, the chamfered rod and the threaded cap. Four runouts remain blocked by the moved intersection.
Combined remains **3,011/5,217**. The **870 isolated wins** comprise
858 unsupported, seven refusals and five failures. Remaining gaps are
871 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next test single and paired placed rim selectors for the thin plates and two rounded prism families.

Filed [PartUp #8](https://github.com/pzfreo/partup/issues/8) for the
[feature-pair fillet parser](diagnostics/feature-pair/issue.md).
[Compiler prompt](diagnostics/feature-pair/compiler-prompt.txt).
A fix would allow testing unique joined seams such as the union tee.
Multiple contact curves still require disambiguation. The separate
[loft diagnostic](diagnostics/loft/README.md) shows a crease at the
middle circle. The 24 smooth lofts need smoothness and arbitrary
placement, with no particular interpolation law required. Neither
diagnostic changes the ledger.

[Round 42](observed/families/coverage/README.md#partdown-2-round-42)
expanded to the [thin M10 fine-pitch nut](observed/families/coverage/extend42/outcomes.csv). It passed live and on replay. All four nuts now pass independently.
Combined remains **3,011/5,217**. The **865 isolated wins** comprise
853 unsupported, seven refusals and five failures. Remaining gaps are
876 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next check the three hex heads, three full-shank thread starts and three ridge starts on thinner walls.

[Round 42](observed/families/coverage/README.md#partdown-2-round-42)
added nine strict replayed wins from the two springs, split washer, three hex nuts and three socket screws.
Combined remains **3,011/5,217**. The **864 isolated wins** comprise
852 unsupported, seven refusals and five failures. Remaining gaps are
877 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Expand the internal threads to the fine-pitch nut. Then check the hex heads and remaining thread starts.

Filed [PartUp #7](https://github.com/pzfreo/partup/issues/7) for a
[reproduced spline point-list parser rejection](diagnostics/spline-path/issue.md).
The [114-source scan](evidence/discovery/README.md#follow-up-on-planar-profiles)
found no explicit knot or degree keyword. The 186 open spline cases
still require a basis or an exact geometric reduction. See the
[compiler prompt](diagnostics/spline-path/compiler-prompt.txt). No score change.

Filed [PartUp #6](https://github.com/pzfreo/partup/issues/6) for missing
Partdown 2 ellipse support. The [independent example and public evidence](diagnostics/ellipse/issue.md)
give full dimensions, centre and analytic mass. Both centred and default
placements failed, while the rectangle control built. See the
[compiler prompt](diagnostics/ellipse/compiler-prompt.txt). This diagnostic
earns no passes. Elliptic prisms are a first target after a fix. Weighted
arcs, arbitrary spline bases and curved blends need independent evidence.

[Round 41](observed/families/coverage/README.md#partdown-2-round-41)
recovered nine standalone screw volumes but all nine moved intersections remain unsupported.
Combined remains **3,011/5,217**. The **855 isolated wins** comprise
843 unsupported, seven refusals and five failures. Remaining gaps are
886 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next test the two springs and washer, three nuts and three socket screws without arbitrary-axis motion.

[Reader expansion](diagnostics/outer-sheet/expanded.csv) confirmed all
five remaining apple and rounded polygon controls. The diagnostic build
now clears 22 of 23 matched failures. All 22 stay open in the pinned
ledger, which checks them by ID. No compiler change or benchmark credit.

Filed [PartUp #5](https://github.com/pzfreo/partup/issues/5) for a
reproducible parser rejection of the public helical sweep form.
[Evidence](evidence/discovery/helical-motion.md) and [compiler prompt](diagnostics/helical-sweep/compiler-prompt.txt)
are recorded. This issue counts for no passes. Round 41 is investigating
the corresponding positive-pitch cut construction independently.

The [matched follow-up](diagnostics/outer-sheet/matched.csv) reproduced
nine pinned failures and cleared eight in the isolated reader build.
The near-equal room retained 304 unanswered Q11 samples. Total diagnostic
passes are 17, all outside the pinned score. Next check helical cuts as
a way of constructing positive-rise screw solids.

[Round 40](observed/families/coverage/README.md#partdown-2-round-40)
added two strict wins on crowned bars, live and replayed.
Combined remains **3,011/5,217**. The **855 isolated wins** comprise
843 unsupported, seven refusals and five failures. Remaining gaps are
886 unsupported, seven refusals and 30 failures, plus 428 exclusions.
The updated [open ledger](observed/families/coverage/open.csv) has 923
modelling cases across 141 generators. Of these, 703 lack language
evidence, 193 still need translations and 27 have measurement issues.
Next separate the remaining spindle, apple and turned-rim measurements
using matched nine-case controls. Keep the pinned results unchanged.
For further geometry work, examine whether the tight pivots can be
joined with a smooth transition within the exact volume and point bounds.

[Outer spindle reader isolation](diagnostics/outer-sheet/README.md)
cleared all nine round 39 failures in a **diagnostic build only**.
The independent control went from 865 disagreed and 234 ambiguous
to zero of each. The original reader, judge and scores are unchanged.
The local [reader handover](diagnostics/outer-sheet/reader-prompt.txt)
is for Quiddity, separate from the PartUp issues. A versioned reader
fix is needed before considering a new scoring baseline.

[Open work](observed/families/coverage/open.csv) reconciles all 925
remaining modelling IDs across 141 generators. The circular loft expansion
passed live and replay. Combined remains **3,011/5,217**. The **853 isolated
wins** comprise 841 unsupported, seven refusals and five failures.
888 unsupported, seven refusals and 30 failures remain, plus 428 exclusions.
The current investigation categories are 703 language evidence gaps,
196 missing translations and 26 measurement problems. These are
provisional diagnoses. Keep diagnostic reader runs separate.

[Round 39](observed/families/coverage/README.md#partdown-2-round-39)
reproduced nine B15 failures live and on replay. A radial ray through the first cylinder end confirms a spurious inner sheet intersection.
Combined remains **3,011/5,217**. The **852 isolated wins** comprise
840 unsupported, seven refusals and five failures. Remaining gaps are
889 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next isolate the reader change outside scoring and audit the open generator groups.

[Round 38](observed/families/coverage/README.md#partdown-2-round-38)
added five strict live and replayed passes. All separated pairs of bends now pass. Nine adjoining pairs still lack a justified sector operation.
Combined remains **3,011/5,217**. The **852 isolated wins** comprise
840 unsupported, seven refusals and five failures. Remaining gaps are
889 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next audit the remaining generator groups and inspect the native STEP ambiguity cases.

[Round 37](observed/families/coverage/README.md#partdown-2-round-37)
added three strict passes, verified live and on replay.
Combined remains **3,011/5,217**. The **847 isolated wins** comprise
835 unsupported, seven refusals and five failures. Remaining gaps are
894 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next test radial bands for short gaps between bends. Five two-bend
sweeps have positive separation g below the single-mask threshold.
Split each meridian into matching concentric bands and build both
bends from outside in, clipping each band before the next addition.
For radius A and the other turn of radius B at angle θ and radial
offset u, the distance to the A axis is
hypot(A−B+(B+u)cos θ, g+(B+u)sin θ). Subtract A+u.
This clearance decreases with u by the triangle inequality and its
minimum over the arc occurs at an endpoint (the interior stationary
point maximizes the dot product for g>0 and angles below π).
Check both directions. Choose band widths below both minima so the
mask removing unwanted revolution sectors misses the other bend
already built. Add straight sections last. This is an untested
proposal and excludes zero gaps.

[Round 36](observed/families/coverage/README.md#partdown-2-round-36)
closed all 17 remaining slight kinks, including a previous B1 failure.
Combined remains **3,011/5,217**. The **844 isolated wins** comprise
832 unsupported, seven refusals and five failures. Remaining gaps are
897 unsupported, seven refusals and 30 failures, plus 428 exclusions.
Next examine wider creases and the concave room at equal radii.

[Round 35](observed/families/coverage/README.md#partdown-2-round-35)
added 12 strict wins in 12 cases, including all four 15° corners.
Combined remains **3,011/5,217**. The **827 isolated wins** comprise
816 unsupported, seven refusals and four failures. Remaining gaps are
913 unsupported, seven refusals and 31 failures, plus 428 exclusions.
Next examine the 17 unresolved slight kinks by contact direction and angle.

[Round 34](observed/families/coverage/README.md#partdown-2-round-34)
added ten strict wins in 11 cases. All ten passed live and replay.
Combined remains **3,011/5,217**. The **815 isolated wins** comprise
804 unsupported, seven refusals and four failures. Remaining gaps are
925 unsupported, seven refusals and 31 failures, plus 428 exclusions.
Next address two waisted plates and arc junctions.

[Round 33](observed/families/coverage/README.md#partdown-2-round-33)
added 16 strict wins from 16 previously unsupported trials. Combined
remains **3,011/5,217**. The **805 isolated wins** comprise 794
unsupported, seven refusals and four failures. Remaining gaps are
935 unsupported, seven refusals and 31 failures, plus 428 exclusions.
Next address crowned bars on cylindrical hubs.

[Round 32](observed/families/coverage/README.md#partdown-2-round-32)
added **23 strict wins in 23 cases**. Rebuild the observed adapter per
[setup](observed/families/healing/README.md) to forward radius lists
and setbacks in round 32. No judge changes. Combined remains
**3,011/5,217**. The **789 isolated wins** comprise 778 unsupported,
seven refusals and four failures. Remaining gaps are 951 unsupported,
seven refusals and 31 failures, plus 428 exclusions. The lookup now
has 982 unique trial IDs, up from 967 after round 31 (corrected for
six retries). Next examine ledges beneath overhanging rims.

[Round 31](observed/families/coverage/README.md#partdown-2-round-31)
added **23 strict wins in 23 cases**, nine pilots and 14 more.
Combined remains **3,011/5,217**. The **766 isolated wins** comprise
755 unsupported, seven refusals and four failures. Remaining modelling
gaps are 974 unsupported, seven refusals and 31 failures. Next test
multiple post walls, single-edge radius and setback requests and
rounded pocket rims on a sphere.

[Round 30](observed/families/coverage/README.md#partdown-2-round-30)
added **11 strict wins** in 11 live and replayed cases. Five scaled
stars, three spherical cap deletions and three permitted zero-size
limits bring the isolated count to **743** (732 unsupported, seven
refusals, four failures). Combined stays **3,011/5,217**. Remaining
modelling gaps are 997 unsupported, seven refusals and 31 failures.
Next investigate square posts and pockets on spherical faces.

[Round 29](observed/families/coverage/README.md#partdown-2-round-29)
added ten strict wins in 13 cases. All drafted boxes and tilted floor
boxes passed live and replay. Three horn refusals remain open.
Combined stays **3,011/5,217**. The **732 isolated wins** comprise
721 unsupported, seven refusals and four failures. That leaves 1,008
unsupported, seven refusals and 31 failures. Next investigate scaled
polygon lofts, zero-size edge treatments and equal-axis conic caps.

[Round 28](observed/families/coverage/README.md#partdown-2-round-28)
added six strict wins in 11 live and replayed cases. All five separated
bends and one full horn passed. The two partial horns and three finite
flats remain open. **722** isolated gains comprise 711 unsupported,
seven refusals and four failures. Combined stays **3,011/5,217**.
The [generator audit](observed/families/coverage/generators.csv) leaves
1,018 unsupported, seven refusals and 31 failures unresolved.
Next examine convex drafted walls, tilted floors and horn seams.

[Round 27](observed/families/coverage/README.md#partdown-2-round-27)
added **five strict passes** in nine live and replayed cases. The new
[generator ledger](observed/families/coverage/generators.csv) includes
all 5,217 IDs, including cases outside the historical inventory.
Combined remains 3,011. Of **716** separate strict recoveries, 706 were
unsupported, six refused and four failed. Remaining modelling gaps
are 1,023 unsupported, eight refusals and 31 failures. Four ambiguous
B9 readings in this round stay open. Next investigate separated bends.

Round 26 added **four strict passes** in nine live and replayed cases.
The [lookup](observed/families/coverage/cases.csv) now records **711**
additional strict wins, 706 previously unsupported and five previously
refused. **1,023** unsupported IDs remain open. Combined stays at
3,011/5,217. No full run, push or CI.

Filed [PartUp #4](https://github.com/pzfreo/partup/issues/4) with an
independent [two-extrusion example](diagnostics/short-flat/Two.part).
The [compiler prompt](diagnostics/short-flat/compiler-prompt.txt)
is ready for a separate compiler session. Keep the four round 26
refusals and one ambiguous B15 uncredited. A similar symptom alone
does not establish that #4 accounts for every refusal.

Rounds from 26 may use geometry groups
outside the historical inventory. Audit the original outcome and
never credit the same ID twice.

Round 25 added **nine strict passes** across 11 cases, including all
four previously refused plates in the half-thickness band. The
[5,217-case lookup](observed/families/coverage/cases.csv) and
[family ledger](observed/families/coverage/families.csv) separate the
**707 isolated strict wins** by previous outcome. **703** were unsupported
and **four** were refused. **1,026** of the original 1,729 unsupported IDs
still lack a strict pass. The combined score stays **3,011/5,217**.
No full run, CI, push or new compiler issue.

Rounds 14–25 recorded 1,178 standalone programs for 1,620 requests.
Live and standalone outcomes matched across all 211 IDs. Of these,
204 passed at 1e-7, three remained unsupported and four failed.
The two wider rounds in round 25 have a real Q11 crease at the pivot.
Keep them as translation gaps. The other two failures are B15 in round
22. The four plates outside the limit band still need the actual thin
straight wall. Preserve its full height. Do not expand the mixed
successive-edge group. Next investigate the two remaining turned
shoulder cases, the other convex upright loop and the thin-wall plates.
For future three-by-three pilots, group by geometry if the historical
family has fewer than three unresolved IDs. Keep the original inventory
and prior recordings available for audit.

Rounds 23–24 added **29 strict passes**. The [case lookup](observed/families/coverage/cases.csv)
tracks all 5,217 IDs and the latest isolated recording where available.
All **698 isolated strict wins** are distinct and outside the 3,011
published passes. **1,031** of the 1,729 unsupported IDs remain without
a strict isolated pass. No full run, push or CI. All 35 published failures,
14 uncredited refusals and 428 exclusions retain their published status.

Rounds 14–24 together recorded 1,135 programs for 1,539 requests across
200 IDs. Both modes agreed on 195 strict passes, three unsupported
cases and two B15 failures. Round 23 handles six linear spline prisms,
seven within-limit similarities and three box edges. Round 24 handles
13 corner edits including the prescribed equal-radius limit. No new
PartUp defect. Next investigate the two wider-than-first rounds beyond
the equal-radius limit, the unresolved turned shoulder and remaining
partial edge chains. Look for independently exact constructions before
expanding. The largest open groups still require general spline
boundaries, nonplanar height grids or helices.

Round 22 added **10 strict passes** in 12 attempts, including five
previously unsupported turned fillets. All outcomes replayed. The
[ledger](observed/families/coverage) now counts **669** distinct isolated
wins among 1,729 unsupported IDs and **1,060** still open. Combined stays
at 3,011/5,217. No full benchmark, CI or push.

**Infrastructure finding.** The [spindle diagnostic](original/examples/spindle.rs)
now traces the first two clean rays at an incorrect point in rounds 3
and 22. The locked reader counts intersections on the excluded inner
sheet of an outer-only STEP face. Retain both B15 failures until a
reader fix can be tested independently. The separate rounded cap B15
ambiguity still needs isolation. No new PartUp issue justified.
Next investigate exact reductions for overlapping turned shoulders,
straight spline special cases and affine transforms.

Round 21 added **27 strict passes** (9 pilots and 18 expansion cases),
all replayed. The ledger records **659** distinct strict wins among the
1,729 unsupported IDs, leaving **1,070**. The published 3,011/5,217
result is unchanged. The planar special cases and rounded square paths
are archived with 150 standard programs for 216 requests. Next try
successive turned rounds, asymmetric bore chamfers and spindle offsets.

Rounds 19–20 added **23 isolated strict passes** in 26 attempts. Live
and standalone results agree. The audit finds **632 distinct wins** among
1,729 combined unsupported IDs. **1,097 remain**. Combined stays at
3,011/5,217. No full run, push or CI. Two unequal spheroids and one
varying loft remain unsupported. Next try one-bend rounded square paths
and the planar special cases of spline slabs. No new compiler defect.

Rounds 14–18 verified 106 strict passes across 45 pilots and 61 expanded
cases with 566 standard programs for 714 requests. The [ledger](observed/families/coverage)
then counted **609 isolated strict wins** among 1,729 unsupported cases.
**1,120 remain**. Combined remains 3,011/5,217. No full run, push or CI.

The 24 round 17 cases include a valley at the radius limit. An earlier
allowed refusal was replaced by a strict pass by backing the intermediate
sector within the wall. The first half-cylinder attempt overran its
straight chord and failed B14. Trimming at the chord fixed the translation.
Round 18 added 23 strict results on stopped valley fillets, consecutive
rounds on a prism and edges crossing openings. Next investigate placed
sweeps, equal curved sections and circular special cases of conics.
No new PartUp defect established.

### Earlier checkpoints

Rounds 14–16 and their expansions added 59 strict passes from the
1,729 unsupported IDs. The [audited archive](observed/families/coverage)
now has **562 distinct isolated strict passes** and **1,167 outstanding**
unsupported IDs. The verified combined score remains **3,011/5,217** on
ec626ea. No full run, promotion, push or CI.

All 27 pilots and 32 expansion cases agreed on recording and standalone
replay. The archive adds 383 Partdown 2 programs for 495 requests. The
round totals were 29, 14 and 16. Ten previous unsupported trials now
pass. The audit checks their earlier status and counts each ID once.
No new compiler defect identified. Next investigate curved prism edges,
a valley foot and chamfers removing enclosed holes.

### Previous checkpoint

The [Partdown 2 archive](observed/families/coverage/README.md) now has
**503 distinct isolated strict passes** from the 1,729 combined unsupported
cases. **1,226** still lack one. The last verified combined result remains
**3,011/5,217** with wheel ec626ea. No promotion, full run, push or CI.

Rounds 6–13 recorded 72 pilots plus 99 cases in seven expansions.
Standalone replay matched all 171 verdicts and tiers. The 160 new strict
passes break down as 0, 49, 18, 19, 22, 17, 20 and 15 including expansions.
The archive includes 738 standalone programs for 944 requests. The
ledger permits 27 identified retries of previous unsupported cases
and checks that no success is counted twice.

- Round 6 left six Q11 creases at tight turns (translation gap) and
  three B15 ambiguous shell classifications after the integral checks
  passed (reader investigation). Keep all nine uncredited.
- In round 9 only one of three curved sections passed. Two unmatched
  section sequences remain unsupported. Do not infer ellipse syntax.
- Rounds 12–13 closed all selected sharp joints, narrow chamfers,
  notches, L rims and exact domes. The six combined failures for
  near-axis domes remain separate. Next sample half-thickness plates,
  short-side transitions and drafted pocket floors in three triples.
  Check inventory groups before freezing. Keep reader diagnostics
  separate from score-bearing replay.

Filed [PartUp #3](https://github.com/pzfreo/partup/issues/3) after
reproducing the independently derived full-turn orientation failure.
Retest with a corrected wheel. No other compiler defect established here.

### Earlier work

[Partdown 3 evidence review](evidence/partdown3) checked all 17 RAVEN
sources and 13 published STEP files against a lexical baseline of 5,705
Partdown 2 texts. The new observations concern parameter defaults, flanges,
staggered placement and reversed end faces. Materials and manufacturing
already occur in version 2. M3 bores carry thread notes. No helical
geometry follows. The [proposed nine](evidence/partdown3/leads.csv) are
three tight top loops, three tight pocket floors and the remaining three
inside-corner shells. None executed in this review. Keep version 3 separate.
No score, standard syntax, compiler or judge changes.


[Ten full family selections](observed/families/coverage/README.md) covered
469 additional IDs with 226 strict passes, 241 unsupported and two refusals.
The original judge and standalone replay agreed on all outcomes and tiers.
With prior isolated gains, 343 distinct combined unsupported IDs now pass
strictly in isolation. The [ledger](observed/families/coverage/families.csv)
leaves 1,386 unsupported without an isolated win. Verified combined stays
3011/5217. No full rerun, CI or push. These archives are opt-in and do not
replace the default suite. Use rims.py with extend1, extend2, extend4 or
extend5 and audit_coverage.py for the ledger. Next target nonparallel joined
edges and validate published spline and sweep semantics before adopting them.

[Public discovery](evidence/discovery) found 481 version 2 and 17 version 3
source additions plus 31 STEP paths relative to the previous UTC day.
Three public pairs have observations with provenance. The owner permits
published Partdown and accompanying STEP for compiler and conformance
language research. Exclude private results and locally run ShapeKit outputs.
PartUp outputs are allowed. Retain independently derived benchmark answers.
No compiler repository changes. The independent moved-plate compiler
handover below remains outstanding.

The [first version 3 evidence found](evidence/discovery/README.md#earliest-version-3-evidence-located)
is from 24 December 2026 in RAVEN AMPS commit e7bdb30. The publication
date of a formal language release remains unknown. Keep version 3 separate.

## Previous survey

[All 38 frozen families](observed/families/coverage) have pilot records.
The five new nine-case rounds passed 33 strictly with ten unsupported,
one B15 failure and one refusal. All outcomes and tiers matched standalone
replay. Round 5 passed all three remaining affine boxes and three low
steps. Sewing still lacks an evidenced operation. The inventory audit
checks 114 survey entries and all later isolated IDs, including the eight
excluded groups. Combined remains 3011/5217. There are now 117 distinct
strict wins outside combined, all previously unsupported. No full run or
CI. Use observed/families/audit_coverage.py to regenerate the ledger.

**Compiler session needed.** Send only the [copy-ready independent prompt](diagnostics/corner/compiler-prompt.txt).
The [minimal program](diagnostics/corner/Corner.part) failed twice on
ec626ea. Both individual operations succeeded. Rotating the second meridian
to coincide with the first produced one solid of volume 254.4681698518946,
matching direct integration. The original moved plate still refuses.
Recheck round 4 with the next frozen build. The torus remains separate.
The independent spindle diagnostic reproduced three deep interior points
read as outside. Preserve the B15 failure while isolating the reader and
STEP trim. No compiler conclusion on the torus.

Next prioritise remaining turned rims, face-driven blends and straight
face translations by geometry. Limit the current pilot rules to their
selected inputs until guards for wider subgroups are established. Keep
all existing results separate from a future authorised full recording.

## Five-round history

Round 4 recorded five strict passes including all three compound parts.
Three screw operations remain unsupported and the moved plate still refuses
at a cap join. Replay matched. A diagonal seam and exact poles retained
the short cylindrical band and did not fix the refusal.

Round 3 started with four strict wins, four evidence gaps and a B15
classification failure on the spindle offset (3/4096, one permitted).
Setting the two meridian endpoints to exact zero radius made no difference.
A split at the outer equator reproduced the same three errors and replay matched. No cause assigned.


Rounds 1 and 2 complete. Both reached 9/9 strict and agreed on replay.
For the axis-tangent quarter turn, cut only the positive quadrant and add
the other three quadrants of the aligned box. Print the calculated centre
as a decimal. No tolerance change. The earlier attempts below are historical.

Round 1 initially reached eight strict passes and one B4 failure in both runs.
Exact quarter-turn coordinates eliminated a scientific notation rejection.
The quadrant construction above resolved the reverse cut. Round 2 recorded
nine strict passes for face movement, thickening and shells. Keep isolated.

## Follow-up plan

[Five isolated rounds](observed/families/coverage/selection.csv) frozen.
Thirteen modelling families still needed dedicated follow-up after the
initial survey. Two additional triples cover the remaining affine boxes and
the next three low steps. The original meeting-round triple includes a
refused moved plate. Keep that outcome distinct from unsupported stock.
Respect all exclusions. No automatic expansion.

## Contact milestone

[Contact and affine pilots](observed/families/contacts) passed 9/9 strictly
at 1e-7 in recording and standalone replay. The 30 files cover 36 requests.
Joined boxes 3/3, partial or successive selections 3/3, affine boxes 3/3.
Do not extrapolate to general contacts or curved affine stock. Next target
the remaining three stretched boxes, six stopped inside-corner edges and
11 other inside step cases before addressing interacting eaves or unequal
crease radii. No additional families were expanded in this pilot.

The [combined recording](results/combined) remains 3011/5217. There are
84 distinct strict passes outside that score across sections (3), healing
(3), deletion expansion (69) and contacts (9). No full run, score change,
CI, push or compiler handover. The same workspace activation below applies.

## Face deletion milestone

[Deletion expansion](observed/families/deletions) recorded and replayed
69 strict passes in 75, six conic stocks unsupported. 72/78 including the
original three, all isolated. Ten notches recovered after replacing an
index-specific rule with a contiguous three-face selection. No score change.
[Next nine frozen](observed/families/contacts/selection.csv) before testing.
Use the lowest ID in the three largest remaining direct box-union fillet
generators, one inner-corner edge per treatment and one successive crease,
then the first two stretched boxes and the one transform-limit box.
No automatic expansion.

## Earlier healing pilot

[Healing pilot](observed/families/healing) completed with the corrected
observed bridge. Live and standalone replay agreed on all nine frozen IDs.
Three strict face-deletion passes at 1e-7 and six unsupported cases, three
each for height fields and path sweeps. Archived 43 requests and 27 files.
All six initial offline programs matched the live recording. No expansion
or full run. Combined stays 3011/5217. No compiler defect established.

Next review the other 75 face-deletion cases by surviving surface and
selected face sets before expanding. The three exact reductions cover only
grooves, bosses and spherical caps. Keep other edits unsupported until
independently justified. Preserve the spline and sweep evidence gaps.

The supplied PartUp CLI wheel is installed in a workspace-local Python 3.12
environment. In this workspace run `source /workspace/scratch/activate-partdown`
to select the native executable and local Rust 1.101.0. Pip verified the
wheel digest. The package reports ec626ea0733bd74c05dd694f780d33728f906f50.
The binary digest differs from results/combined/live/run.json. Keep the
new pilot separate from that historical recording.

The first nine-case recording and replay found an infrastructure issue.
The observed bridge advertised delete_faces for the trial but inherited
the protocol's unsupported default. No deletion request reached the worker.
Enabled the bridge method for observed builds, keeping capability selection
opt-in. Discard that first recording for evaluating the translations.

## Earlier offline milestone

[Next nine, provisional](observed/families/healing) at base 9d4a776f.
All nine inputs inspected offline. Three face edits reduce to exact surface
extensions. Six standalone stock and healed programs passed evidence
validation. The remaining six lack sufficient evidence for exact bicubic
heights, placed partial turns or path sweeps. No compilation, judge verdict,
expansion or score change. Use the isolated healing command in the linked
notes when a supplied default PartUp binary and stable Rust are available.
The bridge change is opt-in and unbuilt. No compiler defect established.

## Audit at 9d4a776f before the next nine

Fresh origin/main, clean tree, no stash or unmerged remote branch. Earlier
family archives passed their reports/SHA256SUMS checks. The sections trial,
its nine indexes and outcomes are committed. Its three wins remain unsupported
in combined. No later pilot was visible. A clone cannot recover another
workspace's uncommitted files.

Compared combined live and replay CSVs by ID, all 5217 outcomes and tiers
agree, two refusal texts differ. No benchmark rerun. The next frozen groups
are face deletion and healing (78), height fields (65) and path sweeps (57).
Their nine inputs are present in observed/families/reports/models.json.gz.
No supplied PartUp executable or Rust toolchain found here.

The largest previously investigated unsupported families remain splines
(204), joined edges (171) and cut or nested edges (138). Revisit joined
box contacts as a distinct subgroup before repeating a broad edge pilot.
The 35 failures group by first check into B15 (11), B9 (10), Q11 (10),
B1 (3) and B26 (1). Of 14 refusals, nine are moved builds including eight
half-thickness plates, three are fillet refusals and two are intersections.
The largest archive checksums and all 272 rims and 22 sections file
references also checked out.

## Verified combined baseline

The [combined recording](results/combined) with PartUp ec626ea reached 3011/5217 (2999 strict, 12 permitted refusals). All 2793 prior passes held. The previous native compiler reached 3003 with the combined translations, including all 180 distinct pilot wins and 30 other strict passes. Strict containment recovered three empty box cuts and separating tangent cuts recovered five refusals. All 32899 files passed the evidence validator and parsed with default features. The independent replay of suite commit 1ed126c4 matched all 5217 outcomes and tiers. Only two moved plate refusal messages differ in wording. See results/combined in partdown-conformance for both raw reports. Replay with suite/run.py and compare using suite/verify.py.

Keep 35 failures, 14 uncredited refusals, 1729 unsupported and 428 excluded visible. Investigate the ten tight chains with four Q11 creases, eight moved plate refusals and B15 offset ambiguity documented in the report. Leave answers and tolerances untouched. Use only independent public evidence and default native Rust. The new PartUp docs/dec24-designs.tsv registers 38 more public files, 13 using additive loft lists. R085a covers named sections only. Keep general curved interpolation inferred.

The [sections trial](observed/families/sections) passed one of three per group. No expansion or credit in the combined run. Next try the frozen triples for face deletion and healing (78), height fields (65) and path sweeps (57). The largest remaining gaps are spline boundaries (204), joined solid edges (171) and cut or nested solid edges (138). Seek public spline control semantics and split edge cases by contact geometry. Older counts and plans below are historical.

## Edge and conic pilot

The next three modelling triples reached 3/3 on partial edge selections, 2/3 on curved prisms and 0/3 on conics. STEP import was also probed separately, 0/3. Partial selections added 45/93 further passes. Keep these 50 strict passes separate from the previous 117 and 13 and from the 2793 official passes. The sharp transition below the tight corner cap fails Q11. Preserve that failure. The standalone suite remains unchanged. Run observed/families/rims.py in partdown-conformance with a fresh output directory to record and verify the isolated pilot.

[Recorded examples and results](https://github.com/pzfreo/partdown-conformance/tree/main/observed/families/rims) cover 105 IDs, 475 requests and 272 standalone files. The recording and standalone replay agreed on every outcome and result. Run observed/families/rims.py observed/families/rims --replay-only to verify with no translator. Next take the frozen triples for lofts, variable or noncircular blends and corner transitions. Keep invalid constructions separate and unscored. For the 48 remaining partial selections, separate successive calls from edges ending at an inside corner before any further trials.

## Standalone Springcraft suite

Use [suite/README.md](suite/README.md) for builds, comparison and re-recording. The portable suite was recorded at b937445 and evaluated with default PartUp 62762f6. Every one of 5217 IDs has a folder, index and outcome. There were 48275 requests including 14088 repeats. The 32506 files in 3875 folders match the old archived bytes. The remaining folders cover exclusions and tests without a translated build. The three unused archived programs were calibration only. No pilots, translator changes, experimental features or check changes contributed.

The live recording matched the historical report including reasons. The [standalone replay](results/standalone) matched every outcome and result. There were 2793 passes, 26 failures, 11 refusals, 1959 unsupported and 428 excluded. Five self-crossing profiles have different refusal wording, documented with links in the report. An interrupted checkpoint with two missing cases resumed to a byte-identical CSV.

The bridge sends the single-threaded corpus order and isolates calibration. Check the worker receipt against the judge report on every batch. Keep recording separate from lookup. The original Quiddity pin is shared via the root library. CI runs the replay without the observed worker. For the next compiler, supply a driver following the four-response protocol, run into a fresh directory and compare outcomes by ID. Keep the old reports and reasons intact.

## Original judge with observed syntax only

The [largest three follow-up](https://github.com/pzfreo/partdown-conformance/tree/main/observed/families/largest) reused the nine frozen samples. Joined solid edges passed 3/3 then 8/179 more. Cuts passed 2/3. Splines passed 0/3. Only joined edges advanced. The 13 new strict passes in 188 attempts are separate from the 117 earlier wins and the 2793 published passes. No full rerun. All 444 programs parsed on the default compiler. The 30 controls passed.

Use observed/families/largest.py and the pinned neutral export to reproduce. The pilot adds material at a pocket or boss root, clips a revolved round on a sphere and solves tangent arcs around a stepped rim. Recompute the inset edges of a convex polyhedron before adding the radius back. All 326 registered design hashes matched. R050 stays inferred. None of the 60 sampled polynomial spans reduces to an exact line or circular arc.

Next subdivide the 171 unresolved joined cases by contact geometry. Start with 40 fillets on pairs of boxes. Keep the failed cut sample with intersecting channels and the spline samples fixed. Seek public knot and control-point semantics before attempting more spline cases. Keep experimental features off and preserve answers and tolerances.

The [family pilot](https://github.com/pzfreo/partdown-conformance/tree/main/observed/families) froze 2387 unsupported and excluded IDs at conformance 133fbad. Keep the 37 failing or refused IDs separate. Three representatives from each of 38 families gave 12 strict passes, 89 unsupported, one uncredited refusal and 12 rejection-policy blocks. The blocked cases were also probed individually without credit. Observed selection can now load the NIST set for diagnostics. STEP import remains unsupported.

Four families passed all three samples. The pilot then passed 105 of their other 106 cases, giving 117/118 at 1e-7. Convex prism rounds reached 44/44, drilled plate offsets 39/40, rounded shells 24/24 and cone offsets 10/10. All 117 wins have initial and edited source links in observed/families/reports/matches.csv. All 580 distinct archived inputs used the default compiler. Keep the pilot opt-in and separate from the published 5217 count. No expected answers or tolerances changed.

Next isolate ambiguous STEP classification for offset-past-holes-e6f7afc6cf60f80f and the moved refusal for fillet-plate-all-edges-at-half-thickness-013968220f283b30. Review two unscored invalid inputs that built. For broader coverage, prioritise spline boundaries (204), joined solid edges (182) and cut or nested solid edges (154). Use the existing samples first. Run the full original suite before promoting pilot gains. See observed/families/README.md for the full list and commands.

Default PartUp 62762f6 with the observed adapter passed **2793/5217 (53.54%)** original Springcraft 3.1.1 seed-1 IDs. There were 2781 strict 1e-7 passes and 12 permitted limit refusals. Keep 26 failures, 11 refusals, 1959 unsupported and 428 exclusions visible. The 249 rejection policies and 179 STEP cases have no credited pass. The 326 public texts matched their registered hashes. This is independent public design evidence, with no claim of official Anthropic verification. No experimental syntax or Open CASCADE was used.

Use partdown-conformance/observed/README.md to reproduce the full run and audit the reports. The original judge saw 4789 IDs. Archive and CSV integrity checks cover all 31245 distinct programs and 5217 verdict rows. Of the original 3150 gaps, 938 passed. The 387 shared examples overlap the frozen set and 386 passed the full test. The reversed operand check for case-0345 failed topology validation. Reproduced the refusal with the default CLI on the archived reverse-intersection file. Preserve all answers and tolerances.

The changes in observed/edges.py added 182 passes over a59263a, all previously unmapped. These comprise 125 fillets, 37 modifications and 20 chamfers. 181 passed at 1e-7 and one refusal was allowed by the judge. No passes were lost. The frozen group remains at 1855/2067. Every new pass has a matching initial source and each edit linked in observed/reports/matches.csv. All 31245 archived inputs parsed with the default compiler and no experimental features.

Use a normal section for parallel edges across a mirror join. Keep the tangent setbacks of successive fillets separate. Clip convex insets by the shifted wall planes. For a rounded polygon use its arc centres as the core, sweep the straight sides and revolve the corners. For equal radii the arc ends directly on the axis. Keep the residual flat section whenever the radii differ. L-shaped offsets distribute over the two rectangular arms.

Rebuild orthogonal side edits in the local sketch and through-bores with separate cutters. Right-angle turns can be rounded with a tangent quarter arc. For a hole, flare the end of its revolved cutting tool. For shells after four vertical rounds, reduce the inside corner radius by the wall thickness down to zero. Two consecutive outward offsets add. The adapter checks for floating-point roundoff in the rotation block of a translated face after a frame change. The judge and its tolerances are unchanged.

The observed worker builds a compound first when necessary for a commutative operation. Both orders are independently compiled and can yield the same program. Subtraction uses a bounded complement from input dimensions, reversing each join and cut and adding the exterior for intersections. Ordinary sketches, slabs and revolutions implement these operations. No compiler changes, expected answers, benchmark selection or tolerances were needed.

The 3150 previously unmapped cases include 1830 unsupported, 369 excluded, 9 failed checks and 4 uncredited refusals. Next isolate the eight near-equality cases in fillet-corner-radius-equals-round. Four have ambiguous STEP classification and four have construction refusals. Use independent geometry controls and preserve all tolerances. Investigate tangent transitions where the second fillet runs into the first. Remaining Boolean gaps include 30 conic profiles and four thread runouts plus 13 failed checks and one refusal. Separate ambiguous STEP point checks from actual construction errors using original analytic controls. Recheck the whole selection after changes. The public language audit remains the authority for accepted forms. Keep private compiler output out of language research.

## Default language boundary

Keep PartUp's `experimental` Cargo feature off for Partdown conformance. The four opt-in proposals are `edges(at:…)`, `directEdit`, `precisionSweep` and `readStep`. Keep them available for feedback to Anthropic. Do not count these trials toward Partdown coverage. The goal is compatibility with independently evidenced syntax, even if some Springcraft requests cannot be expressed.

In partdown-conformance, `examples/` is the byte-for-byte OBSERVED shared suite including its manifest. Keep `cases/` unchanged for historical comparisons. The former supplement now lives in `experimental/` with its own examples, archive and reports. The live adapter still uses the separate `supplement` Cargo feature. Run the default compiler on the main examples and use an explicitly enabled compiler for the experimental suite. Next investigate existing syntax for gaps with public design evidence before adding to the standard set.

Local checks passed for all 387 main examples with the default CLI. The default parser rejected all 4631 extension programs in the trial archive with a feature diagnostic and parsed the other 851. Each of the four experimental examples failed as intended by default and passed with the feature. Rust tests passed with default features, no defaults and experimental enabled. The archived geometry results below predate the feature gate.

## Original Springcraft coverage including experimental trials

Count original seed-1 IDs separately. The frozen 5452 programs map to 2067 of 5217 IDs. Shared overlaps expanded. The supplement now covers the remaining 3150 IDs including queries, rejection and STEP. Preserve the original judge as the authority for case outcomes.

The new supplement maps 3150 previously empty IDs to 5482 additional programs. The join audit against the original expanded archive finds exactly 5217 distinct IDs. Of the 3150, 2475 request modelling operations, 299 supply query operands and query metadata, 190 require rejection, 185 read or sew STEP, and one checks validation. The 33 NIST dependencies are external. Only 408 of these 3150 use exclusively the basic translator, including 292 query inputs. That is a syntax inventory, not public confirmation. Do not add these counts to the evidence scores.

The original Springcraft judge passed **3,078 of 3,150 additional IDs (97.71%)** using native PartUp 0fb61a7 and the experimental adapter. It recorded 68 failures and 4 refusals from compiler timeouts. Of the failures, 39 report ambiguous STEP points. No requests were unsupported and none crashed. The passes include 2,883 at 1e-7, 190 required rejections and 5 permitted refusals.

All 5482 files parsed. A complete standalone build at 600 seconds per file recorded 5156 exports, 117 empty Boolean diagnostics and 209 other diagnostics including all 190 negative cases. The 33 locally restored NIST inputs matched their hashes. See experimental/README.md in partdown-conformance for reproduction. Check experimental/reports/issues.csv for unresolved IDs and the compressed JSON for individual checks. The adapter now preserves grouped tools after edits and uses affine_join for a union with a transformed copy of the same source. This resolved 20 unsupported mirror joins. PartUp passed 92 default and 88 no-default Rust tests and strict Clippy.

Next isolate ambiguous STEP classifications using independent analytic controls, starting with thin annular walls, spline chamfers and fillets. Check the eight stretch failures against the affine transform, then investigate spheroid mass and classification, the sewn ball, and spline build cost under the unchanged live time limit. Temporary face splitting did not fix the thin-wall or spheroid probes. Do not infer a cause from a failing measurement alone. Recheck whole cohorts after changes. Run the other 2067 original IDs through the same adapter before reporting any combined live score.

Engineering decisions include checking edge witnesses against trimmed physical edges, retaining signed sphere radii and real hole loops, periodic controls for single B-spline loops, separate full affine and rigid operations and restricted sibling STEP paths. Imported STEP and new editing syntax are experimental. Known limits include empty intersections, some blends at their limits, complex spline operations and STEP readback. Run the four original controls in PartUp tests/extensions.rs and the complete Rust checks before publishing changes. Keep the frozen manifests, expected answers, original judge and tolerances unchanged.

## Native Rust milestone

[PartUp 3077983](https://github.com/pzfreo/partup/tree/30779832030d96fea4fd64e0f66ef90f30994506) passes **5452/5452 expanded and 387/387 shared** with the locked verifier, without Open Cascade. Expanded comprises 5387 observed and 65 inferred programs. All 59 required rejections are included. Shared overlaps expanded. Follow [evidence/README.md](evidence/README.md) for exact reproduction and [the compiler handover](https://github.com/pzfreo/partup/blob/30779832030d96fea4fd64e0f66ef90f30994506/HANDOVER.md) for the geometry decisions. No reference data, input, scorer, tolerance or evidence classification changed.

All ten failures in ef8fd53 reproduced, then passed after native partition of periodic trims. See evidence/scores/native-changes.csv. Separate solids must stay separate. Regression tests cover a clipped ring with a disconnected pad, a pole-bearing spindle and a short tip. The 15 evidence tests check archived inputs and recorded results. The legacy split-scores files remain a historical comparison. Use evidence/scores for native work.

Next seek independent evidence for 59 rejection contracts, three placed partial turns and three perforated shells. Keep results/ as the historical original-input comparison. Rebuild every program with the native release CLI when refreshing evidence/scores and SHA256SUMS. Preserve clean-room independence. Update both handovers at significant milestones.

## Previous runs at ef8fd53

Start with [evidence/README.md](evidence/README.md) and [PartUp HANDOVER.md](https://github.com/pzfreo/partup/blob/5d1954ba0df687472c06ff786da4a128cea2c6ec/HANDOVER.md). Use PartUp 5d1954b and the locked partdown-measure from the benchmark checkout. Preserve clean-room independence, all reference answers and all tolerances. No other compiler or reference geometry supplies language evidence.

Relative to conformance 8f5177d the tangent cylinder now passes natively. The native run passed **5442/5452**. Six random-chain programs still disagree on containment and four lemons-and-apples programs lack mass. See evidence/scores/all-programs.csv. The split-face run passed **5452/5452** with the same program archive, manifests, scorer and verifier. Both passed the overlapping shared suite **387/387**. The complete native and split-face runs were independent local builds of every input. CI checks regeneration, recorded entries and checksums separately.

The optional Python exporter uses cadquery-ocp 7.8.1.1.post1. It splits closed faces on trimmed periodic geometry. It retains the native file with a warning on invalid topology or a different solid count. Two tiny caps needed that guard. Face names and rounding can change. The consistency check in evidence/scores/step-occt.csv covers the previous eleven failures. Open Cascade also writes the optional profile, so use the locked reader for scoring.
