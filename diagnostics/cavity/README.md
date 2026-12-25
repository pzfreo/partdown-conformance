# Two rim fillets inside a closed cavity

Original Partdown 2 controls for round 70, tested with the
[0.2.0 wheel](../v020/README.md). Each uses the witnessed edge
selection from the [near controls](../near/) twice. The upper
witness stays on the original upper edge after the lower fillet.
Both outputs have a single solid with an oriented inner shell.

* In [inside.part](inside.part), the remaining cylindrical middle
  of the cavity has height 6 and radius 6. Over either rounded end,
  at distance t from the middle, the section radius is
  5 + √(1 − t²) for 0 ≤ t ≤ 1. Integrating disk area gives remaining
  stock volume 11520 − π(216 + 50 + 5π + 4/3) = 10630.799541934883 mm³.
* In [limit.part](limit.part), the two rounds meet halfway through
  the 4 mm height. The void is a cylinder of length 6 and radius 2
  closed by hemispheres. The remaining volume is
  11520 − π(24 + 32/3) = 11411.091454675554 mm³.

The pinned reader returned 10630.799541934883 and 11411.091454675552
mm³ respectively. Reproduce from the repository root:

```sh
folder=$(mktemp -d)
for name in inside limit; do
    "$UPPART" build "diagnostics/cavity/$name.part" -o "$folder/$name.step"
done
cargo run --offline --locked --quiet --release --manifest-path original/Cargo.toml \
  --features observed --example oval_mass -- "$folder"/*.step | grep 'step mass'
```
