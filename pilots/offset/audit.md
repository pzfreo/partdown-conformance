# Which face offsets can reuse the stock sketch?

26 December 2026 UTC. The [95 requests](../../results/face-offsets.csv)
include seven [inward walls](README.md) and five [lowered shelves](closing/README.md)
that passed. A [perpendicular projection](projection/README.md) subsequently recovered one low shelf and two outward walls. The table below describes the original 83 gaps. 80 remain B. [Nine outward controls](outward/README.md) verify how the mask affects three groups. The descriptions below identify what
would justify another pilot. They do not establish language exclusions.

[Springcraft](../../upstream/doc/api.md#offset_faces) moves the selected
surfaces together. Its [adapter contract](../../upstream/doc/contract.md#what-an-adapter-may-do)
preserves the operation and witnesses. The public [Partdown 2 guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/drilling.md#raise-or-recess-part-of-a-side)
(PartUp, Apache-2.0, accessed 26 December 2026 UTC) describes one side
referenced through an indexed outline, a point inside the target face and
a projected mask. Our successful edits use the original profile unchanged.
For an extrusion of region P along the positive local Z axis the projection
of that profile only reaches points whose local XY coordinates lie in P.

| Open requests | Count | Evidence needed |
|---|---:|---|
| [Raise low shelf, fill slot](../../upstream/suite/src/generate.rs#L8948-L9018) | 9 + 10 | An unmasked full side. In the first case the extra strip has area (w−s)(high−low). In the second it has area (b−a)(h−floor). Both interiors lie outside P. |
| [Outward wall](../../upstream/suite/src/generate.rs#L7967-L8041) | 3 | The same general operation would reach two L recesses and one box wall. The original projection misses the added layer. |
| Cylindrical wall | 15 | A selector for the entire curved wall on a native cylinder. Two shrink and 13 grow. The guide's indexed path example supplies no outline index on this primitive. |
| Multiple box faces | 5 | One simultaneous selection of two or three faces. Repeated edits would change the stock seen by later selections. |
| [Five walls and two caps](../../upstream/suite/src/generate/faces.rs#L570-L614) | 6 | All seven faces move inward together. The chamfer leg reduces to max(0, 0.6−(2−√2)t) as the side planes move in by t and the diagonal support by √2 t in x+y. A single side recess cannot move both caps. |
| [Merge two holes](../../upstream/suite/src/generate/faces.rs#L623-L677) | 2 | Both cylindrical faces expand to radius 6 at separation 10. The mask example has one outline. The stock has three loops and the holes must intersect. |
| [Sphere loses flat](../../upstream/suite/src/generate/faces.rs#L678-L710) | 2 | Select only the spherical surface. The fixed plane at 4.5 must disappear when the radius drops to 4. The generating half-profile does not cover the full spherical layer. |
| [All faces past closure](../../upstream/suite/src/generate/faces.rs#L768-L948) | 14 | Joint movement of every selected surface through a change of adjacency on extruded or revolved stock. |
| [Cap through floor, shelf beyond top](../../upstream/suite/src/generate.rs#L9683-L9724) | 5 + 5 | A direct cap offset or an outward shelf edit that reaches the specified distance. Mask clipping or an unsupported selector could hide the intended invalid distance. |
| [Point above cap](../../upstream/suite/src/generate.rs#L9841-L9860) | 7 | Selection by the supplied point alone. No face contains it. Choosing an indexed side would supply an extra answer to the selector. |

## Reproduction

From the repository root run
`cargo run --locked --release --example face_offsets | cmp - results/face-offsets.csv`.
The [audit](../../examples/face_offsets.rs) reads the current case index and
original request records, checks the invalid distances and off-body points,
and checks every classification against its reviewed outcome. Record paths
are relative to results/. No compiler invocation, rejudging or score change.
