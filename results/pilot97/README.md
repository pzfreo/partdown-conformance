# Tangent knife edges and cusps

The [knife edges](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L2194-L2203)
include a groove tangent to a wall and two planes separated by a small
angle. The former is a true zero-angle request. Neither the angle nor
the tool size is adjusted. For a prism, the cross-section left by
the finish determines the volume by multiplication by its length.

At the [bridge cusp](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/ride.rs#L158-L168)
the named rim terminates at the two waist arcs. The file requests the
original rim alone. Extending the selection onto the waists would
change which material the radius-two tool can reach.

Take the first, middle and last sorted IDs in each of the three families.
All nine pilots and 3 remaining cases passed at 1e-7. All 18 pilot files
and 6 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot97/selection.ids target/p97 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round97/selection.ids target/r97 --normals --closest --screw --sweep --sweep-path
~~~
