# Positive draft on a Partdown 2 extrusion

Public Partdown 2 gives a named argument to extrusion. The
[pencil](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/furniture/f_pencil.part.txt#L9-L10)
uses it on a tip (74f2a2eda0c92a7e082ec7461ec5680c570da6f3,
22 December 2026 UTC, MIT). The [rover](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/boulder-climbing-rover/source/blanket.part.txt#L22-L28)
uses 30° on three sets of pads (fa2d53449a3dfe7c8356695c60f2af1f716740a7,
23 December 2026 UTC, MIT). These usages supply the spelling. The
calculations below test the sign and dimensions independently.

Run the following from the repository root on [0.2.1](../release021/README.md).

```sh
dir=$(mktemp -d)
for name in taper single-xy steep-xy close inclined; do
    "$PARTUP" build "diagnostics/placed-draft/$name.part" -o "$dir/$name.step"
    original/target/release/examples/oval_mass "$dir/$name.step" | tail -1
done
```

* [Taper](taper.part) draws all four sides inward from 12 by 10
  over a height of 3. Integration gives 372 − 66√3 mm³. Measured
  257.68464670045415. The equivalent [placed draft](placed.part)
  fails as reported in [#63](https://github.com/pzfreo/partup/issues/63).
  See the [reproduction](issue.md).
* [One wall](single-xy.part) and [steep wall](steep-xy.part) taper
  an oversized rectangle and trim to the original footprint. At
  height z the area is 6 max(0, 8 − z tan α) up to height 5.
  The other three drawn sides stay clear of the footprint. With
  tan α equal to 0.5 and 10 the expected volumes are 202.5 and
  19.2 mm³. Measured 202.5 and 19.19999999999998.
* For [opposing sides](close.part), cut twice with one [reversed
  tool](tool-3813fc8f9440fef5bfb64c116bca23a6740695fed07f4032347caffbc386dfdd.part).
  The tool starts 6 above the neutral plane and extends downward.
  At z its right boundary is 6 − (6 − z) = z. The other three
  sides stay clear. With the second cut facing the first, the area
  is 6 max(0, 8 − 2z). Its integral is 96 mm³, unchanged by the
  [rigid rotation and translation](inclined.part). Both measure 96.

## Separate observation for version 3

The [robot hood](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/two-wheel-bot/v1/source/hood.part#L11-L17)
and its [STEP](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/two-wheel-bot/v1/step/hood.step)
are at 2bd940d352dc0a442acb827d54329cc4afcdb821, 25 December 2026 UTC,
MIT. The STEP product is Hood. Planes #1149 and #1153 have normals
(±cos 7°, 0, sin 7°) as expected for the two sides. Their origins
are one wall thickness, 3.6 mm, inward from the planes through
(±55,0,26). This corresponds to the later shell. The standalone
draft call in that design stays outside the Partdown 2 suite.

## Spline side on PartUp 0.2.4

[Reproduction](spline/issue.md) · [PartUp #89](https://github.com/pzfreo/partup/issues/89)

For an upright wall a bevel with horizontal setback d and height h
would follow inward parallels of distance z d/h in a slab of height h.
A uniform positive draft of arctan(d/h) has this geometry if it acts
by normal offsets. The eight lens and four periodic prism unequal edits
still need a way to realize those moving contacts. The original controls
below test one possible operation independently of the Springcraft IDs.
They do not establish the semantics of a curved draft in other compilers.

On 0.2.4 both line controls and the two zero drafts built. The other
four returned "unsupported: drafting an extrusion face". File names
encode the middle sample height and draft angle.

~~~sh
dir=$(mktemp -d)
for f in diagnostics/placed-draft/spline/*.part; do
  out="$dir/$(basename "$f").step"
  if "$PARTUP" build "$f" -o "$out"; then
    original/target/release/examples/oval_mass "$out" | tail -1
  fi
done
~~~
