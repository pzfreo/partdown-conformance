# Eight stations of one named cut

Houraiji9 and contributors, NIRVANA mechanical phoenix. Revision
467b8b9ab4af63ef9c360819c3a9cdc2702caea6, 23 December 2026, accessed
26 December 2026 UTC. [CERN-OHL-P-2.0](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/LICENSING.md)
covers the [Partdown 2 source](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/ba_05.part.txt#L13-L33)
and [published STEP](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-BA-05_Crown_hinge_plate.step).
The [part map](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/validation/inputs/parts.json)
links NV-BA-05 to ba_05. [PartUp #150](https://github.com/pzfreo/partup/issues/150)
tracks the documentation finding.

The named depth cut passes through separated lugs. The subsequent spin
has count eight about Z. [Sixteen inward faces](bores.csv) lie on eight
cylinders, each with two full-circle ends per face. In coordinates
rotated back by multiples of 45°, the radius is 1.05 mm, the axis is
parallel to X at y = −40.5 and z = 23 mm, and the two intervals are
[−8.35, −5.35] and [5.35, 8.35] mm. This supports eight total stations,
including the seed. Each station has two separate cuts through material.

The [33 batch differences](../../../syntax-audit/batch-inputs.csv)
have rectangular grids of parallel translated cylinders. A single
rotation orbit places centres at constant radial distance from its axis.
These grids have at least three distinct collinear centres in each row,
which cannot lie on one circle. The pair supplies no evidence for a list
of translated solid tools in one difference. A final STEP also cannot
distinguish sequential cutting from a batch operation. No marks change.

Run from the repository root. The checker verifies all three Git blobs.

~~~bash
set -eo pipefail
d=evidence/discovery/dec26/phoenix/spin
w=$(mktemp -d)
url=https://raw.githubusercontent.com/Houraiji9/nirvana-phoenix/467b8b9ab4af63ef9c360819c3a9cdc2702caea6
for p in source/3d-builds/ba_05.part.txt validation/inputs/parts.json cad/parts/NV-BA-05_Crown_hinge_plate.step; do
  curl -fsSL "$url/$p" -o "$w/${p##*/}"
done
node "$d/check.mjs" "$w" "$w" | cmp - "$d/bores.csv"
~~~
