# Direct Partdown 2 operation checks

Independent examples on [PartUp 0.2.1](../release021/README.md).
These are controls without benchmark credit. The ordinary Partdown 2
forms are pinned below. No version 3 features are assumed.

* The [three witnesses and two witnesses](../edge-addition/issue.md)
  reference public Partdown 2 programs by rjbarbour, commit
  5a8b660c69e1249ff3312cb75b626481f515745f, 25 December 2026 UTC,
  no detected root licence. On this wheel both programs now build.
  Removing three 2 mm corner spandrels along a length of 5 gives
  1860 + 15π mm³. Two 2 mm equal chamfers remove 20 mm³ instead.
* [Top opening](https://github.com/simonfelding/workshop/blob/f4bff3b56ee31a625cb9334ee0bdcc91d29c1603/projects/madpakkemaskine/cad-two-rings/base.part.txt#L12)
  and [bottom opening](https://github.com/simonfelding/workshop/blob/f4bff3b56ee31a625cb9334ee0bdcc91d29c1603/projects/madpakkemaskine/cad/camera_bar.part.txt)
  at f4bff3b56ee31a625cb9334ee0bdcc91d29c1603, 24 December 2026 UTC,
  no detected root licence. See the [earlier register](../../evidence/discovery/candidates.csv)
  for file hashes. A later refresh returned 404 for this repository.
  Remove the top face with a unit wall and floor. The radius-3,
  height-5 cup loses a cylinder of radius 2 and height 4. Adding
  a unit lid gives a closed void with the same inner dimensions.
* [Parallel profiles](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L34-L45)
  at 0dfba3935868e6745859b5e3118919f703664e51, 25 December 2026 UTC,
  no detected root licence, use the sketch function offset. The
  examples below test its positive parallel on circles and rectangles.
  This establishes no call for offsetting a solid directly.

| Program | Volume from dimensions in mm³ | STEP integral in mm³ |
| --- | --- | ---: |
| [Three fillets](../edge-addition/three.part) | 1860 + 15π | 1907.1238898038475 |
| [Two chamfers](../edge-addition/two.part) | 1900 | 1900.0000000000002 |
| [Open cup](cup.part) | 45π − 16π | 91.10618695410403 |
| [Sealed cup](sealed.part) | 54π − 16π | 119.38052083641217 |
| [Ball](ball.part) | 4π(3+1)³/3 | 268.082573106329 |
| [Barrel](barrel.part) | 64π + 18π + 3π² + 4π/3 | 291.40820100241757 |
| [Brick](brick.part) | 96 + 128 + 14π + 4π/3 | 272.1710873550433 |

For the barrel rotate the right half of the parallel of a 6 × 4
rectangle. Within the original height the radius is 4. Beyond each
end the radius is 3 + √(1−u²) for 0 ≤ u ≤ 1. Integrating the squared
radius gives the table entry. For the 6 × 4 × 4 brick, extrude its
rounded parallel footprint across both new end layers and fillet
their rims. Partition the result into stock, six face slabs, twelve
quarter cylinders and eight octants. The parallel distance is one.

```sh
dir=$(mktemp -d)
for f in diagnostics/edge-addition/*.part diagnostics/direct-operations/*.part; do
    out="$dir/$(basename "$f").step"
    "$PARTUP" build "$f" -o "$out" && original/target/release/examples/oval_mass "$out" | tail -1
done
```

## Offsetting an angle and a drilled plate

For the [angle](angle.part) the 2D parallel at distance t has area
27 + 24t + (5π/4 − 1)t². Five convex corners supply quarter disks,
and the inside corner subtracts a square counted by both strips.
Use t = 1 over height 4 and t = √(1 − z²) over each end for
0 ≤ z ≤ 1. The predicted and measured volumes are 311.30972953367615 mm³.

A 10 × 10 × 4 block grown by 2 has volume
400 + 720 + 96π + 32π/3. Inside the original bore the nearest
point on its rim is at the same azimuth. At height z beyond either
end the remaining empty radius is max(0, r − √(4 − z²)), from z = 0
to 2. Subtract the integral of the corresponding disk areas for
both ends and the central cylinder of radius max(0, r − 2).
The direct sketch offset creates the external footprint and revolved
cuts restore the empty regions. The bore profile changes topology.

| Bore radius | Calculated volume in mm³ | Measured volume in mm³ |
| --- | ---: | ---: |
| [1](hole1.part) | 1454.8343852212624 | 1454.834385221263 |
| [3](hole3.part) | 1414.3644414141006 | 1414.364441414101 |

[Successive offsets](repeated.part) apply 0.4 then 0.6 to the same
rectangle. The Minkowski sum of concentric disks is a disk of the
summed radius. Using that radius for the end rolls gives exactly
the brick above. The integral again gives 272.1710873550433 mm³.

## Inward offset losing a straight edge

[PartUp #68](https://github.com/pzfreo/partup/issues/68) records the
[derivation and reproduction](shrink.md) on 0.2.2. Compare
[shrink.part](shrink.part) with [remains.part](remains.part).

## Complementary post fillet

Use [negative-foot.part](negative-foot.part) on 0.2.2. Treat the post
foot from the other side of the solid. Its concave round becomes a
convex fillet on the complete rim of a spherical recess. This allows
one constant rolling radius for each wall without chaining adjacent
edges. In the control the block spans −16 ≤ x ≤ −1. The sphere
has radius 8 at the origin. A ball of radius 1/2 tangent to the
outer face and the spherical cavity has centre at x = −1.5 and
cylindrical radius c = √(8.5² − 1.5²) = √70. Scaling both centre
coordinates by 8/8.5 gives the sphere contact at t = −24/17.

Subtract two cavity integrals from the box volume. For −8 ≤ x ≤ t
the squared radial bound is 64 − x². For t ≤ x ≤ −1 it is
(c − √(1/4 − (x + 1.5)²))². Subtract π times the sum of these
integrals from 15 × 32² for 14485.8450321607 mm³. The measured
volume is 14485.845032160703 mm³.
