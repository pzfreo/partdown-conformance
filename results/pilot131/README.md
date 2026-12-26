# Brackets, housings and structural sections

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

Take first, middle and last sorted IDs from each of Springcraft's
[brackets, housings and structural sections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L1431).
Preserve the stock and cumulative operations in order. Eight pilots
and all five [follow-ups](../round131/record.json) passed at 1e-7.
All 35 pilot and 19 expansion inputs reached by the judge matched.

The enclosure stopped on the first shell. Its opening point is the
centre of the planar top, (width/2, depth/2, height). Both half spans
exceed 22 mm and the wall is 1.5252 mm, below the 4.9597 mm corner
radius. The [independent rounded opening](../pilot18/README.md)
reproduces the same missing planar opening on 0.2.5
([PartUp #97](https://github.com/pzfreo/partup/issues/97)).
Steps 2–4 were never reached.

~~~sh
"$PARTUP" build results/pilot18/opening.part -o target/open131.step
~~~

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot131/selection.ids target/p131 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round131/selection.ids target/exp131 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~
