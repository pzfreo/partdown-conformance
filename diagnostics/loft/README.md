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
