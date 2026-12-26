## Union fails when only the remote caps change

PartUp 0.2.8 at ad2bf54b9eface8e64f9b6b2e4629ddc90dc452f, Linux x86-64.
Run `partup build union.part -o union.step`. The second extrusion reports
“intersection curve did not reach tolerance” on face 2 of both inputs.
Removing the final union line gives the same diagnostic. Either prism
builds alone. Expected union volume **53.1138395523336 mm³**.

Change only the first height to 12 mm, only the second to 15 mm, or
both. All three export. No cap reaches the other prism's interior in
any of these four configurations.

| Heights changed | Calculated volume (mm³) | Quiddity 0.7.3 | OCCT 7.8.1 |
|---|---:|---:|---:|
| First | 54.59591831850833 | 54.59591831850830 | 54.59591831850825 |
| Second | 53.74948813357692 | 53.74948813357693 | 53.74948813357688 |
| Both | 55.23156689975166 | 55.23156689975165 | 55.23156689975161 |

### Independent calculation

Let a and b be the unit extrusion directions, D = |a × b| and
n = (a × b)/D. The projection h = n·p is constant on a generator.
Use the four-station centripetal cubic and its Bernstein controls.
Both sectors are simple. Relative to the closing vertex, every earlier
control has positive determinant with every later one, so polar angle
increases along the cubic. Both interior controls lie beyond the chord
on the side opposite the vertex.

The first spline wall has h below −1.948 mm. The entire second profile
projects above −1.202 mm and below the first tip at H = 0.98339843 mm
(rounded). The two walls cannot meet. But both solids contain
(0.7788421241, 0.3647267701, 3.8113568412) strictly inside, confirmed
also by OCCT. For base points p and q of equal h, the two generators
meet at axial positions n·((q−p) × b)/D and n·((q−p) × a)/D.
Evaluating these linear functions over all pairs of control hull vertices
including the tips bounds them inside (1.32, 5.65) and (3.07, 7.04) mm.
The intersection is therefore independent of the four height choices.

Every relevant slice of the first sector lies between its two straight
sides. Its width is k(H−h) by similar triangles, k = 0.545765988339.
The intersection of the extruded strips in the slice is a parallelogram
of area equal to the product of the widths divided by D. Integrating
gives overlap k(H A₂ − M₂)/D = 1.30677602278708 mm³, where A₂ is the
second profile area and M₂ its first moment in h. Integrate over the
second sector via local points r q(t) with q the cubic, 0 ≤ r,t ≤ 1.
The area element is r det(q,q′) dr dt. Subtract the overlap from the
sum of the two prism volumes, 35.50713554306455 and 18.91348003205613 mm³
at the failing heights.
