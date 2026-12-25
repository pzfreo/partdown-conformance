Default Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`. Save this original example as `frustum.part` and run `uppart build frustum.part -o frustum.step`.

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
