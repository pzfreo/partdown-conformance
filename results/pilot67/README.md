# Nearest points on exported solids

On PartUp 0.2.5 with Quiddity 0.7.3 all nine pilots and 37 expansion
cases passed Springcraft B40 at 1e-7. All 46 checked-in programs matched
the corresponding compiler inputs by SHA-256. The pilots use the first,
middle and last sorted IDs for each family.

* Four queries beyond cone tips test the finite apex. In the axial
  section the generator from the tip points along (5, −10). Its dot
  product with the first probe displacement (6, 4) is −10. Moving away
  from the tip along the generator increases squared distance. The
  axial probe also has a negative dot product.
* Twelve drilled stocks test points in the bore. The closest point
  on the wall lies at the same axial coordinate as the probe.
* Thirty placed primitives include interior and exterior points.

The reader returns the query point when the solid contains it. For
exterior points the minimum on a closed trimmed face lies at a surface
projection, an edge projection or a vertex. Quiddity provides these
measurements on the exported STEP. The reader checks trims and rejects
unverified freeform projections. Cylinder controls check points in the
solid and projections on the side, cap and finite rim with both readers.

~~~sh
target/release/partdown-corpus run results/pilot67/selection.ids target/repeat-pilot67 --normals --closest
target/release/partdown-corpus run results/round67/selection.ids target/repeat-round67 --normals --closest
~~~
