# Trimmed horn ray on Quiddity 0.7.3

Non-scoring reproduction of the [round 66 B26 failure](../../observed/families/coverage/round66/outcomes.csv).
Use the [0.2.0 binary](../v020/README.md) and a fresh output directory.
The script targets its specific entity numbering.

```sh
folder=$(mktemp -d)
for f in observed/families/coverage/round66/cases/horn-tori-2be847034ea1a56e/0[123]-*.part
do
    "$UPPART" build "$f" -o "$folder/$(basename "$f" .part).step"
done
python3 diagnostics/horn-ray/check.py "$folder/03-union.step"
cargo run --offline --quiet --locked --release --manifest-path original/Cargo.toml \
    --features observed --example trace_ray -- \
    -9.238782206049514 -26.37047344658316 -24.98086935840155 \
    0.2994524206366138 0.7116063780905106 0.635566369811822 "$folder"/*.step
```

| Solid | First crossing | Second crossing | Third crossing |
|---|---:|---:|---:|
| Horn | 31.991773665142 | 41.390586586115 | |
| Cylinder | 36.445800513043 | 41.532221349485 | |
| Union, trimmed_hits | 31.991773665142 | 41.390586586115 | 41.532221349485 |

The two intervals overlap. The union should have only the first and
last crossings. The intervening horn exit is 7.695550420 mm from
the first end plane, inside the 14.720961908 mm cylinder, with
0.114109067 mm radial clearance. It is interior to the union.

[Independent check](check.py) uses the quartic
(|p|²)² − 4R²(|p|² − h²) = 0 for the horn, with p relative to its
centre and h the axial coordinate. A rational Sturm sequence counts
two positive roots. Opposite signs bracket one in each interval
(31,32) and (41,42). Both agree with the reader on the uncut horn.

In the union, face #2802 on torus #23 has an inner loop #2800.
Its three reversed edges #247, #942 and #2799 select the torus
parameter curves #178, #723 and #2202 via #180, #725 and #2204.
Their signed winding at the two hits is respectively 0 and −1.
The second point therefore lies in the hole. The check uses the
STEP chart u in [0,2π], v in [−2π,0]. Each cubic span lies in
the hull of four successive controls. The corresponding chord
between successive controls of the polygon lies in that same hull,
including the extra end segments in the first and last hulls.
Each hull box excludes the query point, so deformation to the
control polygon preserves winding. Endpoint gaps are below 1e-8
in parameter space and are closed by short straight segments.

The [reader probe](../../original/examples/trace_ray.rs) identifies
the excess hit on face index 0. The analytic solid and STEP trim
agree that it should be excluded. This isolates a trim measurement
problem independently of the outer spindle sheet in Quiddity #915.
No filtered ray or modified export participates in scoring.
