## Partdown 3 rim selection after a pocket cut

**Pending independent review.** This public pair concerns a topic on the
[evidence hold](../../../holds/RAVEN.md). Keep the observations separate
from language rules, implementation and scores. [PartUp #180](https://github.com/pzfreo/partup/issues/180#issuecomment-8103830359) records this restriction.

[2zwegi/thinnest-phone](https://github.com/2zwegi/thinnest-phone/tree/2233233674196148edc52ba51e1aa43ef67f337b),
commit 2233233674196148edc52ba51e1aa43ef67f337b, 26 December 2026 UTC,
accessed that day. [CERN-OHL-P-2.0](https://github.com/2zwegi/thinnest-phone/blob/2233233674196148edc52ba51e1aa43ef67f337b/LICENSE).
Compare the [chassis source lines 10–23](https://github.com/2zwegi/thinnest-phone/blob/2233233674196148edc52ba51e1aa43ef67f337b/cad/partdown/chassis.part.txt#L10-L23)
with the [published chassis STEP](https://github.com/2zwegi/thinnest-phone/blob/2233233674196148edc52ba51e1aa43ef67f337b/cad/step/chassis.step).

The XZ sketch is extruded with down true. A pocket of depth 0.13 mm
precedes two single-distance chamfers that reference the original
extrusion. The start and sides select the outer rim at y=0 for 0.30 mm.
The end and sides select the opposite rim at y=3.40 for 0.25 mm.
The rounded corner at x=−34.5, z=3 gives the following independent checks.

| Boundary | STEP vertex pair | Coordinates (x, y, z) in mm |
|---|---|---|
| Start | #34, #132 | (−34.5, 0.30, 0), (−34.5, 0, 0.30) |
| End | #30, #74 | (−34.5, 3.15, 0), (−34.5, 3.40, 0.25) |
| Front pocket | #106, #152 | (−34.5, 0, 0.95), (−34.5, 0.13, 0.95) |

The side half-width is 75/2. At z=3 the two cap vertices #130 and
#76 are x=−37.2 and −37.25, consistent with those same setbacks.
The pocket at (164−162.1)/2 retains its sharp boundary there. This
supports keeping the original extrusion's side group distinct from
the later pocket wall in this example. It does not settle the order
of two unequal setbacks on one edge, a face by point, or a solid offset.
No Springcraft mark or Partdown 2 change follows.

To reproduce the vertex observations only, run
`node evidence/discovery/dec26/phone/check.mjs PATH_TO_PUBLIC_PHONE_ROOT`
at the pinned revision. Both input files are verified by SHA-256.
