# Edge selections and oblique splits

The standard pilot uses three IDs each from chamfering a post foot on a
ball, filleting every edge of a convex polyhedron and splitting by a
plane. The two edge groups use the supplied points. The split group
has label **B - No public evidence either way** for arbitrary planes.

## Why the plane matters

Springcraft supplies a point and a normal for both halves. The boundary
is the set of x with (x − origin) · normal = 0. Every normal in the
30 split requests has more than one nonzero component. A cut on a
principal plane at any offset will change this boundary. See
[the generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L8742-L8753)
and the recorded planes in the suite indexes.

The [public guide](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference/features.md#L199-L214)
documents the half convention and a principal plane. The general
plane list in the opening grammar suggested trying an explicit placement.
The actual scope of the argument remains unconfirmed. See the
[reference provenance](../../evidence/discovery/syntax-audit/README.md)
and [PartUp #98](https://github.com/pzfreo/partup/issues/98).

## Separate diagnostics

The [preliminary report](plane-probes/record.json) includes the same nine
IDs. The three oblique positive halves were declined with `expected principal plane`.
Each stock built. The judge did not request the negative half after
rejection. The speculative form is archived here only. No extra score or
compiler defect is inferred. To check the documentation question independently
with the supplied 0.2.5 CLI, run these from the repository root.

~~~sh
"$PARTUP" build results/pilot70/plane-probes/control.part -o target/control.step
"$PARTUP" build results/pilot70/plane-probes/principal.part -o target/principal.step
~~~

Both planes bisect a centrally symmetric 4 mm cube. Each half would
have volume 32 mm³. Only the principal control compiled. That control
cannot establish a Partdown language prohibition.

## Reproduce the standard selections

~~~sh
target/release/partdown-corpus run results/pilot70/selection.ids target/repeat-pilot70 --normals --closest --screw
target/release/partdown-corpus run results/round70/selection.ids target/repeat-round70 --normals --closest --screw
~~~

All eight post-foot chamfers and nine polyhedron fillets passed at
1e-7. All 34 standard sources matched the builds. All 30 split cases
are unsupported on the standard path and carry label B.

## Scope clarification, 25 December 2026 UTC

[PartUp #98](https://github.com/pzfreo/partup/issues/98) is closed. The
[updated reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md#L204)
(25 December 2026, Apache-2.0, accessed the same day) now explicitly
limits PartUp splits to principal planes with an optional signed offset.
That resolves the implementation question. A general Partdown 2 language
restriction remains unestablished, so retain B for these 30 requests.
