# Open evidence questions by Springcraft family

1396 of 5217 IDs are in B. They cover all cases in 116 families and part of another 25. Public evidence has yet to establish a faithful expression or exclude one. See the [case records](cases.csv) and [individual gaps](evidence-gaps.md).

Each case counts once at its first missing operation. Families can span several rows. None, partial and full describe the availability of standalone programs. A full source can still depend on an unresolved interpretation.

| First obstacle | Cases | Share | Families touched | None | Partial | Full |
|---|---:|---:|---:|---:|---:|---:|
| Fillets and chamfers | 325 | 23.3% | 27 | 0 | 325 | 0 |
| Face edits and draft | 281 | 20.1% | 28 | 0 | 281 | 0 |
| Solid offsets, shells and thickening | 222 | 15.9% | 21 | 0 | 222 | 0 |
| Profiles and curves | 191 | 13.7% | 30 | 191 | 0 | 0 |
| Height-field slabs | 121 | 8.7% | 17 | 121 | 0 | 0 |
| Direct primitives | 67 | 4.8% | 6 | 67 | 0 | 0 |
| Transforms | 59 | 4.2% | 3 | 46 | 13 | 0 |
| Sweeps | 54 | 3.9% | 4 | 54 | 0 | 0 |
| Batch Booleans | 48 | 3.4% | 2 | 48 | 0 | 0 |
| STEP face sewing | 28 | 2.0% | 5 | 28 | 0 | 0 |

## Where the same request encounters different obstacles

These are the same IDs grouped by requested operation. For example, a two-distance chamfer (chamfer_two) can also depend on a spline, slab or sweep. Count each case once in the first table.

| Request | Open | First obstacles and counts |
|---|---:|---|
| booleans | 175 | slab constructor (46), sweep_path constructor (24), periodic control spline (72), rational conic (14), sweep needs separate bend radii (19) |
| chamfer | 51 | slab constructor (29), sweep_path constructor (4), periodic control spline (18) |
| chamfer_two | 102 | chamfer_two (73), slab constructor (3), sweep_path constructor (3), periodic control spline (23) |
| fillet | 70 | Gn curve (2), slab constructor (29), sweep_path constructor (4), periodic control spline (33), rational conic (2) |
| make | 45 | arc sweep cannot be preserved (3), box constructor (5), cone constructor (5), slab constructor (6), sphere constructor (5), torus constructor (4), periodic control spline (5), rational conic (2), raw multi-loop constructor input (10) |
| transform | 29 | STEP placement requires a proper rigid motion (13), transform (16) |
| union + difference | 3 | periodic control spline (1), rational conic (2) |

## Springcraft families by number of open cases

