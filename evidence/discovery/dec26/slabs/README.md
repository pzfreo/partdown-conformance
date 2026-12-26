# What the 121 slab cases need

26 December 2026 UTC. All remain B. This audit of Springcraft inputs
clarifies which missing semantics matter for a possible translation.
It makes no new claim about a compiler. The [language review](../../../operation-gaps.md#stock-and-profiles)
keeps the Partdown 2 surface guide and Partdown 3 observations separate.

| Springcraft requirement | IDs | Slab operands within IDs |
|---|---:|---:|
| Coefficients differ from heights at the corresponding sites | 87 | 100 |
| Tilted plane over a horizontal floor | 20 | 20 |
| Bilinear top over a horizontal floor | 8 | 8 |
| Refuse a negative corner | 6 | 6 |

The [records](sites.csv) retain the first path to each slab in each
archived case, counting identical repeats once per ID. There are 211
occurrences. Thirteen IDs have two different operands. No ID crosses rows.

## How to check the distinction

The [slab specification](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#L521-L535)
places control i at the mean of knots i+1 through i+3 in each normalized
coordinate. At each such pair (u,v) compute the scalar sum of
hᵢⱼ Nᵢ(u) Nⱼ(v) using the cubic basis from the supplied knots. Check
partition of unity and reproduction of the parameter in both directions.
Record the largest absolute difference from the corresponding coefficient.
This checks values at prescribed coordinates without constructing a solid.

For all 100 positive operands in the first row, at least one difference
exceeds 0.59 mm. For example, in chamfer-across-a-repeated-knot-891ffde71817d1a3,
the coefficient at (¼, ⅔) is 8 mm and the requested height there is
43/6 mm. Making the upper surface pass through that control changes the
request. This comparison addresses direct interpolation of those triples
only. It does not assume a particular surface construction inside PartUp.

For the other 28 positive cases, the four-by-four coefficients agree
with a function a + bu + cv + duv at every site within 1e-12 mm.
The tensor product basis reproduces this function since each axis
reproduces constants and linear functions. The [20 planar tops](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L143-L160)
have d = 0. The [eight saddle tops](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/flip.rs#L42-L60)
have nonzero d. Here a coefficient mismatch cannot justify the gap.
Every positive example has unequal corner heights. Uniform vertical
thickness would preserve their differences on the bottom. A regular
constant normal offset of a plane stays parallel to it, and a regular
normal offset of a saddle retains varying normals. Neither gives the
required horizontal floor. Seek a direct slab expression with a separate
floor and the supplied knot and coefficient semantics.

The [six refusal cases](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L403-L410)
have a negative corner. Clamping makes the corner coefficient the actual
height there. The invalid request must reach the constructor unchanged.
The harness cannot credit a local refusal.

## Reproduction

Run from the repository root with Node 24.22.3. The numerical checks
here describe the archived inputs only. Springcraft tolerances and marks
are unchanged.

```sh
d=evidence/discovery/dec26/slabs
node "$d/check.mjs" | cmp - "$d/sites.csv"
```
