# NIRVANA mechanical phoenix, Partdown 2

Houraiji9 and contributors, [revision 467b8b9ab4af63ef9c360819c3a9cdc2702caea6](https://github.com/Houraiji9/nirvana-phoenix/tree/467b8b9ab4af63ef9c360819c3a9cdc2702caea6),
2026-12-23, accessed 2026-12-26 UTC. The [licensing statement](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/LICENSING.md)
assigns both the design sources and CAD exports to [CERN-OHL-P-2.0](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/LICENSE).
The STEP headers also identify that licence. The tree includes 272 individual STEP
files. The [part map](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/validation/inputs/parts.json) identifies the design,
helpers and parameters. The [author's rebuild summary](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/validation/data/source_rebuild.json)
reports agreement on 565 folded assembly solids by mass properties. That is
provenance only. We measured the individual exports below in local coordinates.

| Source | Published STEP | Observation and limits |
|---|---|---|
| [Peg L9](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_08l_t1.part.txt#L9), [tool](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_08l_t1_t1.part.txt#L6-L8), [parent](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_08l.part.txt#L22) | [HD-08L](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-HD-08L_Cheek_feathers_L.step) | Two outward cylindrical supports of radius 2.2 along X at Y=6, Z=−4.5. Circle stations 9, 12.15, 12.95, 13 mm. The blank would end at 13.15, the tool at 13. Supports overlap. Only the joined parent is exported. |
| [Outline L21](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/tl_113l.part.txt#L21) | [TL-113L](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-TL-113L_Tail_plume_inner_cloisonne.step) | 13 planes through the target match the retained profile. |
| [Bed L24 and outline L32](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/tl_121l.part.txt#L20-L32) | [TL-121L](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-TL-121L_Tail_plume_middle_base.step) | 8 planes bound the removed bed and 22 bound the retained outline. Count supporting planes once even if split into several faces. |
| [Internal gear L16](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/dr_01.part.txt#L16) | [DR-01](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-DR-01_Heart_dial_ring_gear.step) | 36 faces each on tip and root cylinders of radius 13.6 and 15.4. 72 cylinders each at flank radii 2.19641376, 3.64615645, 5.15774840 and 6.61070382 mm. One sample leaves the general arc fitting, phase and backlash rules open. |
| [Lip L40 and mouth L63](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/neck_core.part.txt#L22-L63) | [NK-11](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-11_Neck_link_1_core.step), [NK-21](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-21_Neck_link_2_core.step), [NK-31](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-31_Neck_link_3_core.step), [NK-41](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-41_Neck_link_4_core.step), [NK-51](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-51_Neck_link_5_core.step), [NK-61](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-61_Neck_link_6_core.step), [NK-71](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-71_Neck_link_7_core.step), [NK-81](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-NK-81_Neck_link_8_core.step) | All eight pairs of angular intervals and face senses agree. These observations concern positive turns about X. |

For the tapers, transform straight endpoints from the declared seat to world
coordinates. Require both endpoints and (0,0,110) on each supporting plane
within 1e-6 mm. The three paths wind counterclockwise. A step to the left of
a directed segment tests the interior side. With STEP face sense applied,
the outward normal points into the bed and away from the two retained outlines.
No curved interpolation rule follows.

For each neck let a be sweep_from and b be a + sweep_turn. Check the X-axis
planes with normals (0, cos θ, sin θ). The retained lip has θ = a−9°, b+9°
and senses false, true. The removed mouth has θ = a−0.8°, b+0.8° and reversed
senses. For k=1 the lip runs from −83° to 120.821°, a positive 203.821° sweep.
The [measurements](measurements.txt) list lip start/end then mouth start/end.

## Recheck the public pairs

From this directory with Node 24, download only the [manifest](files.tsv)
paths. The [checker](check.mjs) verifies Git blob IDs and sizes before reading
the AP214 entities. No third-party designs are stored here.

```sh
set -eu
dest=$(mktemp -d)
while read -r path hash size; do
  curl -fsSL "https://raw.githubusercontent.com/Houraiji9/nirvana-phoenix/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/$path" -o "$dest/${path##*/}"
done < files.tsv
node check.mjs "$dest" > "$dest/observed.txt"
diff -u measurements.txt "$dest/observed.txt"
```

[Original controls and PartUp tracking](../../../../pilots/v027/phoenix/README.md)
remain separate from the public observations.

[Surface grids](grids/README.md) covers the full 210-file source screen and three additional STEP exports.
