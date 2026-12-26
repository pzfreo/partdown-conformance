# Fourth pilot and expansion

All 23 partial turns passed the [0.2.5 retest](../partup-025.md), including the centroid checks. The following record documents 0.2.4.

All 40 crossing-cylinder cases and 40 extrusion cases passed at 1e-7.
The first, middle and last cases are in [the pilot](record.json).
The [remaining 74](../round4/record.json) exclude those six. All 664
static programs across the nine pilots and the expansion matched archived
input bytes within their respective cases.

## Revolution direction

The [initial run](before-correction/record.json) used the wrong angle sign.
Its [paired measurements](before-correction/comparison.json) are historical
diagnostics only. Public [angle evidence](../../evidence/README.md#signed-partial-turns-about-local-y)
requires reversing Springcraft's sign on the XZ meridian. We apply one
convention in every placement. The corrected [primary](record.json) and
[secondary](occt.json) reports cover the same three misses, with OCCT
run only on the failed IDs. See [side-by-side measurements](comparison.json).

The three corrected programs violate B6 under a common rigid motion. In
each case the error is already observable in the moved operand before
any Boolean. For a positive radial profile turned through α in (0, 2π),
the transverse first moment contains the strictly positive angular
factor ∫ sin θ dθ = 1 − cos α from 0 to α. It retains its sign under a
rigid rotation of the local frame.

| ID suffix | Initial transverse centroid, mm | Moved in local coordinates, mm |
|---|---:|---:|
| 13123b0caaba2249 | 1.295716 | −1.295716 |
| 9563c7b5b47ebb19 | 0.733340 | −0.733340 |
| f41a48b694fa665c | 1.422198 | −1.422198 |

[Moved files and measured centroids](moved) come from call 0008 in
pilot positions 6–8. Build each with PartUp and use
`cargo run --release --locked --example inspect_export -- OUTPUT.step`
to print Quiddity’s centroid. The offline test projects it on the
negative sketch normal after subtracting the placed origin. The initial
value is the original judge report's first operand centroid Y.
The third case has a 1e-3 result and still fails at the required tier.

[PartUp #95](https://github.com/pzfreo/partup/issues/95) reduces the
defect to [two quarter cylinders](sector). The second frame rotates
the first by +90° about world Z. Both measured centroids are (4/π,4/π,1)
to roundoff. Rigid covariance requires the second to be (−4/π,4/π,1).
Both volumes are 9π/2. This diagnosis does not rely on OCCT deciding
a volume threshold.
