# Partdown 2 operations missing from the reviewed evidence

Rounds 45–65 cover 528 cases. Each original Springcraft report records
unsupported. The reason for each assessment follows from the request
and the public language evidence, independently of that verdict.
Revisit the affected families when new language evidence becomes available.
No compiler defect is inferred. The [ledger](../results/README.md) links
each selection and its per-ID assessments.

| Needed operation | IDs | Where to inspect the request |
|---|---:|---|
| Bicubic height field | 121 | Operand A or one of its Boolean operands in rounds 45 and 58–62 |
| Periodic control spline | 60 | Operand A, including nested profiles in rounds 62–65 |
| Whole-solid offset | 119 | Features and chains in rounds 46, 51, 53 and 54 |
| Selected face offset | 48 | Round 47 |
| Draft on existing faces | 64 | Rounds 48 and 52 |
| Rigid movement of selected faces | 56 | Rounds 47, 49 and 52 |
| Delete and heal selected faces | 60 | Rounds 50 and 55–57 |

## Stock and profiles

A [Springcraft slab](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L204-L214)
has a planar floor at z = 0 and a top described by two clamped cubic
knot vectors and a rectangular array of coefficients. At parameters
u,v the upper height is the sum of hᵢⱼ Nᵢ(u) Nⱼ(v). At interior points
several basis functions can contribute. The coefficient at a grid index
is generally different from the sampled height at that location.

The [public skin example and provenance](discovery/dec25/README.md)
show a grid of triples and thickness. The material does not establish
control coefficients, knot vectors or a planar lower bound independent
of the top. A slab missing from a cut or union also blocks later blends.
Even an intentionally invalid height field must reach the requested
constructor before a refusal can be credited.

The [26 December Partdown 3 measurements](discovery/dec26/README.md#paired-skin-evidence)
show interpolation at all 84 supplied sites and normal thickness at
16 corners. They still leave the independently specified floor and
control coefficients unresolved.

The [profile review](profile-gaps.md) explains the separate periodic
spline requirement. Each of these additional 60 requests contains a
periodic spline with degree, control vertices and knots. Interpolating
the vertices changes the supplied boundary. Some requests start with a
different operand that does build. The 12 standalone operand programs
from rounds 64–65 are saved in the corresponding results directories
under `operands/<id>/`. They cannot complete the requested model.

## Offsets and other edits

The [existing offset evidence](solid-edit-gaps.md) distinguishes region
and plane offsets from a solid parallel body and from offsetting selected
whole faces. In particular an [offset after a cut and two successive
offsets](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/chains.rs#L467-L545)
must operate on the preceding solid. Replacing two positive distances
by their sum would discard the intermediate request. The cases near
closure still require the selected operation even when it should fail.

The [PartUp feature guide](https://github.com/pzfreo/partup/blob/f279baf0280cd3e0b63e70464f8a41581b638d0b/docs/guide/partdown-2/reference/features.md)
(commit f279baf0280cd3e0b63e70464f8a41581b638d0b, Apache-2.0, reviewed
2026-12-25 UTC) describes draft during extrusion. [Springcraft draft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L618-L628)
acts on selected faces of an existing solid with an independent neutral
plane and pull direction. A wall's displacement at signed distance h
from this plane has magnitude |h tan θ|. Changing the plane or drafting
every side may therefore move surfaces that should remain fixed.

The [public edit review](discovery/edits/README.md) records examples
of cuts, face selectors, openings and bounded offsets. It supplies no
equivalent of the following [face edits](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L701-L714).

* Moving selected faces applies a rigid matrix only to the specified
  surfaces, then retrims neighbouring faces. Moving the full body would
  also move the unselected surfaces.
* Deleting selected faces requires healing the gap by extending or
  trimming neighbours. Removing a feature from the construction history
  would bypass the requested operation. A cut supplies no general rule
  for extending a surface across a hole.

All three edit types require point-selected faces. Availability of a
selector alone does not establish the corresponding operation.

## Update, 26 December 2026 UTC

[Paired Partdown 3 draft evidence](discovery/placements/README.md) settles
named end faces and tilt about a horizontal plane. The remaining question
for the 64 cases is selecting the requested walls. All use +Z. Keep the
[build probes](../pilots/v3/README.md) separate from Partdown 2 results.
