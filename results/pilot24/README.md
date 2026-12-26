# Tight fillet chains with normal queries

On 26 December 2026 UTC PartUp 0.2.5 and Quiddity 0.7.3 passed all
[nine pilots](retest/record.json) and [17 further chains](../round24/retest/record.json)
at 1e-7. The six controls are mixed corners and rounded boxes. The
[original pilot](record.json) and [expansion](../round24/record.json)
used PartUp 0.2.4 and omitted normals. All 20 tight chains explicitly
skipped Q11 and Q13 in those runs.

The [generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/robust.rs#L149-L162)
asks for a fillet larger than the stock corner radius. Near each turn
Springcraft permits a range of solutions. The normal-enabled runs check
continuity and symmetry alongside the original volume and point tests.
Q11 found no creases in 78,493 rays and answered all 12,446 sampled
points. Q13 found no discrepancies in 12,446 moved-ray comparisons.
The [source manifest](sources.csv) records both stock and edit files,
checked byte for byte against the suite, and their corresponding exports.
These are confirmations of existing passes.

~~~sh
work=$(mktemp -d)
for group in pilot24 round24
do
  target/release/partdown-corpus run "results/$group/retest/selection.ids" \
    "$work/$group" --normals
done
~~~
