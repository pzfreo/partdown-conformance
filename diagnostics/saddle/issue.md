Default Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`. Save this original example as `chamfer.part` and run `uppart build chamfer.part -o chamfer.step`.

```text
partdown 2
part "Change in slope" {
  sketch low on yz(0) { a = polygon([[-6,0],[6,0],[6,8],[-6,8]]) }
  sketch high on yz(10) { b = polygon([[-6,0],[6,0],[6,10],[-6,6]]) }
  wedge = loft([low,high])
  sketch far on yz(-10) { profile = rect(12,8,center:[0,4]) }
  base = extrude(far,10)
  finish = chamfer(edges(near: [0,-4,8]),1)
}
```

The CLI exits 1 with `unsupported: a chamfer along a curved edge between faces that meet tangentially`. The edge is straight. The supports meet tangentially only at one interior point. Removing the finish builds. Replacing chamfer with fillet builds. Changing only [6,10] to [6,7] also builds, keeping the top bilinear but removing the change in convexity.

The ruled top is z = 8 + xy/30 on 0 ≤ x ≤ 10 and −6 ≤ y ≤ 6. The adjacent top has z = 8 on −10 ≤ x ≤ 0. They share (0,y,8). At the witness y = −4 the right slope is −2/15. Its sign flips at y = 0. A unit equal setback on both sides has a continuous construction. At fixed y let m = y/30. The left contact is (−1,y,8) and the right contact is (1/√(1+m²),y,8+m/√(1+m²)). These straight rulings are perpendicular to the common edge and measure one on their respective surfaces. Join the two contacts at each y. At y = 0 the segment lies in the common tangent plane. The signed area change m/(2√(1+m²)) integrates to zero by symmetry. The volume should remain 1920 mm³, with material removed for negative y and added for positive y. Check the two contact curves too, since omitting the chamfer also preserves volume.

The selection form is evidenced by [cell_door.part.txt line 21](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/cell_door.part.txt#L21), commit 4d02ad98e0f0fb1afeb032112c97254fdfded792, 2026-12-23 UTC, MIT. This is a request to support the geometric transition, without assuming how other implementations treat a change of convexity.

[Midpoint follow-up](https://github.com/pzfreo/uppart/issues/19#issuecomment-8061146709)

Two more controls on c310fa9 keep the change of convexity. Change only `[6,10]` in the high polygon to `[6,9]` or `[6,11]`. Both build successfully with the same command. If the high endpoint height is H, the far top rises from 6 to H, so the cross-edge slope vanishes at fraction 2/(H−6) of the straight edge from y = −6. The successes put tangency at 2/3 and 2/5. The failure at H = 10 puts it exactly at 1/2. This isolates midpoint tangency as a useful regression case. The witness stays at y = −4 in all three tests.
