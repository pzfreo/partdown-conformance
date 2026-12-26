# Partdown 3 · Newton Labs card holder

[Newton Labs, CC BY 4.0](https://github.com/NewtonCDT/porta-tarjeta-modular/blob/3bc5137b0275bd2afe07711cf971aa611c8f3a2e/README.md#licencia).
Commit 3bc5137b0275bd2afe07711cf971aa611c8f3a2e, committed and accessed
26 December 2026 UTC. [PartUp #145](https://github.com/pzfreo/partup/issues/145#issuecomment-8096076082).
Measurements below refer only to the publisher's paired STEP files.

The [rail](https://github.com/NewtonCDT/porta-tarjeta-modular/blob/3bc5137b0275bd2afe07711cf971aa611c8f3a2e/fuente/funda.part.txt#L48-L52)
uses `edges(rail.back, rail.left + rail.right)` and one 0.9 mm chamfer.
The 26 mm YZ extrusion starts at x = −13. Its back is at
y = 2 × 1.6 + 1 + 0.6 + 3 = 7.8 mm. On the [finished rail](https://github.com/NewtonCDT/porta-tarjeta-modular/blob/3bc5137b0275bd2afe07711cf971aa611c8f3a2e/step/1_Funda.step)
both bevels join (|x|, y) = (12.1, 7.8) to (13, 6.9) at both z limits,
79.6 and 92 mm. Addition selects both ends. Both setbacks are equal.
The [unequal corner requests](../../../../pilots/v3/cap-controls/README.md)
still require a distance per edge or an ordered pair with a reference face.

The [hook](https://github.com/NewtonCDT/porta-tarjeta-modular/blob/3bc5137b0275bd2afe07711cf971aa611c8f3a2e/fuente/gancho.part.txt#L12-L22)
targets `plate.front.near` on a 4 mm XZ extrusion. The
[published hook](https://github.com/NewtonCDT/porta-tarjeta-modular/blob/3bc5137b0275bd2afe07711cf971aa611c8f3a2e/step/5_Gancho_pared.step)
has countersinks at x = 0, z = 54 and 32 mm. Each cone narrows from
radius 4.2 at y = −4 to 2.1 at y = −1.9. One target serves both positions.
The front is an extrusion cap. The [64 drafts](../../../../pilots/v3/draft-closure/README.md)
need side walls at mid-height and a draft accepting those witnesses.
This hole call leaves that question open. No Springcraft verdict changes.

Run `node evidence/discovery/dec26/selectors/newton.mjs /path/to/step`
with both linked files in the directory under their original names.
