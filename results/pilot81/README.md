# Tangent endpoints and tori

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

The nine pilots use three ball-in-ring cases, three horn tori and three
of the five general sweeps ending on an arc. Twelve other cases complete
those groups. Eight ball-in-ring and seven horn cases passed at 1e-7.
One horn failed B26. All five sweeps stopped on the first operand.
The 138 primary files reached matched. The 30 unreached files contain
later Boolean operations. The 19 remaining sweeps have multiple bends.

## No residual straight segment

Use the [same tangent construction](../pilot77/README.md) with b = 0.
The endpoint remains the final tangent point. PartUp 0.2.5 rejected
four cases as exceeding the straight run and one as a zero extrusion.
The independent [oblique](oblique.part) and [right-angle](tangent.part)
controls reproduce both failures. See [PartUp #102](https://github.com/pzfreo/partup/issues/102).
The public syntax establishes a bend and world stations. Endpoint
equality is a specific implementation limitation under review there.

In the oblique control the final vector (4,0,3) has length 5.
The setback 10 sin θ / (1 + cos θ) equals 5 exactly. The circle
centred at (10,0,10) reaches (4,0,18) with radius vector (−6,0,8)
orthogonal to (4,0,3). The radius 1 section sweeps volume
π(10 + 10 atan(4/3)). The right-angle control sweeps π(10 + 5π/2).
Neither needs a final extrusion. Increasing either terminal length
makes a different solid and is excluded from scoring.

~~~sh
"$PARTUP" build results/pilot81/oblique.part -o target/oblique.step
"$PARTUP" build results/pilot81/tangent.part -o target/tangent.step
~~~

## B26 reader disagreement

horn-tori-2be847034ea1a56e retains its failure. The [secondary run](../round81/comparison.json)
timed out measuring an intersection. Its three completed export hashes
matched. The union at call 0003 can be checked independently without
measuring the intersection. From the repository root use the archived
union STEP or rebuild the [standalone union](../../suite/cases/horn-tori-2be847034ea1a56e/union.part).

~~~sh
bash build-occt.sh
cargo run --release --locked --example horn_ray -- path/to/output.step
~~~

Recorded SHA-256 `c8f099a00d9e8d7ee63197bf17d54e4134ec64d25522e47998c787d5b589398f`.
Both readers received these bytes and the original B26 ray.

| Reader | Entry | Extra hit | Exit |
|---|---:|---:|---:|
| Quiddity 0.7.3 | 31.99177366514198 | 41.39058658611498 | 41.53222134948466 |
| OCCT 7.8.1 | 31.991773665141984 | | 41.532221349484693 |

For the ray p(t) relative to the torus origin, write q = p·p,
z = p·axis. The horn has major and minor radius R. Its interior has
q² − 4R²(q − z²) < 0. Substitution of the recorded values and shifting
u = t − 36.934461763 gives, to displayed precision,

    u⁴ − 13.313139252 u² + 15.070847277 u − 197.100298370

This is negative for |u| ≤ 3 since 81 + 46 < 197. Outside that interval
the derivative has the sign of u. The two roots bound the torus interval
(31.991774, 41.390587). For the cylinder, with v = t − 44.169920272,
the squared radial distance less radius squared is approximately

    0.673549953 v² + 6.979202485 v + 13.722840978

Its roots give (36.445801, 41.532221), both inside the cap interval
(29.094599, 54.859462). The extra hit lies strictly inside the cylinder.
The union has two crossings. This is a measuring fault with the original
mark preserved. No tolerance or hit filtering changed.
