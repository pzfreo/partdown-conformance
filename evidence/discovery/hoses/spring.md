Partdown 3 language evidence for the helical form of tube, separate from spline interpolation in #90. No compiler output was used.

[Compensator line 16](https://github.com/sergiudanstan/pneumatic-02-destacking/blob/f3f9104603b46b094f876801b814159f68cc3f69/model/compensator.part.txt#L16) and [published STEP](https://github.com/sergiudanstan/pneumatic-02-destacking/blob/f3f9104603b46b094f876801b814159f68cc3f69/destacking.step). Commit f3f9104603b46b094f876801b814159f68cc3f69, 2026-12-25 18:07:29 UTC, accessed 2026-12-25 UTC. No root licence detected.

The path diameter is 14 mm, pitch 5.5 mm, turn count 4.2. The frame origin is (0,0,53), with x along +X and z along +Z. Wire diameter is 2.2 mm.

For 0 ≤ t ≤ 1 let θ = 2π × 4.2t. The centre follows (7 cos θ, 7 sin θ, 53 + 23.1t). This establishes the starting radial direction, positive rotation about +Z, pitch per turn and the fractional endpoint in this example. The wire radius is 1.1 mm. End centre (2.1631189606, 6.6573956141, 76.1) mm.

In STEP surface #36613, take the unit-weight rows 0, 2 and 4 of the degree (2,7) rational patch. At 169 equally spaced longitudinal parameters, evaluate the corresponding degree-seven Bézier spans. The mean of the three equally spaced circular stations differs from the formula by at most 1.03 × 10⁻⁹ mm. Their distances from the mean differ from 1.1 mm by less than 1.6 × 10⁻¹⁰ mm. This is a useful regression for distinguishing the centreline diameter from the wire or outside diameter.
