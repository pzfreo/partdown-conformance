# Public edit examples reviewed 2026-12-25

[Inventory with commit links, licences, access dates and SHA-256](designs.csv).
Checked all 20 sources and two published STEP files. Nineteen sources
declare Partdown 2. The anisotropic import example declares Partdown 3
and is excluded from Partdown 2 evidence. Unconfirmed means no licence
could be established for the specific design. No assets are redistributed.

## Direct STEP import

The [tray](https://github.com/avramce/switch-case-airtag-tray/blob/296ec1342782168dcbd7c2d1cb5787c9e107ad17/source/tray.part#L21)
imports a sibling STEP before cutting, adding a patch, opening a bore
and extruding walls. See the [remix and ancestor credits](https://github.com/avramce/switch-case-airtag-tray/blob/296ec1342782168dcbd7c2d1cb5787c9e107ad17/LICENSE.md)
for CC BY-NC-SA 4.0 and the original CC BY attribution.

| Published file | Solids | Advanced faces | Volume (mm³) | Area (mm²) |
|---|---:|---:|---:|---:|
| original_tray.step | 1 | 659 | 21963.234031 | 38189.463538 |
| switch_tray_airtag.step | 1 | 652 | 20888.004534 | 36516.883298 |

Measured the two published files with Quiddity. Independently follow each
STEP CYLINDRICAL_SURFACE to its axis placement and location. At xy
(−32.2, 22) within 0.000001 mm the input has no such surfaces. The output
has radii 16.2, 16.8, 18 and 19.6 mm. The source predicts all four from
(31.9 + 0.5)/2, wall radius minus 1.2, bore plus 1.8 and wall plus 1.6.
This supports editable STEP stock in Partdown 2. It establishes neither
a universal STEP dialect nor the exact semantics of every edit.
HapticDisplay also imports a STEP then cuts it. Arclet shows vector
and frame origins. Those three sources establish spellings only.

[PartUp 0.2.3 reproducer and sibling control](https://github.com/pzfreo/partup/issues/80).
The compiler rejects the STEP path and both origin argument forms.
Keep the adapter tests (archive `842f41482:observed/exchange/README.md`) separate.

## Other edits

The sources also use imported solids and cutters, plane clipping,
outside cuts and opening selectors. An 8 × 6 × 4 box with an open end
and wall 1 compiled on 0.2.3. Adding a wall exception of 2 on the start
face failed at the comma, consistent with [#50](https://github.com/pzfreo/partup/issues/50).
A revolved sleeve compiled until a bounded solid offset was added
([control and probe](https://github.com/pzfreo/partup/issues/53#issuecomment-8073305683)).
These are implementation gaps. No conformance credits follow from these
probes, and neither feature establishes arbitrary face deletion.
