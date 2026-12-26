# Repeated witnesses, excessive radii and shallow cuts

[Two witnesses](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L789-L805)
lie on the same 40 mm edge. Keep both selections in a single fillet.
The removed volume is 40r²(1 − π/4), counting the rounded edge once.
All three passed at 1e-7.

[The excessive radius](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bodies.rs#L268-L288)
exceeds the largest inscribed circle of the section. All three stocks
built and all three edits were refused as required.

[The shallow intersection](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/cuts.rs#L221-L236)
is a triangular wedge 10 mm long with a 5 mm base and 0.000005 mm rise.
Its volume is 0.000125 mm³. All three pilots and the remaining case
passed at 1e-7.

Use the first, middle and last sorted IDs per family for the pilot.
All 36 pilot and eight expansion files matched the standalone sources.
Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot102/selection.ids target/p102 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round102/selection.ids target/r102 --normals --closest --screw --sweep --sweep-path
~~~
