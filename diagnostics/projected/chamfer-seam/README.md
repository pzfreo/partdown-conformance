# Upright chamfer across a smooth wall junction

With the Linux x86-64 PartUp 0.2.4 wheel at e6ebf4b71843872f512358eb67f0a4e665521980,
save the three Partdown files together and run
`partup build seam.part -o seam.step`. The final chamfer exits 1 with
“unsupported: a chamfer along a curved edge whose contact ends past more of its end face than a run”.
Removing the chamfer builds. Changing only 0.25 to 0.02 also builds.
This is the chamfer counterpart of #78. The selected edge is straight
and vertical. The adjacent wall changes spline span.

The two cutter lofts project consecutive uniform cubic B-spline spans
to the horizontal plane. The five controls have polar angles kπ/4 for
k = 1 through 5 and radii 4.2, 4.1, 4.1, 4 and 4. For four successive
controls multiply by ((1−t)³, 4−6t²+3t³, 1+3t+3t²−3t³, t³)/6.
The position and both first and second derivatives agree at the join.
Intersect the west span with x = −2.62 to get Q = (−2.62, 2.594813781359136).
The join is 0.029598636997 mm from Q.

For straight equal setbacks of 0.25 mm the flat contact is
(−2.62, 2.344813781359136). Solving |C(t)−Q| = 0.25 toward the north
span gives t = 0.923077147295 and (−2.440390239183, 2.768711262132).
The line segment joining the contacts lies across the corner and
sweeps a planar face 3 mm tall and 0.46037890958 mm wide.
At 0.02 both the pick and curved contact are on the west span.

Please support continuing a straight-edge chamfer contact across this
smooth join and check the two setback distances along the whole height.

[PartUp #82](https://github.com/pzfreo/partup/issues/82) includes
[seam.part](seam.part), [north.part](north.part), [west.part](west.part)
and [contact.py](contact.py). Run `python3 -B contact.py` for the
setback calculation. Compare [stock](stock.part) and [control](control.part).
