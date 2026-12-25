# Support an inward sketch offset when a straight edge disappears

On PartUp 0.2.2 Linux x86-64 build 7d12454cb62d1c1c8df58aae1028d05ea97ebbe1,
save this original program as shrink.part and run
`"$PARTUP" build shrink.part -o shrink.step` with a fresh destination.

```
partdown 2
part "Clipped corner disappears" {
  sketch base on xy(1) {
    clipped = path([0,0],line([10,0]),line([10,7.5]),line([9.5,8]),line([0,8]))
    inset = offset(clipped,-1)
  }
  body = extrude(base,4)
}
```

The CLI reports `unsupported: an offset that swallows an edge`.
Please support the valid single connected remainder. This case uses
only line segments and a negative offset. It is separate from losing
a concave arc in a positive offset.

The footprint is the 10 × 8 rectangle clipped to x + y ≤ 17.5.
Insetting each support by 1 leaves 1 ≤ x ≤ 9 and 1 ≤ y ≤ 7,
with x + y ≤ 17.5 − √2. The maximum sum is 16, strictly below the
diagonal bound. The diagonal drops out. The expected solid spans
z = 1 to 5 with volume 8 × 6 × 4 = 192 mm³ and area 208 mm².

For a control, change [10,7.5] to [10,6] and [9.5,8] to [8,8].
The new diagonal bound is 16 − √2. A triangle with legs √2
survives as a cutout. Expected volume is (48 − 1) × 4 = 188 mm³.
This builds and the STEP integral is 188.00000000000009 mm³.

[Public Partdown 2 negative offsets](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L34-L35)
at 0dfba3935868e6745859b5e3118919f703664e51, 25 December 2026 UTC,
no detected root licence. This supports the syntax. The expected
dimensions above follow from the support planes alone.
