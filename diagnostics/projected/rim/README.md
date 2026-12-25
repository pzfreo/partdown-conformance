# [PartUp #77](https://github.com/pzfreo/partup/issues/77)

Linux x86-64 PartUp 0.2.3 at a4ad44b6d6618b089539006d73cc3136ea0f8f26. Put these three original files together and run `partup build pair.part -o pair.step`.

The final 0.25 mm chamfer fails with `face 1 loop 0 breaks after coedge 12`. Removing side2 and trim2 builds. Keeping only the west cut with witness [−3.364762428971617,1.4156612987738593,3] also builds. The minimal pair retains the tangent join.

### Independent geometry

Each cutter loft translates a planar sketch between two parallel planes. The inverse attachment turns the translation vertical. The arc samples in each tilted sketch give chord-length parameters for one cubic. The two projected sections are adjacent uniform cubic B-spline spans with control points at angles kπ/4 and radii 4.2, 4.1, 4.1, 4 and 4 for k = 1…5. The first uses k = 1…4 and the second k = 2…5. Their junction is (−2.59942520191, 2.61609186858) with common first and second derivatives.

For four successive controls A,B,C,D the Bézier controls are (A+4B+C)/6, (2B+C)/3, (B+2C)/3 and (B+4C+D)/6. On each span all derivative controls project more than 2.63 onto the unit chord direction. Second derivative controls have norm below 2.48. Thus radius of curvature is at least 2.63²/2.48 > 2.78 mm. The requested offset is regular. The vertical wall and top are perpendicular, so the chamfer should start at z = 2.75 on the wall and reach 0.25 mm inward along the normal at z = 3. At the witness the latter point is approximately (−1.31420153842, 3.18497146344, 3). The join should continue without a gap.

[Pair](pair.part) · [North](north.part) · [West](west.part) · [North control](only1.part) · [West control](only2.part)
