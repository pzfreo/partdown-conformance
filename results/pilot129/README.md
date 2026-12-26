# STEP fixtures and post-import operations

Use the first, middle and last sorted IDs in each group. The groups
are assemblies, pole bounds and flagged inputs together (7), slabs
and conic prisms (9), and loose faces for sewing (4). These families
have only one ID each. All 18 archived STEP inputs and all 18 Partdown
programs matched the standalone files byte for byte. The two edits
each import the same fixture again before applying the finish.

[Springcraft's fixture judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L2371-L2440)
accepted five numerical results and one permitted refusal in the pilot,
then nine numerical results and one permitted refusal in the expansion.
The missing child and the external void were both rejected explicitly.
The [three-piece assembly](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/files.rs#L309-L340)
has volume 6000 + 500π mm³ and area 2200 + 300π mm². The [rounded
slab](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/files.rs#L197-L225)
loses a section of area r²(tan(φ/2) − φ/2) over length 20√1.01.

Sewing remained unsupported in all four requests. [The operation](../pilot117/README.md)
requires a supplied tolerance, including the case requiring refusal.
These four are B. Simple import would lose that argument.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot129/selection.ids target/p129 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round129/selection.ids target/exp129 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~
