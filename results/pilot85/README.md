# Sweeps with different path requirements

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

The [source review and mathematical argument](../../evidence/discovery/syntax-audit/paths-and-matrices.md)
refer to the [individual radii, twist and control counts](../../evidence/discovery/syntax-audit/path-and-matrix-inputs.csv).
Use the first, middle and last sorted IDs from the remaining 19
two-bend sweeps, the 24 curved spline sweeps and the eight straight
twisted sweeps. The first 11 general sweep IDs were already covered in
rounds 77 and 81. Keep their original marks.

Each twisted sweep uses a disc of radius 0.5, centred 1.5 from the
spindle in a plane normal to the spindle, and axial travel 10. The
disc rotates through 4, 16, 64 or 128 turns as it moves. Every
horizontal slice in local coordinates has area π/4. Volume must be
5π/2 regardless of the number of turns. The transverse plane at
each axial position is distinct, so the sections do not intersect.
An axial profile used as if this were a screw thread would describe
a different solid. No approximation by a sequence of loft sections
is permitted.

Use the sweep_path capability only on recordings that enable it.

~~~sh
target/release/partdown-corpus run results/pilot85/selection.ids target/p85 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round85/selection.ids target/r85 --normals --closest --screw --sweep --sweep-path
~~~

## Independent check

[Four-turn control](../../evidence/discovery/syntax-audit/spindle.part) starts on XY and advances by
4 × 2.5 along Z. Its centroid is (0,0,5) by averaging the moving
centre over four complete turns. PartUp 0.2.5 built the STEP.
Quiddity 0.7.3 found one valid solid with volume 7.853981633944522,
centroid within 1e-14 per coordinate and no unresolved faces. This
checks the mapping separately from Springcraft's Boolean tests.

~~~sh
partup build evidence/discovery/syntax-audit/spindle.part -o target/spindle.step
cargo run --release --locked --example inspect_export -- target/spindle.step
~~~

## Pilot results

Both 64-turn sweeps and the 16-turn sweep passed at 1e-7 on PartUp
0.2.5. All 24 primary programs were reached and matched byte for byte.
The three unequal-radius pilots and three control-spline pilots returned
unsupported. They remain B because the public signatures reviewed do
not establish the requested path semantics in either version.

## Family expansion

The other 16 unequal-radius and 21 spline cases gave the same
unsupported reasons. Both four-turn cases and the other 16-turn
case passed at 1e-7. The two 128-turn cases reached the 60-second
limit in the volume call on A after both operands were exported.
Across the pilot and expansion, 52 of the 64 primary inputs matched
the recorded files. The 12 unreached Boolean programs belong to
the timeouts. Neither timeout is a compiler attribution.

The first diagnostic replay computed both readers' properties within
the timed make call. It timed out before writing comparable hashes.
The corrected worker records the hash before any OCCT measurement and
only logs properties returned by the requested reader. Replaying the
two misses with the unchanged limits produced [two OCCT check
timeouts](../round85/comparison.json). Four operand files matched the
original exports byte for byte. Quiddity timed out on volume, OCCT
on the first check request while loading the STEP. The reports give no basis to certify or reject either
128-turn solid. The official marks remain Quiddity timeouts.

The [isolated measurements and STEP knot checks](../reader-stages.md#twisted-sweeps)
distinguish file loading from the first OCCT request on both 128-turn files.
