The default x86-64 Linux CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` rejects Partdown 2's floor and walls selector on a blind pocket.

Save this original example as `dish.part`.

```text
partdown 2
part "Shallow cup" {
  sketch plan on xy(0) { pad = rect(24,20) }
  slab = extrude(plan,6)
  sketch recess on xy(6) { outline = circle(d:10) }
  dish = cut(recess,depth:4)
  root = fillet(edges(dish.floor,dish.walls),1)
}
```

Run `partup build dish.part -o dish.step` with experimental features off. It exits 1 with `dish.part:7:33: expected cap`. The control omitting the last feature builds.

The floor at z = 2 meets the wall at radius 5. A 1 mm fillet adds material at this concave junction and leaves the upper mouth unchanged. In a meridian its circle centre is at (radius 4, z 3), with tangencies (4,2) and (5,3). The added height is 1 − √(1 − (r−4)²) for 4 ≤ r ≤ 5. Integrating this with weight 2πr gives 2π(25/6 − π) mm³. The expected volume is 2880 − 100π + 2π(25/6 − π) mm³.

Two public designs use this selector on depth cuts.

* [Sink, lines 13–14](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/furniture/f_sink.part.txt#L13-L14), `74f2a2eda0c92a7e082ec7461ec5680c570da6f3`, 2026-12-22 UTC, MIT.
* [Plunger, lines 13–14](https://github.com/simonfelding/workshop/blob/f4bff3b56ee31a625cb9334ee0bdcc91d29c1603/projects/madpakkemaskine/cad-two-rings/plunger.part.txt#L13-L14), `f4bff3b56ee31a625cb9334ee0bdcc91d29c1603`, 2026-12-24 UTC, no detected root licence.
