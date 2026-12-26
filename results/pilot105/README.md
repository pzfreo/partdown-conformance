# Posts, bore rims and sloping cuts

[Corner posts](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/partway.rs#L439-L474) start at height t − deep and end
at reach. The centre line passes through the centre of the rounded
corner of the cavity, and both have radius ρ. Their common quarter
circle can coincide exactly. Keep both Boolean orders and the moved
intersection.

[The bore](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bored.rs#L427-L449) crosses a tangent junction. Its rim
continues onto the curved side and returns. Preserve Springcraft's
selection in one call. For the [sloping cut](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/slant.rs#L311-L352),
the plane through the cylinder axis at height h has equation
z = h − x tan θ. Thus the rim varies from h − R tan θ to h + R tan θ.
The supplied stock reaches 2 mm beyond that upper bound.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 9 at 1e-7. All 36 standalone files matched the archived inputs.

Expansion passes included 5 at 1e-7. All 28 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot105/selection.ids target/p105 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round105/selection.ids target/exp105 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
