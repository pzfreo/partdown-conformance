# Variable fillets on closed chains and post finishes

> [Four one-radius cases](../../pilots/one-radius/README.md) subsequently passed on PartUp 0.2.6. [Four one-wall setbacks](../../pilots/one-wall/README.md) also passed. The original results below are historical.

[The cylinder rim](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L298-L350) has no distinct ends. Unequal
endpoint radii require refusal. [Six equal-radius cases](../../pilots/closed-rim/README.md) subsequently passed. The
[API](../../upstream/doc/api.md#fillet_variable) specifies an ordinary fillet in this situation. The original review
incorrectly treated the start point as choosing an end of a closed chain.

[Post-foot variants](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/posts.rs#L1703-L1755) ask for four each with
G2 continuity, per-edge radii and corner setbacks. Selecting the chain
by position leaves all three extra requirements unresolved. See the
[finish argument audit](../../evidence/discovery/syntax-audit/README.md#argument-review-and-version-separation-25-december-2026-utc).

Use the first, middle and last sorted IDs in each family. All
nine pilots and 15 follow-ups originally stopped before compilation. At that time they were
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot122/selection.ids target/p122 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round122/selection.ids target/exp122 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
