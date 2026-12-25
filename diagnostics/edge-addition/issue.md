Default Linux x86-64 UpPart CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`. Original independent controls.

Save as `three.part` and run `uppart build three.part -o three.step`.

```text
partdown 2
part "Three corners" {
  sketch plan on xy(0) {
    base = rect(24,16,center:[0,0])
  }
  solid = extrude(plan,5)
  finish = fillet(edges(near: [-12,-8,2]) + edges(near: [12,-8,2]) + edges(near: [12,8,2]),2)
}
```

Save as `two.part` and run `uppart build two.part -o two.step`.

```text
partdown 2
part "Three corners" {
  sketch plan on xy(0) {
    base = rect(24,16,center:[0,0])
  }
  solid = extrude(plan,5)
  finish = chamfer(edges(near: [-12,-8,2]) + edges(near: [12,-8,2]),2)
}
```

The CLI exits 1 at the first plus sign with `expected ","` at 7:43 and 7:44 respectively. Keeping only the first edges expression builds in both examples.

Public Partdown 2 uses this form for three fillet witnesses in [case_left.part.txt lines 125–126](https://github.com/rjbarbour/aprilia-450/blob/5a8b660c69e1249ff3312cb75b626481f515745f/model/source/case_left.part.txt#L125-L126) and two chamfer witnesses in [roller_bearing_nj.part.txt line 16](https://github.com/rjbarbour/aprilia-450/blob/5a8b660c69e1249ff3312cb75b626481f515745f/model/source/roller_bearing_nj.part.txt#L16). Snapshot 5a8b660c69e1249ff3312cb75b626481f515745f, 2026-12-25 UTC, no detected root licence.

Each witness is on the interior of a distinct vertical edge. Combine the selections on the original block for one operation. The corner regions are disjoint. For the fillet each cross-section loses three squares of side 2 less three quarter disks of radius 2. Expected volume 5 × (384 − 3 × (4 − π)) = 1860 + 15π mm³. For the chamfer each section loses two right triangles with legs 2, giving 5 × (384 − 4) = 1900 mm³. Unselected edges should stay sharp.
