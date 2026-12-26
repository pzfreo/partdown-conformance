# Complete ellipse profiles in partial turns and rim finishes

**Retest** — [The quarter turn passed](../../pilots/membership/README.md) on the original judge with oriented line crossings. The original reports follow.

The [Partdown 2 profile guide](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference/profiles.md#L68-L95)
specifies both diameters and the optional centre. See the
[provenance and review](../../evidence/discovery/syntax-audit/README.md).
Springcraft supplies [elliptic rims](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rims.rs#L45-L62)
and [tangent profiles](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L481-L493)
with exact axis endpoints. The translator checks opposite endpoints
about a shared centre, each bounding-box corner and all four weights.

For the unit quarter, use controls (1,0), (1,1), (0,1) with weights
1, 1/√2, 1. Set u = 1 − t and v = t. The numerators are u² + √2uv
and v² + √2uv. Their squared sum is (u² + √2uv + v²)², exactly the
denominator squared. Scaling the coordinates by the two radii and
translating gives the specified ellipse. Each successive arc continues
the same curve. A changed weight or incomplete outline fails recognition.

The three tangent ellipses have semiaxes 4 and 9 and centre (4,0).
Their area is 36π and the centroid travels 4θ, so a turn through θ
has volume 144πθ. The direct revolve specifies the signed local angle.
The rim tests use the requested edge witnesses and finish sizes. The
first, middle and last IDs for each rim family and all three tangent
ellipses make the nine pilots.

~~~sh
target/release/partdown-corpus run results/pilot71/selection.ids target/repeat-pilot71 --normals --closest --screw
~~~

## Reader disagreement on a quarter turn

All six rim pilots and two tangent turns passed at 1e-7. All 36 sources
matched the actual inputs. For tangent-to-axis-f8e291e1f4a22a21 the
[primary verdict](record.json) failed B9. [OCCT](occt.json) passed.
The [comparison](comparison.json) binds 13 exports by SHA-256. The
[point probe](witness.json) repeats the same 4,096 sample positions
on intersection export 0004. OCCT agreed with all 4,096 expected
locations. Quiddity returned Unknown twice and agreed on the rest.

Subtract the profile frame origin from the first disputed point and
take the three dot products with its axes. The coordinates are
(0.966465, 2.608695, 7.846140) mm. Both x and y are positive so the
point is in the open angular sector. With ρ = √(x²+y²) the ellipse
test ((ρ−4)/4)² + (z/9)² gives 0.852749, strictly less than one.
The point in the enclosing box is (12.966465, 14.608695, 19.846140)
mm, strictly between 0 and 24 on each axis. This isolates a measurement
failure in point classification. Keep the raw failure under review until
a primary reader passes the unchanged judge.

~~~sh
cargo run --release --locked --example classification_probe -- results/pilot71/record.json tangent-to-axis-f8e291e1f4a22a21 target/repeat-pilot71/session-1/*/00008/0004/output.step
~~~

All eight expansion IDs passed at 1e-7. The two selections cover all
14 rim requests, with 52 matching programs including the tangent turns.

~~~sh
target/release/partdown-corpus run results/round71/selection.ids target/repeat-round71 --normals --closest --screw
~~~
