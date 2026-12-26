# Partdown 3 and the remaining Springcraft cases

> **UNCONFIRMED — RAVEN-AMPS evidence hold.** Historical content only.
> Do not use these claims, links or replay instructions for new work.
> Do not implement flange from this material. Preserve pending Paul’s decision.
> See the [dependency and independent evidence register](../holds/RAVEN.md).

24 December 2026 · [Source and STEP register](raven.csv) · [Partdown 2 register](baseline.csv) · [Audit output](observations.txt) · [Case IDs](leads.csv)

[Sheet-metal flange evidence and compiler support](flanges.md)

**The strongest new evidence is for unit-bearing parameter defaults and sheet-metal geometry.** It does not establish a new general-purpose operation that solves a large Springcraft family. The most useful transfer to existing work is evidence about rim selection, offsets and the orientation of reversed end faces. No version 3 syntax was added to the standard suite.

## What the comparison can establish

The [RAVEN AMPS project](https://github.com/HermiTech-L3C/RAVEN-AMPS/tree/55382f33c08f02253f73a452b16b0f205963dd6b/cad) has 16 parts and one assembly declaring Partdown 3. Twelve parts have individual STEP exports. The four others are the amplifier module, display, main board and control board. All 16 product names occur in the assembly. Its 30 component occurrences match the source multiplicities, with 16 solid definitions. All 12 individual STEP files have one named product matching the part, one manifold solid and one closed shell each. These are document checks, not a topology certification. The assembly alone does not validate joint motion.

The comparison set comprises 5,705 distinct Partdown 2 texts by SHA-256, including assemblies, in the [public snapshot search](../discovery/snapshots.csv). It includes the 5,369 earlier discovery texts plus 336 other unique texts. The scan removes comments and quoted content. Counts describe these files, with one project on the version 3 side. No versioned grammar, mandatory migration, feature removal or backward compatibility can be inferred from absence. Earlier statements implying that materials, manufacturing declarations and explicit units first appeared in version 3 were too broad.

| Feature | Partdown 2 | RAVEN AMPS Partdown 3 | Assessment |
| --- | --- | --- | --- |
| Parameter declarations | 2,178 with a type, across 763 files | All 31 in seven files omit the type and supply a numeric mm default | Strongest syntax difference. It remains unknown whether types can still be written. |
| Literal mm | One [part](https://github.com/shirhatti/laundryroomreno/blob/6a042ff949e388755e897c64cb2738a8315a4435/rooms/laundry/model/flange_r.part.txt#L17) uses mm in hole positions | All 16 parts | Much more consistent use. No evidence that every length requires a suffix. |
| Materials and manufacturing | 5,520 texts mention material, 4,907 use made by, 262 contain kg/m3 | 16, 10 and 16 respectively | Already seen. GPa occurs in two new files and none of the baseline. STEP dimensions cannot prove modulus conversions. |
| Sheet bending | No flange call observed | Four calls in the tray with flush and two also with inset | Only call name absent across the baseline. No test of non-flush bends. |
| Pattern placement | Four files call spread, none with stagger | One staggered field in the cover | Additional keyword evidence. A version 2 parameter named stagger is unrelated. |
| Threaded holes | 26 files use the thread label | Three files, nine holes | Published geometry demonstrates drill bores plus annotations. |
| Edge selection | 352 files call edges | Two panel chamfers and three fillets | Useful examples of earlier syntax, including an extrusion in the opposite direction. |

## What the published geometry shows

* **Tray.** [Lines 9–25](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/tray.part#L9-L25) and [STEP](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/step/tray.step) give a 353.4 × 222 mm footprint after the bends. The 116 and 25 mm heights are measured from the base underside. The 14 mm inset leaves side ends at ±97 mm along the 222 mm length. Each bend has cylindrical supports of radii 1.5 and 3 mm separated by one sheet thickness. This single thickness cannot establish a universal default radius.
* **Cover.** The [pattern](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/cover.part#L19-L30) and [STEP](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/step/cover.step) support 167 hexagonal positions on each side. Five rows of 19 alternate with four of 18. For 6 mm across flats, the circumradius is 6/√3. Pitch is 7.6 mm, alternate rows shift 3.8 mm and row spacing is 7.6√3/2 mm. All 4,008 predicted vertices match the four wall skins at six decimal places. The extrusion spans ±111 mm. No general boundary clipping or margin rule follows from one field.
* **End faces.** On the [front panel](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/front_panel.part#L18) the end is at y = −115 mm. On the [reversed rear panel](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/rear_panel.part#L14-L29) it is at +115. Local (u,v) maps to (−u,115,v) on that rear end. STEP #4297 has the antenna at (−148,115,42), #4324–4333 put the jacks at x = −20, −50, −80 and −110. This agrees with keeping local up and reversing the horizontal axis to maintain handedness. Both panel chamfers reduce the 4 mm corner to 3.2 mm at the destination with 45 degree cones. This is evidence for equal setbacks on these outer rims.
* **Fillets.** The [bumper](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/bumper.part#L13-L22) has four degenerate toroidal supports of major radius 6−5 = 1 and minor radius 5 mm. Its two side counterbores have radius 3.25 mm and shoulders 1.5 mm inside the corresponding entry planes. The [key cap](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/key_cap.part#L12) has four ordinary tori with radii 2.8−0.8 = 2 and 0.8 mm. The power key gives 9−1 = 8 and 1 mm. Even the bumper has a positive path radius. None demonstrates a fillet larger than its supporting corner radius.
* **Knob.** The [radius arc](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/source/knob.part#L22) goes from (0,19.8) to (14,21) mm. The left normal to the chord times √(60²−length²/4), added to its midpoint, gives centre (1.911181,79.769554) mm. This matches [STEP #295–299](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/cad/step/knob.step#L301-L305) and the minor counterclockwise arc. A circular arc remains distinct from a general conic.
* **Threads.** The knob and both panels have one, four and four radius 1.25 mm cylinders respectively, with matching M3 THREAD annotations. The individual files with these notes and the assembly use AP242. The other nine use AP214. The observed bores do not demonstrate a helical flank, pitch law or a screw sweep. Schema selection is not a proven language rule.

The published [version 2 two-rings assembly](../discovery/pairs.csv) and version 3 examples even share the ShapeKit build identifier 9b818382251d. A STEP writer identifier alone cannot date a format change or determine the source version.

## What to try next

The family ledger (archive `842f41482:observed/families/coverage/families.csv`) leaves 1,386 unsupported cases without an isolated strict win. All figures below are subsets, not projected gains. The proposed nine are the first three outstanding IDs in each of the first three rows. They have not been run for this review.

| Outstanding cases | Independent next step and limitation |
| --- | --- |
| 4 tight top loops | Use the ordinary rounded sections as controls. In [curved.rs](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs) the ball is wider than some corners. Derive the transition from the rolling ball, without treating a negative path radius as an ordinary torus. |
| 4 tight pocket floors | Reuse the convex construction as a rotated subtractive tool. [tight.rs](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/tight.rs) relates the sections by a half-turn about y = 10, z = 5. This avoids relying on an unevidenced selector for pocket walls. |
| 3 inside-corner shells | First reconstruct the rounded lower edge of the L. [partway.rs](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/partway.rs) requires an inset cavity with the bottom round reduced by wall thickness and the reflex radius increased. RAVEN only demonstrates the outer convex portion. |
| 4 rounded chamfers | All four remaining stock programs have a 60 × 40 plate and an inner opening. Construct the flared pocket with expanding sections per [rolling.rs](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs). The published outside-edge selection would touch the wrong rim. |
| 6 spindle offsets | Compare trimming and point classification on independent meridians. The bumper and knob show support surfaces. They do not establish how the reader should classify the failing offset, or change the B15 verdict. |

No new construction was found for 204 spline boundaries, 122 conic profiles, 92 lofts, 65 height fields, 57 path sweeps or 51 helices and threads. B-spline edges in a STEP boundary cannot identify the source spline basis. Repeated circles do not establish general affine scaling. Fixed joints and two revolute joints in a static assembly give no evidence of continuous sweep transport. STEP output supplies no import or sewing syntax. Continue the separate version 2 investigations for these areas.

## Reproduction and rights

The manifests contain links, immutable commits, UTC commit dates, repository licence status and SHA-256. See [licence links](../discovery/snapshots.csv). The [RAVEN hardware notice](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/55382f33c08f02253f73a452b16b0f205963dd6b/LICENSE) reserves all rights. No external design or STEP content is included. The audit accepts local published files named by hash or basename. It checks digests before reading, does not run either compiler and is specific to the pinned STEP layout. Its six-place coordinate comparisons are documentary observations only. No benchmark tolerance, answer or judge setting is involved.

From the repository root, with public files available locally, run

```sh
python3 -B evidence/partdown3/audit.py RAVEN_DIRECTORY --baseline HASH_DIRECTORY
python3 -B evidence/partdown3/gaps.py
```

Omit the baseline argument to check just the 30 RAVEN files. The gap audit uses the ten-family expansion at cd6b9ea5. The Springcraft generator links refer to the pinned suite at [a3d86dc](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate).
