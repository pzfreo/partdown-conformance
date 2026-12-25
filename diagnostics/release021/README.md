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
