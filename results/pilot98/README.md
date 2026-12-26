# Interacting rounds

[One operation or two](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L2180-L2204)
distinguishes a simultaneous upright and rim fillet from a rim on an
already rounded concave corner. In the first case all selected edges
are arguments to the same call. In the second case the later call
picks on the edited body.

The [wider second round](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/two_calls.rs#L610-L628)
can exceed the first radius by one part per million. Preserve both
sizes and the call order. Springcraft applies the limit bounds.

Take the first, middle and last sorted IDs in each of the three families.
All nine pilots and 5 remaining cases passed at 1e-7. All 24 pilot files
and 14 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot98/selection.ids target/p98 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round98/selection.ids target/r98 --normals --closest --screw --sweep --sweep-path
~~~
