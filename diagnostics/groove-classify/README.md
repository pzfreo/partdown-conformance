# A point outside a rounded groove is classified inside

Conformance infrastructure investigation on Quiddity 0.7.3 with the
[0.2.1 executable](../release021/README.md). This original unscored
control uses a 16 mm drum and a 1 mm rolling radius.

From the repository root, with PARTUP set to the supplied binary, run

```sh
cargo build --locked --release --manifest-path original/Cargo.toml --features observed \
  --example trace_point --example trace_ray --example oval_mass
dst=$(mktemp -d)/lip.step
"$PARTUP" build diagnostics/groove-classify/lip.part -o "$dst"
tools=original/target/release/examples
"$tools/trace_ray" 0 0 6.03 0.6 0.8 0 "$dst"
"$tools/trace_point" 4.32 5.76 6.03 "$dst"
"$tools/trace_point" 4.362 5.816 6.03 "$dst"
"$tools/trace_point" 4.392 5.856 6.03 "$dst"
"$tools/oval_mass" "$dst" | tail -1
```

| Radius at z = 6.03 | Analytic classification | Classifier |
| ---: | --- | --- |
| 7.20 | In | In |
| 7.27 | Out | **In** |
| 7.32 | Out | Out |

The ray in direction (0.6, 0.8, 0) has one trimmed hit,
`6@7.227397195693486`. The three points lie on that ray. The middle
one clears the boundary by 0.0426 mm radially. Even the distance to
the supporting torus exceeds 0.010 mm.

## Independent construction

In the lower quadrant of the groove the meridian is
q = (8 − 4 sin t, 8 − 2 cos t). The outward unit normal of the
ellipse is n = (−sin t, −2 cos t) / hypot(sin t, 2 cos t).
The rolling centre C = q + n must be at radius 7 for tangency to
the cylinder. Solve 4 sin t + sin t / hypot(sin t, 2 cos t) = 1
on [0, π/2]. Both terms increase, so bisection gives a unique result.

This gives q = (7.112980455666974, 6.049795117944576) and
C = (7, 5.05619790748287). Between C.z and q.z the outside radius is
7 + √(1 − (z − C.z)²). At 6.03 this gives 7.22739719569348.
In this export the torus (#44) and joining circle (#215) agree with
those dimensions. Integrating π times the squared outer radius from
0 to 16 gives 2710.594023822549 mm³, compared with 2710.59402382255
from the STEP reader.

The discrepancy is between classifier and trimmed ray on the same
file. Investigate handling of the trimmed ellipse surface near the
toroidal blend. The untrimmed ellipse would reach radius 7.3098 at
this height. That is a diagnostic lead. No cause is assumed, and
the Springcraft checks and recorded failures stand unchanged.
