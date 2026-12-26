# Transforms at limits and in chains

[Mirror joins](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/chains.rs#L389-L418) need the image x′ = 2a − x before
union and filleting. Springcraft [requires transform](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3254-L3266)
before the [mirror helper](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3358-L3368) runs. A feature already
joined to its parent cannot supply the independent reflected operand.

[There and back](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/chains.rs#L534-L559) requires the original rigid map
and its inverse (Rᵀ, −Rᵀt) as successive calls. Returning the unchanged
stock would skip both operations. The [limit matrices](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L695-L708)
perturb a similarity. Rounding them to a uniform scale loses the
perturbation under test. The [transform review](../../evidence/discovery/syntax-audit/paths-and-matrices.md)
covers the observed move and mirror syntax.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 47 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot118/selection.ids target/p118 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round118/selection.ids target/exp118 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
