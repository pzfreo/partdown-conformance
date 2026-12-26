# Inner corners and pocket floors

For the [L-shaped prism](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L951-L962)
the starting volume is (40 × 10 + 10 × 30 − 10 × 10) × 20 = 12000.
Removing a section of area S over the selected 30-unit edge gives
12000 − 30 S. At a right angle the equal-distance chamfer has
S = d²/2 and the fillet has S = r²(1 − π/4).
The [tight pocket floor](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/tight.rs#L416-L426)
uses a single fillet on the floor loop of the original cut. The
result stays subject to the judge's original bounds at tight turns.

Take the first, middle and last sorted IDs in each of the three families.
All nine pilots and 3 remaining cases passed at 1e-7. All 18 pilot files
and 6 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot96/selection.ids target/p96 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round96/selection.ids target/r96 --normals --closest --screw --sweep --sweep-path
~~~
