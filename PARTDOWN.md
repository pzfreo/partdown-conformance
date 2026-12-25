# Reading and writing Partdown 2

Partdown describes a CAD design in a text file. A `.part` file can explain how to make a solid, from the first sketch through to a hole or a rounded edge. A compiler such as [UpPart](https://github.com/pzfreo/partup) builds that design and exports the result as STEP. This repository tests whether the exported solid has the intended geometry.

This is a working guide to the subset used here. It draws on the [test files](cases/), our [translator](tools/translate.py) and [UpPart’s compatibility notes](https://github.com/pzfreo/partup/blob/a9b655ac60c881618e289a1b4114a1035a7e7deb/docs/compatibility.md). It describes UpPart’s conventions. Other implementations may differ. It is an independent guide with no claim to be the official language specification.

## Make a plate with a hole

Save this as `plate.part`.

```text
partdown 2
part "Mounting plate" {
    param bore: length = 6 in 4..10
    let thickness = 5 mm

    sketch blank on xy {
        outline = rect(30, 20)
    }
    plate = extrude(blank, thickness)

    sketch drill on plate.top {
        opening = circle(d: bore)
    }
    drilled = cut(drill)
}
```

Read the file from top to bottom. The first sketch draws a rectangle centred on the origin. Extrusion adds material from Z = 0 to Z = 5 mm. The second sketch draws a circle on the top face. The cut goes all the way through. The name `drill` refers to the sketch, while `opening` names the region inside it.

With UpPart installed, try these commands in a directory with fresh output names.

```sh
uppart check plate.part
uppart info plate.part
uppart build plate.part -o plate.step
uppart build plate.part --set bore=8 -o plate-8.step
```

You can predict the result before opening either file. The blank contains 30 × 20 × 5 = 3,000 mm³. Subtract the cylinder volume, π × (bore / 2)² × 5. A 6 mm bore leaves **2,858.628 mm³** and an 8 mm bore leaves **2,748.673 mm³**. The outside dimensions stay the same. Both values are rounded to three decimal places.

## Read an actual conformance case

Open [case-0000.part](cases/case-0000.part). It finds where two boxes overlap. Both sketches use `place` to set their origin and directions. The first rectangle is 3.5 mm wide with its centre 1.75 mm along local X. This puts its left edge exactly at the sketch origin.

| Solid | X range in mm | Y range in mm | Z range in mm |
|---|---:|---:|---:|
| First box | 9 to 12.5 | 8 to 10 | 7.5 to 11 |
| Second box | 4.5 to 10 | 8 to 12 | 10 to 16.5 |
| Overlap | 9 to 10 | 8 to 10 | 10 to 11 |

The key line is `common = cut(second,from:0,depth:6.5,outside:true)`. For this intersection, we assume the cutter starts on the second sketch and extends 6.5 mm along its normal. With `outside:true`, the cut removes everything **outside** that box. The remaining solid measures 1 × 2 × 1 mm, giving a volume of 2 mm³ and a surface area of 10 mm².

From the repository root, run `uppart info cases/case-0000.part`. Look up `case-0000` in the [manifest](cases/manifest.json) to find the original Springcraft ID `box-box-44510df7619ef52c`, expected measurements and allowed errors. Those answers live outside the Partdown file. The [live runner](ORIGINAL.md) also checks exported STEP files independently of UpPart’s own measurements.

## Turn a section into a bushing

Save this as `bushing.part`. The polygon traces a wall from radius 3 to radius 7 mm, with a 1 mm bevel on the outer top edge.

```text
partdown 2
part "Bevelled bushing" {
    sketch section on xz {
        wall = polygon([[3,0], [7,0], [7,9], [6,10], [3,10]])
    }
    sleeve = revolve(section, axis: y)
}
```

Here `axis: y` means the **sketch’s** vertical axis. On the XZ plane that points along global Z. A full turn leaves a 6 mm bore, 14 mm outside diameter and 10 mm height. Run `uppart build bushing.part -o bushing.step` to inspect the bevel.

## Quick reference

| Syntax | Meaning in this subset |
|---|---|
| `partdown 2` and `part "Name" { … }` | Declare the version and name the part. Use `//` for a line comment. |
| `param width: length = 20 in 10..40` | Set a default and an inclusive range. Here `in` introduces the range. Other parameter types include `angle`, `count` and `ratio`. |
| `let radius = width / 2` | Define a reusable value. Define names before using them. Only parameters accept command-line overrides. |
| `5 mm`, `2 cm`, `90 deg` | Put a space before a unit. Bare lengths use millimetres and bare angles use degrees. |
| `xy`, `xz`, `yz` | Sketch planes with outward normals along +Z, −Y and +X respectively. |
| `place(origin:[2,3,4], z:[0,0,1], x:[1,0,0])` | Place the sketch in 3D. The local Z direction is the normal, X points along the first sketch coordinate and Y follows the right-hand rule. |
| `rect(10,6,center:[5,3])`, `circle(r:3)` | Draw a rectangle or circle. A missing centre defaults to the sketch origin. Use `r` for radius or `d` for diameter. |
| `outer - inner`, `a + b`, `a & b` | Subtract, combine or intersect planar regions. UpPart uses the last region in a sketch for the sweep. |
| `extrude(s,5)`, `revolve(s,axis:y)` | Add material by sweeping sketch `s` in a straight line or rotating it around an axis. |
| `cut(s)`, `cut(s,depth:2)` | Make a through-cut or cut inward 2 mm from a supporting face. An ordinary cut measures both `from` and depth inward. For example, `cut(s,from:-2,depth:2)` starts 2 mm above the sketch and ends on it. The `outside:true` example uses a separate convention. |
| `fillet(edges(body.top,body.sides),1)` | Round the rim where the top meets the sides. A chamfer bevels the edge instead. |

## When a test fails

First check the sketch axes, whether a measurement is a diameter or radius, and which side of a cut survives. Then check the original ID and the reported operation. A correct volume alone can miss a misplaced hole. A disjoint intersection can also be mathematically empty, leaving no solid for a STEP exporter to write. The [results guide](ORIGINAL.md#reading-the-results) explains how the suite distinguishes failures, refusals and unsupported operations.
