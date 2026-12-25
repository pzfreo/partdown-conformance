PartUp 0.2.4 on Linux x86-64, e6ebf4b71843872f512358eb67f0a4e665521980. This is an original black-box control. Related to #77 and #82. Here the section changes scale along the height, and the fillet also fails.

Save the five files below in one directory. Run `partup build joined-fillet.part -o result.step`. The fillet reports that the sections do not fit within tolerance and the ball's centre does not settle. Changing only `fillet` to `chamfer` reports “contact changes face inside a segment”. Both operations succeed on single-fillet.part with the same witness and radius. Removing the finish line succeeds for both stocks.

### Independent geometry

The remaining material spans −2 ≤ x ≤ 2, 0 ≤ z ≤ 10, −1 ≤ y ≤ 9.92k + 0.005x²/k, where k = 1 − 0.04z. The two sectors reproduce the two halves of the same parabola y = 9.92 + 0.005x² before scaling. Each uses the middle interval of a padded interpolating spline. The radial cuts discard the padding. The single cutter uses three symmetric samples. The witness (0.6, 5.955, 10) lies exactly on the top edge away from the join.

At x = 0 both sides have identical derivatives of all orders. There is no corner to obstruct contact. The planar curve's curvature is bounded by 0.01/k ≤ 1/60 per mm and the side slope in z is about −0.397. A 0.5 mm round or bevel fits comfortably. Expect both edits to complete across the smooth join and agree geometrically with the single cutter.

Integrating in x and z gives 4(10 + 9.92 × 8) + (2/3) ln(5/3) = 357.780550415844 mm³. The two unedited STEP exports measured 357.780550415832 and 357.780550415821 mm³ respectively.

`joined-fillet.part`

```text
partdown 2
part "Canopy" {
  sketch plan on xy(0) { slab = rect(4,14,center:[0,6]) }
  blank = extrude(plan,10)
  use left = part("sector0.part")
  north = cut(import: left, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))
  use right = part("sector1.part")
  wall = cut(import: right, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))
  finish = fillet(edges(near: [0.6,5.955,10]),0.5)
}
```

`sector0.part`

```text
partdown 2
part "Cubic sector" {
  sketch bottom on xy(-1) { rim = path([4.381586405616128,10.39738471826167],spline([[4.35410774665368,10.40117532962587],[4.326411244051605,10.402708031978625],[4.16,10.4],[0.0,10.3168],[-0.16643146481548685,10.31602340269679],[-0.19415796751082484,10.315194861101997],[-0.22176228958792657,10.312465972032701]]),line([-0.8943718175409678,41.59038469468621]),line([16.154883945223293,38.335097818009636])) }
  sketch top on xy(11) { cap = path([2.3593157568702225,5.598591771371669],spline([[2.3445195558904435,5.600632869798545],[2.329606054489326,5.601458171065413],[2.24,5.6000000000000005],[0.0,5.5552],[-0.08961694259295447,5.554781832221349],[-0.10454659789044415,5.554335694439537],[-0.11941046362426816,5.552866292632993]]),line([-0.48158482482975196,22.39482252790796]),line([8.698783662812543,20.641975748159034])) }
  rough = loft([bottom,top])
  sketch clip0 on xy(12) { shape0 = polygon([[0,0],[20.426487199475705,51.06621799868926],[27.272447374172785,47.76205203111542]]) }
  end0 = cut(clip0,depth:14)
  sketch clip1 on xy(12) { shape1 = polygon([[0,0],[0.0,54.99999999999999],[-7.756608773685915,54.45029862481911]]) }
  end1 = cut(clip1,depth:14)
}
```

`sector1.part`

```text
partdown 2
part "Cubic sector" {
  sketch bottom on xy(-1) { rim = path([0.22176228958792657,10.312465972032701],spline([[0.19415796751082484,10.315194861101997],[0.16643146481548685,10.31602340269679],[0.0,10.3168],[-4.16,10.4],[-4.326411244051605,10.402708031978625],[-4.35410774665368,10.40117532962587],[-4.381586405616128,10.39738471826167]]),line([-16.154883945223293,38.335097818009636]),line([0.8943718175409678,41.59038469468621])) }
  sketch top on xy(11) { cap = path([0.11941046362426816,5.552866292632993],spline([[0.10454659789044415,5.554335694439537],[0.08961694259295447,5.554781832221349],[0.0,5.5552],[-2.24,5.6000000000000005],[-2.329606054489326,5.601458171065413],[-2.3445195558904435,5.600632869798545],[-2.3593157568702225,5.598591771371669]]),line([-8.698783662812543,20.641975748159034]),line([0.48158482482975196,22.39482252790796])) }
  rough = loft([bottom,top])
  sketch clip0 on xy(12) { shape0 = polygon([[0,0],[0.0,54.99999999999999],[7.756608773685915,54.45029862481911]]) }
  end0 = cut(clip0,depth:14)
  sketch clip1 on xy(12) { shape1 = polygon([[0,0],[-20.426487199475705,51.06621799868926],[-27.272447374172785,47.76205203111542]]) }
  end1 = cut(clip1,depth:14)
}
```

`single-fillet.part`

```text
partdown 2
part "Canopy" {
  sketch plan on xy(0) { slab = rect(4,14,center:[0,6]) }
  blank = extrude(plan,10)
  use left = part("whole.part")
  north = cut(import: left, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))
  finish = fillet(edges(near: [0.6,5.955,10]),0.5)
}
```

`whole.part`

```text
partdown 2
part "Tool" {
  sketch base on xy(-1) { edgebase = path([-5.2,10.4468],spline([[0.0,10.3168],[5.2,10.4468]]),line([8,17]),line([-8,17])) }
  sketch top on xy(11) { edgetop = path([-2.8,5.6252],spline([[0.0,5.5552],[2.8,5.6252]]),line([8,17]),line([-8,17])) }
  blank = loft([base,top])
}
```
