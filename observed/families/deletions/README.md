# Remaining face deletions

[Results](outcomes.csv) from the 75 unsampled face deletions in the frozen
inventory. The live judge and standalone replay agreed on all outcomes and
tiers with the [pilot compiler](../healing/compiler.json). 69 passed at
1e-7 and six remained unsupported. Together with the original three,
72/78 passed in isolation. No change to the full score.

| Group | Strict | Unsupported |
| --- | ---: | ---: |
| delete-faces, including holes, shaft grooves, notches and bevels | 23 | 0 |
| delete-closing, including caps, chord cuts, notches and bevels | 11 | 6 |
| Eight turned families, three each | 24 | 0 |
| Remaining bosses, root rounds and inside rounds | 11 | 0 |

[Extensions](../extensions.py) uses the input frame to project witnesses
onto the sketch or the radial section of a full turn. Only unique interior
hits count. A through-bore disappears by removing its selected inner loop.
Two straight neighbours meet at their line intersection. Across a three-face
recess the collinear lips become one segment. This rule handles a notch
regardless of the first index of its three sides. An initial index-specific
implementation missed ten notches and passed 59. The corrected run retained
those passes. For a spherical arc centred at (0,c) above a cylinder of
radius w, the upper meeting height is c + √(R² − w²). An equatorial plane
meets the sphere at radius R. Opposite chord faces removed from a common
circle restore its disk. These follow the selected surfaces in the pinned
Springcraft generate.rs, generate/edits.rs and generate/faces.rs.

The programs use the [audited forms](../../../evidence/README.md) for
rectangular strip unions, circle subtraction, mixed absolute paths, placed
extrusions and full turns. The six blocked stocks are three spheroid
sections and three clipped ellipses. Their conic arcs have no established
exact translation here. This is insufficient language evidence.

Use the [same setup](../healing/README.md) and a fresh output directory.

```sh
python3 -B observed/families/rims.py target/new-deletions --pilot deletions
python3 -B observed/families/rims.py observed/families/deletions --pilot deletions --replay-only
```
