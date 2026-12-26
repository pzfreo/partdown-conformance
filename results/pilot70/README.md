# Edge selections and oblique splits

> All 30 splits now pass. See [split in plane coordinates](#split-in-plane-coordinates).
> The original results and the rejected syntax probes remain below.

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

## Split in plane coordinates

26 December 2026 UTC. All 30 splits pass on tagged PartUp 0.2.5 and
Quiddity 0.7.3. The earlier tests attempted a frame directly inside
`split`. The [Partdown 2 reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md#L202-L216)
(25 December 2026, Apache-2.0, rechecked 26 December) defines half 1 as
positive and half 0 as negative on a principal plane. The [import
evidence](../../evidence/discovery/placements/README.md) independently
establishes how to express the stock in a different coordinate frame.

Springcraft supplies a point o, unit normal n and the
[Frame::along](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L120-L139)
basis F with third column n. Partdown imports the stock in that frame.
For any point p the local coordinates are q = Fᵀ(p − o). Its local height
is exactly n · (p − o). Splitting at local xy(0) therefore uses the requested
plane and sign. The last import of each branch maps back by p = Fq + o.
The compiler performs both coordinate changes and the actual split.
There is no constructed cutting tool or alteration of the judge's samples.

| Program | STEP input | Operation |
|---|---|---|
| base.part | None | Build the original stock |
| positive-local.part | base | Import in plane coordinates and split with half 1 |
| positive.part | positive-local | Restore world coordinates |
| negative-local.part | base | Import in the same frame and split with half 0 |
| negative.part | negative-local | Restore world coordinates |

The [nine pilots](../../pilots/split/record.json) were the first, middle
and last sorted IDs for spheres, cylinders and tori. The [first three](plane/record.json)
and [remaining 27](../round70/plane/record.json) follow the earlier batch
boundaries for accounting. They cover eight spheres, seven cylinders,
four tori, seven cones and four boxes. The [original B34 judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3029-L3091)
found zero misplaced points in 245,760 checks across both sides.
Maximum absolute volume imbalance was below 1.71 × 10⁻¹³ mm³.
All [150 sources and exports](../../pilots/split/sources.csv) are pinned,
including byte comparisons for 120 STEP handoffs. This establishes these
30 nonempty pairs only. Empty pieces need their own evidence.

~~~sh
cargo build --release --locked --bins
work=$(mktemp -d)
flags=(--step-input --cylinder --normals --closest)
target/release/partdown-corpus run pilots/split/selection.ids "$work/nine" "${flags[@]}"
for batch in pilot70 round70; do
  target/release/partdown-corpus run "results/$batch/plane/selection.ids" "$work/run-$batch" "${flags[@]}"
done
bash pilots/split/check.sh "$work/run" | cmp - pilots/split/sources.csv
python3 build.py splits-04ba9c05c1e9786f positive.part "$work/positive"
cmp "$work/positive/output.step" "$work"/run-pilot70/session-1/*/00000/0003/output.step
~~~

An additional offline check derives both volumes independently for the
eight sphere cases. For sphere centre c and radius r, set d = n · (c − o).
The heights are r + d for the positive cap and r − d for the negative cap.
Integrating circular areas π(r² − z²) from r − h to r gives
πh²(r − h/3). All 16 values agree to within 10⁻⁹ mm³ with the nine-decimal
volumes in B34. Run `cargo test --release --locked --test results both_spherical_split`.
This checks the sign convention in addition to the sum.
