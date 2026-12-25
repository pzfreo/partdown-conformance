# Vertical corner fillet crossing a tangent spline join

On PartUp 0.2.3 Linux x86-64 (a4ad44b6d6618b089539006d73cc3136ea0f8f26), save the three files together. Run `partup build seam.part -o seam.step`. The final fillet is refused with “a rolling-ball fillet whose contact crosses onto the next face”. Removing the fillet builds. Changing only the radius to 0.02 also builds.

## Independent expectation

The cut walls are vertical. Their horizontal sections are two consecutive uniform cubic B-spline spans with five controls at angles kπ/4 for k = 1 through 5 and radii (4.2, 4.1, 4.1, 4, 4). The two lofts project to these spans under the specified placements. Both spans share position, first derivative and second derivative at (−2.59942520191, 2.61609186858). Projecting the three Bézier derivative controls of each span onto its unit chord gives speeds above 2.63. Second derivative norms are below 2.48, so the curvature radius exceeds 2.78 mm.

The left wall x = −2.62 cuts the west span at parameter 0.01033546646. For each horizontal section solve x(t) − r y′(t)/|C′(t)| = −2.62 + r. At radius 0.25 the contact lies on the north span at t = 0.97303745522, just across the smooth join. The contact point (−2.54485210194, 2.67074571310) plus the inward unit normal times 0.25 gives centre (−2.37, 2.49206515331). The other contact is (−2.62, 2.49206515331). The short circular arc between them is tangent to both walls and extrudes unchanged from z = 0 to 3. The offset stays regular through the join. At radius 0.02 the contact remains on the west span at t = 0.00751574344.

Please support this continuous wall contact and check both tangent points and the constant radius throughout the height.

[PartUp #78](https://github.com/pzfreo/partup/issues/78) includes [seam.part](seam.part), [north.part](north.part) and [west.part](west.part). Local comparison programs are [stock](stock.part) and [small radius](control.part). See the [projection proof](../README.md) and [adjacent spans](../rim/README.md).
