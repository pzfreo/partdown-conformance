# Can a single-radius edge fillet cover round 27?

On 26 December 2026 UTC the [PartUp Partdown 2 finishing guide](https://github.com/pzfreo/partup/blob/03fad970e810cbe6e509b0e39f32143217980824/docs/guide/partdown-2/reference/finishes.md)
(Apache-2.0, blob 356e78b3d269cb302104c8460f33a0af59fcea7f) describes
edge selection, radius and stopping at a chain boundary. The guide has
changed since the [earlier review](../blend-gaps.md). None of those
controls establishes the shape or selection needed below.

The [audit](check.mjs) uses the stock and feature from the original
[pilot](../../results/pilot27/record.json) and [expansion](../../results/round27/record.json).
It checks all 72 IDs against the current case index. It reads no dimensions
from the target. [Witnesses](witnesses.csv) use zero-based indices.
Side i begins at vertex i. A side names an extruded face for a face
request and its starting vertex identifies the vertical edge otherwise.

* **24 [conic](../../upstream/doc/api.md#fillet_conic) requests, 66 edges.**
  Let θ be the exterior turn between successive directed sides. A circle
  tangent at equal setback d has radius d cot(θ/2). Its centre and the
  contact chord midpoint are respectively d/sin(θ/2) and d sin(θ/2)
  from the vertex. Subtract the radius from the first distance to locate
  the arc midpoint. Its fractional travel from chord midpoint to vertex
  is cos(θ/2)/(1+cos(θ/2)). This recovers √2−1 at a right angle.
  Using each actual turn, the smallest absolute difference from the
  requested shoulder is 0.00049344 (fillet-conic-dcae8e2ce92f582b).
  Changing the radius cannot remove this difference.
* **24 [G2](../../upstream/doc/api.md#fillet_g2) requests, 71 edges.**
  The contacts with the planar sides fix the comparison circle's
  radius at the tangent offset. Its curvature is at least 0.17985
  per mm across the inputs. Each request requires zero curvature at
  contact, including the equal-area examples.
* **24 [face fillets](../../upstream/doc/api.md#fillet_faces), 48 faces.**
  Each witness lies inside one side face. Every ordered pair names
  sides i and i+2 modulo the polygon size. The intervening bevel has
  width at least 0.55031 mm. There is no shared edge to pick by point.
  The width is repeated for both witnesses of each pair.

The request column gives shoulder, centre radius or rolling radius
respectively. The 1e-10 mm line residual identifies face witnesses and
the 1e-9 shoulder guard checks numerical separation in this audit only.
Neither changes the judge. These are B cases. This check excludes one
translation strategy and establishes no general language limit.

## Seven curved-stock cases

The final four rows check the [round 122 post feet](../../pilots/one-wall/README.md).
Every point lies on the sphere and strictly inside the box's minimum-X
wall (xmin). That wall is planar. A rolling ball gives normal curvature
of magnitude 1/offset in the transverse section at the wall, at least
3.255 per mm here. Matching the wall requires zero. One selector alone
does not remove the G2 condition.

The separate [conic contact audit](../../pilots/conic-shoulders/README.md)
covers the three round 128 square-hole rims. It also independently checks
the same 66 planar edges using the interior angle. The combined scope
is 27 conics, 28 G2 requests and 24 face pairs, each ID counted once.

From the repository root with Node 24 run

~~~sh
set -o pipefail
node evidence/blend-audit/check.mjs | cmp - evidence/blend-audit/witnesses.csv
~~~
