The default x86-64 Linux UpPart CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` rejects the Partdown 2 ellipse profile. This is a missing profile implementation. No geometry is emitted.

Save this original example as `oval.part`.

```text
partdown 2
part "Oval coupon" {
  sketch profile on xy(0) {
    outline = ellipse(12, 8, center: [2, 1])
  }
  coupon = extrude(profile, 3)
}
```

Run `uppart build oval.part -o oval.step` without experimental flags. It exits 1 with `error: oval.part:4:23: unsupported profile ellipse`. Removing the centre argument gives the same error. Changing only the function name to `rect` builds successfully.

Two independent public Partdown 2 designs support this interpretation.

* [Planar extrusion, lines 7–8](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/furniture/f_toilet_water.part.txt#L7-L8), commit `74f2a2eda0c92a7e082ec7461ec5680c570da6f3`, 2026-12-22 UTC, MIT. This uses the centred ellipse directly as the extruded region.
* [Ear trim, lines 7–28](https://github.com/starbucks005-alt/etl-lab/blob/ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391/al-panel/3D_printer_files/scripts/copper_v1/ear_trim.part.txt#L7-L28), commit `ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391`, 2026-12-24 UTC, no detected root licence. The opening adds twice the clearance to ear width and height. The outer ellipse adds twice the band width to both opening dimensions. The specified edge clearances on the axes follow when the arguments are full dimensions.

Expected one solid with cross section ((x−2)/6)² + ((y−1)/4)² ≤ 1 and 0 ≤ z ≤ 3 mm. Scaling a unit disk by 6 and 4 multiplies area by 24, so volume is 72π mm³. The centroid is (2,1,1.5) mm and bounds are [−4,8] × [−3,5] × [0,3] mm. This test needs an exact ellipse, including unequal axes and centre translation.
