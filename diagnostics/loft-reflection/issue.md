# Reflection changes a loft shoulder fillet into a parameter loop failure

On UpPart 0.2.1 e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc
save these two original Partdown 2 files as down.part and up.part.

~~~
partdown 2
part "Negative corner" {
  sketch blank on xy(2) { base = rect(10,10,center:[1,1]) }
  block = extrude(blank,2)
  sketch low on xy(1) { a = circle(r:2,center:[2,2]) }
  sketch first on xy(3) { b = circle(r:2,center:[2,2]) }
  sketch second on xy(5) { c = circle(r:1,center:[1,1]) }
  form = cut(loft: [low,first,second])
  blend = fillet(edges(near: [0.8,0.4,3]),0.25)
}
~~~
~~~
partdown 2
part "Negative corner" {
  sketch blank on xy(6) { base = rect(10,10,center:[1,1]) }
  block = extrude(blank,2)
  sketch low on xy(9) { a = circle(r:2,center:[2,2]) }
  sketch first on xy(7) { b = circle(r:2,center:[2,2]) }
  sketch second on xy(5) { c = circle(r:1,center:[1,1]) }
  form = cut(loft: [second,first,low])
  blend = fillet(edges(near: [0.8,0.4,7]),0.25)
}
~~~

Run `"$UPPART" build down.part -o down.step` and
`"$UPPART" build up.part -o up.step` in a fresh directory.

Down fails with “face 6 (nurbs) loop 0 does not close in parameters
after coedge 28” at (0.5,1) versus (−0.5,1). Up exports a solid with
measured volume 177.7551200558864 mm³.

Expected the same geometric result under z ↦ 10 − z. The two unit
half-heights about the shoulder exchange places. The circular loft
stations exchange order and the shoulder witness maps exactly to its
counterpart. Its squared distance in the sketch from (2,2) is
1.2² + 1.6² = 4. Its height is one mm from either cap. Reflection
preserves the rolling ball radius, tangency and enclosed volume.
The numeric volume is an observation only. Please investigate the
orientation-dependent failure at the periodic seam.

[Partdown 2 circular loft](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/kaynak/arka_kanat_iskeleti.part.txt#L325),
24 December 2026 UTC, no detected root licence.
