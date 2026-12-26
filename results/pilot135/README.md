# Springs, washers and thread runouts

Take first, middle and last sorted IDs from each of these groups.

* [Springs and lock washer](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L1063-L1097).
  The screw motion adds an axial rise but its volume element remains
  r dr dz dθ. For section area A at centroid radius R the volume is
  ARθ. The circular wire has pitch greater than its diameter.
* [Threaded rod](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L98)
  and two plain washers. The washer volume is π times the difference
  of the squared radii times thickness.
* [Runouts](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts/fasteners.rs#L524-L547).
  Keep both operands, both placements and the original Boolean
  comparisons. The core radius varies linearly over 2.5 pitches.

All nine pilots passed at 1e-7. All 33 primary programs in the
inventory matched the corresponding CLI inputs.
The [M12 runout starting on the cone](../round135/record.json)
also passed at 1e-7. All eight primary inputs matched.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot135/selection.ids target/p135 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round135/selection.ids target/exp135 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~
