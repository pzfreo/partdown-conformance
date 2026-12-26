# Point contacts and tangent cavities

## Repeated sketch vertex

All 16 edit requests stop on the initial extrusion, before the requested
fillet or chamfer. PartUp 0.2.5 reports a crossing at the shared vertex.
Both programs are supplied for each ID. Only the stock was reached.
[Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs)
supplies one outline visiting the contact point twice. The
[public path reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/paths.md)
(25 December 2026, Apache-2.0, accessed that day) does not establish
the interpretation of this contact as two material regions. Keep B
pending public evidence. A rejection of the stock cannot establish
a required refusal of a later blend.

In the [independent example](point-contact.part) two squares of side
4 meet at (4,4). Their interiors are disjoint. Extrusion by 4 under
the requested interpretation gives volume 128 with four faces meeting
at one edge. Run `"$PARTUP" build results/pilot82/point-contact.part -o target/contact.step`.
No split into separate sketches or Boolean substitution was attempted.

## Tangent void

Eight passed and void-touching-skin-71580825a19fb56d failed B1. The
[paired report](../round82/comparison.json) covers 14 matching export
hashes. Calls 0006 and 0013 are the same difference. A cylinder of
radius 2 and length 6 inside a cube of side 10 touches the side along
a line. The volume is 1000 − 24π and area 600 + 32π. OCCT reports
consistent measures but invalid topology. Quiddity cannot provide mass.
Neither observation alone identifies a compiler defect at a line contact.
Leave this under review. All 88 reached primary programs matched.
