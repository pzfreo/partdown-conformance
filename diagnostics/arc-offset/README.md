# Sketch offset past a concave arc

PartUp 0.2.1 build e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc.
Save this original Partdown 2 example as grown.part. Run
`"$PARTUP" build grown.part -o grown.step` with a fresh destination.

```
partdown 2
part "Grown angle" {
  sketch plan on xy(0) {
    disk = path([0,0],line([6,0]),line([6,3]),line([4,3]),arc([3,4],through:[3.2928932188134525,3.2928932188134525]),line([3,6]),line([0,6]))
    outside = offset(disk,2)
  }
  base = extrude(plan,1)
}
```

Observed `unsupported: an offset that swallows an arc`. This is a
request to support the disappearing arc in a positive parallel.
The expected solid is connected, with volume 71 + 5π mm³.

Start with the sharp L, a 6 × 6 square missing its upper right
3 × 3 quadrant. Its area is 27 and perimeter 24. Growing by d up
to 2 adds perimeter strips and five quarter disks, subtracting one
overlap square. The area is 27 + 24d + (5π/4 − 1)d².

Rounding the inside corner fills the part of [3,4]² outside the
unit disk centred at (4,4). Up to d = 1 the two advancing sides
meet a residual arc of radius 1 − d. The added area over the sharp
parallel is (1 − π/4)(1 − d)². At d = 1 the two parallels coincide.
All larger positive parallels therefore coincide by addition of disks.
The arc must vanish, leaving a sharp interior corner at (5,5) for d = 2.

Two independent controls on this wheel

* Set d to 0.5. Expected 39 + π/4, measured 39.78539816339745 mm³.
* Keep d = 2 and replace the line to (4,3) and the arc by
  `line([3,3])`. Measured 86.70796326794897 mm³, matching 71 + 5π.

[Public sketch offset](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L34-L45),
25 December 2026 UTC, no detected root licence. The source documents
the syntax. The limiting behaviour above follows from Euclidean distance.
