# Public Partdown evidence · circular lofts and sheet-metal flanges

Reviewed 2026-12-27 under [CLEAN_ROOM.md](CLEAN_ROOM.md#public-evidence). Only independent publishers’ Partdown and STEP files inform the geometric findings. No compiler, generated comparison geometry or benchmark answers were used.

## Circular lofts

**Two Partdown 2 spar designs establish smooth interpolation through laterally offset circles on parallel planes.** Each uses one ordinary `loft` with a list of 14 sketches, each containing one circle. There is no explicit smoothing setting. Both spanwise centre paths change direction. Diameters decrease from 0.360 to 0.242 mm. The sections are parallel even where the path bends. See the [source register](#source-register) for links and STEP identifiers.

- **Station correspondence.** In the Dragonfly assembly, follow the front and rear spar products to their advanced faces and the eight supporting rational B-spline surfaces, including the opposite wings. For each support, expand the STEP knot multiplicities and evaluate the homogeneous control net, dividing by the resulting weight. Use the actual plane separation along y, reversing the parameter from tip to root and reflecting y for the opposite wing. At 61 evenly spaced circumferential parameter values per support per station, the maximum axial and radial residuals were each below 2 × 10⁻¹⁴ mm. This is a numerical consistency check on the supporting surfaces. Other geometry trims portions of those surfaces.
- **Smooth versus ruled.** The supports are degree two around the circle and cubic along the span. Ten simple interior span knots give C² continuity there. For each adjacent pair, compare the surface halfway between the planes to the midpoint of the corresponding two section points. In the last interval the sampled maximum differences are 0.038562 mm front and 0.019286 mm rear. Straight generators between corresponding points would give zero. These examples do not determine a general end condition, an interpolation switch or a rule for unequal plane orientations.
- **Seams.** One support per spar covers a 120° arc and the other covers two 120° arcs. The rational middle weights are 0.5 to rounding. For fixed circumferential parameter, the direction from the source circle centre stays constant across the stations within 2 × 10⁻¹⁴ radians after unwrapping. In the positive-y product frames the front split is at 0° and −120°, the rear at −120° and 120°, measured from +x toward +z. The span parameters run from tip to root, opposite to the sketch list. A STEP patch boundary cannot establish a language-level starting angle. No independently rotated sketch axes or explicit seam controls were verified.
- **Ends.** Both spar products are solids with planar end regions sharing the end-circle arcs. The spar is integrated into other wing geometry. The clearest isolated cap evidence is the Partdown 3 potting mix, a two-section coaxial loft with one conical face and two planar disks. Its slope is (76.2 − 60.325) / (132.08 − 2.54) mm/mm. The nursery pot explicitly opens the top using `shell` after lofting. Its 0.06 inch wall corresponds to a 1.524 mm floor and a radial separation of 1.524 × √(1 + 0.125²) mm on the sloped wall. Its top has two boundary loops. An open mouth still leaves a closed solid boundary.
- **Unresolved.** Two coaxial sections cannot distinguish smooth from ruled interpolation through three or more stations. No verified pair here resolves a multi-station coaxial loft, tilted circular planes, an uncapped loft surface, an explicit ruled mode, or Partdown 3 interpolation through three or more circles. The elliptical, polygonal and point-ended examples below are separate cases.

## Sheet-metal flanges

**No eligible Partdown 3 pair verified a native flange feature.** In the cooling assembly the bracket source describes alternative manufacturing sequences using `made by` and `or made by`, including a bending step. Its geometry comes from a constant-width sketch stroke with rounded corners, an extrusion and cuts. The specified 1.4 mm rounding appears on eight cylindrical surfaces. That dimension belongs to the sketch. The same design lists stamping as another manufacturing route.

Other designs use `param` and `let` for dimensions, `part` references for shared inputs, an inside thickness direction for `skin`, or separate extrusions named after flanges. A top-opening shell and a separately extruded rim also occur. The source-only rows establish vocabulary only. None justifies translating a requested flange into several operations.

The inspected material gives no reliable flange command, arguments, selected-edge orientation, radius reference, default radius, neutral-axis position, allowance, setback, offset sign or flush versus stepped placement rule. A finished solid alone cannot determine developed length. A useful discriminating pair would identify the original edge, stock thickness, bend angle, measured inner and outer arcs, and the new wall relative to the original face. Allowance also needs a corresponding flat length or an explicit development rule. No syntax is inferred from the missing evidence.

## Search and verification

GitHub code searches covered `.part` and `.part.txt` on indexed default branches. Searches combined Partdown and version markers with loft, circle, tilt, offset, seam, ruled, flange, sheet, bend, radius, allowance, flush and stepped terms. The review excluded project-owner repositories and excluded evidence, skipped restrictive material, and prioritised paths with public STEP exports. Search results are capped and indexed coverage is incomplete. Counts below refer to inspected designs, not keyword hits.

Each link pins the publisher tree. For each of the 22 design files and 12 distinct STEP files, the Git blob hash of the retrieved bytes matched the path in that commit. Shared assembly links are intentional. Product names, local geometry and source dimensions establish correspondence to the extent stated per row. Co-location alone cannot identify parameter overrides or prove which revision a publisher compiled. Only the identified feature and measured parameters are relied on. Source-only rows give no STEP evidence. Dimensions are in mm unless marked otherwise. STEP numbers refer to entities in the linked file.

Licence checks included the repository root, applicable design directories, README notices and source headers. “None found” means no applicable grant was identified, with inspection only under the public evidence rule. Licence links refer to the pinned revision. No design or STEP bytes are included here.

## Source register

| Partdown link | Published STEP link | Commit | Access date | Licence | Observation and limits |
|---|---|---|---|---|---|
| [v2 · on_kanat_iskeleti.part.txt](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/on_kanat_iskeleti.part.txt) | [dragonfly-x4-montaj.step](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/dragonfly-x4-montaj.step) | `3e41ff6b58a8904439f5f6e2bd865f1070b4654b` | 2026-12-27 | None found | Verified front spar. Product #125678, surfaces #132074 and #132145. Fourteen circles over 43.507 mm, centre x from 0.726 to 0.088 mm with intermediate excursion. Tip faces #150556 and #150569, root face #152104. Maximum sampled final-span departure from the straight chord 0.038562 mm. |
| [v2 · arka_kanat_iskeleti.part.txt](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/arka_kanat_iskeleti.part.txt) | [dragonfly-x4-montaj.step](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/dragonfly-x4-montaj.step) | `3e41ff6b58a8904439f5f6e2bd865f1070b4654b` | 2026-12-27 | None found | Verified rear spar. Product #222425, surfaces #229524 and #229565. Fourteen circles over 41.203 mm, centre x from 1.939 to 0.054 mm. Tip faces #250077 and #250083, root face #261715. Maximum sampled final-span departure 0.019286 mm. |
| [v3 · soil.part.txt](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/soil.part.txt) | [poinsettia-stand.step](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/exports/poinsettia-stand.step) | `0b8697801060ab3a18c6990d4eea458bb8b873db` | 2026-12-27 | None found | Verified unedited two-circle loft. Product #16891. Planes #16916 and #16919 at 2.54 and 132.08 mm, radii 60.325 and 76.2 mm, cone #16922, three-face closed shell #16946 and solid #16947. No intermediate station. |
| [v3 · pot.part.txt](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/pot.part.txt) | [poinsettia-stand.step](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/exports/poinsettia-stand.step) | `0b8697801060ab3a18c6990d4eea458bb8b873db` | 2026-12-27 | None found | Verified two-circle loft followed by top removal, holes and a rim. Product #16556. Cone #16621, bottom radius 62.23 mm, height 152.4 mm, slope 0.125. Inner cone #16618. Top annulus #16796, six 5.715 mm radius drains on a 45.72 mm pitch radius. Edited solid #16861. |
| [v3 · rad_bracket.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/26-cooling/rad_bracket.part.txt) | [26-cooling.step](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/step/26-cooling.step) | `a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c` | 2026-12-27 | None found | Verified formed-looking bracket, product #17163. Extruded rounded stroke spans x = 286 to 326 mm. Eight cylindrical surfaces of radius 1.4 mm and seat/hole radii 12.3 and 3.3 mm (#17312, #17315). Sheet width in the sketch is 3 mm. The manufacturing sequence does not generate a bend. |
| [v3 · door_flange.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/12-doors/door_flange.part.txt) | — | `a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c` | 2026-12-27 | None found | Source only. A named hem uses skin with thickness and an inside side selection, followed by a cut. No matching door export identified. This gives no flange placement rule. |
| [v3 · firewall.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/10-body-structure/firewall.part.txt) | — | `a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c` | 2026-12-27 | None found | Source only. Imported sheet thickness, two rectangular profiles and a 13.5 mm extrusion called a side flange. No matching structure export identified. |
| [v3 · bonnet_hinge_lid.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/13-bonnet-and-boot-lid/bonnet_hinge_lid.part.txt) | — | `a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c` | 2026-12-27 | None found | Source only. The flange length parameter drives a 41 mm rectangular plate extrusion. No matching hinge export identified. |
| [v3 · flansch.part.txt](https://github.com/fl0wb0b/stl-sammlung/blob/db7f745e44ee4cf05a31cdb2dedc74acdff8ac1e/multiplus-ablufthaube/quellen/flansch.part.txt) | — | `db7f745e44ee4cf05a31cdb2dedc74acdff8ac1e` | 2026-12-27 | None found | Source only. A polygonal ring is extruded and cut, with a chamfer. No standalone STEP identified. The parent hood references this part. A flange width parameter alone establishes no bend. |
| [v3 · haube.part.txt](https://github.com/fl0wb0b/stl-sammlung/blob/db7f745e44ee4cf05a31cdb2dedc74acdff8ac1e/multiplus-ablufthaube/quellen/haube.part.txt) | [haube-links.step](https://github.com/fl0wb0b/stl-sammlung/blob/db7f745e44ee4cf05a31cdb2dedc74acdff8ac1e/multiplus-ablufthaube/step/haube-links.step) | `db7f745e44ee4cf05a31cdb2dedc74acdff8ac1e` | 2026-12-27 | None found | Parent hood #4. Rim z = 565 + 45 + 25 + 1 − 1 = 635 mm matches the STEP. Includes 4 mm insert holes. A part reference passes width and seal parameters. Cannot isolate the imported component or verify its individual faces, so use source only for that relationship. |
| [v3 · drip_pan.part.txt](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/drip_pan.part.txt) | [poinsettia-stand.step](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/exports/poinsettia-stand.step) | `0b8697801060ab3a18c6990d4eea458bb8b873db` | 2026-12-27 | None found | Product #14924. Drafted extrusion, top-opening shell and separately extruded rim. Rim envelope 327.66 × 454.66 mm, height 25.4 mm, corner radius 30.48 mm match the inch dimensions. No bent flange. |
| [v3 · panel.part](https://github.com/zrrbite/dosis/blob/f6527baf83e870fe01fd0f5c1a08f7a431ad622a/hardware/stand/source/panel.part) | [stand-assembly.step](https://github.com/zrrbite/dosis/blob/f6527baf83e870fe01fd0f5c1a08f7a431ad622a/hardware/stand/step/stand-assembly.step) | `f6527baf83e870fe01fd0f5c1a08f7a431ad622a` | 2026-12-27 | None found | Product #10960. Top z = 130 + 78 = 208 mm and 3.4 mm drill diameter match. Grid holes, extrusion and groove operations. External spacing dependency not independently checked. No sheet-metal operation identified. |
| [v2 · tilt_saddle.part](https://github.com/The-Osprey1/Camera-Buddy/blob/897590fba5449eb6604d544b641ad15a5c8786ee/hardware/v3/model-source/tilt_saddle.part) | [camera-buddy-v3-assembly.step](https://github.com/The-Osprey1/Camera-Buddy/blob/897590fba5449eb6604d544b641ad15a5c8786ee/hardware/v3/step/camera-buddy-v3-assembly.step) | `897590fba5449eb6604d544b641ad15a5c8786ee` | 2026-12-27 | None found | Product #28417. Plate x = 33.42 to 36.42 mm and floor z = 93.34 mm. Extruded plate, holes and slots. Tilt refers to the servo holder, not loft stations. |
| [v2 · kuyruk_gecisi.part.txt](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/kuyruk_gecisi.part.txt) | [dragonfly-x4-montaj.step](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/dragonfly-x4-montaj.step) | `3e41ff6b58a8904439f5f6e2bd865f1070b4654b` | 2026-12-27 | None found | Product #58305. End x coordinates −10.6 and −14 mm and bore radius 0.55 mm agree. Three polygon sections followed by opening the start with shell. The circle cuts the bore. |
| [v3 · body_top.part.txt](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/source/body_top.part.txt) | [bird-quadcopter.step](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/bird-quadcopter.step) | `df86eefa406476360b5852f6b010107a233ddf0d` | 2026-12-27 | None found | Product #4. Seven ellipses, end stations y = −58 and 82 mm, four pilot radii 0.85 mm. Circular bores do not define the loft. |
| [v3 · head.part.txt](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/source/head.part.txt) | [bird-quadcopter.step](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/bird-quadcopter.step) | `df86eefa406476360b5852f6b010107a233ddf0d` | 2026-12-27 | None found | Product #36994. Six ellipses ending at y = −98 mm, two eye openings of radius 2.1 mm. Excluded from circle interpolation. |
| [v3 · leg_short.part.txt](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/cad/leg_short.part.txt) | [leg_short.step](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/step/leg_short.step) | `e35f5d90283c694697373505198f133327ba335d` | 2026-12-27 | [CC BY 4.0](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/README.md) | Product #4. Height 120 mm, reaches 66 mm in both directions and two 4.3 mm radius bores. The two gusset profiles are polygonal. |
| [v3 · stator.part.txt](https://github.com/cdomotor-g/ring-jet/blob/dcb6ad7096c38da099ec886b6d20ec5f71551ee9/model/project/stator.part.txt) | [ring_jet_motor.step](https://github.com/cdomotor-g/ring-jet/blob/dcb6ad7096c38da099ec886b6d20ec5f71551ee9/print-files/ring_jet_motor.step) | `dcb6ad7096c38da099ec886b6d20ec5f71551ee9` | 2026-12-27 | None found | Product #32958. Outer, bore and hub radii 17.8, 17 and 6.5 mm match. The four vane stations use polygons. Circles belong to the ring. |
| [v2 · gehaeuse.part.txt](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/gehaeuse.part.txt) | [gn1_6_apple.step](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/step/gn1_6_apple.step) | `0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c` | 2026-12-27 | [MIT](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/LICENSE) | Variant mismatch. Product #4 names Apple, corresponding to style 1. Source default is 0. No verified override. Source only, two housing plans and flange dimension references. |
| [v2 · body.part.txt](https://github.com/wuisabel-gif/robot-koi/blob/cb50977d72f27729ba5c03953fcfa443f5e02314/cad/source/body.part.txt) | [robot-koi.step](https://github.com/wuisabel-gif/robot-koi/blob/cb50977d72f27729ba5c03953fcfa443f5e02314/cad/robot-koi.step) | `cb50977d72f27729ba5c03953fcfa443f5e02314` | 2026-12-27 | None found | Product #4. Four 1.7 mm radius screw bores and four 1.35 mm radius side/nose bores. Successive two-profile elliptical lofts. No single multi-circle interpolation. |
| [v2 · nose.part.txt](https://github.com/wuisabel-gif/robot-koi/blob/cb50977d72f27729ba5c03953fcfa443f5e02314/cad/source/nose.part.txt) | [robot-koi.step](https://github.com/wuisabel-gif/robot-koi/blob/cb50977d72f27729ba5c03953fcfa443f5e02314/cad/robot-koi.step) | `cb50977d72f27729ba5c03953fcfa443f5e02314` | 2026-12-27 | None found | Product #12301. Starts at y = −130 mm, reaches −200 mm and starts with a 37.9 mm semi-axis. Three ellipses with a terminal point and arrival direction. Cannot infer open circular ends. |
| [v2 · tail_dark.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/mech-cat/source/tail_dark.part.txt) | [mech-cat.step](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/mech-cat/model/mech-cat.step) | `dfeb3f64b5474cdd85e5fc1255598ecbba57eb80` | 2026-12-27 | [MIT](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/LICENSE) | Product #39750. Stem radius 1.45 mm and upper z = 10.9 mm. Two separate octagonal lofts. The round stem is extruded. |

## Partdown 2 adapter evidence

| Public source | Published STEP | Commit | Access date | Licence | Observation and limits |
|---|---|---|---|---|---|
| [theironchef/cads-last-stand · adapters/threedbuilds.py](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py) | None used | `2c47b14d64112896ef5e129b0d7a28994a96e2cf` | 2026-12-27 | [Apache-2.0](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/LICENSE) | Paul approved this third-party Partdown writer as syntax evidence. A session exposed to ShapeKit discovered the link. This review independently read the public file at the pinned commit. No outputs, private findings or geometry from that session were used. |

The [part header](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L596-L598) explicitly selects **Partdown 2**. The observations below describe emitted syntax. They establish neither compiler acceptance nor Partdown 3 behaviour. The adapter was not run. These findings supersede earlier gaps in syntax evidence only. The recorded benchmark results stand.

| Operation | Directly evidenced in the writer | Inferred or unresolved |
|---|---|---|
| [Selection](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L163-L198) | Edge points use `edges` with `near`. Face points use `.near` on the named generating feature. The writer combines picks with `+`. | **Inferred** which feature owns a point after edits. The writer uses estimates and can decline a pick. No general whole-body face lookup, tie rule or tolerance follows. |
| [Face editing](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L492-L510) | `offset` takes one face and scalar `by`. `move` takes one or more faces and vector `by`. `delete` takes a face selection. `shell` supplies `wall` with optional `open` faces. | **Inferred** sign, healing and retrimming. No demonstrated simultaneous multi-face offset, whole-solid offset, general matrix face motion or explicit healing argument. |
| [Fillets](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L468-L469) and [special forms](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L481-L490) | One radius for an edge selection. One variable edge with two radii and two ordered points under `at`. A full round names two side faces under `between` and the middle face under `full`. | **Inferred** interpolation law and endpoint behaviour. The writer reflects the start across the pick to get the other endpoint. That requires a Cartesian midpoint. Two stations on one edge do not demonstrate independent radii on several edges. |
| [Chamfers](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L471-L479) | One size, an ordered distance pair with `along` naming the first distance’s face, or a distance with `angle` from `atan` and a reference face under `along`. | **Inferred** angle convention and geometric effect of reversing the face. No per-edge distance list demonstrated. |
| [Draft](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L500-L503) and [frame](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L149-L152) | Existing face picks can be combined. `angle` is the arctangent of a slope. `from` names a frame at the neutral point with z along the neutral normal and a perpendicular x axis. | **Inferred** positive tilt direction, neutral-line preservation and adjacent-face trimming. This is distinct from [extrusion taper](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L319-L345), where the writer negates the taper. |
| [Scaling](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L600-L616) | For one body the writer saves a Partdown stage and imports it with `origin` and a vector under `scale`. A nonzero reference point triggers another import with its negated coordinates. | **Inferred** origin convention and factor axes. No standalone scale command, one-call arbitrary pivot, reflection or general affine transform established. The two-import sequence cannot count as a single Springcraft scale. |

### Independent geometry checks

All shapes here are **inferred** test expectations derived from elementary geometry. These are new controls, not measurements or replacement benchmark answers. Use a fresh 12 × 8 × 6 mm rectangular block for each, starting at the origin. Its volume is 576 mm³.

- **Face edits.** An outward 2 mm offset of the positive-x face, or translating that face by 2 mm along x with adjacent planes extended, gives 14 × 8 × 6 = 672 mm³. For deletion, first consider a through bore of radius 1 along z. Removing its cylindrical wall and healing the planar openings would restore 6π mm³ and return the volume to 576. A remaining opening would distinguish a different deletion rule.
- **Fillets.** Rounding a straight 12 mm convex right-angle edge with radius 2 removes 12(4 − π) mm³. For a variable edge, check radii 1 and 2 at opposite ends. A midpoint radius of 1.5 would be consistent with linear variation but cannot establish it alone. A semicircular full round replacing the top between the two y walls has radius 4, axis at y = 4 and z = 2, and volume 12(16 + 8π) mm³.
- **Chamfers.** Setbacks of 3 on top and 2 on the side along a 12 mm right-angle edge remove 12 × 3 × 2 / 2 = 36 mm³. The slope magnitude relative to the top is 2/3. Check both intercepts because swapping them preserves volume.
- **Draft.** With z = 0 neutral, a slope magnitude of 1/4 on the positive-x wall moves its upper edge by 1.5 mm. Outward tilt gives 612 mm³ and inward tilt 540 mm³ by adding or subtracting the triangular prism of volume 8 × 6 × 1.5 / 2.
- **Scale.** For factors (2, 3, ½), dimensions become 24 × 24 × 3 mm and volume becomes 1,728 mm³. To distinguish a true pivot from translation, require P = (1, 2, 3) to stay fixed. Under P + S(X − P), X = (4, 6, 5) becomes (7, 14, 4). Volume alone cannot verify placement.

## Public Boolean syntax

Rechecked 2026-12-27. The [command register](evidence/operations.csv) links
each emitted command to a pinned public design or the approved Partdown
writer. The existing source registers record licences and revisions.
No external design or STEP bytes were added for this review.

* [Index ring, line 14](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/bank-vault-door/source/index_ring.part.txt#L14)
  uses a quoted sibling filename for subtraction. See the [MIT source record](evidence/discovery/edits/designs.csv).
* [Phoenix parent, lines 8 and 22](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_08l.part.txt#L8-L22)
  imports a named sibling onto existing stock. The [peg, line 9](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_08l_t1.part.txt#L9)
  retains overlap with an imported tool. See the [CERN-OHL-P-2.0 source and STEP review](evidence/discovery/dec26/phoenix/README.md).
  Using quoted filenames in these two forms is inferred.
* The [approved writer's selector note](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L26-L29)
  and [staged import](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L584) support
  saving combined stock before picking faces on a named import.
  Selection across that boundary is inferred.
* The [lamp design](https://github.com/hawthorne-ben/eclipse-lamp/blob/d85af0fb0adfb2191dd4f822d62339ca33324eb6/cad/eclipse_rim.part.txt#L20-L55)
  shows max and plotted stations. For integer indices the expression
  `max(0, 1 - (i - j) * (i - j))` is one at station j and zero at every
  other station. This inferred lookup avoids relying on an unverified
  absolute-value function. The same original coordinates are retained.

The two-solid calls union, difference and intersection in older recordings
are PartUp extensions. They cannot supply a Partdown verdict. An imported
cut that misses the stock earns no substitute geometry.

### Sketch intersection

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Bank vault yoke, lines 11 and 31](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/bank-vault-door/source/yoke.part.txt#L11-L31) | Unused | fa2d53449a3dfe7c8356695c60f2af1f716740a7 | 2026-12-27 | MIT | Public v2 sketch regions intersect with `&`. Applying this operator to an ellipse and rectangle is inferred. No shape product is evidenced. |

The [meridian equations](evidence/discovery/meridians/README.md) give the
independent boundary. Numeric multiplication still computes coordinates.

## Axis scaling and remaining operations

Reviewed existing profile, surface, sweep and matrix evidence against the 865
outstanding IDs. Searched GitHub for Partdown in .part and .part.txt designs
outside the owner's repositories. Search coverage is bounded. Unlicensed
observations are syntax only. STEP links below refer to publisher files at
the source commit. Component checks establish only the parameters listed.
No external files are included.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [qiaob/3d-resources · abdomen.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/abdomen.part.txt#L11) | [Assembly](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/model/dance-spider-robot.step) | dfeb3f64b5474cdd85e5fc1255598ecbba57eb80 | 2026-12-27 | MIT | v3 named import scales X by 1.38. Abdomen product #46569 has X coordinates ±74.52 and ±72.036 mm at the equator. No frame order or shear established. |
| [qiaob/3d-resources · egg.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/egg.part.txt#L5-L7) | [Assembly](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/model/dance-spider-robot.step) | dfeb3f64b5474cdd85e5fc1255598ecbba57eb80 | 2026-12-27 | MIT | Meridian radius 54 mm with 1.8 mm wall predicts 54 × 1.38 = 74.52 and 52.2 × 1.38 = 72.036 mm. Both agree with the scaled component. |
| [shlayb/Mini-dog-robot · tutup.part](https://github.com/shlayb/Mini-dog-robot/blob/77061c811e230e0d46f8b751c0bd55d42f2d9e02/cad/sumber/tutup.part#L29) | [Assembly](https://github.com/shlayb/Mini-dog-robot/blob/77061c811e230e0d46f8b751c0bd55d42f2d9e02/cad/robodog.step) | 77061c811e230e0d46f8b751c0bd55d42f2d9e02 | 2026-12-27 | None identified for path | v3 shell with an opening and a face thickness exception. Cover #22694 has 33 − 30.6 = 2.4 mm sides and 34 − 31 = 3 mm roof, rise 34 − 20.6 = 13.4 mm. Does not establish isolated face layers. |
| [peasepoint/rusticdriveinsign · arrow_back.part.txt](https://github.com/peasepoint/rusticdriveinsign/blob/0b40a18c55fe66dc7ba76b2054a6072ef7f4e600/source/partdown/arrow_back.part.txt#L26) | [Assembly](https://github.com/peasepoint/rusticdriveinsign/blob/0b40a18c55fe66dc7ba76b2054a6072ef7f4e600/step/rustic_drive_in_sign.step) | 0b40a18c55fe66dc7ba76b2054a6072ef7f4e600 | 2026-12-27 | None identified for path | v2 inward polygon offset. Arrow #107105 shows 67.85 − 66.95 = 0.90 mm inset and 2.5 − 1.9 = 0.6 mm skin. No rolling offset on solid stock. |
| [kutaydemir07/car-claude-3d-builds · dash_form.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/50-dashboard/dash_form.part.txt#L14-L17) | [Assembly](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/step/50-dashboard.step) | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-27 | None identified for path | v3 sew accepts a grid in the design. No separately identifiable skin product to verify defaults in the assembly. No supplied knot vectors, flat floor or loose STEP tolerance. [Diagnostic](https://github.com/pzfreo/partup/issues/115#issuecomment-8131920613). |
| [TurkisiEngineering/turkisi-cad-hub · port_tap.part.txt](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/3e41ff6b58a8904439f5f6e2bd865f1070b4654b/kurs/sifirdan-cad/bolum-06/01-p26/port_tap.part.txt#L30) | Unused | 3e41ff6b58a8904439f5f6e2bd865f1070b4654b | 2026-12-27 | None identified for path | v2 sewn strips used as a cut tool. No imported loose faces or joining tolerance. |
| [Lukas-Wieser/Heli-Pilot-Trainer · pitch_link.part.txt](https://github.com/Lukas-Wieser/Heli-Pilot-Trainer/blob/e2033e9ee38057e55b13df4984f082ddba9710ac/cad/lagerlos/pitch_link.part.txt#L7-L15) | Unused | e2033e9ee38057e55b13df4984f082ddba9710ac | 2026-12-27 | AGPL-3.0 | v2 twist parameter drives frame trigonometry. No sweep law. |
| [starbucks005-alt/etl-lab · face_plate.part.txt](https://github.com/starbucks005-alt/etl-lab/blob/ca759073683b2fd56af0255e1e484457e3594b34/al-panel/3D_printer_files/scripts/copper_v2/face_plate.part.txt#L7-L44) | Unused | ca759073683b2fd56af0255e1e484457e3594b34 | 2026-12-27 | None identified for path | v2 grow parameter drives planar outline offset only. |
| [codi388/desk-robot-arm · motor.part.txt](https://github.com/codi388/desk-robot-arm/blob/b8995d0b98b843db56657bb6eae754b74d00a9e8/cad/source/motor.part.txt#L8) | Unused | b8995d0b98b843db56657bb6eae754b74d00a9e8 | 2026-12-27 | None identified for path | v2 weight is mass, unrelated to rational curve coefficients. |
| [mikebarkmin/rheinwatt · watch_face.part.txt](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/riders/watch_face.part.txt#L9) | Unused | 62d09c9bff75b998d3843e5ee1f7ffa221ddf716 | 2026-12-27 | MIT | v2 sculpt slab uses an elliptical profile and a depth. No control heights or independent floor. |
| [mwolf1989/gastrogarden · gehaeuse.part.txt](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/gehaeuse.part.txt#L10) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-27 | MIT | v2 skin is a length parameter. No face thickening operation established. |

The [approved v2 adapter](#partdown-2-adapter-evidence) supplies the scale
vector syntax. Combining it with a placed STEP import is **inferred v2**.
An independent 2 × 4 × 6 mm box starting at zero, origin (1,1,1), frame X
along −Y and Z along +Z, scaled by (2,3,½), gave bounds [−6,2] × [−3,3]
× [−½,2½] on 0.2.14. Thus the tested map is D R (p − o). The row lengths
of the requested linear map give diagonal D. Normalize the rows to get R,
require a proper rotation and use o = −Rᵀ D⁻¹ t for translation t.
All 16 transform-limits matrices qualify. None of the 30 outstanding
[affine matrices](evidence/discovery/syntax-audit/path-and-matrices.md)
have orthogonal rows. Column scaling before rotation would be a different
map. No decomposition into multiple imports is used.

## Public design failure review

The supplied December 2026 survey grouped 1,341 of 5,215 public designs
by their first error. These public design counts are separate from Springcraft.
This review used the [pinned 0.2.15 binary](HANDOVER.md) with default features.
It inspected 109 linked designs and one dependency. Of 86 linked designs
built directly, 84 were refused and two exported STEP after the survey time
limit. The additional dependency was also tested on its own. No shape
equivalence or category-wide fix is claimed. Source-only entries support
syntax observations. Issue links identify the investigation for each example.

<details>
<summary>Source revisions, repository licence observations and checks</summary>

Accessed 28 December 2026 UTC. Unidentified means no root licence was
established for the path. No publisher STEP data were used. No external
design text was added to this repository.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [kutaydemir07/car-claude-3d-builds · starter_lever_pin.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/22-engine-ancillaries/starter_lever_pin.part.txt#L10) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Fits and tolerances. Refused. [#216](https://github.com/pzfreo/partup/issues/216)|
| [yuechen-li-dev/HeliosCAD · pedestal.part](https://github.com/yuechen-li-dev/HeliosCAD/blob/785b8d9842a98f55360766a85b2e02859f30be7e/src/partdown/pedestal.part#L31) | Unused | 785b8d9842a98f55360766a85b2e02859f30be7e | 2026-12-28 | AGPL-3.0 | Fits and tolerances. Refused. [#224](https://github.com/pzfreo/partup/issues/224)|
| [kutaydemir07/car-claude-3d-builds · cable_drum.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/50-dashboard/cable_drum.part.txt#L11) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Fits and tolerances. Source only. [#216](https://github.com/pzfreo/partup/issues/216)|
| [123avihai-collab/House-3d · led.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/design/pergola-3d/led.part.txt#L3) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Material stiffness given in GPa. Refused. [#212](https://github.com/pzfreo/partup/issues/212)|
| [Hemiize/vive-tracker-battery-puck · contact.part.txt](https://github.com/Hemiize/vive-tracker-battery-puck/blob/2a4084e391ccd7ba187addf3f66f4b234fc10e98/cad/contact.part.txt#L3) | Unused | 2a4084e391ccd7ba187addf3f66f4b234fc10e98 | 2026-12-28 | MIT | Material stiffness given in GPa. Refused. [#212](https://github.com/pzfreo/partup/issues/212)|
| [az9713/claude-3d-build-poinsettias-stand · end_block.part.txt](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/end_block.part.txt#L3) | Unused | 0b8697801060ab3a18c6990d4eea458bb8b873db | 2026-12-28 | Unidentified | Material stiffness given in GPa. Refused. [#212](https://github.com/pzfreo/partup/issues/212)|
| [mikebarkmin/rheinwatt · watch_face.part.txt](https://github.com/mikebarkmin/rheinwatt/blob/c71073db13b3ebd64c376def0cedc6234d378af6/art/riders/watch_face.part.txt#L9) | Unused | c71073db13b3ebd64c376def0cedc6234d378af6 | 2026-12-28 | MIT | Organic shapes (`sculpt`). Refused. [#52](https://github.com/pzfreo/partup/issues/52)|
| [hardikk-gupta/Be-Someone-s-Santa · deer_glints.part.txt](https://github.com/hardikk-gupta/Be-Someone-s-Santa/blob/4e21a39edbdbe54db06b4b6057147ea48c1f7318/imported/3d-builds-design/deer_glints.part.txt#L8) | Unused | 4e21a39edbdbe54db06b4b6057147ea48c1f7318 | 2026-12-28 | Unidentified | Organic shapes (`sculpt`). Refused. [#52](https://github.com/pzfreo/partup/issues/52)|
| [Zzino440/frostborn-like · berry.part.txt](https://github.com/Zzino440/frostborn-like/blob/f43d0e9da1afe7d647c808f14743191ad2ef4e76/tools/plants_3dbuilds/berry.part.txt#L10) | Unused | f43d0e9da1afe7d647c808f14743191ad2ef4e76 | 2026-12-28 | Unidentified | Organic shapes (`sculpt`). Refused. |
| [letazancode/claude-3d-builds · head.part.txt](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/city-stomping-dragon/source/head.part.txt#L7) | Unused | fa2d53449a3dfe7c8356695c60f2af1f716740a7 | 2026-12-28 | MIT | Organic shapes (`sculpt`). Refused. |
| [Tom0Brien/evin · beak.part.txt](https://github.com/Tom0Brien/evin/blob/8fd964c8b57441dff2cb8901bdaf5bdc24f9f936/cad/design/beak.part.txt#L23) | Unused | 8fd964c8b57441dff2cb8901bdaf5bdc24f9f936 | 2026-12-28 | Unidentified | Organic shapes (`sculpt`). Source only. |
| [ookgezellig/arnhemsche-eau-de-cologne-fontein · reservoir_band.part.txt](https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein/blob/2287527de5acbbdc1bd1225f948d7b3316e80b1d/ontwerp/partdown/reservoir_band.part.txt#L5) | Unused | 2287527de5acbbdc1bd1225f948d7b3316e80b1d | 2026-12-28 | Unidentified | Printing notes. Refused. [#214](https://github.com/pzfreo/partup/issues/214)|
| [Korvova/3dhend · tube_gear.part.txt](https://github.com/Korvova/3dhend/blob/a36ad72538561dd8e18baebb1cbde884b3a95b4c/2-pristavka-p2s/project/tube_gear.part.txt#L5) | Unused | a36ad72538561dd8e18baebb1cbde884b3a95b4c | 2026-12-28 | Unidentified | Printing notes. Refused. [#213](https://github.com/pzfreo/partup/issues/213)|
| [abdullah-netiz/tomoshi · shard_cap.part.txt](https://github.com/abdullah-netiz/tomoshi/blob/2fb00a9d7e82e5f16dcbca71cd00aea31b21481f/hardware/case-02-compact/source/shard_cap.part.txt#L5) | Unused | 2fb00a9d7e82e5f16dcbca71cd00aea31b21481f | 2026-12-28 | Unidentified | Printing notes. Refused. [#213](https://github.com/pzfreo/partup/issues/213)|
| [kathuman/claude-projects · bar_black.part](https://github.com/kathuman/claude-projects/blob/224574a2bec62737dbfb60bc2524bc24e98348e7/flip-segment-clock/cad/source/bar_black.part#L5) | Unused | 224574a2bec62737dbfb60bc2524bc24e98348e7 | 2026-12-28 | GPL-3.0 | Printing notes. Refused. [#214](https://github.com/pzfreo/partup/issues/214)|
| [pagarca/ender3-mmx-hub · bushing.part.txt](https://github.com/pagarca/ender3-mmx-hub/blob/775f5274287a4852f92d4d4456d7429ff3d7e6e5/src/bushing.part.txt#L6) | Unused | 775f5274287a4852f92d4d4456d7429ff3d7e6e5 | 2026-12-28 | CERN-OHL-S-2.0 | Printing notes. Refused. [#213](https://github.com/pzfreo/partup/issues/213)|
| [kutaydemir07/car-claude-3d-builds · door_mirror_housing.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/12-doors/door_mirror_housing.part.txt) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Curved skins and surface cuts. Source only. |
| [qiaob/3d-resources · cap.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/cap.part.txt#L15) | Unused | dfeb3f64b5474cdd85e5fc1255598ecbba57eb80 | 2026-12-28 | MIT | Curved skins and surface cuts. Refused. [#53](https://github.com/pzfreo/partup/issues/53)|
| [starbucks005-alt/etl-lab · face_plate_fit_test.part.txt](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v2/face_plate_fit_test.part.txt#L27) | Unused | 0dfba3935868e6745859b5e3118919f703664e51 | 2026-12-28 | Unidentified | Curved skins and surface cuts. Refused. [#53](https://github.com/pzfreo/partup/issues/53)|
| [starbucks005-alt/etl-lab · washer_nut.part.txt](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/washer_nut.part.txt) | Unused | 0dfba3935868e6745859b5e3118919f703664e51 | 2026-12-28 | Unidentified | Unit arithmetic. Source only. |
| [Sidera-Labs/astragal · fit_test.part](https://github.com/Sidera-Labs/astragal/blob/6db5a19fbece04d963db3d1e1e730a9ff175884b/design/fit_test.part) | Unused | 6db5a19fbece04d963db3d1e1e730a9ff175884b | 2026-12-28 | Unidentified | Unit arithmetic. Source only. |
| [gerardoortega74-rgb/volante-de-badminton-3d · cuerpo.part.txt](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L31) | Unused | 7beab763981e05a3464361725a39c6c428eeb160 | 2026-12-28 | Unidentified | Unit arithmetic. Refused. [#35](https://github.com/pzfreo/partup/issues/35)|
| [BadBagel47/fyriskaos · sill.part.txt](https://github.com/BadBagel47/fyriskaos/blob/b23d91dd8f547b05f35fd2cfd39bd23782bf7258/assets/cad/sedan/sill.part.txt) | Unused | b23d91dd8f547b05f35fd2cfd39bd23782bf7258 | 2026-12-28 | Unidentified | Fillets and chamfers that cannot be built. Source only. |
| [az9713/claude-3d-build-poinsettias-stand · bloom.part.txt](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/bloom.part.txt#L10) | Unused | 0b8697801060ab3a18c6990d4eea458bb8b873db | 2026-12-28 | Unidentified | Fillets and chamfers that cannot be built. Refused. |
| [kutaydemir07/car-claude-3d-builds · door_lock_cylinder.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/12-doors/door_lock_cylinder.part.txt#L12) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Fillets and chamfers that cannot be built. Refused, slot clearance needs checking. |
| [Hemiize/vive-tracker-battery-puck · cell.part.txt](https://github.com/Hemiize/vive-tracker-battery-puck/blob/2a4084e391ccd7ba187addf3f66f4b234fc10e98/cad/cell.part.txt#L13) | Unused | 2a4084e391ccd7ba187addf3f66f4b234fc10e98 | 2026-12-28 | MIT | Fillets and chamfers that cannot be built. Refused. |
| [socraticstatic/analog-teardowns · u_hump.part.txt](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/spinner/models/cabin49/u_hump.part.txt#L11) | Unused | a29a621f4312fe811a10ee62d654877bd1e1c343 | 2026-12-28 | Unidentified | Fillets and chamfers that cannot be built. Refused. |
| [mwolf1989/gastrogarden · lampe_apple.part.txt](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/lampe_apple.part.txt) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Points picked from a list. Source only. |
| [kutaydemir07/car-claude-3d-builds · servo_spring_a.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/43-brakes-and-pedals/servo_spring_a.part.txt#L8) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Points picked from a list. Refused. [#223](https://github.com/pzfreo/partup/issues/223)|
| [bmelton/chambermaid · joint_test_slot.part.txt](https://github.com/bmelton/chambermaid/blob/0dbf44ab44a18a474e56a8966f8e7e3cc7c6d831fcfb5b8313c6e4199c8592b5/cad/joint_test_slot.part.txt#L21) | Unused | 0dbf44ab44a18a474e56a8966f8e7e3cc7c6d831fcfb5b8313c6e4199c8592b5 | 2026-12-28 | MIT | Points picked from a list. Source only. [#37](https://github.com/pzfreo/partup/issues/37)|
| [peasepoint/rusticdriveinsign · post.part.txt](https://github.com/peasepoint/rusticdriveinsign/blob/0b40a18c55fe66dc7ba76b2054a6072ef7f4e600/source/partdown/post.part.txt#L26) | Unused | 0b40a18c55fe66dc7ba76b2054a6072ef7f4e600 | 2026-12-28 | Unidentified | Points picked from a list. Refused. [#37](https://github.com/pzfreo/partup/issues/37)|
| [vadi2/gothenburg-3d · bolts.part.txt](https://github.com/vadi2/gothenburg-3d/blob/80e3921c107a35f7b718c4ac0931c77c0a225d62f69e75ba1b6656ed3ee09332/models/cad/bench/bolts.part.txt#L14) | Unused | 80e3921c107a35f7b718c4ac0931c77c0a225d62f69e75ba1b6656ed3ee09332 | 2026-12-28 | GPL-3.0 | Points picked from a list. Source only. |
| [giovo90/ramie-robotyczne · wozek_mgn12.part.txt](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/wozek_mgn12.part.txt#L10) | Unused | d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2 | 2026-12-28 | Unidentified | Pilot holes for threads other than M4 and M5. Refused. [#44](https://github.com/pzfreo/partup/issues/44)|
| [matthewyongenwang-coder/fence-without-barriers · tnut.part.txt](https://github.com/matthewyongenwang-coder/fence-without-barriers/blob/f144b2e71330b144dd697f866331652602d22a59/cad/source/tnut.part.txt#L14) | Unused | f144b2e71330b144dd697f866331652602d22a59 | 2026-12-28 | CERN-OHL-S-2.0 | Pilot holes for threads other than M4 and M5. Refused. [#44](https://github.com/pzfreo/partup/issues/44)|
| [sergiudanstan/robotic-gripper · tool_flange.part.txt](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/model/tool_flange.part.txt#L14) | Unused | 9b884be1c850bbd46358aa21b575eabab88762df | 2026-12-28 | Unidentified | Pilot holes for threads other than M4 and M5. Refused. [#44](https://github.com/pzfreo/partup/issues/44)|
| [kutaydemir07/car-claude-3d-builds · belt_nut_plate.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/51-seats/belt_nut_plate.part.txt#L12) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Pilot holes for threads other than M4 and M5. Refused. [#44](https://github.com/pzfreo/partup/issues/44)|
| [socraticstatic/analog-teardowns · hub.part.txt](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/reunion-tower/models/lamp/hub.part.txt#L15) | Unused | a29a621f4312fe811a10ee62d654877bd1e1c343 | 2026-12-28 | Unidentified | Pilot holes for threads other than M4 and M5. Refused. [#44](https://github.com/pzfreo/partup/issues/44)|
| [mwolf1989/gastrogarden · pfosten_apple.part.txt](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/pfosten_apple.part.txt) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Faces that are in several pieces. Source only. |
| [sergiudanstan/stewart-platform-6dof · joint_ball.part.txt](https://github.com/sergiudanstan/stewart-platform-6dof/blob/608ac70b558c3e81a86ecaedefe5db1b15e95431/cad/partdown/joint_ball.part.txt#L9) | Unused | 608ac70b558c3e81a86ecaedefe5db1b15e95431 | 2026-12-28 | Unidentified | Faces that are in several pieces. Refused. |
| [captrambo/mjx-hypercar-printable-rc-car · toe_link.part.txt](https://github.com/captrambo/mjx-hypercar-printable-rc-car/blob/a749bafe09e4e6cc14a9949f551bab7533b9a511/project/toe_link.part.txt#L16) | Unused | a749bafe09e4e6cc14a9949f551bab7533b9a511 | 2026-12-28 | Unidentified | Faces that are in several pieces. Refused. |
| [shirhatti/laundryroomreno · flange_l.part.txt](https://github.com/shirhatti/laundryroomreno/blob/6a042ff949e388755e897c64cb2738a8315a4435/rooms/laundry/model/flange_l.part.txt#L14) | Unused | 6a042ff949e388755e897c64cb2738a8315a4435 | 2026-12-28 | Unidentified | Faces that are in several pieces. Refused. |
| [sergiudanstan/pneumatic-02-destacking · main_bar.part.txt](https://github.com/sergiudanstan/pneumatic-02-destacking/blob/f3f9104603b46b094f876801b814159f68cc3f69/model/main_bar.part.txt#L13) | Unused | f3f9104603b46b094f876801b814159f68cc3f69 | 2026-12-28 | Unidentified | Faces that are in several pieces. Refused. |
| [socraticstatic/analog-teardowns · n_seam.part.txt](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/spinner/models/cabin99/n_seam.part.txt#L7) | Unused | a29a621f4312fe811a10ee62d654877bd1e1c343 | 2026-12-28 | Unidentified | Mixing splines with other outlines. Refused. |
| [123avihai-collab/House-3d · sneakers.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/design/closets-3d/sneakers.part.txt#L6) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Mixing splines with other outlines. Refused. [#219](https://github.com/pzfreo/partup/issues/219)|
| [kutaydemir07/car-claude-3d-builds · belt_rear.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/51-seats/belt_rear.part.txt#L8) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Mixing splines with other outlines. Refused. |
| [hardikk-gupta/Be-Someone-s-Santa · sleigh_pole.part.txt](https://github.com/hardikk-gupta/Be-Someone-s-Santa/blob/4e21a39edbdbe54db06b4b6057147ea48c1f7318/imported/3d-builds-design/sleigh_pole.part.txt) | Unused | 4e21a39edbdbe54db06b4b6057147ea48c1f7318 | 2026-12-28 | Unidentified | Mixing splines with other outlines. Source only. |
| [jonjin/christmas-tree-2026-h2d · snowdrift.part.txt](https://github.com/jonjin/christmas-tree-2026-h2d/blob/81a266cecc50bf2cb956a06935ede7cf98df114b/relief-tree/design/snowdrift.part.txt#L13) | Unused | 81a266cecc50bf2cb956a06935ede7cf98df114b | 2026-12-28 | Unidentified | Mixing splines with other outlines. Source only. [#55](https://github.com/pzfreo/partup/issues/55)|
| [mwolf1989/gastrogarden · pflanzkorb_braun.part.txt](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/pflanzkorb_braun.part.txt#L11) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Placing a frame on a face. Source only. |
| [kathuman/claude-projects · ear.part](https://github.com/kathuman/claude-projects/blob/224574a2bec62737dbfb60bc2524bc24e98348e7/four-legged-robot/cad/source/ear.part#L14) | Unused | 224574a2bec62737dbfb60bc2524bc24e98348e7 | 2026-12-28 | GPL-3.0 | Placing a frame on a face. Refused. [#34](https://github.com/pzfreo/partup/issues/34)|
| [0x3ddie/skeleton-arm · band_spool.part.txt](https://github.com/0x3ddie/skeleton-arm/blob/a9ff85878ed29e3aeceaa10403c633c65d47770d/CAD/band_spool.part.txt#L17) | Unused | a9ff85878ed29e3aeceaa10403c633c65d47770d | 2026-12-28 | Apache-2.0 | Placing a frame on a face. Refused. [#220](https://github.com/pzfreo/partup/issues/220)|
| [ookgezellig/arnhemsche-eau-de-cologne-fontein · afvoer_schuin_vr.part.txt](https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein/blob/2287527de5acbbdc1bd1225f948d7b3316e80b1d/ontwerp/partdown/afvoer_schuin_vr.part.txt#L19) | Unused | 2287527de5acbbdc1bd1225f948d7b3316e80b1d | 2026-12-28 | Unidentified | Placing a frame on a face. Refused. |
| [kylebrussell/nuno-player · plug_clamp.part.txt](https://github.com/kylebrussell/nuno-player/blob/df914d3e52aa1a69b8505131654087e31e30812b/dock/housing/source/plug_clamp.part.txt#L20) | Unused | df914d3e52aa1a69b8505131654087e31e30812b | 2026-12-28 | Unidentified | Placing a frame on a face. Refused. [#34](https://github.com/pzfreo/partup/issues/34)|
| [giovo90/ramie-robotyczne · szyna_mgn12.part.txt](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/szyna_mgn12.part.txt#L9) | Unused | d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2 | 2026-12-28 | Unidentified | Holes in awkward places. Refused. [#217](https://github.com/pzfreo/partup/issues/217)|
| [sergiudanstan/marble-cnc-machine · y_rail.part.txt](https://github.com/sergiudanstan/marble-cnc-machine/blob/49f3c18433d4f0f14c6112b3fa78279735a96b13/model/y_rail.part.txt#L11) | Unused | 49f3c18433d4f0f14c6112b3fa78279735a96b13 | 2026-12-28 | Unidentified | Holes in awkward places. Refused. [#217](https://github.com/pzfreo/partup/issues/217)|
| [sergiudanstan/wood-cnc-router · x_rail.part.txt](https://github.com/sergiudanstan/wood-cnc-router/blob/96c56a488ac571a0a7f9656d2d0f0b34b19444a6/model/x_rail.part.txt#L11) | Unused | 96c56a488ac571a0a7f9656d2d0f0b34b19444a6 | 2026-12-28 | Unidentified | Holes in awkward places. Refused. [#217](https://github.com/pzfreo/partup/issues/217)|
| [sergiudanstan/robotic-gripper · rail.part.txt](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/model/rail.part.txt#L11) | Unused | 9b884be1c850bbd46358aa21b575eabab88762df | 2026-12-28 | Unidentified | Holes in awkward places. Refused. [#217](https://github.com/pzfreo/partup/issues/217)|
| [sergiudanstan/pneumatic-16-drilling · side_left.part.txt](https://github.com/sergiudanstan/pneumatic-16-drilling/blob/85bc3f9f53e9bb2ccb208e963e5b45579b72014b/model/side_left.part.txt#L13) | Unused | 85bc3f9f53e9bb2ccb208e963e5b45579b72014b | 2026-12-28 | Unidentified | Holes in awkward places. Refused. |
| [123avihai-collab/House-3d · tag_out_mid.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/hvac/units-3d/tag_out_mid.part.txt#L9) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Fonts, characters and SVG artwork. Refused. [#43](https://github.com/pzfreo/partup/issues/43)|
| [MoSattler/nightstand · back_lettering.part.txt](https://github.com/MoSattler/nightstand/blob/8421ba8815c729bfd8df6a7fc68968b170dfb566/hardware/source/back_lettering.part.txt#L10) | Unused | 8421ba8815c729bfd8df6a7fc68968b170dfb566 | 2026-12-28 | Unidentified | Fonts, characters and SVG artwork. Source only. [#43](https://github.com/pzfreo/partup/issues/43)|
| [alialyami90/Pomodoro · label.part.txt](https://github.com/alialyami90/Pomodoro/blob/e5038de896426f33d7a92225d25fad880cfde4bc/enclosure/source/label.part.txt#L15) | Unused | e5038de896426f33d7a92225d25fad880cfde4bc | 2026-12-28 | Unidentified | Fonts, characters and SVG artwork. Source only. [#53](https://github.com/pzfreo/partup/issues/53)|
| [kutaydemir07/car-claude-3d-builds · image_centre.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/50-dashboard/image_centre.part.txt#L9) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Fonts, characters and SVG artwork. Refused. [#43](https://github.com/pzfreo/partup/issues/43)|
| [junhwi9252-cpu/3d · uno.part.txt](https://github.com/junhwi9252-cpu/3d/blob/a1b5eb4dda16998a8590502de194a5ab601f97ed/rc-car/project/uno.part.txt#L30) | Unused | a1b5eb4dda16998a8590502de194a5ab601f97ed | 2026-12-28 | Unidentified | Fonts, characters and SVG artwork. Refused. [#43](https://github.com/pzfreo/partup/issues/43)|
| [junhwi9252-cpu/3d · wire_coil.part.txt](https://github.com/junhwi9252-cpu/3d/blob/a1b5eb4dda16998a8590502de194a5ab601f97ed/rc-car/project/wire_coil.part.txt#L8) | Unused | a1b5eb4dda16998a8590502de194a5ab601f97ed | 2026-12-28 | Unidentified | Coils and tubes along curves. Refused. [#222](https://github.com/pzfreo/partup/issues/222)|
| [kutaydemir07/car-claude-3d-builds · valve_spring_end.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/21-cylinder-head/valve_spring_end.part.txt#L8) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Coils and tubes along curves. Refused. [#222](https://github.com/pzfreo/partup/issues/222)|
| [jscott3201/kelva-bms · expansion_valve_lines.part.txt](https://github.com/jscott3201/kelva-bms/blob/9705c7e0a4ff9d9787f282db966c8fa0457851df/web/part-kit/refrigerant/parts/expansion_valve_lines.part.txt#L6) | Unused | 9705c7e0a4ff9d9787f282db966c8fa0457851df | 2026-12-28 | Unidentified | Coils and tubes along curves. Refused. [#221](https://github.com/pzfreo/partup/issues/221)|
| [captrambo/mjx-hypercar-printable-rc-car · shock.part.txt](https://github.com/captrambo/mjx-hypercar-printable-rc-car/blob/a749bafe09e4e6cc14a9949f551bab7533b9a511/project/shock.part.txt#L26) | Unused | a749bafe09e4e6cc14a9949f551bab7533b9a511 | 2026-12-28 | Unidentified | Coils and tubes along curves. Refused. |
| [jonjin/christmas-tree-2026-h2d · tier.part.txt](https://github.com/jonjin/christmas-tree-2026-h2d/blob/81a266cecc50bf2cb956a06935ede7cf98df114b/tabletop-tree/design/tier.part.txt#L36) | Unused | 81a266cecc50bf2cb956a06935ede7cf98df114b | 2026-12-28 | Unidentified | Coils and tubes along curves. Refused. |
| [letazancode/claude-3d-builds · radio.part.txt](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/boulder-climbing-rover/source/radio.part.txt#L9) | Unused | fa2d53449a3dfe7c8356695c60f2af1f716740a7 | 2026-12-28 | MIT | Hole starting faces and options. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [qiaob/3d-resources · foot.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/foot.part.txt#L12) | Unused | dfeb3f64b5474cdd85e5fc1255598ecbba57eb80 | 2026-12-28 | MIT | Hole starting faces and options. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [sergiudanstan/pneumatic-12-drilling · chuck.part.txt](https://github.com/sergiudanstan/pneumatic-12-drilling/blob/34358dff274756034ff00c167933594a8069def5/model/chuck.part.txt#L10) | Unused | 34358dff274756034ff00c167933594a8069def5 | 2026-12-28 | Unidentified | Hole starting faces and options. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [kutaydemir07/car-claude-3d-builds · ex_bracket.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/24-exhaust/ex_bracket.part.txt#L14) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Hole starting faces and options. Refused. [#146](https://github.com/pzfreo/partup/issues/146)|
| [sergiudanstan/stewart-platform-6dof · foot_angle.part.txt](https://github.com/sergiudanstan/stewart-platform-6dof/blob/608ac70b558c3e81a86ecaedefe5db1b15e95431/cad/partdown/foot_angle.part.txt#L14) | Unused | 608ac70b558c3e81a86ecaedefe5db1b15e95431 | 2026-12-28 | Unidentified | Hole starting faces and options. Refused. [#146](https://github.com/pzfreo/partup/issues/146)|
| [drishyabashyal/open-robot-designs · bracket_b.part](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/jetson-orin-nano-case/source/bracket_b.part#L7) | Unused | 2bd940d352dc0a442acb827d54329cc4afcdb821 | 2026-12-28 | MIT | Imports with thickness or scale. Source only. [#226](https://github.com/pzfreo/partup/issues/226)|
| [hardikk-gupta/Be-Someone-s-Santa · spruce_b_snow.part.txt](https://github.com/hardikk-gupta/Be-Someone-s-Santa/blob/4e21a39edbdbe54db06b4b6057147ea48c1f7318/imported/3d-builds-design/spruce_b_snow.part.txt#L10) | Unused | 4e21a39edbdbe54db06b4b6057147ea48c1f7318 | 2026-12-28 | Unidentified | Imports with thickness or scale. Source only. [#225](https://github.com/pzfreo/partup/issues/225)|
| [kutaydemir07/car-claude-3d-builds · sill_outer.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/11-outer-panels/sill_outer.part.txt#L9) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Imports with thickness or scale. Source only. [#227](https://github.com/pzfreo/partup/issues/227)|
| [Icoolhed/iphone-panel · red_line.part.txt](https://github.com/Icoolhed/iphone-panel/blob/c28f01846d044c44c7be42a75b4d63b8bd644967/stand/model/red_line.part.txt) | Unused | c28f01846d044c44c7be42a75b4d63b8bd644967 | 2026-12-28 | Unidentified | Parameters without a clear type. Source only. |
| [kutaydemir07/car-claude-3d-builds · reverse_idler.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/30-gearbox/reverse_idler.part.txt) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Parameters without a clear type. Source only. |
| [sergiudanstan/pneumatic-12-drilling · chute.part.txt](https://github.com/sergiudanstan/pneumatic-12-drilling/blob/34358dff274756034ff00c167933594a8069def5/model/chute.part.txt#L7) | Unused | 34358dff274756034ff00c167933594a8069def5 | 2026-12-28 | Unidentified | Parameters without a clear type. Refused. [#215](https://github.com/pzfreo/partup/issues/215)|
| [123avihai-collab/House-3d · in_case.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/hvac/units-3d/in_case.part.txt#L4) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Parameters without a clear type. Refused. [#215](https://github.com/pzfreo/partup/issues/215)|
| [captrambo/mjx-hypercar-printable-rc-car · fpv_pod.part.txt](https://github.com/captrambo/mjx-hypercar-printable-rc-car/blob/a749bafe09e4e6cc14a9949f551bab7533b9a511/project/fpv_pod.part.txt#L12) | Unused | a749bafe09e4e6cc14a9949f551bab7533b9a511 | 2026-12-28 | Unidentified | Parameters without a clear type. Refused. [#215](https://github.com/pzfreo/partup/issues/215)|
| [kutaydemir07/car-claude-3d-builds · actuator_pinion.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/53-heating/actuator_pinion.part.txt#L7) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Gears. Refused. [#51](https://github.com/pzfreo/partup/issues/51)|
| [socraticstatic/analog-teardowns · e_flywheel.part.txt](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/spinner/models/parts/e_flywheel.part.txt#L7) | Unused | a29a621f4312fe811a10ee62d654877bd1e1c343 | 2026-12-28 | Unidentified | Gears. Refused. [#51](https://github.com/pzfreo/partup/issues/51)|
| [gupbeheer/brick-switch-remote · gear.part.txt](https://github.com/gupbeheer/brick-switch-remote/blob/91963776ad88f342e6024d4bcef32abc7f9ff4ad/switch-drive/source/gear.part.txt#L8) | Unused | 91963776ad88f342e6024d4bcef32abc7f9ff4ad | 2026-12-28 | MIT | Gears. Refused. |
| [sergiudanstan/robotic-gripper · ring_gear.part.txt](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/model/ring_gear.part.txt#L9) | Unused | 9b884be1c850bbd46358aa21b575eabab88762df | 2026-12-28 | Unidentified | Gears. Refused. [#51](https://github.com/pzfreo/partup/issues/51)|
| [qiaob/3d-resources · sun.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/sun.part.txt#L12) | Unused | dfeb3f64b5474cdd85e5fc1255598ecbba57eb80 | 2026-12-28 | MIT | Gears. Refused. [#51](https://github.com/pzfreo/partup/issues/51)|
| [alialyami90/Pomodoro · screw.part.txt](https://github.com/alialyami90/Pomodoro/blob/e5038de896426f33d7a92225d25fad880cfde4bc/enclosure/source/screw.part.txt#L9) | Unused | e5038de896426f33d7a92225d25fad880cfde4bc | 2026-12-28 | Unidentified | Sketching on an existing face. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [letazancode/claude-3d-builds · cap.part.txt](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/bank-vault-door/source/cap.part.txt#L9) | Unused | fa2d53449a3dfe7c8356695c60f2af1f716740a7 | 2026-12-28 | MIT | Sketching on an existing face. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [az9713/claude-3d-build-poinsettias-stand · screw.part.txt](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/screw.part.txt#L11) | Unused | 0b8697801060ab3a18c6990d4eea458bb8b873db | 2026-12-28 | Unidentified | Sketching on an existing face. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [sergiudanstan/pneumatic-02-destacking · support_roller.part.txt](https://github.com/sergiudanstan/pneumatic-02-destacking/blob/f3f9104603b46b094f876801b814159f68cc3f69/model/support_roller.part.txt#L11) | Unused | f3f9104603b46b094f876801b814159f68cc3f69 | 2026-12-28 | Unidentified | Sketching on an existing face. Refused. [#218](https://github.com/pzfreo/partup/issues/218)|
| [123avihai-collab/House-3d · in_coil.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/hvac/units-3d/in_coil.part.txt#L17) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Sketching on an existing face. Refused. |
| [123avihai-collab/House-3d · drain_grate.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/design/poolcover-3d/drain_grate.part.txt#L9) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Scattered patterns. Refused. [#53](https://github.com/pzfreo/partup/issues/53)|
| [kutaydemir07/car-claude-3d-builds · ex_brick.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c/source/24-exhaust/ex_brick.part.txt#L12) | Unused | a505db62cf0fb5c7b1d8cb281a6d998dabd00e0c | 2026-12-28 | Unidentified | Scattered patterns. Source only. [#53](https://github.com/pzfreo/partup/issues/53)|
| [letazancode/claude-3d-builds · blanket.part.txt](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/boulder-climbing-rover/source/blanket.part.txt#L21) | Unused | fa2d53449a3dfe7c8356695c60f2af1f716740a7 | 2026-12-28 | MIT | Scattered patterns. Source only. |
| [askcloudarchitech/mini-rack · case_fan_plate.part.txt](https://github.com/askcloudarchitech/mini-rack/blob/b178325c5265735af9cd878230c4d959f2a00cff/design/project/case_fan_plate.part.txt#L34) | Unused | b178325c5265735af9cd878230c4d959f2a00cff | 2026-12-28 | CC-BY-SA-4.0 | Scattered patterns. Refused. [#53](https://github.com/pzfreo/partup/issues/53)|
| [jonjin/christmas-tree-2026-h2d · backdrop.part.txt](https://github.com/jonjin/christmas-tree-2026-h2d/blob/81a266cecc50bf2cb956a06935ede7cf98df114b/relief-tree/design/backdrop.part.txt#L34) | Unused | 81a266cecc50bf2cb956a06935ede7cf98df114b | 2026-12-28 | Unidentified | Scattered patterns. Refused. [#53](https://github.com/pzfreo/partup/issues/53)|
| [BadBagel47/fyriskaos · seams.part.txt](https://github.com/BadBagel47/fyriskaos/blob/b23d91dd8f547b05f35fd2cfd39bd23782bf7258/assets/cad/sport/seams.part.txt) | Unused | b23d91dd8f547b05f35fd2cfd39bd23782bf7258 | 2026-12-28 | Unidentified | Timeouts. Sibling refused after 41 s. [#49](https://github.com/pzfreo/partup/issues/49)|
| [mikebarkmin/rheinwatt · arms.part.txt](https://github.com/mikebarkmin/rheinwatt/blob/c71073db13b3ebd64c376def0cedc6234d378af6/art/riders/arms.part.txt) | Unused | c71073db13b3ebd64c376def0cedc6234d378af6 | 2026-12-28 | MIT | Timeouts. Exported after 30 s. [#53](https://github.com/pzfreo/partup/issues/53)|
| [123avihai-collab/House-3d · srv_drain_side.part.txt](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/hvac/units-3d/srv_drain_side.part.txt) | Unused | 13a70e0ba16016213d6ffe520227f8871219bc84 | 2026-12-28 | Unidentified | Timeouts. Exported after 30 s. [#53](https://github.com/pzfreo/partup/issues/53)|
| [moshrell/demo · kruemmer_eisen.part.txt](https://github.com/moshrell/demo/blob/aec263eb94925bc441357c36c7d714aef289dd47/gegenlauf/tools/motor-cad/kruemmer_eisen.part.txt#L11) | Unused | aec263eb94925bc441357c36c7d714aef289dd47 | 2026-12-28 | Unidentified | Result failed its own check. Refused. [#229](https://github.com/pzfreo/partup/issues/229)|
| [qiaob/3d-resources · egg.part.txt](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/dance-spider-robot/source/egg.part.txt#L7) | Unused | dfeb3f64b5474cdd85e5fc1255598ecbba57eb80 | 2026-12-28 | MIT | Result failed its own check. Refused. [#211](https://github.com/pzfreo/partup/issues/211)|
| [shirhatti/laundryroomreno · dumbbells.part.txt](https://github.com/shirhatti/laundryroomreno/blob/6a042ff949e388755e897c64cb2738a8315a4435/rooms/downstairs/model/dumbbells.part.txt#L41) | Unused | 6a042ff949e388755e897c64cb2738a8315a4435 | 2026-12-28 | Unidentified | Result failed its own check. Refused at tangent contact, design validity uncertain. |
| [peasepoint/rusticdriveinsign · route_shield_back.part.txt](https://github.com/peasepoint/rusticdriveinsign/blob/0b40a18c55fe66dc7ba76b2054a6072ef7f4e600/source/partdown/route_shield_back.part.txt#L15) | Unused | 0b40a18c55fe66dc7ba76b2054a6072ef7f4e600 | 2026-12-28 | Unidentified | Result failed its own check. Refused. [#228](https://github.com/pzfreo/partup/issues/228)|
| [Sidera-Labs/astragal · section.part](https://github.com/Sidera-Labs/astragal/blob/6db5a19fbece04d963db3d1e1e730a9ff175884b/design/section.part#L56) | Unused | 6db5a19fbece04d963db3d1e1e730a9ff175884b | 2026-12-28 | Unidentified | Other diagnostics. Refused. |
| [hardikk-gupta/Be-Someone-s-Santa · ornaments_gold.part.txt](https://github.com/hardikk-gupta/Be-Someone-s-Santa/blob/4e21a39edbdbe54db06b4b6057147ea48c1f7318/imported/3d-builds-design/ornaments_gold.part.txt#L12) | Unused | 4e21a39edbdbe54db06b4b6057147ea48c1f7318 | 2026-12-28 | Unidentified | Other diagnostics. Refused. [#53](https://github.com/pzfreo/partup/issues/53)|
| [abdullah-netiz/tomoshi · shard_tray.part.txt](https://github.com/abdullah-netiz/tomoshi/blob/2fb00a9d7e82e5f16dcbca71cd00aea31b21481f/hardware/case-02-compact/source/shard_tray.part.txt#L13) | Unused | 2fb00a9d7e82e5f16dcbca71cd00aea31b21481f | 2026-12-28 | Unidentified | Other diagnostics. Source only. |
| [chevimo77-maker/Yuwibox · body.part.txt](https://github.com/chevimo77-maker/Yuwibox/blob/3f24ced1f31b5fb0b5eaaabb568af50d29089029/modelo-3d/fuente/body.part.txt#L32) | Unused | 3f24ced1f31b5fb0b5eaaabb568af50d29089029 | 2026-12-28 | Unidentified | Other diagnostics. Refused. |
| [askcloudarchitech/mini-rack · side_cover_high.part.txt](https://github.com/askcloudarchitech/mini-rack/blob/b178325c5265735af9cd878230c4d959f2a00cff/design/project/side_cover_high.part.txt#L14) | Unused | b178325c5265735af9cd878230c4d959f2a00cff | 2026-12-28 | CC-BY-SA-4.0 | Other diagnostics. Refused. [#230](https://github.com/pzfreo/partup/issues/230)|
| [drishyabashyal/open-robot-designs · tub.part](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/two-wheel-bot/v1/source/tub.part#L16) | Unused | 2bd940d352dc0a442acb827d54329cc4afcdb821 | 2026-12-28 | MIT | Other diagnostics. Refused. [#231](https://github.com/pzfreo/partup/issues/231)|
| [giovo90/ramie-robotyczne · szyna_z.part.txt](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/szyna_z.part.txt#L8) | Unused | d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2 | 2026-12-28 | Unidentified | Other diagnostics. Refused. [#35](https://github.com/pzfreo/partup/issues/35)|
| [BadBagel47/fyriskaos · core.part.txt](https://github.com/BadBagel47/fyriskaos/blob/b23d91dd8f547b05f35fd2cfd39bd23782bf7258/assets/cad/sport/core.part.txt#L25) | Unused | b23d91dd8f547b05f35fd2cfd39bd23782bf7258 | 2026-12-28 | Unidentified | Imported fillet. Sibling alone refused after 42 s. [#49](https://github.com/pzfreo/partup/issues/49)|

</details>

## Off-centre face sketches

Paul supplied these four source references. Face axes are inferred from
placement and checked against holes on independent stock. No publisher STEP
comparison is claimed. The [six-face test](tests/face_frames.rs) measures the
changed volume and its centroid for each operation. It is outside Springcraft.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [neuroZ68/personal-manufacturing · pi_zero_2w.part.txt](https://github.com/neuroZ68/personal-manufacturing/blob/8bfd3f5cdb92d07ecef7c9f9dc238d8dfaf32ce7/examples/pi-wall-case/claude-3d-builds/pi_zero_2w.part.txt#L25-L28) | Unused | 8bfd3f5cdb92d07ecef7c9f9dc238d8dfaf32ce7 | 2026-12-28 | MIT | Socket at y = 16.9 and left slot at local −16.9 imply local x along −Y. |
| [123avihai-collab/House-3d · out_lid.part.txt](https://github.com/123avihai-collab/House-3d/blob/8260d2d8e3f8cc991c3155f02976343ccbadf2aa/tools/hvac/units-3d/out_lid.part.txt#L9-L14) | Unused | 8260d2d8e3f8cc991c3155f02976343ccbadf2aa | 2026-12-28 | Unidentified | Positive-y plate and underside pocket at negative local y imply a bottom y reversal. |
| [boodskap/water-can-scale · lid.part.txt](https://github.com/boodskap/water-can-scale/blob/e30d73b1bb2be15a2143f4a83efa554854ebeb06/hardware/source/lid.part.txt#L11-L18) | Unused | e30d73b1bb2be15a2143f4a83efa554854ebeb06 | 2026-12-28 | MIT | Plate begins at y = 40.6. The bottom window at local −56.6 meets it at +56.6. |
| [MoSattler/nightstand · usb.part.txt](https://github.com/MoSattler/nightstand/blob/8421ba8815c729bfd8df6a7fc68968b170dfb566/hardware/source/usb.part.txt#L9-L17) | Unused | 8421ba8815c729bfd8df6a7fc68968b170dfb566 | 2026-12-28 | Unidentified | Back mouth uses the negative of the socket’s x coordinate, consistent with local x along −X. |

## Joined sketch side selectors

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [YiannisBourkelis/autoptis · chassis.part.txt](https://github.com/YiannisBourkelis/autoptis/blob/e80df6249f36489d956e4a683973fff606d60412/hardware/case/source/chassis.part.txt#L29-L35) | Unused | e80df6249f36489d956e4a683973fff606d60412 | 2026-12-28 | MIT | v2 indexed polygon sides paired in an edge selector. |
| [matthewyongenwang-coder/fence-without-barriers · deck.part.txt](https://github.com/matthewyongenwang-coder/fence-without-barriers/blob/f144b2e71330b144dd697f866331652602d22a59/cad/source/deck.part.txt#L68-L71) | Unused | f144b2e71330b144dd697f866331652602d22a59 | 2026-12-28 | CERN-OHL-S-2.0 | v2 named top, left and right profile sides in finishing selectors. |
| [Eric-Ness/fingerboard-pool-bowl · rail.part](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/source/rail.part#L17-L23) | Unused | a6f334b390e0fb6f7af46fa6918b45239ee2be49 | 2026-12-28 | CC0-1.0 | v2 named sides of a slot profile. |

**Inferred combination supplied by Paul.** After `outline = foot + rest` and
extrusion of the sketch, `edges(body.side(rest.edge[1]), body.side(foot.top))`
should select the common edge of the surviving walls. The index belongs to
the original polygon. Resolve the named side against the surviving pieces
and require a unique shared edge. The sources establish the selector forms.
They do not settle the treatment of removed or ambiguous segments.

[PartUp #32 reproduction](https://github.com/pzfreo/partup/issues/32#issuecomment-8145649868)
uses a 20 × 8 foot joined to a 6 mm wide upright and extruded 5 mm.
The shared edge is (3,4,0) to (3,4,5). Both v2 and v3 on 0.2.15 reject
the named fillet with `expected original extruded profile`. The v2 chamfer
also fails. A positional fillet control gives 1040 + 5(1 − π/4) mm³.
This control is outside Springcraft. No scored translator change.

## Solid offset and height-grid slab follow-up

Reviewed 2026-12-28 UTC after the 0.2.19 full run. Source text only.
These observations leave 149 offset and 121 slab IDs without a faithful
mapping. Neither operation is established as a documented language limit.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Road bike chain](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/road_bike/chain.part.txt#L9-L14) | Unused | 62d09c9bff75b998d3843e5ee1f7ffa221ddf716 | 2026-12-28 | MIT | v2 subtracts two opposite signed offsets of the same polygon inside a YZ sketch. The separate extrusion sets axial thickness. This gives no rule for rounding a solid's end edges. |
| [Drill jig](https://github.com/chriszero/nolu-configurator/blob/ca2a24e35501da97fbbf69995485b1e73bcff4e8/cad/drill_jig.part.txt#L7-L33) | Unused | ca2a24e35501da97fbbf69995485b1e73bcff4e8 | 2026-12-28 | MIT | v3 combines a sketch element with its reflection across x. Offset appears in commentary about spacing. No solid offset or solid mirror follows from this sketch. |
| [Phone stand](https://github.com/Icoolhed/iphone-panel/blob/857d85cffcd065588cbfae60ce3ada7f2ae3dd61/stand/model/stand.part.txt#L15-L90) | Unused | 857d85cffcd065588cbfae60ce3ada7f2ae3dd61 | 2026-12-28 | None identified | v3 declares slab as a scalar parameter used for extrusion and cut depth. No independent grid of heights or knots. |
| [Stand plate](https://github.com/Icoolhed/iphone-panel/blob/857d85cffcd065588cbfae60ce3ada7f2ae3dd61/stand/model/plate.part.txt#L16) | Unused | 857d85cffcd065588cbfae60ce3ada7f2ae3dd61 | 2026-12-28 | None identified | v3 uses a qualified slab value in arithmetic for the extrusion distance. No height field. |
| [Nose cap](https://github.com/m-oonlight/STILT/blob/300ce7df392072a93de481cb5cb7c56e8b10cb0b/project/nose_cap.part.txt#L13) | Unused | 300ce7df392072a93de481cb5cb7c56e8b10cb0b | 2026-12-28 | None identified | The slab mention is a comment. It supplies no callable form. |

The [publisher's adapter](https://github.com/theironchef/cads-last-stand/blob/a6098e6a88d04407b560bc5e55d6777b6ecaa108/adapters/threedbuilds.py)
(Apache-2.0, 2026-12-28) has the same Git blob
`aab1450e82c173e1b57da3529dfa7a6a8419da60` as the revision cited in
the operation table. Keep the earlier citations and reopen on new evidence.

Separately, the [analytic face controls](tests/face_frames.rs) passed all
36 combinations on PartUp 0.2.19 with Quiddity 0.7.3. This includes the
12 previously mirrored placements. This implementation check supplies
neither language evidence nor Springcraft points.

## Simultaneous per-edge fillet radii

Reviewed public Partdown 3 designs on 2026-12-28 UTC. The four files below
mention radii in comments. Each observed fillet call supplies one scalar
radius. A selector can cover several edges, but the calls do not assign
distinct radii to individual edges in one operation. Separate calls can
change the topology seen by later selections. The 41 `fillet_radii` cases
remain blocked for lack of evidence. This is no documented prohibition.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Front knuckle](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/40-front-suspension/front_knuckle.part.txt#L33-L35) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | Two successive edge selections, each with its own scalar fillet call. |
| [Trailing arm](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/41-rear-suspension/trailing_arm.part.txt#L37-L49) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | Three successive rounds followed later by two more. Each call has one radius. |
| [Cylinder head](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/21-cylinder-head/head.part.txt#L22-L24) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | Two side selectors in separate calls with run_on disabled. This option does not demonstrate a radius list. |
| [Powertrain head](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/head.part.txt#L22-L24) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | Byte-identical to the cylinder head above. Counted as one observation across both paths. |

## Spline stations and sweep bends

Reviewed 2026-12-28 UTC. The [T-318C-2 assembly](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/ソース/t318c2.asm.txt#L9-L19)
by sin1’s studio ([CC BY 4.0](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/LICENSE)) fixes both leads to the frame.
The [published STEP](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/STEP/t318c2.step) at the same revision has SHA-256
`bb8104756879cd9324482fea74b41e6786f46ad7b1f11adea6db4a9b9e13b03c`.
The source filenames, end centres and 0.7 mm diameters identify the two
parts. Only measurements are recorded here.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Red lead](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/ソース/fan_wire_r.part.txt#L7) | [Assembly](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/STEP/t318c2.step) | 0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1 | 2026-12-28 | CC BY 4.0 | v2 tube along a five-point spline. Longitudinal STEP curves #9557, #9563, #9571. All five stations agree. |
| [Black lead](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/ソース/fan_wire_k.part.txt#L7) | [Assembly](https://github.com/sin1n24/electronic-parts-3d/blob/0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1/STEP/t318c2.step) | 0fee7c164ecd31a71e9be9abd49c2e4e4d85cea1 | 2026-12-28 | CC BY 4.0 | v2 tube along a five-point spline. Longitudinal STEP curves #9872, #9878, #9886. All five stations agree. |
| [Boiler pipes](https://github.com/jscott3201/kelva-bms/blob/7e996fbf1d4f815feb42efe3a4c5a8b6c3e9d5ba/web/part-kit/water/parts/boiler_pipes.part.txt#L7-L17) | Unused | 7e996fbf1d4f815feb42efe3a4c5a8b6c3e9d5ba | 2026-12-28 | MIT or Apache-2.0 | 4 v2 sweeps use point lists with a single zero bend. No per-corner radius list. |
| [Tower pipe](https://github.com/jscott3201/kelva-bms/blob/7e996fbf1d4f815feb42efe3a4c5a8b6c3e9d5ba/web/part-kit/cooling/parts/tower_water_pipe.part.txt#L7-L13) | Unused | 7e996fbf1d4f815feb42efe3a4c5a8b6c3e9d5ba | 2026-12-28 | MIT or Apache-2.0 | 3 v2 sweeps use point lists with a single zero bend. No per-corner radius list. |
| [Pressure tubes](https://github.com/jscott3201/kelva-bms/blob/7e996fbf1d4f815feb42efe3a4c5a8b6c3e9d5ba/web/part-kit/water/parts/water_pressure_tubes.part.txt#L7-L9) | Unused | 7e996fbf1d4f815feb42efe3a4c5a8b6c3e9d5ba | 2026-12-28 | MIT or Apache-2.0 | 2 v2 sweeps use point lists with a single zero bend. No per-corner radius list. |

Each lead has three degree-seven longitudinal curves with 29 poles.
The knot multiplicities (8, 7, 7, 7, 8) place the span endpoints at
zero-based pole indices 0, 7, 14, 21 and 28. At each index, averaging the
three positions recovers the corresponding source point within 6 × 10⁻¹⁵ mm.
Each position is 0.35 mm from that source point within 2 × 10⁻¹⁵ mm.
The interior points therefore act as interpolation sites in these examples.
The STEP degree describes the exported boundaries. Neither the degree of
the underlying spine nor a general knot rule follows from these observations.

The [35 cubic paths and 19 unequal-bend requests](evidence/discovery/dec26/sweeps/README.md)
still need faithful inputs. Treating controls as interpolation sites or
sampling each bend into a polyline would change the requested geometry.

## Mirrored feature groups and a retained original

Reviewed 2026-12-28 UTC. The Dragon guard provides a way to distinguish
a copied group from an in-place reflection. The source defines one duct
with a 94 mm bore and a 1.5 mm wall. Its first mirror uses XZ. The second
uses YZ and includes the first mirror among the selected features.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Guard, lines 12–53](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/partdown/guard.part.txt#L12-L53) and [mirrors](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/partdown/guard.part.txt#L150-L152) | [Guard frame](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/prints/guard.step) | dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d | 2026-12-28 | MIT | Partdown 3 groups named features including earlier reflected features. All four bores remain in one solid. The reference to shear on line 70 concerns mechanical failure. |
| [Base plate](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/partdown/base_plate.part.txt#L12-L14) | [Guard frame](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/prints/guard.step) | dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d | 2026-12-28 | MIT | The guard reads motor offsets of 54 and 72 mm from this part. Only those parameters were checked against the guard. |
| [Plug](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_l/partdown/plug.part.txt#L7-L12) | Unused | dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d | 2026-12-28 | MIT | A scalar multiplies rectangle dimensions and extrusion height before construction. No existing solid receives an affine transform. |
| [Lower leg](https://github.com/Patrick948-stack/telescoping-design-pull-up-bar--dips/blob/3a8cd66e31a92719dc489b5a296a8afc74976e39/history/version-3-strength-first/source/leg_lower.part.txt#L19) | Unused | 3a8cd66e31a92719dc489b5a296a8afc74976e39 | 2026-12-28 | None identified for this path | Shear describes the load on screws in a comment. No matrix operation is shown. |

The publisher's guard STEP has SHA-256
`3e1675fd0808255e2cf2c1e6c8ff2238498537a290c0f03aa7617f54b90aa50f`.
It contains one manifold solid. Following the four advanced faces
#30734, #32094, #36010 and #37334 to cylindrical surfaces #6604, #7072,
#7923 and #8306 gives radius 47 mm and vertical axes at (54, −72),
(−54, −72), (54, 72) and (−54, 72) mm respectively. Each axis also
has a 48.5 mm radius surface. The original and both reflected groups
therefore coexist at the expected locations and wall thickness.

This observation establishes retention for this feature sequence only.
The [transform inputs](evidence/discovery/syntax-audit/paths-and-matrices.md#matrices-on-existing-solids)
need an independent transformed operand. Neither a standalone reflected
body nor a general linear map is demonstrated. Five mirror cases and
30 affine cases remain blocked by missing public evidence.

## Whole solids and selected faces

On 2026-12-28 UTC a GitHub code search for Partdown in public designs
covered offset and join, slab and knots, skin and side, thickening,
fillet radii and run_on, chamfer distances, sewing and sweep controls.
The discovery sample included neighbouring files in selected trees.
After deduplication by Git blob, 1,300 v2 and 969 v3 files passed the
version screen. A word followed by an opening parenthesis outside quoted
strings and line comments gave 333 offset, 273 slab, 269 chamfer, 264
fillet, 12 skin and seven sew candidates. These are search leads only.
The sample is incomplete and overlaps earlier searches. Only the pinned
observations below support the conclusions. No STEP inference was needed.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Jump ship bow](https://github.com/makesgamessteve-hash/fukuruma/blob/6cf0c2ec1e69ed5b12c3cc88ac01a1782bb7e509/tools/models/jump_ship/bow.part.txt#L31-L41) | Unused | 6cf0c2ec1e69ed5b12c3cc88ac01a1782bb7e509 | 2026-12-28 | Steve, [CC BY 4.0 for art](https://github.com/makesgamessteve-hash/fukuruma/blob/6cf0c2ec1e69ed5b12c3cc88ac01a1782bb7e509/LICENSE-ASSETS.md) | Six v2 offsets name individual wedge sides and a limiting sketch with `within`. Three also supply `down`. No complete solid operand or rolling join is shown. |
| [Car seat](https://github.com/Mineru98/virtual-new-years/blob/11a25882f6764981d06813f6714b306a842161f6/assets-src/3d-builds/car/seat.part.txt#L8-L10) | Unused | 11a25882f6764981d06813f6714b306a842161f6 | 2026-12-28 | None identified | Two v3 slabs inside sculpt have scalar depths. The turned backrest also has blend and round dimensions. No height coefficients, knots or independent floor appear. |
| [Balloon panel](https://github.com/Mineru98/virtual-new-years/blob/11a25882f6764981d06813f6714b306a842161f6/assets-src/3d-builds/balloon/gore.part.txt#L8-L9) | Unused | 11a25882f6764981d06813f6714b306a842161f6 | 2026-12-28 | None identified | A v3 skin names a grid of seam points, thickness and an inside side. The input gives no face on existing stock. The surface law and wall geometry remain unverified. |
| [Capsule panel](https://github.com/lvjp/3d-prints/blob/9c8448045fbb150b336e3ab24a8428342302f965/capsule-holder/source/panneau.part.txt#L129-L132) and [size](https://github.com/lvjp/3d-prints/blob/9c8448045fbb150b336e3ab24a8428342302f965/capsule-holder/source/panneau.part.txt#L36) | Unused | 9c8448045fbb150b336e3ab24a8428342302f965 | 2026-12-28 | None identified | One v3 fillet adds three proximity selections, supplies one length and sets `run_on` false. No radius assignment per selection. |
| [Round insert](https://github.com/SaieshwarTech/eeg-speech-headband/blob/3b051702e88e1613014937df90c16f68327d72cc/hardware/cad/round_insert.part#L7-L11) | Unused | 3b051702e88e1613014937df90c16f68327d72cc | 2026-12-28 | MIT | The inner comma separates inputs to a minimum. The v3 fillet receives one computed radius. |
| [Display frame](https://github.com/mithro/esp32-to-lcd/blob/452694e125676c72edb9eaf8a12220299e12e379/frame/source/front.part.txt#L59-L64) | Unused | 452694e125676c72edb9eaf8a12220299e12e379 | 2026-12-28 | Apache-2.0 | A v3 chamfer uses the difference of two dimensions plus clearance, divided by two. Each selected screw seat receives the same size. |

### Which inputs would benefit

At ledger ec04bb078 the current writer can express the **initial stock**
for 389 distinct blocked feature IDs. The audit checks the command register
on each generated file including siblings. It does not build the stock,
translate the missing edit or invoke the judge.

* [Solid growth](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#offset) has the largest reach. 129 IDs
  need one operation and 20 need two successive operations, 169 calls in
  all. All distances are positive. There are no face selectors. Even a
  simultaneous shift of all six planes of a box leaves sharp intersections.
  The required dilation has cylindrical edges and spherical corners.
* Of 36 [face layers](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#thicken), 19 outward and 14 inward
  requests name one face. Two outward and one inward name two faces.
  A public example returning only the swept layer of a selected face
  would therefore address the input form of 33 IDs before considering joins.
* All 41 per-edge fillets (two to nine points) and 25 per-edge chamfers
  (three points) specify unequal values within each call. Five of each
  require refusal. None reduces to the single-radius case. One fillet
  occurs in a chain and would be missed by reading only the feature field.
* The other 138 IDs need G2 (28), conic (27), a face pair (24), setback
  (20), setback with G2 (20), variable radius (14) or face motion (5).
  These counts are disjoint. The [121 slab cases](evidence/discovery/dec26/slabs/README.md)
  need new stock syntax and are outside the 389.

Reproduce the input check from the repository root with the 3.1.1
checkout. This reads the current ledger so counts can change after gains.

```sh
python3 - <<'PY' | cargo run --release --locked --features adapter-v2 --example feature_inputs
import csv
with open('results/provisional.csv') as ledger:
    for row in csv.DictReader(ledger):
        op = row['blocked']
        if op.startswith('fillet_') or op in ('offset', 'thicken', 'chamfer_distances', 'move_faces'):
            print(row['id'], op)
PY
```

All five reviewed operations remain B. Reopen on a public whole-solid
offset with rounded joins, a coefficient slab with a separate floor, a
selected-face layer without its stock, or one finish accepting a length
per selection. The counts measure opportunity only.

## Cam offsets and bicubic grids

GitHub search on 2026-12-28 UTC included `filename:part.txt` and
`extension:part`, with second pages for offset, skin, slab, shell and sew.
Other terms included envelope, grow, dilate, Minkowski, heightmap, terrain,
knots, Bézier (ASCII), bicubic, Bernstein, freeform and control points.
This is a sample. Search results changed during pagination. The focused
screen of 462 distinct Git blobs (215 v2 and 247 v3) included 203 absent
from the preceding 2,269-file screen. It yielded 380 offset, 177 slab,
63 skin and six sew call candidates after excluding strings and comments.

### Offset operands

Of the 380 offsets, 352 occurred within sketch braces. Of the remaining
28, six named wedge sides in the [jump ship bow](#whole-solids-and-selected-faces).
The other 22 take profile expressions, including nested offsets. Nesting
two profile offsets does not establish successive growth of a solid.
The cam pair below checks the effect of a signed offset inside a sketch
attached to **an existing solid face**, where context is easy to misread.

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [boriskozak · blush.part.txt](https://github.com/boriskozak/catnapster/blob/32bac18a8776cd457a771552d98be048abc8db43/design/blush.part.txt#L8-L9) | Unused | 32bac18a8776cd457a771552d98be048abc8db43 | 2026-12-28 | None identified for this path | 4 outside sketch braces. Polygon inputs. |
| [boriskozak · head.part.txt](https://github.com/boriskozak/catnapster/blob/32bac18a8776cd457a771552d98be048abc8db43/design/head.part.txt#L41-L42) | Unused | 32bac18a8776cd457a771552d98be048abc8db43 | 2026-12-28 | None identified for this path | 4 outside sketch braces. Polygon inputs. |
| [fl0wb0b · halter.part.txt](https://github.com/fl0wb0b/stl-sammlung/blob/bf0957722311f39aa012db6ef499c05d43b260c6/cerbo-gx-wandhalter/quellen/halter.part.txt#L33) | Unused | bf0957722311f39aa012db6ef499c05d43b260c6 | 2026-12-28 | None identified for this path | 1 outside sketch braces. Polygon input. |
| [kutaydemir07 · bell.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/bell.part.txt#L11) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified for this path | 1 outside sketch braces. Slot input. |
| [kutaydemir07 · case.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/case.part.txt#L12) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified for this path | 1 outside sketch braces. Slot input. |
| [kutaydemir07 · gasket_front.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/gasket_front.part.txt#L9) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified for this path | 1 outside sketch braces. Slot input. |
| [kutaydemir07 · gasket_rear.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/gasket_rear.part.txt#L9) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified for this path | 1 outside sketch braces. Slot input. |
| [kutaydemir07 · rear_cover.part.txt](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/rear_cover.part.txt#L11) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified for this path | 1 outside sketch braces. Slot input. |
| [rjbarbour · case_left.part.txt](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/case_left.part.txt#L40-L42) | Unused | 49d116f6f936ff28f05a27ac6d7e150a6590200d | 2026-12-28 | None identified for this path | 4 outside sketch braces. Nested offsets on circular profile combinations. |
| [rjbarbour · case_right.part.txt](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/case_right.part.txt#L40-L42) | Unused | 49d116f6f936ff28f05a27ac6d7e150a6590200d | 2026-12-28 | None identified for this path | 4 outside sketch braces. Nested offsets on circular profile combinations. |
| [Calculator web](https://github.com/airpocket-soundman/cipherflute-hand-calculator/blob/c9e4c184c16cb0878f003c752182fda5b60cb929/design/partdown/web.part.txt#L7-L35) | [Web](https://github.com/airpocket-soundman/cipherflute-hand-calculator/blob/c9e4c184c16cb0878f003c752182fda5b60cb929/print/step/web.step) | c9e4c184c16cb0878f003c752182fda5b60cb929 | 2026-12-28 | MIT | V3 signed spline offsets in two cam sketches. Separate cut depths and mirrors. No dilation of the plate. |
| [Headrest](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/51-seats/headrest.part.txt#L4-L20) | [Seats and belts](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/step/51-seats-and-belts.step) | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | V3 sew takes closed rows of points. The bicubic support interpolates this grid. No independent floor or user-specified knots. |
| [Seat back frame](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/51-seats/seat_back_frame.part.txt#L3-L5) | [Seats and belts](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/step/51-seats-and-belts.step) | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | Only the pivot and slope defaults referenced by the headrest were checked. |

In web shell #32996, the planes perpendicular to X are at ±4, ±3.1 and
±0.9 mm. The plate is 8 mm thick. The recess depths measured from each
side are 0.9 and 3.1 mm. At the first path station (Y,Z) = (0,17) mm,
16 seam vertices on the two sides have in-plane distances 2.25 mm
at |X| = 0.9 and 3.1, and 3.1 mm at |X| = 3.1 and 4. This separates both
widths from the depths even though one width and one depth share a number.
The [149 offsets](#which-inputs-would-benefit) still need whole-solid growth.

### Grid points versus coefficients

Headrest product #104734 leads through representation #104746 to solid
#105264 and face #105219 on support #104897. Its 13×11 control net
has 11×9 distinct knot pairs. Evaluate the tensor product at those
pairs, subtract the published pivot and undo the 18° frame rotation.
All 99 entries including the seam match the supplied stations within
7×10⁻¹³ mm. This checks the support, including regions later trimmed.
The second pole row begins at X ≈ 256.499 mm while the second station
is at 260 mm. Treating supplied heights as interpolation data would
change the [87 positive noninterpolating cases](evidence/discovery/dec26/slabs/README.md).
The example establishes no general prohibition on other grid forms.

A narrower target follows from grouping [archived operands](evidence/discovery/dec26/slabs/sites.csv)
by ID. **59 IDs use only 4×4 grids**, including 30 positive noninterpolating
cases, 20 tilted planes, eight bilinear tops and one invalid corner.
Four cubic coefficients per axis leave only the four repeated zeros and
four repeated ones. The basis is then exactly the cubic Bernstein basis.
A direct Bézier block accepting the original coefficients, rectangular
domain and separate floor could cover this input form without interior
knot syntax. The invalid corner still needs a real constructor refusal.
The remaining 62 IDs have interior knots. No such block was established.
Both operations remain B with no scoring changes.

To reproduce, download the five linked files for the two pairs under their
published basenames into one directory. Run
`python3 evidence/discovery/offset_and_grid.py DIRECTORY` with NumPy and
SciPy (1.8 or newer for the design matrix). The checker pins all five
SHA-256 digests. No publisher files are redistributed.

## Variable fillets on crossed cylinders

Reviewed 2026-12-28 UTC. The 772 unsupported ledger entries include 762
with a named translation blocker and ten with prior compiler reports.
A GitHub search across these groups screened 393 distinct public design
blobs (171 v2, 222 v3) for constructors, surface grids, offsets, finishes,
sweeps, cutting tools, face changes, transforms, sewing and profile forms.
This sample overlaps earlier screens. The actionable translation uses the
[public v2 adapter](#partdown-2-adapter-evidence), specifically its
[ordered two-station fillet](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L481-L486).
Its use on combined stock and the radius law remain inferred.

The [eight input chains](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crossed.rs#L375-L427)
supply an interior edge pick, the starting endpoint and two radii.
The opposite endpoint follows from the stock alone. In coordinates
relative to the axes' intersection, the two cylinders satisfy
X² + Y² = X² + Z² = r². The covering blocks leave the branch
Y < 0, Z > 0. It runs from (−r,0,0) to (r,0,0) unless the end plane
X = 0 clips it at (0,−r,r). The translator checks the clipping bounds,
cover orientation, cylinder dimensions, pick and endpoint before emitting
one edit. It preserves the original pick and radius order. The other
endpoint does not depend on where along the edge the pick happens to lie.

The worker and offline exporter agree on all eight bundles. With sibling
names normalised, the stock matches the saved 0.2.19 inputs. The public
command check covers 80 files including the base and edit siblings.
Direct builds on PartUp 0.2.19 each wrote a single solid with one additional
round face. These are compiler observations only. The ledger is unchanged.

Reproduce without invoking the judge in a fresh directory under target.

~~~sh
work=$(mktemp -d target/crossed.XXXXXX)
grep '^fillet-variable-dies-out-where-its-faces-touch-' results/provisional.csv | cut -d, -f1 > "$work/ids"
cargo run --release --locked --features adapter-v2 -- export "$work/ids" "$work/out"
python3 results/public_syntax.py check "$work/out/cases"
for file in "$work"/out/cases/*/step-01.part
do
  "$PARTUP" build "$file" -o "${file%.part}.step"
done
~~~

On a closed circle no opposite endpoint exists. Six requests require
refusal of unequal end radii. [PartUp #259](https://github.com/pzfreo/partup/issues/259)
records the constant and piecewise controls. A pair of distinct points on
a circle introduces a different law, so the translator still declines
those six requests.

### Indexed finish sizes

| Partdown | Published STEP | Commit | Access date | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Enclosure](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/gehaeuse.part.txt#L9-L56) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | V2 lines 45 and 56 index the size list by the style parameter. The result is one length for the selected edges. |
| [Bonnet](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/13-bonnet-and-boot-lid/bonnet_skin.part.txt#L10) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | V3 import takes a surface file, thickness and side. It does not select faces on the current solid. |
| [Boot lid](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/13-bonnet-and-boot-lid/boot_lid_skin.part.txt#L10) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | Same surface import form. Extracting a replacement surface from the supplied solid would bypass the requested operation. |

[PartUp #260](https://github.com/pzfreo/partup/issues/260) reproduces the inline
index parsing failure. For each operation at both style settings a local
binding produced a byte-identical STEP to the literal control. This
offers no per-edge assignment for the 41 fillets or 25 chamfers.

## Recent GitHub design search

On 2026-12-28 UTC, searched public GitHub repository READMEs by push date
and commit messages by committer date from 2026-12-26. Queries used
`"partdown"`, `"3d builds"` and `"part.txt" "cad"`. Examined selected
default-branch trees for `.part` and `.part.txt` designs under the evidence
policy. Recent activity dates a repository, not each design in it.

The scan identified 1,223 distinct v2/v3 source blobs across 36 repositories.
Compared by Git blob ID with six earlier scans (2,605 distinct blobs), 1,144
were additional (187 v2, 957 v3). Compared call names and argument shapes,
then checked promising differences in context. This is a search sample.
It cannot rule out other forms elsewhere or detect every expression using
familiar calls. No new faithful whole-solid offset or height-grid slab emerged.

| Public v3 design | STEP | Revision | Access UTC | Licence | Scope of evidence |
| --- | --- | --- | --- | --- | --- |
| [Monitor](https://github.com/sutharhitesh665/one-board-desk/blob/9b748d58666714d9f2a0eec4e2622418f8746718/3d/source/monitor.part.txt#L44-L47) | Unused | 9b748d58666714d9f2a0eec4e2622418f8746718 | 2026-12-28 | CC BY 4.0 | Indexing the depth list selects one scalar for the cut. |
| [Insert](https://github.com/Macelskie/makpac-organizer/blob/3d939e6aae64adeca048510e9b410f062fdbac70/makpac-organizer/assets/3d_builds/basis/einsatz.part.txt#L66-L68) | Unused | 3d939e6aae64adeca048510e9b410f062fdbac70 | 2026-12-28 | MIT | One imported tool with outside selection. No simultaneous subtraction. |
| [Hull](https://github.com/Mineru98/virtual-new-years-family/blob/2fa3c7ea71d6253c4eea3f9c338fbf63dfa017a1/assets-src/3d-builds/boat/project/hull_up.part.txt#L30-L32) | Unused | 2fa3c7ea71d6253c4eea3f9c338fbf63dfa017a1 | 2026-12-28 | None identified | A sewn point grid supplies a cutter. No bicubic height coefficients, flat floor or loose-face tolerance. |
| [Cushions](https://github.com/Mineru98/virtual-new-years-family/blob/2fa3c7ea71d6253c4eea3f9c338fbf63dfa017a1/assets-src/3d-builds/swing/project/cushions.part.txt#L10) | Unused | 2fa3c7ea71d6253c4eea3f9c338fbf63dfa017a1 | 2026-12-28 | None identified | Local pillow formula based on a rectangle. |
| [Swing wire](https://github.com/Mineru98/virtual-new-years-family/blob/2fa3c7ea71d6253c4eea3f9c338fbf63dfa017a1/assets-src/3d-builds/swing/project/wire.part.txt#L10) | Unused | 2fa3c7ea71d6253c4eea3f9c338fbf63dfa017a1 | 2026-12-28 | None identified | Named turns with one zero bend. No unequal bend sizes. |
| [Cartridge](https://github.com/bmelton/chambermaid/blob/e39c88f622dffb1d40f6a6f43618b862eeda13cba2005e7ceeaaa865d3abb78a/cad/cartridge.part.txt#L31-L35) | Unused | e39c88f622dffb1d40f6a6f43618b862eeda13cba2005e7ceeaaa865d3abb78a | 2026-12-28 | MIT | Local block formula based on a rectangle. No solid box primitive. |
| [Riser](https://github.com/bmelton/chambermaid/blob/e39c88f622dffb1d40f6a6f43618b862eeda13cba2005e7ceeaaa865d3abb78a/cad/riser.part.txt#L103-L106) | Unused | e39c88f622dffb1d40f6a6f43618b862eeda13cba2005e7ceeaaa865d3abb78a | 2026-12-28 | MIT | Local patch formula based on a polygon. No surface constructor. |

## Wire centreline and cap measurements

Using the two [fan leads and assembly](#spline-stations-and-sweep-bends)
above, [wire.py](evidence/discovery/dec26/sweeps/wire.py) checks the three
publisher file hashes. Run with the directory containing the original
filenames and optionally a second directory with PartUp builds named
`fan_wire_r.step` and `fan_wire_k.step`. Requires NumPy and SciPy.

Averaging three unit-weight longitudinal rows gives 29 centre poles per
lead. Elevating each chord-spaced natural cubic span to degree seven
matches all poles within 1.3 × 10⁻¹³ mm. The same comparison with
not-a-knot ends misses by up to 0.0202 mm. The STEP breaks agree with
cumulative arc length fractions. Both published cap axes agree with the
natural cubic tangents within 10⁻¹² per component. This infers a rule for
these examples only.

PartUp 0.2.19 places the cap origins correctly but differs by 0.4160°
and 0.1489° on red, 0.4236° and 0.1529° on black. See
[PartUp #261](https://github.com/pzfreo/partup/issues/261) for a separate
minimal control. A natural cubic has zero end curvature. All 35 requested
[cubic paths](evidence/discovery/dec26/sweeps/hose.mjs) have nonzero
initial curvature, so this finding supplies no equivalent translation.

## Part files and simultaneous edits

Reviewed 2026-12-28 UTC. GitHub code search paired Partdown with fillet,
chamfer, shell, sweep, mirror, scale, cut, surface, skin, sew, thicken and
offset under `extension:part`. Screened 362 distinct source blobs from
11 selected public design trees, including sibling designs. Compared with
the 3,749 distinct blobs in the [previous scans](#recent-github-design-search),
259 were additional (88 v2 and 171 v3). This sample includes 51 fillet
calls and 79 chamfer calls. None demonstrated simultaneous independent
sizes. Follow-up searches in `.part.txt` included cuts with lists,
distance fields, blends, tools and imports. No independent solid list
was established. The examples below illustrate the differences.

| Design | STEP | Commit | Access UTC | Licence | Evidence and limits |
| --- | --- | --- | --- | --- | --- |
| [Round insert](https://github.com/SaieshwarTech/eeg-speech-headband/blob/3b051702e88e1613014937df90c16f68327d72cc/hardware/cad/round_insert.part#L11) | Unused | 3b051702e88e1613014937df90c16f68327d72cc | 2026-12-28 | MIT | v3 takes a minimum and multiplies it by a scalar. One radius. |
| [Rail tile](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/source/rail_tile.part#L43-L53) | [Tile](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/step/rail-tile.step) | a6f334b390e0fb6f7af46fa6918b45239ee2be49 | 2026-12-28 | CC0-1.0 | v2 applies three scalar chamfers at separate stages. |
| [Quarter](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/source/quarter.part#L12) | [Tile](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/step/rail-tile.step) | a6f334b390e0fb6f7af46fa6918b45239ee2be49 | 2026-12-28 | CC0-1.0 | Tile uses the default 4 mm floor. |
| [Back cover](https://github.com/shlayb/Mini-dog-robot/blob/77061c811e230e0d46f8b751c0bd55d42f2d9e02/cad/sumber/tutup.part#L9-L29) | [Robot](https://github.com/shlayb/Mini-dog-robot/blob/77061c811e230e0d46f8b751c0bd55d42f2d9e02/cad/robodog.step) | 77061c811e230e0d46f8b751c0bd55d42f2d9e02 | 2026-12-28 | None identified | v3 shell opens the bottom and overrides roof thickness. Side walls remain. |
| [Body dimensions](https://github.com/shlayb/Mini-dog-robot/blob/77061c811e230e0d46f8b751c0bd55d42f2d9e02/cad/sumber/badan.part#L10-L25) | [Robot](https://github.com/shlayb/Mini-dog-robot/blob/77061c811e230e0d46f8b751c0bd55d42f2d9e02/cad/robodog.step) | 77061c811e230e0d46f8b751c0bd55d42f2d9e02 | 2026-12-28 | None identified | Only the cover's 66 × 100 mm plan and 20.6 mm starting height checked. |
| [Arms](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/riders/arms.part.txt#L19-L22) | Unused | 62d09c9bff75b998d3843e5ee1f7ffa221ddf716 | 2026-12-28 | MIT | v2 cut takes blended sculpting slabs. Neither a batch of existing cylinder solids nor a slab height grid. |
| [Left body](https://github.com/boriskozak/catnapster/blob/32bac18a8776cd457a771552d98be048abc8db43/design/body_left.part.txt#L29) | Unused | 32bac18a8776cd457a771552d98be048abc8db43 | 2026-12-28 | None identified | v3 cut uses an inside-distance condition and coordinate constraints. No outward dilation or list of independent tools. |

The rail tile STEP (SHA-256
`c7c8aaf798536355c86aa348402cead8eec054f565206dd5ea51d8036712f3d4`)
has one solid. At the right shoe centred at x = 60 the top lies at
z = 4 + 5 = 9 mm. The trim vertices of face #4159 span y = 7.5 to 9
and z = 7.5 to 9. Face #4054 spans y = 4.2 to 4.7 and z = 8.5 to 9.
These give the separate 1.5 and 0.5 mm setbacks. The pocket is cut
between the two finishes.

The robot STEP (SHA-256
`3172cf4de6e644444808d63a2c975c870cca5db0cf4c6493e66d45d823f50d2a`)
identifies the cover as product #22694. In shell #26833, faces #26161
and #26650 at z = 34 and 31 give a 3 mm roof. The top agrees with
20.6 + 13.4. Faces #25774 and #25396 at x = 33 and 30.6 retain a
2.4 mm wall. Returning that shell would leave extra material in a
request for the roof layer alone.

For the five reflections the [placed import](#axis-scaling-and-remaining-operations)
has positive determinant for positive scales. In a direct 0.2.19 control
with a 2 × 4 × 6 mm box, origin (1,1,1), Z along +Z and X along −Y,
scale [1,1,1] succeeded. Changing only the first factor to −1 gave
`import scale factors must be positive finite numbers`. This probes
the pinned implementation only. No public signed scale is inferred.

## Crossed fillet contact check

After the [eight direct builds](#variable-fillets-on-crossed-cylinders),
run `python3 evidence/discovery/dec26/crossed.py "$work/out/cases"` with
NumPy and SciPy. The checker uses the frozen input radii and starting
point independently of the translated program. It reads the two boundary
curves of the exported round surface without running Springcraft.

In the coordinates of the [crossed edge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crossed.rs#L355-L381),
measure angles from the left tangent. A contact has y = −5 sin θ
and z = (5 + r) sin θ. Recover r from their ratio. The second contact
exchanges and negates these coordinates. The normal plane through the
original edge station φ contains the ball centre. Taking the dot product
with the edge tangent gives
2 cos φ sin θ − sin φ cos θ = 5 sin φ cos φ / (5 + r).
Solve for φ before integrating the edge speed to obtain the fraction of
arc length. Using θ directly would attach the radius to the wrong point.

All eight 0.2.19 STEP exports reproduced byte for byte. At 99 interior
parameters on each of two boundaries per export, the largest cylinder
residual was 4.80 × 10⁻⁹ mm or less. The recovered radius differed from
the specified linear law by at most 6.04 × 10⁻⁹ mm. Endpoint positions
were checked separately. This samples the supporting surface boundaries.
It does not verify the trims, intervening surface, volume or judge verdict.

## Section sweeps and loose faces

Reviewed 2026-12-28 UTC. Ran 25 public GitHub code searches using
`partdown filename:part.txt -user:pzfreo` with sweep and tube paths,
twist, STEP sewing, imports, stitching, primitive names, blend and
junction terms, hyperbolas and elliptical arcs. Screened additional
default-branch designs from seven selected repositories including
siblings. Deduplication by Git blob ID against the preceding 4,008
sources left 582 additional texts (468 v2, 114 v3). This is a sample.
The extra texts contain 152 tube calls, 41 fillets and 18 chamfers.
All 59 finishes have one size argument classified as a scalar expression.
The examples below include earlier hits revisited in context.

| Design | Published STEP | Revision | Access UTC | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Coaster rails](https://github.com/FELIS11011/plush-coaster-stand/blob/66441f36c3a99ee80800ad6fbdebed7d642a0ebd/design/track_1_turq.part.txt#L8-L13) | Unused | 66441f36c3a99ee80800ad6fbdebed7d642a0ebd | 2026-12-28 | MIT | Three v2 sweeps use polygon sections along spatial splines. No control knots or twist parameter shown. |
| [Top guard](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/partdown/top_guard.part.txt#L9-L52) | [STEP](https://github.com/sujaychandrakoyyalamudi/Dragon/blob/dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d/hardware/cad/dragon_s/prints/top_guard.step) | dedf7722e1d617f3dd72aa731d2fa3fbfdafbf7d | 2026-12-28 | MIT | Four v3 section sweeps use plotted stations and zero bend. Checked one side of each frame. |
| [helmet_straps](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/riders/helmet_straps.part.txt#L5-L8) | Unused | 62d09c9bff75b998d3843e5ee1f7ffa221ddf716 | 2026-12-28 | MIT | v2 sewing is a manufacturing method. The import names an STL. |
| [man_helmet_straps](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/riders/man_helmet_straps.part.txt#L5-L8) | Unused | 62d09c9bff75b998d3843e5ee1f7ffa221ddf716 | 2026-12-28 | MIT | v2 sewing is a manufacturing method. The import names an STL. |
| [Glovebox lid](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/50-dashboard/glovebox_lid.part.txt#L5-L12) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | v3 sewing follows injection moulding. The surface comes from a sibling part. |
| [Toy body](https://github.com/a-tsygankov/smart-toy/blob/8991caaed4945f606b7c05249eb61ae238b61e59/toy/assets/trumbo/body.part.txt#L10-L18) | Unused | 8991caaed4945f606b7c05249eb61ae238b61e59 | 2026-12-28 | None identified for this design | A scalar-diameter ball is a blended cutting brush. It does not demonstrate an exact standalone sphere. |
| [Lamp carrier](https://github.com/socraticstatic/analog-teardowns/blob/71f0f270f72edf4fa26429ebe208c72a1558f609/reunion-tower/models/lamp/carrier.part.txt#L12) | Unused | 71f0f270f72edf4fa26429ebe208c72a1558f609 | 2026-12-28 | None identified for this design | v2 ring gives six hole locations, not a torus. |
| [Solar spacer](https://github.com/fl0wb0b/stl-sammlung/blob/bf0957722311f39aa012db6ef499c05d43b260c6/solarmodul-abstandshalter/quellen/haelfte.part.txt#L30-L67) | Unused | bf0957722311f39aa012db6ef499c05d43b260c6 | 2026-12-28 | None identified | Two v3 chamfers with run_on disabled use separate scalar sizes. |

[PartUp #264](https://github.com/pzfreo/partup/issues/264) records an
independent straight control. In 0.2.19 a rectangular section and a
polygon both fail at the spline token in `sweep`. The four collinear
stations as a list with zero bend compile. No Springcraft ID is assigned.
Even accepting the spline would leave the 35 [cubic paths](evidence/discovery/dec26/sweeps/README.md)
without a proven control-vertex and knot mapping.

Run `python3 evidence/discovery/dec26/sweeps/guard.py top_guard.step`
on the linked export. The checker verifies its hash and follows the
outer boundaries of eight planar faces. In the two hexagons and two
dodecagons the midpoint radial direction makes angles of 30° and 15°
respectively with X. Projecting the trim vertices onto that direction
gives the designed apothem plus or minus half the web width within
8 × 10⁻¹⁵ mm. The four measured centre distances are 9.98190451,
20.58190451, 30.3 and 40.9 mm. Thus the trigonometric plot supplies
discrete stations in this zero-bend example. The sides are straight.
Increasing the station count would still approximate the [19 requested
paths](evidence/discovery/syntax-audit/paths-and-matrices.md) with two
distinct circular radii. No such approximation is used.

All three sewing/import matches concern manufacture. None consumes loose
STEP faces with a joining tolerance. The [28 sewing requests](pilots/sewing/README.md)
and [67 direct constructors](evidence/discovery/syntax-audit/constructors-and-batches.md)
remain open. These searches establish no language prohibition.

## PartUp 0.2.20 syntax checks

On 2026-12-28 UTC, reviewed the 764 unsupported IDs at 50566e14d.
Ran 19 GitHub code searches with `partdown filename:part.txt -user:pzfreo`
and one of offset, skin, fillet, chamfer, radii, setback, conic, continuity,
curvature, affine, shear, matrix, heightfield, surface, grid, thicken,
inflate, dilate or outset. Used up to 100 hits per search and expanded
selected design trees to include siblings and plain .part files.

After filtering licences, excluding blobs in the preceding four local
search lists and verifying downloaded Git blob IDs, the sample contained
2,647 distinct texts from 15 repositories (89 v2, 2,558 v3). Excluded
21 files where the blob check failed. Mineru98 accounts for 2,422 texts.
These counts describe this sample only. The screen removes quoted strings
and line comments and splits calls at top-level commas. Checked candidate
arguments in the linked sources.

| Design | Published STEP | Revision | Access UTC | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Front gasket](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/gasket_front.part.txt#L9) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | The v3 shell_body formula offsets a planar slot. |
| [Rear gasket](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/20-31-powertrain/gasket_rear.part.txt#L9) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | The v3 shell_body formula offsets a planar slot. |
| [Car body](https://github.com/Mineru98/virtual-new-years-family/blob/73751090bb657650881cc0c908eceb9b08412981/assets-src/3d-builds/car/project/shell.part.txt#L10-L141) | Unused | 73751090bb657650881cc0c908eceb9b08412981 | 2026-12-28 | None identified | Nine named grids in one v3 sew. The [later offsets](https://github.com/Mineru98/virtual-new-years-family/blob/73751090bb657650881cc0c908eceb9b08412981/assets-src/3d-builds/car/project/shell.part.txt#L176-L185) operate in sketches. |
| [Yut stick](https://github.com/Mineru98/virtual-new-years-family/blob/73751090bb657650881cc0c908eceb9b08412981/assets-src/3d-builds/yut/project/yut_stick.part.txt#L8-L20) | Unused | 73751090bb657650881cc0c908eceb9b08412981 | 2026-12-28 | None identified | v3 sew takes multiple inline grids. The first has eleven rows of three points. |
| [Bell tiles](https://github.com/Mineru98/virtual-new-years-family/blob/73751090bb657650881cc0c908eceb9b08412981/assets-src/3d-builds/bell/project/tiles_side.part.txt#L8-L18) | Unused | 73751090bb657650881cc0c908eceb9b08412981 | 2026-12-28 | None identified | v3 sweep along spline stations with different list lengths. No explicit control knots. |
| [Figure](https://github.com/Mineru98/virtual-new-years/blob/fb5e567acafef80d2b430a487925685ecdaaa332/assets-src/3d-builds/prague/fig_b.part.txt#L10-L14) | Unused | fb5e567acafef80d2b430a487925685ecdaaa332 | 2026-12-28 | None identified | One v3 sculpt brush uses a rectangular slab with 60 mm depth, rounding and blend. |
| [Valve mouth](https://github.com/nlk-jan/3d-models/blob/f4a13eea3ed34c0da8c62102263612edb22f3210/models/wine-tank-sampling-valve/cad/source/body.part.txt#L72-L74) | Unused | f4a13eea3ed34c0da8c62102263612edb22f3210 | 2026-12-28 | None identified | One v3 chamfer has two setbacks and an along face on one rim. |
| [deckel](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/deckel.part.txt#L36) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Indexing by stil selects one finish size. |
| [konsole](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/konsole.part.txt#L22) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Indexing by stil selects one finish size. |
| [lampe](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/lampe.part.txt#L18) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Indexing by stil selects one finish size. |
| [lampe_lite](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/lampe_lite.part.txt#L23) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Indexing by stil selects one finish size. |
| [lampenarm](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/lampenarm.part.txt#L20) | Unused | 0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c | 2026-12-28 | MIT | Indexing by stil selects one finish size. |

### What the calls cover

* All 52 offset calls were v3. A lexical check found 50 after a sketch
  declaration and before the next closing brace. The two formula calls
  above take slots. None showed the rounded growth of an existing solid
  required by [149 IDs](https://github.com/pzfreo/partup/issues/257).
* The 73 skin calls give a list and thickness, 47 also specify a side.
  The single slab brush above gives a scalar depth. These leave the
  [121 height fields](https://github.com/pzfreo/partup/issues/258) open.
  Of 247 sew calls, all take one list argument. Multi-panel examples
  distinguish separate grids from a single closed ring grid. Neither
  demonstrates sewing a loose STEP file with a specified tolerance.
* Of 34 fillets and 252 chamfers, eight second arguments began with a
  bracket. Seven index a list, including the [two enclosure finishes](#indexed-finish-sizes).
  The valve uses two distances on one rim. None assigns unequal sizes
  to the different chains in the [66 simultaneous edits](#which-inputs-would-benefit).

### Independent controls on the pinned executable

Used the [0.2.20 binary](HANDOVER.md) with default features and
`partup build FILE -o OUTPUT.step`. No Springcraft run or score change.

1. Rechecked [#260](https://github.com/pzfreo/partup/issues/260) with
   style 0 and 1 for both operations. All four indexed builds matched
   their corresponding literal STEP files byte for byte. The two styles
   produced distinct files for each operation.
2. Rebuilt both [fan leads](#wire-centreline-and-cap-measurements).
   The largest of four cap angle differences measured by wire.py was
   9.86 × 10⁻¹⁴ degrees. The [release notes](https://github.com/pzfreo/partup/blob/659b66d02d796f435bfa0bc09f3dcb47a0fa2a3c/CHANGELOG.md#L11)
   specify natural cubic ends. Their zero curvature excludes all 35
   requested cubic paths even with new interpolation sites. Running
   `node evidence/discovery/dec26/sweeps/hose.mjs` gave initial curvature
   from 0.029173 to 0.204202 per mm. In both versions of Partdown the
   [straight rail](https://github.com/pzfreo/partup/issues/264) and a
   square polygon variant still gave `expected "["` at the spline token.
   Both rectangular controls with the same stations and zero bend built.
3. The following independent multi-grid control gave `expected "tube"`
   at line 9 column 10 with either version header, consistent with the
   earlier [single grid](https://github.com/pzfreo/partup/issues/115).
   The six planar grids share full edges. The diagnostic precedes any
   check of interpolation, closure or supported grid dimensions.

~~~text
partdown 3
part "Six panels" {
  let base = [[[0,0,0],[0,4,0]],[[6,0,0],[6,4,0]]]
  let top = [[[0,0,2],[6,0,2]],[[0,4,2],[6,4,2]]]
  let front = [[[0,0,0],[6,0,0]],[[0,0,2],[6,0,2]]]
  let rear = [[[0,4,0],[0,4,2]],[[6,4,0],[6,4,2]]]
  let left_wall = [[[0,0,0],[0,0,2]],[[0,4,0],[0,4,2]]]
  let right_wall = [[[6,0,0],[6,4,0]],[[6,0,2],[6,4,2]]]
  body = sew([base,top,front,rear,left_wall,right_wall])
}
~~~

## Named faces and offset masks

Reviewed 2026-12-28 UTC. Keep three questions separate. Which feature
created the surface? Which group did the author select? Which names does
a given compiler accept for that point after another operation?

### Independent public evidence

The [approved v2 adapter](#partdown-2-adapter-evidence) distinguishes
edge proximity from face selection in [lines 26–28](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L26-L28).
Its [owner search](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L182-L198)
works from recipe surfaces, with fallbacks for finishes and moved faces.
It emits `feature.near(point)` and can decline an unresolved owner.
This is a selection strategy. It does not establish that exactly one
name can refer to each face.

| Intent | Public form | Scope |
| --- | --- | --- |
| Offset one complete face | `offset(owner.near(point), by: distance)` | [Writer lines 496–498](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L496-L498). Scalar distance, no mask. |
| Translate one or more faces | `move(owner.near(point), by: vector)` | [Writer lines 505–507](https://github.com/theironchef/cads-last-stand/blob/2c47b14d64112896ef5e129b0d7a28994a96e2cf/adapters/threedbuilds.py#L505-L507). The writer joins multiple picks with +. |
| Limit an offset to a projected region | `offset(wedge.side(outline.edge[i]), by: distance, within: mask)` | [Jump ship bow](#whole-solids-and-selected-faces), six side edits, three with down. The combination with a point qualifier is inferred. |

The single-face example gives no evidence of a rounded **solid** offset.
Nor does moving a face return just the swept layer required by thicken.

| Design | Published STEP | Revision | Access UTC | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Propeller](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/source/prop.part.txt#L9-L19) | [Assembly](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/bird-quadcopter.step) | df86eefa406476360b5852f6b010107a233ddf0d | 2026-12-28 | None identified | v3 hub.end and hub.sides after a blade pattern and a hole. Outer rim rounded, bore sharp. |
| [Motor](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/source/motor.part.txt#L8-L18) | [Assembly](https://github.com/wuisabel-gif/bird-quadcopter/blob/df86eefa406476360b5852f6b010107a233ddf0d/cad/bird-quadcopter.step) | df86eefa406476360b5852f6b010107a233ddf0d | 2026-12-28 | None identified | v3 bell.end and bell.sides after two earlier additions. The chamfer is on the bell's outer end. |
| [Bell housing](https://github.com/kutaydemir07/car-claude-3d-builds/blob/f5421719ac048b88ebc73fb5f1f0a247845b4f0b/source/30-gearbox/bell.part.txt#L50-L55) | Unused | f5421719ac048b88ebc73fb5f1f0a247845b4f0b | 2026-12-28 | None identified | A role can precede a hole location pick, including body.front.near at two different Y coordinates. Source only. |

Assembly SHA-256 `e17ca6bf3b6337450d5babb56c0f75952e3be932a0d4435e58c6267503b11312`.
In product coordinates, follow the shape definition representation of
Propeller, 3 inch (#14799) to its advanced faces. Cylinder #17282 reaches
z = 4.5 at radius 5.5. Torus #17345 has radii 4.5 and 1 and reaches
z = 5.5 at radius 4.5. Bore #17410 stays at radius 0.75 from 0 to 5.5.
The later bore wall is excluded from this rim treatment. The example
does not directly exercise a bare feature.near call. On Motor 1404
(#13730), cylinder #14424 ends at z = 10.5, radius 8.95. The boundary
circles of cone #14433 connect it to z = 11.5, radius 7.95. Both setbacks
equal 1 mm. Core #14455 has radius 6.8 and shaft #14720 radius 0.75.

### Implementation checks

Run the [original controls](tests/feature_faces.rs) using the pinned
PartUp 0.2.20 and Quiddity 0.7.5. The controls are outside Springcraft.

~~~sh
PARTUP="$PWD/compiler/target/release/partup" cargo test --locked --release --features adapter-v2 --test feature_faces -- --ignored
~~~

* A 20 × 12 × 6 block grows by 72 mm³ for a +1 mm whole right face
  offset. An X translation of 1 mm gives the same STEP bytes on this
  plane. Masking a side with a 4 mm strip projected from z = 3 adds
  12 mm³ centred at (10.5,0,4.5). The pinned parser requires within
  after side, even with a point qualifier, and rejects within after
  the plain feature.near selector. See [PartUp #270](https://github.com/pzfreo/partup/issues/270).
* Both disconnected top fragments still respond to the original stock
  name. Offsetting each adds 260 mm³ with centroid X of −8.5 or +8.5.
  The stock name rejects the new pocket wall and floor. The cut name
  accepts both. The same measurements after import check the translator's
  staged stock convention. First moments distinguish equal-volume edits.
* A stud name accepts the old deck while the stud is the latest feature.
  After an unrelated pocket the stud name rejects the same deck point,
  and stock still works. The latest repeat and mirror names accept both
  stud caps and the deck. The original stud selects its own cap only
  among the two tested caps. Do not generalise latest-name acceptance.
* On the new quarter cylinder, stock fails the ownership check. The
  fillet name still permits deletion after drilling a separate hole.
  The recovered corner and retained bore give volume 3,600 − 24π mm³.
* For a cylinder with an axial bore, the end/sides fillet and chamfer
  reach both rims when the original sketch is annular. Only the outer
  rim changes after a separate hole or cut. Rotating the annular sketch
  into YZ moves the treated end to +X. Separate root and pocket controls
  probe the junctions of the two named groups.

### Audit of the 0.2.20 full run

Historical command at `e649cb611`, before the selector checks became mandatory.

~~~sh
python3 results/face_picks.py --compare-shell "$PARTUP" target/r20/full20-?-??
~~~

Of 139,291 recorded programs, 2,484 contain 3,915 face picks in 528 IDs.
Every pick refers to a preceding solid declaration. This structural check
cannot certify witness geometry. The judge recorded 468 geometry passes,
51 required refusals, six unsupported cases and three failures. All nine
misses involve two-distance chamfers on imported stock. Four involve
[PartUp #173](https://github.com/pzfreo/partup/issues/173), two involve
[#99](https://github.com/pzfreo/partup/issues/99) and three report ambiguous
STEP classification. The audit prints their IDs. No verdict changed.

The offset groups are disjoint. 56 single-face IDs include 17 required
refusals. All 27 simultaneous multi-face offsets passed but their combined
selector remains inferred. Seven inward and five closing offsets used the original sketch
as a mask for the entire removed strip. Changing only the selector to the
unmasked owner and dropping within in 60 standalone builds changed STEP
bytes. Maximum absolute volume and area differences were below 9 × 10⁻¹⁴
mm³ and 3 × 10⁻¹⁴ mm² respectively. Equal mass properties cannot prove
identical trims.

The 23 picks after an earlier edit are shell openings on surviving
extrusion caps. The test substitutes the extrusion name for the fillet
name without changing a coordinate. All 23 STEP exports matched the
recordings byte for byte. The approved writer favours the original owner.
Acceptance of the finish name is an implementation observation. Keep
this distinction when interpreting the historical ledger.

## Cap owners and whole-face rerun

On 28 December 2026 we applied the [approved v2 writer's owner search
and whole-face syntax](#independent-public-evidence). For the 23 shell
openings the translator checks that the witness lies on an extrusion
cap plane and names that extrusion. It keeps the intervening fillet.
The 12 single-face offsets name the extrusion directly with the supplied
world point and distance. Five closing cases no longer need a local
edit followed by STEP placement. Bounded patch examples remain separate.

The diff against `7cef6af3f` selected exactly these 35 IDs. We ran fresh
PartUp 0.2.20 builds and the unchanged Springcraft judge with the full
run settings and Quiddity 0.7.5. Each recorded edit matched its checked-in
program. Compared with the original edited solid in world coordinates,
all 23 shell STEP files matched byte for byte and all 12 offset STEP
files changed. All 35 retained `pass` at `1e-7`. Only their run labels
changed in the ledger. The 27 inferred multi-face cases were untouched.

Against the 2,484 original programs containing face picks, the new
guard rejected exactly the 23 shell calls through a finish and 60
masked offset calls across these 35 IDs. It accepted every replacement.

| Executable | SHA-256 |
| --- | --- |
| PartUp | `967d08247a822495a066f6c92b354213b2120ca8acea8a775aaf8cc4226b0d80` |
| partdown-corpus | `d3f536233f160b194c68f47c70c66d69f82b0b7e37fdddd308181bb3cb92772a` |
| partup-springcraft | `d4dc5d6e3904c69fe0a2da82ff00d618fdf9d34240396d1ae2dadb7d1fd8466c` |

To reproduce from this revision with the pinned compiler in `PARTUP`,
use a fresh output directory. The recording audit checks exact IDs and
marks against the ledger and inspects all 177 recorded programs including
60 offset calls and 23 shell calls.

~~~sh
cargo build --locked --release --bins --features adapter-v2
work=$(mktemp -d target/owners.XXXXXXXX)
awk -F, '$6=="owners20" {print $1}' results/provisional.csv > "$work/selection.ids"
test "$(wc -l < "$work/selection.ids")" -eq 35
target/release/partdown-corpus run "$work/selection.ids" "$work/owners20" \
  --cylinder --normals --closest --curvature --step-input --screw --sweep \
  --sweep-path --drawings --interference
python3 results/face_picks.py "$work/owners20"
python3 results/face_picks.py --suite suite/cases
~~~

## Simultaneous face offsets

Reviewed 2026-12-28 UTC independently of PartUp. Keep all 27 as inferred.
Both [original](https://github.com/theironchef/cads-last-stand/blob/7a4fc3751108b6547c5e79e22d29c541335f2fc1/adapters/threedbuilds.py#L495-L509)
and [revised](https://github.com/theironchef/cads-last-stand/blob/991c9b938d33daaee744dc50830ba0e5154194c9/adapters/threedbuilds.py#L492-L510)
versions of the Apache-2.0 v2 writer select one face for offset. Shell,
draft, move and delete join picks with +. A vector translation cannot
replace a common scalar distance along different face normals.

GitHub code searches included partdown with offset, near, within and
faces, filenames part.txt, extensions part and partdown, and writer
names do_offset_face and threedbuilds. Screened 128 public design files
and 46 older revisions, 166 distinct Git blobs across 22 repositories.
After stripping comments and strings, split arguments by nesting depth.
Of 1,895 v2 and 254 v3 offset calls, 142 and 18 respectively had + at
the outer level of argument one. None combined near picks. Prior
revisions of Aprilia files dominate these counts. This is a sample.

| Design | Published STEP | Revision | Access UTC | Licence | Observation and limits |
| --- | --- | --- | --- | --- | --- |
| [Breather seal](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/breather_seal.part.txt#L10-L14) | Unused | 49d116f6f936ff28f05a27ac6d7e150a6590200d | 2026-12-28 | None identified | v2 + combines sketch regions. |
| [Year plate](https://github.com/phil-schneider/3d-models/blob/076cac79fad482c5c97ebf636bc10b8eb854caa7/silvesterbrille-wechseljahr/cad/partdown/year_2027.part.txt#L13-L16) | Unused | 076cac79fad482c5c97ebf636bc10b8eb854caa7 | 2026-12-28 | None identified | v3 by belongs to nested moves of lettering. |
| [Front cover](https://github.com/jastill/WallVentForXToolS3/blob/d503e55dd004b9a9119f366b48c21598c8b4c9d1/design/project/cover.part.txt#L9-L20) | [Cover](https://github.com/jastill/WallVentForXToolS3/blob/d503e55dd004b9a9119f366b48c21598c8b4c9d1/step/front-cover.step) | d503e55dd004b9a9119f366b48c21598c8b4c9d1 | 2026-12-28 | None identified | v3 shell joins two original side selectors after a chamfer. |

Cover STEP SHA-256 `fbc9561407dfd7fa8c12c762b20a3dfbf27a32642722ea0a2af17c26145155bd`.
The two selected polygon edges lie at z = −110 and y = −5.4 mm.
Faces #546 and #587 there have U-shaped trims, with side vertices at
|x| = 75.4 and 72.4 mm. Both openings retain the specified 3 mm wall.
This corroborates grouping for shell only.

The [recording test](tests/feature_faces.rs) checks the original 0.2.20
archive against the seed-1 requests, including each rigidly moved copy.
All 159 calls preserved all 740 ordered picks and signed distances.
Five offset-faces, six shrink-chamfered-boxes and sixteen faces-past-closing
IDs require two to ten faces, with 21 inward and six outward edits.
This verifies translation fidelity independently of public syntax status.

## Edge picks beyond a trim

[PartUp #273](https://github.com/pzfreo/partup/issues/273) includes the independent
minimal fixture, on-edge control and a proposed warning. Public evidence
reviewed 2026-12-28 UTC. Every row below is from YiannisBourkelis/autoptis
at `4d02ad98e0f0fb1afeb032112c97254fdfded792`. The [hardware licence][hw]
is CERN-OHL-S-2.0. MIT applies to software. GitHub searches for
`"edges(near:" "partdown" extension:txt` and separate edges, near and
partdown terms in part.txt also found many sources without a confirmed
matching individual STEP. The search does not cover unindexed files.

| Design | STEP | Observation and limits |
| --- | --- | --- |
| [Glass plate, lines 35–56][glass] | [Plate][glass-step] | Default 8° wedge, mirrored lip ends, R1 axes below. Two misses and two hits. |
| [Hinge plate, lines 24–33][hinge] | [Hinge][hinge-step] | R2 upright ends and four upper 1.3 bevels spanning z=12.55 to 13.85. The two tabs per side share a supporting line. |
| [Hood, lines 41–51][hood] | [Hood][hood-step] | Both R7.4 inner shoulder axes have x=±59 and z+y tan(20°)=50.565092. An exact hit can be far from the midpoint. |
| [Chassis, lines 158–160][chassis] | [Chassis][chassis-step] | R0.5 groove and R0.6 stop cylinders parallel to X at (y,z)=(28.6,44.343) and (20.3,3.6). Ordinary hits do not resolve miss handling. |
| [Camera head, lines 17–22][camera] | [Head][camera-step] | R21 drum with 45° bevel and opposite R2.6 toroidal round at x=−17.4, major radius 18.4. Arc hits provide no evidence for extending trimmed arcs. |
| [Cell door, lines 14–21][door] | Unused | Central pick on the bottom edge between feet. No off-edge control. |

### Geometry

Let u=|x| and t=tan(8°). The slope plane is u−z=34.5−yt. At z=10.7
the requested u is 45.2−yt. For the R1 axis offset the end plane by
1 mm into the lip and the slope plane by its normal length √(2+t²).
These give the observed diagonal cylinder axes on both sides.

| y | u at pick | Finite diagonal miss (mm) | Axis y | Axis u−z |
| ---: | ---: | ---: | ---: | ---: |
| −13.5 | 47.097301 | 0.703290 | −14.5 | 37.959022 |
| 2.5 | 44.848648 | 0 | 3.5 | 35.429287 |

The upper diagonal spans u=46.297301 to 46.6. Its endpoint z=10.202699
leaves √2 × 0.497301 mm along its extension. A vertical edge shares
that endpoint. The diagonal cylinder direction distinguishes them.
The y=2.5 picks remain inside their segments.

**Implementation check.** PartUp 0.2.20 (pin and hash in HANDOVER.md)
fails on line 56. Build the prefix through line 55 closed with a brace.
At the positive upper point the diagnostic reports a smooth seam at
0.468 mm and a sharp neighbour at 0.700 mm. Closest finite distance
fails even after excluding smooth edges. On this stock the first two
parametric midpoint distances are 0.91733 and 1.48443 mm above,
0.33069 and 1.08720 mm below, identical under reflection. Only one
straight support per pick has residual below 1e−7 mm. Both midpoint
ranking and exact hits followed by line continuation fit these four.

**Limits and proposal.** The hinge picks at y=−20 and 9 share the line
u=45.88−yt per side at the same height. Infinite lines alone cannot
choose between disjoint tabs. The group establishes coverage of both,
leaving tie breaking open. The hood picks at y=0 on edges spanning
−32 to 35 are 1.59627 mm from their midpoints. A universal 1 mm
midpoint gate would lose them. No reviewed pair establishes the
fallback algorithm on a point off every support.

Preserve exact finite hits first. On a miss consider only a unique
eligible sharp straight edge on whose extension the point lies within
numerical precision. Try a separate 1 mm endpoint overrun limit as a
policy choice. Warn with the witness, chosen segment, gap and on-edge
alternative. Keep ambiguous and remote picks unresolved. No change
to the translator, face picks or witness coordinates.

### Invalid points on seed 1

All 18 recorded 0.2.20 B18 marks are required refusals. From the saved
box dimensions the top-centre distance is min(width,depth)/2. Two
opposite edges tie and no supporting line contains the point. The five
fillets miss by 1.662–2.701 mm, the six chamfers by 1.697–3.227 mm.
The seven offsets are face requests 0.560–1.887 mm above the top.
Projected loss under the proposal is zero. An unconditional edge snap
with arbitrary tie breaking risks 11 marks. Extending that to faces
risks another seven. These are consequences of the selection rules,
not new judge results. Preserve any actual losses on retest.

[hw]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/LICENSE
[glass]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/glass_plate.part.txt#L35-L56
[glass-step]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/step/glass_plate.step
[hinge]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/hinge_plate.part.txt#L24-L33
[hinge-step]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/step/hinge_plate.step
[hood]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/hood.part.txt#L41-L51
[hood-step]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/step/hood.step
[chassis]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/chassis.part.txt#L158-L160
[chassis-step]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/step/chassis.step
[camera]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/camera_head.part.txt#L17-L22
[camera-step]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/step/camera_head_print_2.step
[door]: https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/cell_door.part.txt#L14-L21

### Can inspect resolve Springcraft points?

[Addressing a point](upstream/doc/contract.md#L539-L545) specifies the
kernel's distance query at 10·ε and forbids the adapter from choosing a face
when several apply. The [refusal rule](upstream/doc/api.md#L1352-L1356)
explicitly gives the adapter responsibility for a missing handle when
the kernel takes edge and face handles. Our worker passes Partdown point
selectors to a new build. It cannot pass an inspect ID as an edit handle.

On the pinned 0.2.20 CLI the following read-only test uses 10 × the suite's
TOLERANCE, or 0.000001 mm. It queries each original seed-1 point against
both the stock input.part and its output.step from the full run. No edit
diagnostic or judge verdict enters the test.

~~~sh
PARTUP="$PWD/compiler/target/release/partup" cargo test --locked --release --test feature_faces inspect_point -- --ignored
~~~

| Request | IDs | Edges per query | matched_faces per query |
| --- | ---: | ---: | ---: |
| Fillet | 5 | 0 | 1 |
| Chamfer | 6 | 0 | 1 |
| Offset faces | 7 | 0 | 0 |

All 36 successful queries therefore identify the expected empty candidate
set **for the requested entity type**. The edge filter also tracks the
radius on non-midpoint and oblique line controls. For the triangular prism
in the test, try the following.

~~~sh
partup inspect triangle.part --edges --near 9,9,4 --radius 0.000001 --json
~~~

The point lies outside x+y ≤ 10, yet matched_faces is 2. Even (1,1,4),
strictly inside the top face, returns two face candidates. These counts
are consistent with bounding boxes. They cannot determine membership or
ambiguity. The CLI omits the closest point, distance and edge or face
parameters. A nonempty result cannot identify the kernel address.

A negative-only check could work if PartUp guarantees complete candidate
coverage and Springcraft confirms this use for a point-based compiler.
It must apply by operation to every stock, retain the original witness,
record the query for replay and distinguish errors from successful empty
results. For full resolution request a trimmed-entity distance query with
ties, parameters and usable addresses. Keep this diagnostic outside
scoring pending those guarantees. No Springcraft rerun or ledger change.
