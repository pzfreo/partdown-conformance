# Common centres for retraced arcs

Reviewed 26 December 2026 UTC. The [Partdown 2 paths guide](https://github.com/pzfreo/partup/blob/30aa4c30c5a099101f3ab23a4dbec81b8f5b87d6/docs/guide/partdown-2/reference/paths.md#arc-by-centre)
(Apache-2.0, accessed that day) gives a centre and a clockwise or
counterclockwise direction for a circular arc. The [Springcraft profile](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/profile.rs#L18-L25)
provides the centre, radius, start and signed sweep in the sketch frame.

Use the common centre when every segment in a loop is an arc of the
same circle and at least one reverses direction. Keep the original
endpoints. This rule applies before compilation. It does not depend
on a case ID or a diagnostic and does not retry a rejection. Every
partial arc must still have a nonzero sweep smaller than one full turn.
The [previous programs](previous) used independently rounded midpoints.
Their [precision audit](../../results/main2e65.md#precision-of-the-two-original-inputs)
shows why three-point reconstruction is unsuitable for exact retracing.

## Independent checks

The [three requests](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L492-L505)
advance to 1.2π, return to 0.8π and advance to 2π. The sector from
0.8π to 1.2π is traversed three times. Each profile therefore violates
the simple boundary condition. All three [pilot](record.json) responses
and [two](../../results/pilot103/center/record.json) plus
[one](../../results/round103/center/record.json) confirmation responses
identify a crossing as invalid input. The unchanged B18 judge credits
that refusal. Two previously unsupported extrusions gain credit.
The revolution already passed and contributes no additional pass.
Three lens edits and three touching curved profiles retained their
1e-7 passes in the pilot. Those six records do not replace earlier marks.

For a positive check on both directions, the [ccw](ccw.part) and
[cw](cw.part) controls start at (5,0) and end at (−4,−3). Closing each
sector through the centre gives volume 25 × (π ± atan(3/4)) mm³ at
height 2. The positive sign gives the major arc. Quiddity measured
94.62734405957694 and 62.452288619912736 mm³ respectively. Both errors
are below 3e-14 mm³.

## Reproduce

Use the [2e65acf4 binary](../../results/main2e65.md#binary) and
Quiddity 0.7.3. From the repository root run the following commands.

~~~bash
set -eu
cargo build --release --locked --bins --example inspect_export
work=$(mktemp -d)
flags=(--normals --closest --screw --sweep --sweep-path)
target/release/partdown-corpus run pilots/center/selection.ids "$work/nine" "${flags[@]}"
for batch in pilot103 round103; do
    target/release/partdown-corpus run "results/$batch/center/selection.ids" "$work/$batch" "${flags[@]}"
    n=0
    while read -r id; do
        cmp "suite/cases/$id/make.part" "$work/$batch"/session-1/*/"$(printf %05d "$n")"/0001/input.part
        n=$((n+1))
    done <"$work/$batch/order.ids"
done
for way in ccw cw; do
    "$PARTUP" build "pilots/center/$way.part" -o "$work/$way.step"
done
target/release/examples/inspect_export "$work/ccw.step" "$work/cw.step"
~~~

For the earlier three-point results use conformance revision
81117efc0. [PartUp #112](https://github.com/pzfreo/partup/issues/112)
still concerns an independently reproducible three-point diagnostic.
It no longer blocks these Springcraft requests.
