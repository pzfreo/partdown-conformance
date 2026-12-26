# Near-coincident boxes, B1 mass diagnostics

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

Both failures concern [rotations about the box centre](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L5305-L5319)
of about 10⁻⁹ radians. The nonzero origin compensates for that rotation.
The displacement is smaller than the declared STEP uncertainty of 10⁻⁷ mm.
The [original marks](comparison.json) remain failures on both readers.
The [direct measurements](boxes.json) support a measurement fault in each
case. Retest with corrected readers. There is no basis here to blame PartUp.

| ID suffix | Order | STEP loops, mm³ | First order, mm³ | Quiddity 0.7.3, mm³ | OCCT 7.8.1 signed, mm³ |
|---|---|---:|---:|---:|---:|
| 606d4cb2c19f1ee5 | [A − B](../../suite/cases/near-coincident-boxes-606d4cb2c19f1ee5/difference.part) | 1.1155725e−8 | 1.1155728e−8 | 1.1155726e−8 | −5.62152e−10 |
| 606d4cb2c19f1ee5 | [B − A](../../suite/cases/near-coincident-boxes-606d4cb2c19f1ee5/reverse-difference.part) | 1.1155727e−8 | 1.1155728e−8 | both masses missing | 2.83996e−9 |
| e35f8199cf77a812 | [A − B](../../suite/cases/near-coincident-boxes-e35f8199cf77a812/difference.part) | 2.7602909e−7 | 2.7602906e−7 | 2.7602895e−7 | −1.39127e−8 |
| e35f8199cf77a812 | [B − A](../../suite/cases/near-coincident-boxes-e35f8199cf77a812/reverse-difference.part) | 2.7602908e−7 | 2.7602906e−7 | second mass missing | 7.26372e−8 |

The OCCT helper rejects nonpositive volumes. Its diagnostic command
retains the sign. Both positive reverse readings are below one third
of the loop integral. Quiddity returns no mass for three of four reverse
shells. Combining the more favourable readings would hide these problems.

## Checks independent of the readers

1. Equal box volumes imply equal differences exactly. Subtract the same
   overlap from either operand. To estimate their magnitude, on a pair
   of opposite faces the first-order normal shift has the form uX + vY
   with X and Y uniform on [−1,1] over the face. The coefficients are
   the two off-diagonal rotation entries along the face normal times
   the corresponding half lengths. The sum of the lost depths on the
   pair is the absolute shift to first order. For a ≥ b the sorted
   absolute coefficients, integrating over X gives (a² + b²Y²)/(2a).
   Averaging over Y gives a/2 + b²/(6a). Multiply by face area and sum
   over the three pairs. This estimate omits higher-order terms including
   edge overlaps and is diagnostic only.
2. The [read-only probe](../../examples/box_differences.rs) follows
   MANIFOLD_SOLID_BREP through each closed shell, plane and oriented
   linear edge loop. Adjacent edges share endpoints. Every edge appears
   twice in opposite directions. Loop orientation agrees with face sense.
   The forward shell has 28 vertices, 42 edges and 14 faces. Each reverse
   shell has 14 vertices, 21 edges and nine faces.
3. For each vertex in both input frames, let g be the minimum signed
   clearance to the six walls, positive inside. At an A − B boundary
   min(gA, −gB) must vanish. Reverse the operands for B − A. The largest
   absolute residual was below 2 × 10⁻¹⁵ mm. Edge-line and face-plane
   residuals were below 3 × 10⁻¹⁵ mm. The JSON retains the world bounds.
4. For successive vertices p, q and fixed loop vertex h, sum
   (p−h) × (q−h) around the face. Half the norm gives the planar area.
   Dot the sum with h and divide by six for the signed contribution
   to volume by the divergence theorem. All six shell volumes are
   positive. The two orders differ by less than 10⁻¹³ mm³ in each
   case. This checks the explicit 3D loops, without certifying every
   representation in the STEP file or replacing a Springcraft score.

## Reproduction

Use the PartUp 0.2.4 expansion recording with the OCCT helper built.
The probe checks the standalone input bytes and paired STEP hashes for
calls 0006 and 0007 in zero-based directories 00012 and 00032. It only
reads those four exports. The diagnostic is specific to the planar,
straight-edged, single-loop faces in these files.

~~~sh
cargo run --release --locked --example box_differences -- \
  target/cli024/exp2/session-1/* >target/boxes.json
diff -u results/round2/boxes.json target/boxes.json
~~~
