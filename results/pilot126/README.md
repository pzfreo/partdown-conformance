# Puck cavities and paraboloid tips

The ten [rounded pucks](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/edits.rs#L431-L455) have no opening.
For wall thickness t the internal round radius is max(round − t, 0).
Five walls stop before the radius and five pass it. All ten stocks
matched their recorded inputs. The complete edit requires a [sealed
shell](../../pilots/v3/README.md#closed-shells).

The six [paraboloids](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L179-L213) stop at the rational
conic in an operand. Replacing a parabolic segment by a circular
arc would change the variation of curvature along the meridian.
See [the profile review](../../evidence/profile-gaps.md).

Use the first, middle and last sorted IDs in each family. All
nine pilots and 7 follow-ups returned unsupported. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot126/selection.ids target/p126 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round126/selection.ids target/exp126 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
