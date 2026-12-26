# Spherical intersections and tangent continuation

The [two spheres](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L92-L108)
can form a union or an intersection. For equal radii 5 with centres
six units apart, their common circle has radius √(25 − 9) = 4.
The same circle bounds different material depending on the operation.
Keep the operation and use the supplied selector on its result.
The [tangent continuation](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/ride.rs#L113-L130)
tests a round at the junction of a lug and a plate. The file retains
the original face history and leaves continuation to the compiler.

Take the first, middle and last sorted IDs in each of the three families.
All nine pilots and 3 remaining cases passed at 1e-7. All 18 pilot files
and 6 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot100/selection.ids target/p100 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round100/selection.ids target/r100 --normals --closest --screw --sweep --sweep-path
~~~
