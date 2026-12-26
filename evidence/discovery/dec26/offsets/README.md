# Offset operations in Partdown 2

Two [Let Azan Code designs](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/LICENSE), MIT,
commit fa2d53449a3dfe7c8356695c60f2af1f716740a7, 23 December 2026,
accessed 26 December 2026 UTC. Measurements use local coordinates
in the two public STEP assemblies. All lengths are in mm.

* [Brass crest](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/kinetic-wave-sculpture/source/crest.part.txt#L11-L16) offsets a rounded
  polygon outward by 5, subtracts the original, clips the band and
  extrudes it symmetrically by a total of 34. The [assembly](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/kinetic-wave-sculpture/kinetic-wave-sculpture.step)
  has two concentric pairs in this product. Radii 56 and 61 share
  (y,z) = (33.3284818,413.6089907). Radii 100 and 105 share
  (−4.8668827,363.1253491). All four cylindrical faces end at x = ±17.
* [Glazing](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/skyscraper-earthquake-test/source/glazing.part.txt#L8-L20) offsets a notched
  rectangle inward by 3. From the [storey dimensions](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/skyscraper-earthquake-test/source/storey.part.txt),
  the rectangle has half dimensions 240/2 − 14 = 106 and 224/2 − 14 = 98.
  Removing a 40 square centred on each corner gives four reentrant
  corners at (±86,±78). In the [assembly](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/skyscraper-earthquake-test/skyscraper-earthquake-test.step)
  the only curved faces of Glazing are four cylinders of radius 3
  centred exactly there to seven decimal places. They run from z = 0.3
  to 0.3 + 115 − 12 − 2 × 9 − 0.6 = 84.7.

The signed distances affect the planar boundaries. The extrusion limits
remain as specified. Neither pair supplies an operation that grows an
existing solid in every direction.

Run `node evidence/discovery/dec26/offsets/check.mjs /path/to/assemblies`
with both linked STEP files under their published names. The check pins
each Git blob and follows the product to its shell and trim vertices.
[PartUp #158](https://github.com/pzfreo/partup/issues/158) tracks the findings.

## Implications for the frozen unsupported requests

The [inventory](../../../../suite/inventory.csv) identifies 149 requests
by the gap “no direct offset mapping”. Six overlap the hold register and
are excluded from this analysis. Of the other 143, 103 request a direct
offset, 20 offset after a cut and 20 offset twice.

For instance, offsets-1681f232cbb71b96 has a box from z = 0 to
2.3706902982821068. By the [distance definition](../../../../upstream/doc/api.md#offset)
a 1.5085667222704593 offset includes the point directly above the middle
of its top at z = 3.8792570205525661. An expanded sketch extruded to the
original height misses that point. Changing the extrusion depth would
still miss the requested spherical corner geometry. Keep the gap open.

## Partdown 3 refresh

Reviewed 26 December 2026 UTC. The [Yeti project](https://github.com/Nrico/yeti-buddy/tree/f5bb5b34d0fefb7677b1a9b5a45fd426fbe426d8/design)
([MIT](https://github.com/Nrico/yeti-buddy/blob/f5bb5b34d0fefb7677b1a9b5a45fd426fbe426d8/LICENSE),
26 December) retains the same feet and body sources as the
[earlier inventory](../files.csv). Only the chassis changed among eight
part files. The two sculpt slabs still take planar regions and depth.
There is no STEP in this revision. The [Polo mount](https://github.com/Youngermaster/polo-phone-mount/tree/300a91813422877d443b099aac60f72f4a7a9b2d/cad)
([CC BY 4.0](https://github.com/Youngermaster/polo-phone-mount/blob/300a91813422877d443b099aac60f72f4a7a9b2d/README.md#licence),
26 December) has 14 part files. None uses a whole-solid offset or
a slab with a height grid. These searches leave the [121 slab cases](../slabs/README.md)
open. No Partdown 3 marks or language exclusions follow.
