# Curved sections, 26 December 2026 UTC

The [nine pilots](record.json) use the first, middle and last sorted ID
in each of three geometric groups. The ordinary sections family contains
eight tori and six cylinders. Four near-crest sphere requests form their
own family. The [expansion](expansion.json) covers the five other tori.
The [section review](../../results/sections.md) counts each ID once.

| Group | Pilot | Follow-up | Independent check |
|---|---|---|---|
| Tori | 3 pass | 5 pass | Two closed circles per section |
| Oblique cylinder | 3 fail | Held | One closed loop strays from the plane |
| Near-crest sphere | 3 fail | Held | No curves returned |

The [initial OCCT response](occt-initial.json) and [comparison](comparison-initial.json)
show three cylinder refusals. The two support planes of a cylinder cap
and the query plane can meet along an infinite line completely outside
the cap. The initial helper refused the unbounded parameter interval.
The revised helper checks the trimmed planar face domain for whole
unbounded lines before sampling. It ignores a whole line only when
OCCT classifies its reference point outside that face. A finite
intersection interval still goes through the usual measurement.
This classification assumes OCCT has reported any crossings of the
trim as finite intervals. The [revised responses](occt.json) and
[comparison](comparison.json) show six secondary passes. Neither
revision changes the primary reader.

For the [two torus cuts](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L8859-L8894)
a plane through the axis gives two circles of minor radius r. A parallel
offset z from the central plane gives two concentric circles of radii
R ± √(r² − z²), where R is the major radius. Thus the total lengths
are 4πr and 4πR respectively. The original judge checks these lengths,
closure and boundary membership. No formulas supply points to the worker.

For the [near-crest cases](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/asked.rs#L117-L137)
the exported radius is 5 mm. Plane distances 4.999 and 4.5 mm give
nonzero circle radii 0.099995 and 2.179449 mm. Quiddity returned no pieces
on all three. On the three cylinders the greatest distances to the plane
were 0.000217934, 0.000015371 and 0.000115866 mm in sorted order.
See [all raw endpoint statistics](../../results/section-audit.csv).

~~~sh
d=target/curved-sections
mkdir -p "$d"
for batch in selection expansion; do
  target/release/partdown-corpus run pilots/curved-sections/$batch.ids "$d/$batch" --drawings --normals --closest --cylinder
done
target/release/partdown-corpus second-opinion "$d/selection" "$d/secondary"
cargo run --release --locked --example drawing_audit -- "$d/selection"
cargo run --release --locked --example section_audit -- "$d/selection" "$d/expansion"
~~~
