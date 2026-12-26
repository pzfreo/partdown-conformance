# Clipped sketch profiles, 26 December 2026 UTC

The original audit looked for an individual rational arc. These complete
closed outlines have exact Partdown 2 sketch expressions. The translator
checks the ordered lines, conic endpoints, weights and tangent intersections
against the original input encoding using Springcraft portable trigonometry.
It never fits arbitrary control points. It receives no family or case ID.

The [Partdown 2 profile reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/profiles.md)
and [feature reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md)
are Apache-2.0, dated 25 December 2026 and reviewed 26 December UTC.
See also the earlier [sketch clipping controls](../../evidence/discovery/meridians/README.md).
The measured exports here check implementation only.

## Nine pilots and three additional requests

* All three [groove pilots](../../results/pilot123/clipped/record.json)
  and the [remaining three](../../results/round123/clipped/record.json)
  passed the original judge at 1e-7. The [meridian](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bodies.rs#L435-L465)
  is a 6 by 12 rectangle minus the part of a 6 by 3 ellipse inside it.
  Its centre is (6,6). Revolve this sketch, then use the requested
  near-point selector and radius in the [fillet](../../suite/cases/fillet-groove-mouth-28154eeb7b1a8a61/edit.part).
  The removed half ellipse has area 9π/4 and first moment about the
  spindle 6·9π/4 − 9. The stock volume is 432π − 2π(6·9π/4 − 9).
* Three [truncated prisms](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/faces.rs#L480-L497)
  use the ellipse with semiaxes 5 and 3 intersected with a rectangle
  ending at x = 4. Integrating the vertical chord up to that cut and
  extruding 6 gives volume 90(π − acos(0.8) + 0.48).
* Three [half balls](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/faces.rs#L437-L451)
  use equal semiaxes 4, with a rational quarter circle of weight 1/√2.
  The through point is (2√2,−2√2). Revolving the quadrant gives 128π/3.

The six deletion requests remain B. Springcraft stopped at its operation
gate without calling the worker. Separate stock builds verified the
[volumes](controls.csv) with Quiddity. The missing operation deletes
the flat face and continues the adjacent curved surface. These controls
give no credit for deletion. The [original nine-case report](record.json)
includes all six unsupported marks. The pilot123 report is an extract
of its three groove cases with the original run metadata.

## Reproduction

Use the pinned PartUp 0.2.5 CLI and Quiddity 0.7.3 with fresh output paths.

~~~bash
set -eu
cargo build --locked --release --bins --example inspect_export
flags=(--normals --closest --screw --sweep --sweep-path --cylinder)
p=pilots/clipped
target/release/partdown-corpus run "$p/selection.ids" target/clip9 "${flags[@]}"
target/release/partdown-corpus run "$p/expansion.ids" target/clip3 "${flags[@]}"
bash "$p/controls.sh" target/clip9 target/clip3 target/clipbases >target/controls.csv
cmp target/controls.csv "$p/controls.csv"
~~~
