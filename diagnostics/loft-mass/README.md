# Missing mass on one loft shoulder

Standalone reader handover for the symptom in [Quiddity #790](https://github.com/pzfreo/quiddity/issues/790).
Use Quiddity 0.7.3 from the existing lockfile and the
[UpPart 0.2.1 wheel](../release021/README.md). These original controls
require no Springcraft run. They use the [changing radius tool](../unequal-rounds/README.md)
on just one straight edge. Keep the four Partdown files together.

```sh
cargo build --release --locked --manifest-path original/Cargo.toml --features observed --example oval_mass
out=$(mktemp -d)
for f in base brief; do
    "$UPPART" build "diagnostics/loft-mass/$f.part" -o "$out/$f.step"
    original/target/release/examples/oval_mass "$out/$f.step"
done
```

The [base](base.part) and [tool](noblend.part) take a quarter-circle
spandrel out of an 8 × 8 × 9.1 mm block. Its radius stays at 1.3 for
6.6 mm, rises linearly to 1.9 over 1.2 mm, then stays at 1.9 for the
last 1.3 mm. Subtract the integral of (1 − π/4)r² to obtain

    64 × 9.1 − (1 − π/4) ×
        (6.6 × 1.3² + 0.4 × (1.3² + 1.3 × 1.9 + 1.9²) + 1.3 × 1.9²)
      = 578.3322221871986 mm³

The reader returns this volume. The [second block](brief.part) uses
a [tool with one additional fillet](short.part) at the upper join.
The witness at (0.76,0.38,7.8) is 1.9 from the circle centre in
that plane. The rolling radius is 0.3 mm. The resulting volume will
differ from the base. Both files export a single solid with no
unresolved faces and pass the reader's geometric validity check.

On the second file the first nine faces return mass. Face 9
(`blend1.round_0`, #2017 in this export) returns no mass, no net
refusal and no integration refusal. The entire solid consequently
has no volume or area. Investigate either a missing diagnostic or
a lost integral on that patch. This symptom alone does not establish
which component is responsible. Keep the original checks in force.
