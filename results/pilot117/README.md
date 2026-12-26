# Display data, sewing and face thickening

**Display review** — [24 nonspherical cases](../../pilots/displays/README.md) passed B42. Four sphere displays remain pending.

**Update, 26 December** — [Harness measurements pending](../measurements.md) supersedes the original evidence diagnosis for sections, projections, assemblies and displays below.

The [display query](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L599-L603) requires face triangles with
exact normals at their vertices and crease polylines. A rendered image
does not preserve those data. The [sewing request](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L753-L758)
requires joining separate STEP faces with the given tolerance. Import
alone does not establish this operation. Keep the upstream loose faces
unchanged.

[Thickening](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L716-L724) returns only the material swept from
the selected face along its normal. For a rectangular face of area A
and signed distance t the volume is A |t|. Moving a face of the stock
or opening a shell would retain other material. See the [survey](../../evidence/discovery/syntax-audit/assembly-checks.md#other-requested-outputs).

Use the first, middle and last sorted IDs in each family. All
nine pilots and 67 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot117/selection.ids target/p117 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round117/selection.ids target/exp117 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
