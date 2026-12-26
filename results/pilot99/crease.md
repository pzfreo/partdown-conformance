# Wider crease reader diagnostics

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

On 26 December 2026 UTC the [probe](../../examples/crease_probe.rs)
replayed the [pilot](crease.json) and [follow-up](../round99/crease.json).
It checks each final export against the original SHA-256 for call
0005. The two remaining calls build the comparison zone and
difference. The probe uses the worker's existing read-only measurement
functions and the original [Springcraft scanner](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/sound.rs#L126-L286).
No geometry is changed or re-exported.

| Second radius r | Primary Q10 | Primary Q11 | Secondary Q10 | Secondary Q11 |
|---|---|---|---|---|
| 2.311728635720634 | Ambiguous | 276 missing normals | 0 of 8,144 wrong | 0 missing, no crease |
| 2.000002 | 0 of 8,155 wrong | 304 missing normals | 1 wrong, allowed | 0 missing, one reported crease |

Each scan starts with 408 points. The pilot retains its Quiddity
failure and OCCT pass. The follow-up retains both failures. This
diagnoses reader faults. Neither case has a verified primary pass.

## Point limits

Springcraft's [room](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crease_run.rs#L421-L466)
has an open corner above the floor. In the column 0 < x,y < r,
the last ball of radius r centred at (r,r,r) and the vertical
cylinder above its centre must remain clear. The disputed points
are also clear of the two earlier floor rounds. For z below 2
each horizontal coordinate exceeds 2 − √(4 − (z − 2)²).
The [regression](../../tests/results.rs) checks the points against
these limits. In the pilot Quiddity returned two inside and four
unknown answers where OCCT and the limits require outside. In the
follow-up OCCT classified one clear point as inside. The judge's
existing allowance for one discrepancy applies.

## First hits without normals

Both exports label the last patch as an outer spindle face with
DEGENERATE_TOROIDAL_SURFACE and the final flag true. The axis is
vertical through (r,r,2). Let ρ = hypot(x − r, y − r) and R = r − 2.
The selected sheet satisfies hypot(ρ − R, z − 2) = 2. The other
sheet satisfies hypot(ρ + R, z − 2) = 2. Every missing normal
was requested at a first hit attributed to Quiddity face 12.

* For the pilot, STEP face #741, all 276 hits satisfy the excluded
  sheet equation within 1e-7 mm and miss the selected sheet beyond
  that distance. See [Quiddity #915](https://github.com/pzfreo/quiddity/issues/915).
* For the follow-up, STEP face #715, R is about 0.000002 mm. All
  304 hits satisfy hypot(ρ, z − 2) = 2 within 1e-7 mm and lie
  farther than 1e-7 mm from both sheet equations in this residual
  test. This describes the measured points. It makes no assumption
  about the algorithm used by the reader.

## Why OCCT reported an outer edge

The follow-up trace identifies the two adaptive rays whose final
hits average to the reported crease at (−3.999794, −3.384918,
−3.999929) mm. The hits are on x = −4 and z = −4 and the two
reported normals are perpendicular. Both rays start in the open
room above the floor. With direction (−1,−1,−1)/√3 both reach
z = −1 inside the block before either can reach an outside wall.
The original limits and OCCT agree on outside at the starts and
inside at z = −1. Yet each OCCT ray returned just one crossing
at distance greater than 12 mm, beyond the interior witness.
An earlier entry crossing is missing. The outer edge cannot
establish a defect at the inside corner.

## Reproduction

Set P99 and R99 to the archived run directories. Place the probe
beside the OCCT helper so the worker can find it. From the repository
root with Quiddity 0.7.3 and OCCT 7.8.1 run

~~~sh
bash build-occt.sh
cargo build --release --locked --example crease_probe
cp target/release/examples/crease_probe target/release/crease_probe
target/release/crease_probe results/pilot99 "$P99"/session-1/*/00000/0005/output.step >target/pilot99-trace.json
target/release/crease_probe results/round99 "$R99"/session-1/*/00000/0005/output.step >target/round99-trace.json
cmp results/pilot99/crease.json target/pilot99-trace.json
cmp results/round99/crease.json target/round99-trace.json
cargo test --locked --release --test results wider_crease_probes
~~~
