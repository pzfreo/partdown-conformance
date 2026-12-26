# Direct constructors and batch Booleans, 26 December 2026 UTC

The [pinned public survey](README.md#argument-review-and-version-separation-25-december-2026-utc)
was checked for direct solid and collection operations in both versions.
These findings support B (no public evidence either way for the required
operation). Call-name searches miss synonyms and other grammar.

## Direct constructors

Springcraft [tests the native constructor itself](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L4619-L4625).
For example, an extrusion of a rectangle with area ab and height c has
volume abc, but it tests extrusion. The judge permits that stand-in for
ordinary operands and explicitly excludes it here. The same distinction
applies to turning a circular or triangular section for a torus, sphere
or cone.

After deduplicating source bytes, removing quoted strings and // comments
and looking for a word before an opening parenthesis, the 5,826 version 2
and 873 version 3 texts contained no box, block, cube, cuboid, prism, cone,
frustum, sphere, globe, ellipsoid or torus calls (case insensitive).
Two examples illustrate why the name ball alone is inconclusive.

* [Partdown 2 wrist](https://github.com/elkuku/watch-arm/blob/14eb598d1142a7d31940be04e2ab56c2c2434eba/test-piece/straight-key-design/wrist_test.part.txt#L15-L19),
  23 December 2026, no root licence identified. The ball controls a
  local raise within a sculpt operation.
* [Partdown 3 figure](https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein/blob/4f48cd5388ac74b4878504466ac4fa31ead121da/ontwerp/partdown/dame.part.txt#L7-L15),
  25 December 2026, licence unidentified. The list blends multiple
  fields. Even the equal-diameter entry is part of a blend.

Neither establishes a stand-alone exact spherical B-rep constructor.

In the [case index](../../../results/cases.csv), 67 IDs still require
those four exact constructors. The 48 ordinary constructor checks cover
12 per primitive. The other 19 require a verdict on invalid parameters.
There are five invalid sizes for each of box, cone and sphere, and four
invalid tori with minor radius twice the major radius. A local size
check would bypass the compiler. Preserve the original unsupported
marks until an evidenced constructor can receive the request unchanged.

The [surface reference](https://github.com/pzfreo/partup/blob/96a943ebb4fad09c5cc109e0fdea1924e3c3e8a9/docs/guide/partdown-2/reference/surfaces.md#limb-ball-and-local-raise)
(Apache-2.0, dated and accessed 26 December 2026 UTC) describes the
sculpt operation as sampled or interpolated. A diameter argument on
that brush does not establish an exact sphere primitive.


## One operation on multiple solids

The [Partdown 2 reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md)
(25 December 2026, Apache-2.0) documents binary union and difference.
The same survey found no call names containing union or difference in
either version that supplied an operand collection. A feature pattern
copies a feature. [Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3998-L4088)
supplies individual solids and asks for one operation, then compares
against successive binary operations. Although A ∖ (B ∪ C) and
(A ∖ B) ∖ C agree as sets, authoring the same sequence on both sides
would remove the distinction being tested.

## Subsequent review of translated boxes

The [Partdown 2 repeat review](../../../pilots/v027/translated/README.md)
on 26 December 2026 UTC resolves six of the 21 unions. Springcraft
explicitly defines the translated pattern as a union_all. One repeat
takes every supplied world displacement of the identical extrusion.
The 15 other unions and 33 multi-tool differences remain open.
