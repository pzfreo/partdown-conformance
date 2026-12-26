# Can a circular fillet supply the conic section?

26 December 2026 UTC. **All 27 conic fillet IDs remain in B.** The
[Partdown 2 finishing guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/finishes.md)
(Apache-2.0, accessed 26 December 2026 UTC) documents a circular
rolling fillet. [Springcraft](../../upstream/doc/api.md#fillet_conic)
fixes the setback on each side and the shoulder of the conic between
them. These inputs exclude a circular section at every selected edge.
This finding leaves explicit conic syntax open. It gives no compiler
verdict and does not change the ledger.

## Flat faces

[24 prisms](../../upstream/suite/src/generate/blends.rs#L39-L73)
supply 66 edge selectors. At a selected vertex let U and V point
along its two sides, both unit length, with interior angle θ. Contacts
lie at dU and dV relative to the vertex for the requested setback d.
A circular arc tangent at both contacts subtends π−θ. Its rational
quadratic middle weight is

    w = cos((π−θ)/2) = sin(θ/2) = |U−V|/2.

The shoulder is the fraction from the chord midpoint toward the vertex
at the middle parameter. For weights (1,w,1), that fraction is
w/(1+w). Its displacement from the required shoulder is therefore

    |ρ − w/(1+w)| d |U+V|/2.

The smallest difference in the [per-selector audit](inputs.csv) is
0.0002434264 mm at zero-based selector 3 of
`fillet-conic-dcae8e2ce92f582b`. All 66 differ even if each selected
edge were allowed its own circular radius. This is a comparison at
the shoulder, not a bound on closest-point distance.

## A square hole in a sphere

The three [spherical rim inputs](../../upstream/suite/src/generate/posts.rs#L1728-L1829)
need a different test. The section through the sphere centre normal
to the edge contains a straight wall and a circular sphere trace.
Let E be their intersection and A and Q the requested contacts on
the wall and sphere. Springcraft fixes EA = EQ = d in straight-line
distance. Let T be the intersection of the wall and the sphere
tangent at Q.

If the blend were circular, tangent lengths TA and TQ would be equal.
Both E and T would then lie on the perpendicular bisector of AQ.
The wall through A and E cannot be that bisector, so T would have
to equal E. But the tangent at Q cannot pass through a distinct point
E of the same sphere trace. This excludes a circle independently
of the shoulder value.

For a numerical check write E = (x,s), A = (x,s−d) and let q be
the second coordinate of Q from the [chord angle](../../upstream/suite/src/generate/posts.rs#L335-L345).
The tangent at Q has equation Q·T = R². Since Q·E = R²−d²/2,
T = (x,s+u) with u = d²/(2q). Thus TA = d+u and
TQ = √(2su+u²). In `fillet-square-hole-rim-in-a-ball-05dda4a418a04728`
the supplied ρ is √2−1, the quarter-circle value for perpendicular
planes. The tangent lengths differ by 0.0133384 mm. The other two
differences exceed 0.014 mm.

## Reproduce

The [audit](../../examples/conic_shoulders.rs) reads only the seed 1
requests and the case index. It checks every selector in request order.
Empty columns indicate the other geometric test. The assertions flag
inputs for review if the separation becomes small. They have no role
in the adapter or the Springcraft judge.

~~~bash
cargo run --locked --release --example conic_shoulders | cmp - pilots/conic-shoulders/inputs.csv
~~~
