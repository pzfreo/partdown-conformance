The default Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e` rejects a placed axial sketch for a helical cut, even when its axes coincide with the standard XZ plane. This is a limitation of sketch placement for helical motion separate from #5.

Save this original example as `straight.part` and run `uppart build straight.part -o straight.step`.

```text
partdown 2
part "Inclined groove" {
  frame spindle = place(origin:[0,0,0],z:[0,0,1],x:[1,0,0])
  sketch disk on place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]) {
    outline = circle(r:6,center:[0,0])
  }
  stock = extrude(disk,10)
  sketch section on place(origin:[0,0,0],z:[0,-1,0],x:[1,0,0]) {
    slot = circle(r:0.5,center:[4,2])
  }
  groove = cut(section,along:helix(pitch:3,turns:2,about:spindle))
}
```

Exit 1 with `placed sketches require finite linear motion or revolution`. Change only the section support to `on xz(0)` and the control builds. The placed sketch has local horizontal +X and local vertical (−Y) × X = +Z. It gives exactly the same radial section. The spindle is unchanged.

Please also check the rigidly rotated case. Replace the frame and disk axes with `z:[0.6,0,0.8],x:[0.8,0,-0.6]` and the section axes with `z:[0,-1,0],x:[0.8,0,-0.6]`. This is a proper rotation about Y of the whole design. The same error reproduces.

For radial screw motion every section point (u,v) travels to (u cos θ, u sin θ, v + 3θ/(2π)) before rotation. The radial range [3.5,4.5] and height range [1.5,8.5] fit inside the cylinder. Pitch 3 exceeds the tool diameter 1. The removed volume is 4π radians times first radial moment 4π(0.5)² = 4π² mm³ in total. The remainder is 360π − 4π² ≈ 1091.494937688 mm³. The unplaced control yields one geometrically valid solid at this volume. Both placements should preserve it.

Public Partdown 2 examples establish the components independently. [Named-axis helical cuts](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-p26-igne-valf/kaynak/bonnet_sleeve.part.txt#L11-L25) at a292d275be81e9630649d639d7385da89f8040e5 and [a placed circular sketch](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L31) at 7beab763981e05a3464361725a39c6c428eeb160, both 2026-12-24 UTC with no detected root licence. The equivalence above follows from geometry. No public export is claimed to establish arbitrary transport.
