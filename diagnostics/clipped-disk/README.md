# Circular meridians via equal ellipse diameters

Run with the [0.2.0 wheel](../v020/README.md) from the repository root.

```sh
folder=$(mktemp -d)
for name in apple button
do
    "$PARTUP" build "diagnostics/clipped-disk/$name.part" -o "$folder/$name.step"
done
cargo run --offline --quiet --locked --release --manifest-path original/Cargo.toml \
    --features observed --example trace_ray -- 0 0 0 1 0 0 "$folder/apple.step"
cargo run --offline --quiet --locked --release --manifest-path original/Cargo.toml \
    --features observed --example oval_mass -- "$folder"/*.step
```

Using the [ellipse and rectangle intersection](../ellipse-band/README.md)
with equal diameters represents a circle. On this binary the exported
surfaces are revolutions of rational curves. Both controls use the
unchanged pinned reader. Neither contributes to the score.

* [Apple](apple.part) revolves the half-plane clip of a radius 5
  disk centred at −3. With ρ ≥ 0 the cross-section condition is
  (ρ−3)² + z² ≤ 25. The ray from the centre along +X has one exit
  at 8. The reader reports exactly that, with no inner-sheet hit at 2.
  Integrating shells gives 4π ∫₀⁸ ρ√(25−(ρ−3)²) dρ =
  4π [64/3 + 3(6 + 25(π/2 + asin(3/5))/2)] ≈ 1537.740327640776
  mm³. The reader gives 1537.7403276407765.
* [Button](button.part) has radius 5 up to height 7 and a core
  of radius x = 0.001 above it. At additional height s between 0
  and r = 4.999 the radius is x + √(r²−s²). Integrating discs gives
  π(175 + x²r + πxr²/2 + 2r³/3) ≈ 811.544390375264 mm³.
  The reader gives 811.5443903752642.
