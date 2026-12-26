# Full-width chamfers, excessive rounds and a disappearing void

[Chamfering by the cylinder radius](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L818-L853) leaves a
cylindrical stem of height H − R and a cone of height R. The volume
is πR²(H − 2R/3). Springcraft's [excessive fillet](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L929-L945)
uses R + 0.00002 mm. No rolling ball of that radius fits inside the
stock. Preserve the exact requested radius.

[The 4 mm chamfer](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L754-L787) cuts away the bore or cube
already in the stock. With transverse coordinates y and 20 − z, the
maximum sum on the cube is 3.4. For the bore it is 2.4 + 0.8√2.
Both are less than 4. The removed wedge includes the entire void.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 6 at 1e-7, 3 by required refusal. All 18 standalone files matched the archived inputs.

Expansion passes included 1 at 1e-7. All 2 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot108/selection.ids target/p108 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round108/selection.ids target/exp108 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
