PartUp 0.2.1 Linux x86-64 build e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc.
Save these original standalone programs as loft.part and turned.part.
Both describe a frustum of radii 7 and 4, height 6, shelled from the top.

~~~
partdown 2
part "Tapered sleeve" {
  sketch low on xy(0) { first = circle(r:7,center:[0,0]) }
  sketch high on xy(6) { last = circle(r:4,center:[0,0]) }
  body = loft([low,high])
  cup = shell(open:body.top,wall:1)
}
~~~

~~~
partdown 2
part "Tapered shell" {
  sketch endFace on xy(0) { disk = circle(r:8,center:[0,0]) }
  block = extrude(endFace,6)
  sketch side on xz(0) { trim = path([7.5,-1],line([9,-1]),line([9,7]),line([3.5,7])) }
  turn = cut(side,axis:y,at:0)
  cup = shell(open:block.top,wall:1)
}
~~~

Run in a fresh directory.

~~~sh
partup build loft.part -o loft.step
partup build turned.part -o turned.step
~~~

At z=3 intersect both solids along the radial ray from (0,0,3) in direction (0.6,0.8,0).

* Expected hits at 4.381966011250105 and 5.5 mm. The turned example gives these.
* Loft gives 4.5 and 5.5 mm. This is a **radial** gap of 1, hence a **normal** thickness of 0.894427190999916 mm.

The meridian line is r + z/2 = 7. A unit normal offset toward the axis subtracts sqrt(1.25) from the right hand side. The inner floor is z=1. The volume of a frustum is πh(a²+ab+b²)/3 for end radii a,b. Subtract the inner frustum of height 5 with radii 6.5−sqrt(1.25), 4−sqrt(1.25) from the outer one. The expected volume is 307.97069773101754 mm³. Measured 307.9706977310174 for turned and 292.42991617165 for loft, exactly consistent with subtracting 1 radially.

This can also be checked directly in the loft STEP. The rational side surfaces (#37 and #61 in this build) use matching knots and weights. Their first axial control columns (#19,#20 and #43,#44) have radii 7.3,3.7 and 6.3,2.7 at identical elevations −0.6 and 6.6. Both therefore have slope −0.5 with a radial separation of 1 throughout. Please preserve normal wall thickness independently of the construction of the outer face.
