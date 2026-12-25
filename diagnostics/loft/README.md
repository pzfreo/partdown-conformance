# Circular loft through three stations

The [wing spar](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/arka_kanat_iskeleti.part.txt#L325)
at `a292d275be81e9630649d639d7385da89f8040e5` and the
[clock column](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/grandfather-clocks/models/amsterdam/column_left.part.txt#L73)
at `a29a621f4312fe811a10ee62d654877bd1e1c343` both loft a list of
parallel circular sketches with changing centres and diameters.
Both snapshots are dated 2026-12-24 UTC with no detected root licence.
See [the public index](../../evidence/discovery/candidates.csv) for hashes.
Neither design specifies a derivative at an interior circle.

The [original coupon](waist.part) places its circles at heights 0, 5
and 10 mm with leftmost X coordinates −4, −2 and −4 mm. A ruled
connection gives slopes +0.4 and −0.4 in that meridian. The unequal
one-sided derivatives preclude a smooth join.

Run `"$UPPART" build diagnostics/loft/waist.part -o target/waist.step`
from the repository root. The pinned ec626ea0 executable wrote two
degree (2,1) surfaces. The left meridian of #37 goes from (−4.2,0,−0.5)
to (−1.8,0,5.5) at the extended limits (#27 and #28). The corresponding
pair for #56 is (−1.8,0,4.5) and (−4.2,0,10.5) (#46 and #47).
The slopes agree with the ruled construction. Replacing each xy(z)
by the equivalent explicit frame with origin (0,0,z), normal +Z
and X direction +X also produced a parallel-plane rejection.

This is an unscored compiler diagnostic. The 24 smooth Springcraft
lofts leave the interpolant open but require smoothness and arbitrary
pose. The observed list form has no demonstrated smoothness guarantee.
No language rule or compiler defect is inferred from the STEP output.

## Rounded transitions between stations

A different construction uses the [cavity](turned.part) and the
[positive solid](bulb.part). Reproduce it with the supplied 0.2.0
wheel. The [valve placement](../attached-cutter/README.md),
[loft cut](../placed-loft/issue.md) and [edge witnesses](../../observed/families/near_edges.py)
have independent uses elsewhere in the suite.

```sh
for stem in turned bulb; do
    "$UPPART" build "diagnostics/loft/$stem.part" -o "target/$stem.step"
    original/target/release/examples/oval_mass "target/$stem.step"
done
```

Heights 0, 5 and 10 have radii 4, 2 and 4 with centres (0,0),
(0.5,0) and (0,0). Extend the central cylinder from 4 to 6.
The joins at 4 and 6 are away from the requested stations.
Round each with a 0.5 mm ball. The station at 5 remains in the
cylindrical region. The unrounded volume is twice a height-4
frustum of radii 4 and 2 plus a height-2 cylinder of radius 2.
By Cavalieri this is 248π/3 mm³, even with the 0.5 lateral shift.
The unrounded block less this volume is 14716.295007303243 mm³.

The two joins are mirrors of each other. The reader measures
14716.280851442178 mm³ with only the first fillet and
14716.266695581111 mm³ with both. The two changes agree within
3 × 10⁻¹² mm³. The retained inner body measures 259.7333044188885 mm³.
Their sum is the 24 × 24 × 26 block volume. These diagnostics test
the two operations and the complement identity. They do not prove
smoothness for unrelated station lists or award benchmark credit.
