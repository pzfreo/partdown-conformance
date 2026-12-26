# Partdown 2 sweeps with one bend

The [public section sweep](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/sweeps.md#section-along-a-polyline)
(25 December 2026 UTC, Apache-2.0, accessed that day) takes world
stations and one bend radius. The [Springcraft path](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L236-L242)
supplies tangent lengths a and b around a turn of radius R and angle θ.
For 0 < θ < π the corner lies R tan(θ/2) beyond the first tangent point
by the right triangle with the centre of the bend. Call this distance d.
For origin O, initial direction Z and transverse direction X the three
stations are

* O
* C = O + (a + d) Z
* C + (b + d) (cos(θ) Z + sin(θ) X)

This is a change of path notation. PartUp constructs the original sketch
and a single sweep. No segmented solids or union substitutes are used.
The first, middle and last sorted IDs from each eligible group make
nine pilots. The 24 other general sweeps have different path structures.

For the quarter-turn controls, R = 5 and a = b = 10. The path length
is L = 20 + 5π/2. A round section of radius r < 5 encloses πr²L
with surface area 2πrL + 2πr² including the end caps. When r > 5
the section passes through the axis and the sweep folds. Springcraft
requires an invalid-input refusal in that case.

The nine pilots passed and so did all seven additional requests. All
100 checked-in inputs matched. Twelve cases passed at 1e-7. All four
past-limit requests returned invalid input for crossing the bend axis.
The other 24 members of sweeps remain unassessed.

~~~sh
target/release/partdown-corpus run results/pilot77/selection.ids target/p77 --normals --closest --screw --sweep
target/release/partdown-corpus run results/round77/selection.ids target/r77 --normals --closest --screw --sweep
~~~
