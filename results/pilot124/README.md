# Sealed balls, cones and frustums

> The [2e65acf4 diagnostics](../../pilots/v3/README.md#closed-shell-dimensions-on-26-december-2026-utc) confirm all fourteen canonical shells. The original judge still needs the moved edit.

The [frustum](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/edits.rs#L312-L348) and [curved shell](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/edits.rs#L371-L405)
requests have no opening. For a sphere the inward cavity radius is
R − t. For a conical side with equation H r + R z = HR, moving inward
by t reduces the right side by t √(H² + R²). Removing either end
would change the boundary of the cavity.

All fourteen Partdown 2 stocks matched the archived inputs. No shell
was issued after the missing opening-free mapping. The [separate
version 3 probes](../../pilots/v3/README.md#closed-shells) cover the
nine pilot IDs. PartUp 0.2.5 rejected them. The preview guide records
an implementation assumption on wall direction.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 5 follow-ups returned unsupported. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot124/selection.ids target/p124 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round124/selection.ids target/exp124 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
