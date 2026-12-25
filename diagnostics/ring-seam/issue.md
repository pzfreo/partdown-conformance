Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`, default settings. Save this independent example as `positive.part` and run `uppart build positive.part -o positive.step`.

```text
partdown 2
part "Linked tubes" {
  sketch first on place(origin:[0,0,0],z:[1,0,0],x:[0,1,0]) {
    left = circle(r:2.9,center:[9.5,0])
  }
  a = revolve(first,axis:y,at:0)
  sketch second on place(origin:[14.4,0,0],z:[0,0,1],x:[1,0,0]) {
    right = circle(r:2.9,center:[9.5,0])
  }
  b = revolve(second,axis:y,at:0)
  root = fillet(edges(near: [7.2,2.1,2.1]),1)
}
```

The build exits 1 with “unsupported: a rolling-ball fillet whose sections do not fit within the tolerance” for both section choices. Change only the first sketch frame to `place(origin:[0,0,0],z:[-1,0,0],x:[0,-1,0])` and run `uppart build negative.part -o negative.step`. That succeeds. Both stock-only programs build after deleting the root line. Repeated both finished builds with fresh output paths and observed the same split.

Both first frames give local Y = global +Z. A complete turn sweeps exactly (hypot(x,y) − 9.5)² + z² ≤ 2.9² in both programs. The seam moves between the positive and negative Y meridians at x = 0. The second torus lies entirely in x ≥ 14.4 − 9.5 − 2.9 = 2, clear of both seams. Its own seam is on the far side of the first torus. At the unchanged witness the two radial coordinates are both hypot(7.2,2.1) = 7.5, and 2² + 2.1² = 2.9². This is a transverse intersection with distinct normals, away from either seam.

The two calls should have the same acceptance and describe the same radius-one root fillet. Build success alone does not establish that the accepted STEP is correct. Please check invariance of the rolling path and its trims when changing the meridian.
