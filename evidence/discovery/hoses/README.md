# Spatial tube evidence from public assemblies

The [register](files.csv) pins 25 December 2026 UTC public design
snapshots with dates, links, root licence findings and Git blob IDs.
Nine machine assemblies have 286 Partdown 3 files and nine STEP
exports. A separate revision of the [console project](../edits/designs.csv)
has 11 Partdown 2 files and three STEP exports. Its
[licence](https://github.com/jonathandanforth/z3-m-coupe-parts/blob/fc8cd546b621f0f411f4252ccc08416e573e6f6c/LICENSE)
is CC BY-NC 4.0. Counts are paths and can include previously seen
content. The register does not assert that every design matches a
specific export. No third-party files are redistributed.

- [PartUp #90](https://github.com/pzfreo/partup/issues/90) records
  [spline interpolation and inside wall thickness](issue.md).
- [PartUp #91](https://github.com/pzfreo/partup/issues/91) records
  [placement, pitch and fractional turns](spring.md).

These are version 3 observations. Neither result establishes a
version 2 operation or the prescribed moving section frame for the
35 nonplanar Springcraft path inputs. No conformance score changes.

## Reproduction

Save the files below from their pinned links under their Git blob
IDs in a directory of your choice. Both checkers verify these IDs
before reading the data. No compiler is involved.

- From pneumatic-02-destacking use destacking.step, hose_far.part.txt,
  hose_near.part.txt and compensator.part.txt.
- From pneumatic-38-glueing use glueing.step and hose.part.txt.

~~~sh
python3 -B evidence/discovery/hoses/check.py "$dir"
python3 -B evidence/discovery/hoses/spring.py "$dir"
~~~

Each surface is an exported rational tensor product. Its three
boundary stations in the transverse direction are 120° apart. Their
longitudinal weight rows are unity. Interior longitudinal knots have
multiplicity seven, so the corresponding degree-seven Bézier spans
can be evaluated directly. The checks concern these particular STEP
entities, not an arbitrary STEP parser.

## Partdown 2 console crown

[PartUp #92](https://github.com/pzfreo/partup/issues/92) records
[the 75 grid sites, their parameters and endpoint conditions](crown.md).
Save lid.part.txt and console-lid.step under the blob IDs in the same
register. Run the checker on the published data. The three small
original parser controls can be run separately.

~~~sh
python3 -B evidence/discovery/hoses/crown.py "$dir"
for name in gridcut grid-flat grid-round; do
  "$PARTUP" build "evidence/discovery/hoses/$name.part" -o "target/$name.step"
done
~~~

On PartUp 0.2.4 gridcut stops in the inner plot. Using literal lists
instead reaches the surface keyword, where both versions are rejected.
See the [height net audit](../../../diagnostics/curve-inventory/README.md#interpolation-grids).

## Partdown 3 gear vertices

[PartUp #93](https://github.com/pzfreo/partup/issues/93) records the
[transverse station calculations](gears.md) on three gears from the
same published robotic gripper. From the register, use sun.part.txt,
planet.part.txt, ring_gear.part.txt and robotic-gripper.step. Run
`python3 -B evidence/discovery/hoses/gears.py "$dir"` on those blobs.
The 360 external vertices fit the proposed angular and radial law.
The 480 internal vertices fit the radii but have a systematic angular
difference. Vertex agreement alone does not verify the intervening
edges or establish that this command can replace arbitrary tooth
profiles in Springcraft.
