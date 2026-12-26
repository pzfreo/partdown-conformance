# Point classification on two chains and two annular intersections

**Retest** — [All four cases passed](../pilots/membership/README.md) on PartUp 0.2.5 with the updated Quiddity measurements. The original reports follow.

Four Quiddity 0.7.3 failures reproduce on the actual judge points.
The [measurements](chain-points.json) include the matching STEP hashes,
all corresponding call numbers and the first zero-based witness for
every combination of expected and reported sides in each sample.
The [probe](../examples/chain_points.rs) compares these exports byte
for byte and checks their inputs against the standalone programs.

| Source and sample | Points | Quiddity unknown | Quiddity wrong side | OCCT wrong side |
|---|---:|---:|---:|---:|
| [Boolean chain](../suite/cases/random-chains-0e59080274b93a96/intersection.part) B9 | 4,096 | 74 | 123 | 0 |
| [Two fillets](../suite/cases/fillet-onto-an-earlier-round-turned-321cdf91dcaa3d74/step-02.part) B15 global | 4,096 | 79 | 1,430 | 0 |
| Same fillets B15 near the blend | 4,096 | 21 | 694 | 0 |
| [Pilot annulus](../suite/cases/clear-inside-the-box-eadc16d7a17acb02/intersection.part) B9 | 4,096 | 63 | 0 | 0 |
| [Expansion annulus](../suite/cases/clear-inside-the-box-d3971312fb012d5d/intersection.part) B9 | 4,096 | 29 | 0 | 0 |
| Total | 20,480 | 266 | 2,247 | 0 |

The primary reader refuses a batch at the first unknown. This diagnostic
continues through all points. OCCT 7.8.1 agreed with the independent
tests and Springcraft everywhere. The original four secondary passes at
1e-7 remain separate from the four primary failures in [round 8](round8/comparison.json),
[round 34](round34/comparison.json), [pilot 40](pilot40/comparison.json)
and [round 40](round40/comparison.json). Retest with a corrected primary
reader before changing any verdict.

## Independent checks

The [scalar tests](../examples/support/chain_sections.rs) project each
world point onto the recorded local axes. The smallest absolute formula
margin over all samples exceeded 0.0002 mm. These are signed membership
tests, so the margin need not equal the shortest distance to the surface.

* The cone radius varies linearly between the two end radii. Check the
  axial interval and radial inequality for each cone. A point must lie
  inside the first and outside the second, or inside the torus where
  hypot(ρ − major, z) < minor. It must also satisfy all six box limits.
* In the turned profile compare ρ with the wall radius on the straight
  interval. Below the wall use the lower circular fillet. Above the
  wall use the upper fillet followed by the spherical crown. At height z
  the right branch of a circle centred at (a,b) reaches
  a + sqrt(R² − (z−b)²). The change to the crown occurs at the end
  angle of the upper fillet. The base and crown bound the height.
* Both annuli have an 8 mm tall stock with a radius 2 mm bore. The
  coaxial radius 2.0001 mm cylinder starts 2 mm below the stock and
  ends 2 mm above it. Thus 0 < z < 8 and 2 < ρ < 2.0001 are necessary
  and sufficient away from the surface. Every sampled point is outside.
  The largest possible interior margin is 0.00005 mm, smaller than
  the observed minimum absolute margin. This check explains the unknown
  answers without claiming that these samples test the thin interior.

## Reproduction

Use the archived PartUp 0.2.4 recording for round 8 and 0.2.5 for the
other three. With the OCCT helper built, pass the case directories in
the order below. Regenerating the four exports from the linked standalone
programs also requires preserving the listed call paths and original
bytes. The replay refuses mismatched hashes.

~~~sh
cargo run --release --locked --example chain_points -- \
  target/cli024/exp8/session-1/*/00030 target/cli025/exp34/session-1/*/00020 \
  target/cli025/p40/session-1/*/00005 target/cli025/exp40/session-1/*/00011 \
  >target/chains.json
diff -u results/chain-points.json target/chains.json
~~~

The pinned Springcraft code supplies the [B9 intersection sample](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L5046-L5097),
[B15 chain sample](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3454-L3488)
and [near-point schedule](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1657-L1706).
