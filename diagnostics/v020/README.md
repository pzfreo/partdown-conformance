# UpPart 0.2.0 black-box controls

The [Linux binary wheel](https://raw.githubusercontent.com/pzfreo/uppart/02381d3ee640f7f53c2fac61a813be43a8e2ab4d/wheels/uppart_cli-0.2.0+g20a73caa3a9642e2a360c5671e3bf658e283296c-py3-none-manylinux_2_35_x86_64.whl)
was frozen on the binary-artifacts branch on 2026-12-25 UTC, commit
02381d3ee640f7f53c2fac61a813be43a8e2ab4d, for compiler revision
20a73caa3a9642e2a360c5671e3bf658e283296c. Verified the supplied
SHA-256 digests before black-box use.

* Wheel `ceeb81d7d67c531ea4a1f23a69a4734172e7cab36045947285b7717cc8b25138`
* Executable `4037c2229aa746630f6d72c14d67afca7d38f979140df84e2497c1d65fb8335c`

Run `"$UPPART" build diagnostics/v020/placed.part -o target/placed.step`.
The half-ellipse control from [#14](../ellipse-band/README.md) and
this displaced copy each give one geometrically valid solid. Quiddity
0.7.3 solid_mass returns None for the XZ version and a volume of
603.1857894892402 mm³ for the tilted copy, consistent with 192π.
The washer gives 125.66370614359177 mm³ against 40π. Retain the exact
input frame in every scored case. The reader discrepancy is unresolved.

Both #15 horn placements, #16 edge additions, #17 skin grid, #18
tilted cut and #19 saddle chamfer still fail to build. The standard
#18 sketch builds. These issue numbers were closed upstream by the
time of the check. Only this specific artifact was tested. The #20
frustum, #21 chamfer, #22 positive and #24 named root still fail.
No control contributes to the Springcraft ledger.

## Five rigid placements of the same spheroid

From the repository root with the pinned binary in UPPART, run

```sh
mkdir -p target/oval
for f in diagnostics/ellipse-band/oval-turn.part diagnostics/v020/placed.part diagnostics/v020/same.part diagnostics/v020/shift.part diagnostics/v020/tilt.part; do
    "$UPPART" build "$f" -o "target/oval/$(basename "$f" .part).step"
done
cargo run --quiet --release --offline --locked --manifest-path original/Cargo.toml \
  --features observed --example oval_mass -- target/oval/*.step
```

Revolving the half ellipse gives equatorial radius a = 6 and polar
radius c = 4 mm. Integrating discs gives V = 4πa²c/3 = 192π mm³.
Integrating the surface of revolution gives
A = 2πa²(1 + (1 − e²) atanh(e)/e) = 356.0029494877654 mm²
where e² = 1 − c²/a². Symmetry gives half that area per quadrant
swept through a full turn.

All five imports have one geometrically valid solid and no unresolved
faces. Only placed (shifted and tilted) returns both expected values.
For oval-turn, same (explicit XZ), shift and tilt, face 1 has area
178.0014747438827, face 0 has no mass and neither shell nor solid
has mass. integration_refused is false on both faces and
solid_volume_refused is false. This isolates a frame-sensitive
measurement symptom. Export and reader causes remain to be distinguished.

## Exact translation pair for Quiddity 0.7.3

Related open report [Quiddity #790](https://github.com/pzfreo/quiddity/issues/790)
describes missing face mass at poles with neither net nor integration
refusals. This control reproduces that symptom on two quadrant sweeps.

```sh
mkdir -p target/oval-pair
"$UPPART" build diagnostics/v020/large.part -o target/oval-pair/large.step
python3 diagnostics/v020/translate_control.py
cargo run --quiet --release --offline --locked --manifest-path original/Cargo.toml \
  --features observed --example oval_mass -- target/oval-pair/origin.step target/oval-pair/moved.step
```

The diagnostic script only accepts the nine expected 3D points of
the original radius 30 × 20 control within 1e-12 mm of their integer
coordinates. It writes two new files with exact integer coordinates.
They differ only by adding (10,15,5) mm to every 3D point. Directions,
weights, surface parameters, trims, topology and units are identical.
No Springcraft input or output is used.

Both imports are valid with no unresolved faces. At the origin face 0
has no mass and the solid has no mass. After translation both areas
are 4450.036868597068 mm² and the solid gives 75398.22368615503 mm³
and 8900.073737194136 mm² as expected from 24000π and 25 times the
small control area. Neither face reports a net or integration refusal.
This establishes translation sensitivity in the reader independently
of how UpPart rounds coordinates. Individual pilot failures may have
other causes. Keep the scored files and pinned reader unchanged.

## Reflecting the meridian

Build [reflected.part](reflected.part) with the 0.2.0 wheel and
measure as above. Its sketch changes the clipping rectangle centre
from (4,0) to (−4,0) relative to oval-turn.part. This rotates the
meridian by π around the axis and preserves the complete revolution.
At the same XZ origin, this representation yields volume
603.1857894892405 mm³ and area 356.0029494877655 mm². The right half
still lacks face mass. As in the integer translation pair, no scored
STEP is edited. Round 65 uses the left half consistently across
all unequal-axis inputs, including every moved operation.
