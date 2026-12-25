# UpPart 0.2.1 black-box checks

[Linux wheel and checksum](https://github.com/pzfreo/uppart/tree/12cd04e0a173ef14056324c901d5ffafc5d57545/wheels)
published 25 December 2026 at 11:17 UTC, build e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc.
The downloaded wheel matched SHA-256
`78bad5859095e8169fb82625c4931371bf20bd1b029c073b16c747adb8e7e0ad`.
Use the wheel's executable as UPPART. From the repository root run

```sh
cargo build --locked --release --manifest-path original/Cargo.toml --features observed --example oval_mass
for src in diagnostics/placed-helix/*.part diagnostics/release021/*.part; do
    dst="target/$(basename "$src").step"
    "$UPPART" build "$src" -o "$dst" && original/target/release/examples/oval_mass "$dst"
done
```

All three [grooves](../placed-helix/issue.md) yield 1091.494937688037 mm³,
as predicted from the first radial moment. This confirms the fix for
[#18](https://github.com/pzfreo/uppart/issues/18) on these examples.

The [local](local.part) and [placed](placed.part) clipped ellipse
are transverse to the spindle. At axial coordinate z the screw
rotates the entire planar section by 2πz/24. Placement rotates and
translates that section before the twist. Both operations preserve
area. The ordinate runs from −2√(1−x²/25) to zero over −3 ≤ x ≤ 1.
Integrate with primitive x√(1−x²/25) + 5 asin(x/5) and multiply by
3 mm travel. Both volumes should be 22.812273135 mm³ to nine decimals.
No benchmark credit.

The [quarter turn](../axis-parabola/quarter-turn.part) now ends at
(0,−6,0) within roundoff (#121) in agreement with the
[public sector evidence](../../evidence/discovery/dec25/README.md)
for #36. The [four ports](../spun-cut/plate.part) now build with
volume 394.3008881569226 mm³, agreeing with 432 − 12π. Reported
[on #59](https://github.com/pzfreo/uppart/issues/59#issuecomment-8064722242).
The [seam split](../axis-parabola/spout.part) still fails with
“a hole lies in no region” and the [nested tool](../nested-cutter/frame.part)
still returns “tool requires source path”. Use the same build command
above with these four inputs. These rechecks leave prior scores intact.

The executable SHA-256 was
`335c2d630dcf8cbbf5ac365a2f9e2076f65b2a9df44fd658802c34efae71a35b`.
The [crown](crown.part) adds a fourfold array of clipped elliptical
sweeps. The [opposing twist](reverse.part) starts at −3, mirrors
the blank and array across XY and discards the negative half.
Reflection preserves volume and area. The reader gives respectively
166.2187245302813 and 166.21872453028132 mm³, and areas
195.77968022040278 and 195.7796802204027 mm². For a prescribed
start profile rotate the source back through the full twist first.

The [flat grid](../skin-grid/skin.part) from #17 now builds. At
12 × 9 × 2 mm the expected volume is 216 mm³ and area is
2(108 + 24 + 18) = 300 mm². The reader gives 216.00000000000003
and 300.00000000000006 respectively. Raising only the two inner
columns by 1 mm in [Ridge](../skin-grid/ridge.part) gives
`skin requires a uniform planar rectangular grid`. This rules out
direct use of the new grid support for curved slabs in this build.
The [spline window](../spline-window/window.part) still needs a
standalone outline (#55). The [101-turn sweep](../transverse-helix/long.part)
still gives `invalid helix pitch or turn count` (#57).

## Gear outline

The [printer evidence](../../evidence/discovery/dec25/README.md#printer-assemblies-at-1152-utc)
motivated [a 26-tooth control](cog.part). With module 2 the pitch
radius is 26 mm. The [Springcraft definition](../../upstream/suite/src/generate/parts.rs#L475-L484)
would give tip radius 28, root radius 23.5 and two root fillets
of radius 0.76 per tooth, plus rational quadratic flanks.

```sh
"$UPPART" build diagnostics/release021/cog.part -o target/cog.step
grep '=CYLINDRICAL_SURFACE(' target/cog.step | cut -d, -f3 | sort | uniq -c
grep -c '=PLANE(' target/cog.step
```

Observed 26 cylinders of each major radius, no fillet cylinders,
and 678 planes including the two ends. The profile uses planar
flank segments. The observed syntax specifies neither a root
fillet nor a conic interpolation law. This difference disqualifies
the shortcut without establishing a compiler defect.

## Joining inclined sweeps

[Oblique control](oblique.part) uses an axis with unit direction
(0.6, 0, 0.8). The second origin is displaced four units along that
axis, exactly two pitches. One transverse disk of radius 0.5 per
axial section over eight units gives 2π mm³. The integral measured
6.283185307157734 mm³. This checks the construction at four turns.
The 128-turn requests in round 82 have their own time limit.
