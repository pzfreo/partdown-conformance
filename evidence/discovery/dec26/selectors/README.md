# Point selection on named faces

Accessed 26 December 2026 UTC. [PartUp #145](https://github.com/pzfreo/partup/issues/145)
records the public hole evidence. The [nine original controls](../../../../pilots/v3/qualified-hole/README.md)
test the implementation separately.

## Scope

The [source register](files.csv) covers 313 distinct part blobs. Each
observation records a one-based line and enclosing call followed by
the nested call or named argument. The scan skips strings and line
comments. It cannot resolve aliases or prove a language prohibition.
The STEP counts use the complete pinned trees. Only the robot STEP
was measured. No unlicensed source or STEP file is redistributed.

| Public revision | Commit date UTC | Licence found | Version | Parts | STEP paths |
|---|---|---|---:|---:|---:|
| [Arclet](https://github.com/ostapyrih/Arclet-Hardware/tree/6dbb575d8764189f21dd10626367af93492a816a) | Dec 23 2026 | CC BY-SA 4.0 for designs | 2 | 28 | 1 |
| [Laser display](https://github.com/burakcakirer/ee423-rgb-laser-display/tree/62929fa0b9323711b62b86e0cf7d7a4430862823) | Dec 24 2026 | None | 2 | 30 | 1 |
| [Haptic display](https://github.com/eightlines/HapticDisplay/tree/f75510c2f2f20fc60403fc02eaa201b293e2d5f9) | Dec 23 2026 | None | 2 | 14 | 6 |
| [Balance bot](https://github.com/prasodium/balance-bot/tree/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5) | Dec 26 2026 | None | 3 | 25 | 1 |
| [Aprilia](https://github.com/rjbarbour/aprilia-450/tree/49d116f6f936ff28f05a27ac6d7e150a6590200d) | Dec 26 2026 | None chosen per README | 2 | 216 | 0 |

The 288 Partdown 2 files contain 83 point arguments on edge groups.
The single draft argument occurs in a [cut](https://github.com/ostapyrih/Arclet-Hardware/blob/6dbb575d8764189f21dd10626367af93492a816a/consoles/h1/s3/case/source/stick_ring.part#L14).
The board STEP in that tree is a different item. All three shell calls
name openings. No file in either version showed a standalone draft
operation or a chamfer with an along argument.

## Partdown 3 paired measurements

The [robot assembly](https://github.com/prasodium/balance-bot/blob/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5/design/cad/robot.step)
contains three named products corresponding to the three hole calls
with a point on a named face group. The [reader](robot.mjs) verifies
the Git blob, follows product definitions to faces and reads analytic
supports, vertices and circular boundaries in product coordinates.
The [ten measurements](robot.csv) use mm. Each circle is listed as
height@radius. The radius of a cone's support refers to its reference
plane. Use its trim circles for the actual end radii.

* [Battery clamp](https://github.com/prasodium/balance-bot/blob/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5/design/source/clamp.part.txt#L33).
  A top entry at (26,−4) has radius 3 over z = 96.8 to 97.2 and
  a radius 1.7 bore below. The recess depth is 0.4.
* [Keel](https://github.com/prasodium/balance-bot/blob/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5/design/source/keel.part.txt#L60-L62).
  The [frame parameters](https://github.com/prasodium/balance-bot/blob/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5/design/source/frame.part.txt#L48-L53)
  give (±20,−15) in the bottom face coordinates. At (±20,+15)
  the radius is 3.2 from z = −10.5 to −8.5 and 1.7 above it.
* [Training bumpers](https://github.com/prasodium/balance-bot/blob/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5/design/source/bumpers.part.txt#L49).
  The input pair ±(30.5,13.2) appears at ±(30.5,−13.2). From z = −16.5
  to −15 the radius decreases from 3.2 to 1.7. Equal radial and axial
  changes imply a 45° half-angle. The smaller bore continues to −10.5.

These bottom entries reverse local Y and preserve X. The top and bottom
selectors precede the point refinement. The measured positions cannot
decide how the point resolves competing coplanar faces. These examples
do not establish selecting arbitrary side walls for [draft](../../../../pilots/v3/draft-closure/README.md)
or a reference face for chamfer. Keep the 64 draft cases open, including
23 with selected walls on both axes.

## Reproduce from the repository root

~~~bash
set -eo pipefail
d=evidence/discovery/dec26/selectors
node "$d/scan.mjs" | cmp - "$d/files.csv"
curl -fsSL https://raw.githubusercontent.com/prasodium/balance-bot/07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5/design/cad/robot.step | node "$d/robot.mjs" | cmp - "$d/robot.csv"
~~~

## Partdown 2 qualified right face

An [additional eight pinned trees](additional.csv) supplied 180 version 2
and 80 version 3 part paths. Accessed 26 December 2026 UTC. Counts cover
this [follow-up scan](additional-files.csv) only. Earlier studies overlap.
The [hardware licence](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/LICENSE)
applies to autoptis designs. Of the 68 STEP paths, the one measured for
this investigation was the public mech-cat assembly.

Version 2 contains 34 point arguments to edge selectors, two point
refinements in hole calls and one draft argument in an extrusion.
Version 3 contains one chamfer with an along argument in the
[plate](https://github.com/thanhtranarch/T3LabLite/blob/22bf93eb3c79ae6a89b393c8f01d277122b0accd/lite_guard/fixtures/3d_builds/more/plate.part.txt#L7).
The plate repository still has no STEP path. Neither version supplied
a point refinement inside draft or chamfer. The following drilling
observations are separate from the Partdown 3 robot above.

qiaob/3d-resources at dfeb3f64b5474cdd85e5fc1255598ecbba57eb80,
25 December 2026 UTC, [MIT](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/LICENSE).
Both the [forearm](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/mech-cat/source/forearm.part.txt#L15-L17)
and [hind shank](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/mech-cat/source/hind_shank.part.txt#L15-L17)
use a symmetric 2.4 mm extrusion on YZ. The hole target refines the
right face at (1.2,0,3.4). The drilling location is (0,0).

The [public STEP assembly](https://github.com/qiaob/3d-resources/blob/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/mech-cat/model/mech-cat.step)
contains two occurrences of each product. The [read-only extraction](limbs.mjs)
verifies the blob, decodes product names, and follows shape representations
to [cylinders parallel to X](limbs.csv). Face IDs 26375, 29846, 33559
and 36040 each have radius 1.15 mm with y = z = 0 and trim vertices
at x = ±1.2 mm. The 2.3 mm nominal hole therefore follows the drilling
location. The selector point at z = 3.4 is outside the bore. These
examples leave ambiguity handling open. [PartUp #146](https://github.com/pzfreo/partup/issues/146)
has the [independent reproducer](../../../../pilots/v2/right-hole/README.md).

~~~bash
set -eo pipefail
d=evidence/discovery/dec26/selectors
node "$d/scan.mjs" --additional | cmp - "$d/additional-files.csv"
curl -fsSL https://raw.githubusercontent.com/qiaob/3d-resources/dfeb3f64b5474cdd85e5fc1255598ecbba57eb80/print/articulated/mech-cat/model/mech-cat.step | node "$d/limbs.mjs" | cmp - "$d/limbs.csv"
~~~
