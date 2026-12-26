# Draft closure on named end faces

26 December 2026 UTC. Nine original Partdown 3 controls built on
[PartUp 1ce74656](../../main1ce7/README.md) and matched independent
predictions in Quiddity 0.7.3. They have no Springcraft scores. The
[measurements](measurements.csv) identify the source and STEP bytes.

## Which Springcraft inputs could use this?

The [Partdown 2 review](../../../evidence/discovery/dec26/README.md)
found extrusion draft arguments. Springcraft asks for a subsequent
[draft on an existing body](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#draft).
The [public hood](../../../evidence/discovery/placements/README.md)
supports a Partdown 3 draft on two vertical end caps. The
[PartUp guide](https://github.com/pzfreo/partup/blob/1ce7465686495f40186c64ca3e4d331ef01c74fd/docs/guide/partdown-3/index.md#draft-on-an-existing-solid)
(1ce7465686495f40186c64ca3e4d331ef01c74fd, Apache-2.0, dated and
accessed 26 December 2026 UTC) documents selecting one or both caps.
It explicitly describes the parser rejecting point selection.
The guide and CLI results establish implementation behaviour only.

The [64 requests](inputs.csv) all supply a box with +Z pull and z = 0
neutral plane. Springcraft's supplied box alternative extrudes the XY
base to height h. Every one of the 104 witnesses lies halfway up a
side wall, at z = h/2. The named extrusion caps are at z = 0 and h.
For example, [closing-drafts-05a2b454c79d8e04](../../../suite/cases/closing-drafts-05a2b454c79d8e04/base.part)
requires the y maximum wall at z = 2.1098745293351233 mm.
Neither cap contains that point. Changing the extrusion axis or replacing
a witness by a chosen face would change the test. The [earlier point
probes](../drafts-2e65.csv) remain unconfirmed syntax.

| Requested sides | Top survives | Walls meet below top | Angle exceeds 90° |
|---|---:|---:|---:|
| X only | 5 | 13 | 8 |
| Y only | 8 | 7 | 0 |
| X and Y | 11 | 12 | 0 |
| Total | 24 | 32 | 8 |

In the register x0 and x1 denote the minimum and maximum X walls,
likewise y0 and y1. Preserve witness order. With n walls selected
along an axis, that dimension shrinks by n z tan θ. The first dimension
to reach zero sets the closing height. Angles above 90° require refusal.
A selector rejection alone cannot verify that refusal. All 64 remain B.

## Independent controls

The controls use a different, deliberately chosen stock. A centred
12 mm extrusion along X gives vertical end caps, 8 mm depth along Y
and height 10 mm above z = 0. Three symmetric drafts retain the top
(10°, 20°, 30°), three close at a central ridge (45°, 60°, 80°)
and three tilt only the positive end until it meets the unchanged
negative wall (55°, 65°, 88°). This last group checks the tilt sense.

For m tilted ends let s = m tan θ, H = min(10,12/s) and T = 12 − sH.
The XZ section has area A = (12 + T)H/2. Integrating width 12 − sz
and its first moment gives the following checks.

* Volume is 8A. Surface area is 2A + 8[12 + T + H(m sec θ + 2 − m)].
* The centroid height is (6H² − sH³/3)/A. The Y coordinate is zero.
  For m = 2 the X coordinate is zero. For m = 1 the section midpoint
  at height z is −sz/2, so the X centroid is −s times centroid height
  divided by two.
* The retained top gives six faces. Closure leaves five. Every export
  has one valid solid. All five scalar measurements agree within 1e-7
  absolute in mm, mm² or mm³. No judge checks or tolerances changed.

## Reproduction

From the repository root, the first two checks work offline. For a fresh
recording set PARTUP to the pinned executable. STEP hashes can vary
between exports. The checker computes the analytic predictions afresh.

~~~bash
set -eo pipefail
d=pilots/v3/draft-closure
node "$d/inputs.mjs" | cmp - "$d/inputs.csv"
node "$d/check.mjs"
echo "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba  $PARTUP" | sha256sum -c -
cargo build --locked --release --example inspect_export
w=$(mktemp -d)
for f in "$d"/*.part; do
  n=$(basename "$f" .part)
  "$PARTUP" build "$f" -o "$w/$n.step"
  target/release/examples/inspect_export "$w/$n.step" >"$w/$n.mass"
done
node "$d/check.mjs" "$w"
~~~
