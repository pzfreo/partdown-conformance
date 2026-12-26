# Surface intersections and half cylinders

The [matrix](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/matrix.rs#L753-L798) uses one closed edge on a union or a
difference. Keep the original operand order, the supplied intersection
point and the single finish size. Select only complete Partdown 2
inputs. See [round 113](../pilot113/README.md) for the other requests.

On a [half cylinder](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bodies.rs#L310-L364) the distance d is straight,
so the angle subtended on a radius R face is 2 asin(d/(2R)). Using
d/R instead would interpret d as arc length. A uniform cut on one or
both longitudinal edges removes the same section at every height.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 9 at 1e-7. All 18 standalone files matched the archived inputs.

Expansion passes included 6 at 1e-7. All 12 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot112/selection.ids target/p112 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round112/selection.ids target/exp112 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
