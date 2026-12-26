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
nine pilots and 47 follow-ups originally stopped before compilation. They were
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot118/selection.ids target/p118 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round118/selection.ids target/exp118 --normals --closest --screw --sweep --sweep-path --cylinder
~~~

## Placement retest, 26 December 2026 UTC

[Public evidence and frame derivation](../../evidence/discovery/placements/README.md)
allow the worker to offer rigid transforms under --step-input. The
[nine pilots](retest/record.json) passed both chains three times each.
Three limit matrices remained unsupported. The [34 follow-ups](../round118/retest/record.json)
passed. Keep the original record and outcomes-before-placement.csv in each directory.

* All 20 rigid chains pass the exported stock to import, then pass the
  moved export to the inverse import. For all [60 stages](placement.csv)
  check volume, area and centroid, including Rp + t at the intermediate
  stage. Maximum centroid error was below 1.6 × 10⁻¹⁴ mm.
* All 20 mirror chains use [Springcraft's fallback](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L364-L376)
  after a refused reflection. Springcraft supplies the mirrored primitive.
  Partdown constructs it, joins and fillets. A quarter-round removes
  (1 − π/4)r² along length 2a from volume 2abc. These passes provide
  no evidence for reflection by import or for the separate 32 mirror joins.

[Program and export hashes](sources.csv) cover all 140 builds. Replay
with the same compiler and reader versions as above.

~~~sh
for batch in pilot118 round118; do
  target/release/partdown-corpus run results/$batch/retest/selection.ids target/placement-$batch --step-input --normals --closest --screw --sweep --sweep-path --cylinder
done
cargo run --release --locked --example placement -- target/placement-pilot118 target/placement-round118
~~~