| Family | Open | Family total | First obstacles and counts |
|---|---:|---:|---|
| spline-prisms | 60 | 60 | periodic control spline (60) |
| slabs | 40 | 40 | slab constructor (40) |
| chamfer-uneven | 30 | 30 | chamfer_two (30) |
| invalid-new-acts | 30 | 30 | chamfer_distances (5), chamfer_two (5), fillet_radii (5), fillet_variable (5), offset_faces (10) |
| offsets | 30 | 30 | offset (30) |
| stretches | 30 | 30 | affine (30) |
| closing-drafts | 24 | 24 | draft (24) |
| delete-faces | 24 | 24 | delete_faces (24) |
| dense-holes | 24 | 24 | difference_all (24) |
| drafts | 24 | 24 | draft (24) |
| fillet-conic | 24 | 24 | fillet_conic (24) |
| fillet-faces | 24 | 24 | fillet_faces (24) |
| fillet-g2 | 24 | 24 | fillet_g2 (24) |
| move-faces | 24 | 24 | move_faces (24) |
| patterns | 24 | 30 | difference_all (9), union_all (15) |
| sewing | 24 | 24 | sew (24) |
| sweeps-spline | 24 | 24 | sweep_path constructor (24) |
| thicken | 24 | 24 | thicken (24) |
| offset-faces | 23 | 30 | offset_faces (23) |
| chain-offset-after-cut | 20 | 20 | offset (20) |
| chain-offset-twice | 20 | 20 | offset (20) |
| chamfer-uneven-corners | 20 | 20 | chamfer_distances (20) |
| faces-past-closing | 20 | 20 | move_faces (2), offset_faces (18) |
| fillet-setbacks | 20 | 20 | fillet_setback (20) |
| fillet-setbacks-g2 | 20 | 20 | fillet_setback_g2 (20) |
| fillet-uneven-corners | 20 | 20 | fillet_radii (20) |
| fillet-variable | 20 | 20 | fillet_variable (20) |
| full-rounds | 20 | 20 | full_round (20) |
| offset-l-prisms | 20 | 20 | offset (20) |
| offset-past-holes | 20 | 20 | offset (20) |
| closing-offsets | 19 | 24 | offset_faces (19) |
| sweeps | 19 | 30 | sweep needs separate bend radii (19) |
| delete-closing | 18 | 18 | delete_faces (18) |
| transform-limits | 16 | 16 | transform (16) |
| invalid-sizes | 15 | 30 | box constructor (5), cone constructor (5), sphere constructor (5) |
| shells | 13 | 24 | shell without a selector (13) |
| transforms | 13 | 40 | STEP placement requires a proper rigid motion (13) |
| boxes | 12 | 12 | box constructor (12) |
| cones | 12 | 12 | cone constructor (12) |
| fillet-short-edges | 12 | 12 | fillet_radii (12) |
| self-crossing-curved-profiles | 12 | 18 | arc sweep cannot be preserved (3), periodic control spline (3), raw multi-loop constructor input (6) |
| spheres | 12 | 12 | sphere constructor (12) |
| thicken-bores | 12 | 12 | thicken (12) |
| tori | 12 | 12 | torus constructor (12) |
| chamfer-two-elliptic-drum | 10 | 10 | chamfer_two (10) |
| offset-polyhedra | 9 | 9 | offset (9) |
| spline-prisms-low-degree | 9 | 9 | periodic control spline (9) |
| chamfer-ends-on-a-curved-spline-face | 8 | 8 | slab constructor (8) |
| chamfer-spline-against-spline | 8 | 8 | periodic control spline (8) |
| chamfer-turned-spline-rim | 8 | 8 | periodic control spline (8) |
| draft-inside-its-limit | 8 | 8 | draft (8) |
| draft-past-its-limit | 8 | 8 | draft (8) |
| fillet-ends-on-a-curved-spline-face | 8 | 8 | slab constructor (8) |
| fillet-spline-walls-at-a-sharp-corner | 8 | 8 | periodic control spline (8) |
| fillet-spline-walls-chamfer-two | 8 | 8 | periodic control spline (8) |
| fillet-variable-dies-out-where-its-faces-touch | 8 | 8 | fillet_variable (8) |
| fillet-variable-radius-along-an-arc | 8 | 8 | fillet_variable (8) |
| invalid-constructions | 8 | 20 | torus constructor (4), raw multi-loop constructor input (4) |
| move-a-flat-on-a-curved-neighbour | 8 | 8 | move_faces (8) |
| move-faces-inside-their-limit | 8 | 8 | move_faces (8) |
| move-faces-past-their-limit | 8 | 8 | move_faces (8) |
| chamfer-curved-slab-top-with-boss-and-hole | 7 | 7 | slab constructor (7) |
| chamfer-loft-caps | 7 | 7 | periodic control spline (7) |
| chamfer-sweep-path-caps | 7 | 7 | sweep_path constructor (7) |
| invalid-points | 7 | 18 | offset_faces (7) |
| chamfer-ends-on-a-spline-face | 6 | 6 | slab constructor (6) |
| chamfer-spline-prism-rim | 6 | 6 | periodic control spline (6) |
| conic-profiles | 6 | 12 | rational conic (6) |
| fillet-ends-on-a-spline-face | 6 | 6 | slab constructor (6) |
| fillet-spline-against-spline | 6 | 6 | periodic control spline (6) |
| fillet-surface-pair-matrix | 6 | 11 | Gn curve (2), periodic control spline (2), rational conic (2) |
| fillet-turned-spline-rim | 6 | 6 | periodic control spline (6) |
| frustum-shells-closed | 6 | 6 | shell without a selector (6) |
| move-a-face-into-a-hole | 6 | 6 | move_faces (6) |
| offset-cones-to-apex | 6 | 6 | offset (6) |
| offset-tori-past-the-hole | 6 | 6 | offset (6) |
| paraboloid-tips | 6 | 6 | rational conic (6) |
| shrink-chamfered-boxes | 6 | 6 | offset_faces (6) |
| slab-inside-its-limit | 6 | 6 | slab constructor (6) |
| slab-past-its-limit | 6 | 6 | slab constructor (6) |
| variable-fillet-on-a-closed-chain | 6 | 6 | fillet_variable (6) |
| chamfer-surface-pair-matrix | 5 | 10 | chamfer_two (5) |
| puck-shells-past-rounds | 5 | 5 | shell without a selector (5) |
| puck-shells-within-rounds | 5 | 5 | shell without a selector (5) |
| ball-shells | 4 | 4 | shell without a selector (4) |
| blend-post-foot-on-a-ball-by-kind | 4 | 12 | fillet_g2 (4) |
| chamfer-analytic-pairs-off-axis | 4 | 8 | chamfer_two (4) |
| chamfer-bored-ball-upper-rim | 4 | 4 | chamfer_two (4) |
| chamfer-convexity-flips-along-an-edge | 4 | 4 | slab constructor (4) |
| chamfer-cut-across-a-knot-then-blended | 4 | 4 | slab constructor (4) |
| chamfer-edge-of-a-slab-top | 4 | 4 | slab constructor (4) |
| chamfer-spline-walls-at-a-sharp-corner | 4 | 4 | periodic control spline (4) |
| chamfer-turned-rims | 4 | 8 | chamfer_two (4) |
| cone-shells-closed | 4 | 4 | shell without a selector (4) |
| deleted-bosses | 4 | 4 | delete_faces (4) |
| deleted-inside-rounds | 4 | 4 | delete_faces (4) |
| deleted-root-rounds | 4 | 4 | delete_faces (4) |
| dips-past-axis | 4 | 8 | periodic control spline (2), rational conic (2) |
| fillet-convexity-flips-along-an-edge | 4 | 4 | slab constructor (4) |
| fillet-curved-slab-top-with-boss-and-hole | 4 | 4 | slab constructor (4) |
| fillet-cut-across-a-knot-then-blended | 4 | 4 | slab constructor (4) |
| fillet-edge-of-a-slab-top | 4 | 4 | slab constructor (4) |
| fillet-loft-caps | 4 | 4 | periodic control spline (4) |
| fillet-post-feet-on-a-ball | 4 | 12 | fillet_radii (4) |
| fillet-sloped-rim | 4 | 12 | periodic control spline (4) |
| fillet-sweep-path-caps | 4 | 4 | sweep_path constructor (4) |
| offset-root-rounds | 4 | 4 | offset (4) |
| offset-root-rounds-past | 4 | 4 | offset (4) |
| offset-tori | 4 | 4 | offset (4) |
| chamfer-across-a-repeated-knot | 3 | 3 | slab constructor (3) |
| chamfer-half-cylinder-straight-distances | 3 | 8 | chamfer_two (3) |
| chamfer-pipe-tee-junction | 3 | 6 | chamfer_two (3) |
| chamfer-spheroid-cap-rim | 3 | 6 | chamfer_two (3) |
| deleted-bore-grooves | 3 | 3 | delete_faces (3) |
| deleted-bore-rounds | 3 | 3 | delete_faces (3) |
| deleted-countersinks | 3 | 3 | delete_faces (3) |
| deleted-dome-rounds | 3 | 3 | delete_faces (3) |
| deleted-foot-rounds | 3 | 3 | delete_faces (3) |
| deleted-hemisphere-rounds | 3 | 3 | delete_faces (3) |
| deleted-rim-bevels | 3 | 3 | delete_faces (3) |
| deleted-rim-rounds | 3 | 3 | delete_faces (3) |
| fillet-across-a-repeated-knot | 3 | 3 | slab constructor (3) |
| fillet-spline-prism-rim | 3 | 3 | periodic control spline (3) |
| fillet-square-hole-rim-in-a-ball | 3 | 6 | fillet_conic (3) |
| offset-cone-roots | 3 | 3 | offset (3) |
| offset-cone-roots-past | 3 | 3 | offset (3) |
| tangent-to-axis | 3 | 12 | periodic control spline (3) |
| chamfer-analytic-pairs-ring-ring | 2 | 4 | chamfer_two (2) |
| fixture-sew-ball | 1 | 1 | sew (1) |
| fixture-sew-cone | 1 | 1 | sew (1) |
| fixture-sew-lens | 1 | 1 | sew (1) |
| fixture-sew-two-squares | 1 | 1 | sew (1) |
| part-gear-helical-left-30 | 1 | 1 | rational conic (1) |
| part-gear-helical-right-15 | 1 | 1 | rational conic (1) |
| part-gear-internal | 1 | 1 | rational conic (1) |
| part-gear-spur-lightened | 1 | 1 | rational conic (1) |
| part-gear-spur-pinion | 1 | 1 | rational conic (1) |
| part-gear-spur-wheel | 1 | 1 | rational conic (1) |
| part-gears-meshing-equal | 1 | 1 | rational conic (1) |
| part-gears-meshing-pinion-and-wheel | 1 | 1 | rational conic (1) |
| part-machined-plate-cam | 1 | 1 | periodic control spline (1) |
