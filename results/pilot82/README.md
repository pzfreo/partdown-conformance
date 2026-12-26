# Point contacts and tangent cavities

> The [0.2.7 polygon review](../../pilots/v027/point-contact/README.md) supersedes the point-contact marks below. All 16 now pass.
> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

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
All 88 reached primary programs matched. The following independent check
establishes [PartUp #106](https://github.com/pzfreo/partup/issues/106)
for this case. Both raw failures remain unchanged.

### A line of contact cannot bound a planar opening

In the [generator's local coordinates](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/cuts.rs#L372-L425)
the cylinder runs along y between 2 and 8. On the cube wall x = 0,
the closed cross-section condition becomes 4 + (z − 5)² ≤ 4. Thus only
z = 5 touches the wall. No open subset of the plane has been removed.

The [standalone difference](../../suite/cases/void-touching-skin-71580825a19fb56d/difference.part)
exports a planar face #342 with inner bound #341. Its loop #340 traverses
#321 in reverse and #338 forward. Both edges have endpoints #302 and
#304 and the same supporting line through #305 in direction #47. The
loop retraces its entire length and encloses zero area. Yet #431 declares
a manifold solid. This conclusion follows from the explicit 3D entities,
independently of either reader's mass result.

### Independent reproduction

[contact.part](contact.part) subtracts a radius-one cylinder of length
four from a cube of side eight. The axis is at x = 1, y = 4. The same
error appears on planar face #333 with edges #312 and #329. Shift the
axis to x = 1.5 for a positive-clearance control. Both have volume
512 − 4π mm³. Only the tangent input produces the retraced inner loop.
A correct compiler must avoid declaring an invalid manifold. If the
contact cannot be represented, a diagnostic is preferable to successful
invalid export. The control is never substituted for the requested case.

With [PartUp 0.2.5](../partup-025.md) and OCCT 7.8.1, run from the
repository root. The script checks hashes before using entity numbers.

~~~sh
bash build-occt.sh
bash results/pilot82/contact.sh >target/contact82.json
diff -u results/pilot82/contact.json target/contact82.json
~~~

To reuse the archived Springcraft exports, pass the original case
directory `target/cli025/exp82/session-1/*/00012` to the script.
The [diagnostic record](contact.json) matches a fresh build. The
read-only OCCT query `wire_trace` lists parent face and wire indices
starting at one. Both tangent cases report BRepCheck_SelfIntersectingWire
on face 6, wire 2. The control passes the OCCT validity check. The
scoring worker never requests this extra query.
