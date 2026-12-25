UpPart 0.2.0 Linux x86-64 at 20a73caa3a9642e2a360c5671e3bf658e283296c, default settings. Original control for a curved-edge chamfer with a loop closure error. The rolling fillet in #22 used a different finishing operation and a different seam change.

Save as `axial-back.part` and run `uppart build axial-back.part -o back.step`.

```text
partdown 2
part "Linked tubes" {
  sketch first on xz(0) {
    left = circle(r:2.9,center:[9.5,0])
  }
  a = revolve(first,axis:y,at:0)
  sketch second on place(origin:[14.4,0,0],z:[0,0,-1],x:[-1,0,0]) {
    right = circle(r:2.9,center:[9.5,0])
  }
  b = revolve(second,axis:y,at:0)
  root = chamfer(edges(near: [7.2,2.1,2.1]),1)
}
```

Observed twice with fresh output paths, exit 1 with `a chamfer along a curved edge whose result does not check: face 1 loop 0 breaks after coedge 12`.

In a second file change only the second sketch frame to `place(origin:[14.4,0,0],z:[0,0,1],x:[1,0,0])`. This builds twice. Removing the chamfer builds with either frame.

Both frames have the same local y axis along global +Y. Reversing local x and the plane normal rotates the starting meridian through π about this axis. A complete revolution of the same circle gives the same torus. Both tubes have major radius 9.5 and minor radius 2.9. At the witness, each distance from the respective axis is √(7.2² + 2.1²) = 7.5. Both tube equations give (7.5 − 9.5)² + 2.1² = 2.9². The two surface normals there are proportional to (−1.92,−0.56,2.1) and (1.92,2.1,−0.56), so the intersection is transverse. The witness is on neither seam.

Expected the same 1 mm chamfer on the same intersection with closed trim loops in both representations. Build acceptance alone does not establish that the other export is geometrically correct.
