# Crowned bars and vanishing holes

[The crowned bar](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crowned_bar.rs#L976-L1010) has a hub of radius 4
meeting sides at y = ±1.5, so their positive x intersection is
√(16 − 1.5²). Preserve the hub rounds before selecting the crown.
The [wider sides](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crowned_bar.rs#L1402-L1449) use a later call with
a distinct radius, sometimes just 0.000008 mm larger.

[The wedge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L754-L787) contains a bore or a cube. A radius
8 round removes that whole void. In the transverse plane the closest
possible point of the cube to the tool centre (8,12) is at least
√2 × 6.2 mm away. The bore centre is at least √2 × 6.7 mm away,
so even allowing its radius 0.8 the void remains outside the retained
quarter disk. Keep the original cut before the fillet.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 9 at 1e-7. All 27 standalone files matched the archived inputs.

Expansion passes included 3 at 1e-7. All 9 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot106/selection.ids target/p106 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round106/selection.ids target/exp106 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
