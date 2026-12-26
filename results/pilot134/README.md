# Threaded fasteners

Take the first, middle and last sorted IDs for each of hex screws,
socket screws and nuts. Preserve the complete [Springcraft fastener
chains](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts/fasteners.rs#L162-L395).
In particular the ridge is clipped to the specified heights before
union. On the nut a constant radial slice of the ridge rotated through
one pitch sweeps an annular fraction equal to the thread width at
that radius divided by pitch. Integrating 2πr times this fraction
and multiplying by nut height gives the added volume inside the bore.
The two countersinks remove material from the threaded stock.

All nine pilots and the [M3 nut](../round134/record.json) passed at
1e-7. All 48 pilot and six expansion programs in the inventory matched
the corresponding CLI inputs.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot134/selection.ids target/p134 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round134/selection.ids target/exp134 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~
