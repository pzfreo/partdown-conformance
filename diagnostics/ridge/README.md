# Two cubic spans at a double knot

The [Springcraft generator](../../upstream/suite/src/generate/knot_cut.rs)
specifies a 20 mm square slab, constant along Y. Expanding the clamped
cubic basis with heights 3,3,3,7,7,7 gives

    h(x) = 3 + 2(x/10)³              for x ≤ 10
         = 7 − 2((20−x)/10)³         for x ≥ 10.

The spans meet at height 5 and slope 0.6. Their second derivatives
have opposite signs. Use two interpolating splines and preserve the join.
See [projected cutters](../projected/README.md) for the Partdown 2 basis.

Extend the outer ends 5 mm. At 5 mm intervals from −5 to 25, the
six secant slopes are 0.05, 0.05, 0.35, 0.35, 0.05, 0.05. Lift each point
to the plane y = h − 0.4x + c. Each squared chord length becomes
25(1 + m² + (m−0.4)²), equal for both slopes m. Within each span
the four stations therefore have equally spaced chord parameters.
The unique cubic interpolant recovers x, y and h exactly. Loft identical
translated profiles between c = 40 and −40. Projection along Y covers
the whole blank. Close above z = 16 and remove the upper region from
a blank of height 9. Integrating by reflection gives 2,000 mm³,
or 250 mm³ at half scale. The independent half-scale control measured
250.0000000000002 mm³ on PartUp 0.2.4.

[Round 98](selection.csv) selects by the supplied point. At the knot
both segments meet the pick. [Round 99](local.csv) validates the point
against h and performs the cuts in the loft frame. The only convex
interface between roof and end cut is the entire chain at y = 10.
Select it by both feature names. Recover placement by subtracting the
complement in a larger enclosing cube from a smaller enclosing cube.
Both strictly contain the original stock.

For the half-scale trimmed control the initial volume is 125 mm³.
The chain length is twice the integral from 0 to 5 of
√(1 + 0.36(x/5)⁴). Multiply this length by the removed area
r²/2 for chamfer or (1−π/4)r² for fillet. The integrated curvature
correction vanishes because the endpoint tangents agree. At r = 0.4
the named method gave 124.17248628161933 and 124.64482807239303 mm³,
within 2 × 10⁻¹¹ of the off-knot point controls.

Run `python3 -B diagnostics/ridge/check.py observed/families/coverage/round99`
to undo cutter placement and check section coordinates and chords.
The same check applies to round 98 and the named expansion.
