# PartUp #146 · Partdown 2 right-face hole

[Compiler handover](https://github.com/pzfreo/partup/issues/146),
26 December 2026 UTC. [Public Partdown 2 syntax and four measured bores](../../../evidence/discovery/dec26/selectors/README.md#partdown-2-qualified-right-face)
establish the distinction between the selected face and the drilling
location. All nine original programs are independent of Springcraft.
No judge outcome or language label changes.

Run the [minimal example](block-2.part) with
`partup build pilots/v2/right-hole/block-2.part -o block.step`.
[PartUp 1ce74656](../../main1ce7/README.md) reports
`5:25: expected ","` at the dot before near. No STEP is written.
This program should drill a radius 1 hole on the X axis through a
10 × 16 × 12 mm block. The cap point (5,2,4) names the face.
The separate (0,0) position determines the bore. Expected volume
is 1920 − 10π mm³, area 944 + 18π mm² and centroid (0,0,0).

## Nine controls

The [record](checks.csv) contains predictions and source hashes.
The same syntax failed on all three sections with diameters 2, 3 and
4 mm. For a section of area A and perimeter P and a centred bore of
radius r, the two end faces each have area B = A − πr². The extrusion
has volume 10B and area 2B + 10(P + 2πr). The two first moments of the
remaining section are unchanged by the centred hole. The last group
clips a 2 × 2 right triangle at the rectangle's upper right. Its area
is 2 and centroid (22/3,16/3), so subtract 44/3 and 32/3 from the
original zero moments. Divide by B for the Y and Z centroid coordinates.

Run the offline check first. With the pinned CLI, the final command
reproduces checks.csv. For any future successful build the checker
requires Quiddity validity and agreement within 1e-7 absolute on
volume, area and all three centroid coordinates.

~~~bash
set -eo pipefail
d=pilots/v2/right-hole
node "$d/check.mjs"
cargo build --locked --release --example inspect_export
w=$(mktemp -d)
for f in "$d"/*.part; do
  n=$(basename "$f" .part)
  if "$PARTUP" build "$f" -o "$w/$n.step" >"$w/$n.log" 2>&1; then
    test -s "$w/$n.step"
    target/release/examples/inspect_export "$w/$n.step" >"$w/$n.mass"
  else
    test ! -e "$w/$n.step"
  fi
done
node "$d/check.mjs" "$w"
~~~
