# Solid edit evidence for round 17

Reviewed 25 December 2026 UTC. These results mean that the reviewed
Partdown 2 material does not establish an expression for the requested
operation. They do not assert that no implementation could support it.
The [pilot](../results/pilot17/record.json) and
[expansion](../results/round17/record.json) record the exact requests
under `feature`. Springcraft detects the missing capability before
making the solid. A checked-in base program alone earns no pass.

## Outward solid offset

Springcraft requires all points within the requested distance of an
[existing solid](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L604-L607).
For example a box offset extends the top and bottom as well as the sides,
with cylindrical edge regions and spherical corners. Offsetting the
planar sketch before extrusion cannot produce these boundaries.
The [profile guide](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/profiles.md)
documents offsets of regions. The [feature guide](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/features.md)
also documents plane offsets. Neither establishes a whole-solid offset.

## Whole selected faces

Springcraft [selects one or more faces by points](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L681-L689),
moves each surface along its own normal and trims or extends adjacent
faces. The public [face plate](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v1/face_plate.part.txt#L31-L46)
uses both planar offsets and bounded face offsets. The latter supply a
`within` sketch. No evidence here establishes that this argument may
be omitted or that multiple selected whole faces are retrimmed together.
Inventing a bounding sketch would introduce geometry outside the request.

On 26 December 2026 UTC the [side offset review](../pilots/offset/README.md)
verified seven inward offsets using the unmodified stock sketch as
the mask. These now pass, including both B16 checks. The other 23
requests in this family remain open. This evidence does not establish
a mask for outward growth or simultaneous retrimming of several faces.
Source only, commit 0dfba3935868e6745859b5e3118919f703664e51, retrieved
2026-12-25 UTC, licence unconfirmed, [provenance](discovery/edits/designs.csv).

## Chamfer with two unequal setbacks

The [edge and reference face](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L436-L446)
identify which side receives each independent setback. The
[finishing guide](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/finishes.md)
shows one distance. On a right-angle corner two unequal setbacks give
a cross-section slope of magnitude d₂/d₁, different from 1. Neither a
single-distance chamfer nor successive bevels express that request.

All three guides above are PartUp implementation documentation pinned
to e6ebf4b71843872f512358eb67f0a4e665521980, Apache-2.0, accessed
2026-12-25 UTC. Also see the [public source review](discovery/README.md)
and [edit examples](discovery/edits/README.md). Keep these evidence gaps
open to revision if directly applicable public examples emerge.
