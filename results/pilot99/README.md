# Tight corners and unequal rounds

[The tilted floor](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pivot.rs#L258-L277)
uses the corner radius again on the floor rim. A width w by depth d
rectangle with four rounded corners of radius r has area
wd − (4 − π)r². The [tight top loop](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L2365-L2376)
uses a single finish call. The [wider crease](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crease_run.rs#L682-L699)
asks for a larger tool after the floor edges. Keep the judge's bounded
checks where a ball cannot follow the entire turn.

Eight pilots passed. For fillet-down-the-crease-wider-0b5d404494fde704
the requested second radius is 2.311728635720634 after a radius of 2.
Quiddity returned an ambiguous point at Q10. [OCCT passed](comparison.json)
at 1e-7 using the same seven exports. Each hash and STEP file matched.
Keep the original Q10 failure under review. The other two crease pilots
passed at 1e-7 with the same translation.

Two of the other three requests passed. For
fillet-down-the-crease-wider-479459c24ee00bac the second radius
is 2.000002 after a radius of 2. The [expansion comparison](../round99/comparison.json)
has two Q11 failures. Quiddity lacked answers at 304 of 408 points.
OCCT reported a crease near (−4, −3.385, −4), far from the edited
inside corner. All seven exports matched. Neither result alone
establishes the cause. Keep both cases under review.

Take the first, middle and last sorted IDs in each of the three families.
All 24 pilot files
and 8 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot99/selection.ids target/p99 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round99/selection.ids target/r99 --normals --closest --screw --sweep --sweep-path
~~~

The [read-only follow-up](crease.md) identifies missing or misplaced
ray hits on both readers. It preserves every original mark.
