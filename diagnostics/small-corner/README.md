# Small spherical corner with two outward transitions

The [Springcraft construction](../../upstream/suite/src/generate.rs#L7100-L7185)
allows a free junction inside a zone of side 3R for largest radius R.
Keep the three requested edge radii. For this alternative, the smallest
radius r determines the spherical octant and the one ordinary fillet.
The [earlier construction](../unequal-rounds/README.md) used R there.

Measure axial depth from the high corner. The disk centres have
inward coordinates (t,t) for local radius t. Each cutter starts at
depth r, stays at radius r until a = r + 1.25R, then grows linearly
to its own edge radius at b = 2.75R. Continue to the far face. The
fillets at these stations have radius min(t/2,R/4). The axial slope
is bounded by (R−r)/(1.5R−r) < 2/3. The maximum turn in the cut
quadrant is at most atan((√2−1) × 2/3), so the normal-section
setback is below 0.035R. Both stations have at least R/4 clearance
from the protected depths 2r and 3R. Their separation exceeds R/2.

In particular, the entire sphere fits up to depth 2r. Where the
cuts grow beyond r they are already deeper than R. The two removed
spandrels therefore remain disjoint. Outside the zone each edge has
the exact constant section. The cutter's positive axial direction
points into the block, reversing the order of the two inward
transverse axes to preserve handedness.

## Ten-millimetre control

The [cube](cube.part) has radii 1, 1.5 and 2. Without the two shoulder
rolls per cutter, the removed volume equals

    1 − π/6 + (1 − π/4) [9 + I(1.5) + I(2)]
    I(t) = 2.5 + 2(1+t+t²)/3 + 4.5t².

Here I integrates squared radius from depth 1 to 10. The first term
of the loss is the corner cube less its spherical octant. The
[check](check.py) removes only the rolls in a fresh folder. Predicted
and measured volume both equal 988.8024486886625 mm³. With the rolls
the reader reports 988.8025089624167 mm³ on PartUp 0.2.2.

~~~sh
python3 diagnostics/small-corner/check.py target/no-roll
partup build target/no-roll/plain.part -o target/plain.step
partup build diagnostics/small-corner/cube.part -o target/small.step
original/target/release/examples/oval_mass target/plain.step target/small.step
~~~
