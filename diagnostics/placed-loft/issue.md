Default Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`. Save this original example as `frustum.part` and run `partup build frustum.part -o frustum.step`.

```text
partdown 2
part "Frustum" {
  sketch plan0 on place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]) {
    r0_0 = circle(d:12,center:[0,0])
  }
  sketch plan1 on place(origin:[0,0,10],z:[0,0,1],x:[1,0,0]) {
    r1_0 = circle(d:6,center:[0,0])
  }
  body0 = loft([plan0,plan1])
}
```

The CLI exits 1 with `expected parallel independent loft planes`. Replace only the first and second place expressions with `xy(0)` and `xy(10)` respectively and the build succeeds.

The frames are independent, have exactly the same unit normal and X axis, and are separated by 10 mm. Each maps (u,v) to (u,v,h), exactly the corresponding XY plane. Both programs should build the same solid. For a ruled connection the radius at height z is 6 − 0.3z and the volume is π × 10 × (36 + 18 + 9)/3 = 210π mm³. A shared rigid rotation of the two frames should also preserve that volume.

Public Partdown 2 [quill loft](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L31-L33) uses parallel explicit frames and two circular sketches. Snapshot 7beab763981e05a3464361725a39c6c428eeb160, 2026-12-24 UTC, no detected root licence. This establishes usage. The equivalence above follows from the coordinate maps.

The same message occurs for a subtractive loft. Save as `placed-bore.part` and run `partup build placed-bore.part -o placed-bore.step` on c310fa9.

```text
partdown 2
part "Reducer bore" {
  sketch plan on xy(0) { body = rect(24,24,center:[0,0]) }
  stock = extrude(plan,8)
  sketch lower on place(origin:[0,0,-1],z:[0,0,1],x:[1,0,0]) { inlet = circle(d:12) }
  sketch upper on place(origin:[0,0,9],z:[0,0,1],x:[1,0,0]) { outlet = circle(d:6) }
  bore = cut(loft: [lower,upper])
}
```

Changing only the placed planes to `xy(-1)` and `xy(9)` builds. The cutter spans the 8 mm thickness. Its radii at z = 0 and z = 8 are 5.7 and 3.3 mm, so the expected remaining volume is 4608 − 165.84π mm³. Both frames define identical disks in the two programs.

[Public Partdown 2 cut loft](https://github.com/makesgamessteve-hash/fukuruma/blob/efa033feb4ac78a6abd2fe620bc20836355c043b/tools/models/drop_ship/fairings.part.txt#L65-L68), commit efa033feb4ac78a6abd2fe620bc20836355c043b, 2026-12-23 UTC, MIT at repository root.
