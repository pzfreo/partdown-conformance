On UpPart `ec626ea0733bd74c05dd694f780d33728f906f50` (native Linux x86-64, default features), two additive extrusions sharing a complete rectangular interface fail to join. Both work separately. No revolution or edge selector is involved.

Save this original Partdown 2 example as `Two.part`.

```text
partdown 2
part "Cap" {
  sketch plan0 on place(origin:[0,0,0],z:[0,-1,0],x:[1,0,0]) {
    r0_0 = path([-6,0],line([4.000004,0]),line([4.000004,5]),arc([0.000004,9],through:[2.82843112474619,7.82842712474619]),line([-6,9]))
  }
  body0 = extrude(plan0,6)
  sketch plan1 on place(origin:[-6,0,0],z:[1,0,0],x:[0,1,0]) {
    r1_0 = path([0,0],line([4.000004,0]),line([4.000004,5]),arc([0.000004,9],through:[2.82843112474619,7.82842712474619]),line([0,9]))
  }
  body1 = extrude(plan1,6)
}
```

Run `uppart build Two.part -o two.step` with a fresh output path. Repeated builds exit 1 on body1 with `invalid result: edge 18 ends 5.656854249373393e-6 mm from vertex 0`. Edges 20 and 24 also fail. Reversing the operations and renumbering the plans still fails.

### Expected solid

Let e = 0.000004 mm. The first extrusion spans −6 ≤ y ≤ 0. The second spans −6 ≤ x ≤ 0 and y ≥ 0. They share precisely the rectangle y = 0, −6 ≤ x ≤ 0, 0 ≤ z ≤ 9. Their interiors are disjoint. The union is one closed solid.

At z = 9 the outside boundary has two short straight runs from (e,0,9) to (0,0,9) to (0,e,9). Their endpoints must remain distinct. The diagonal distance e√2 agrees with the reported error. This observation does not establish the internal cause.

In each sketch the arc is a radius-4 quarter circle about (e,5). The second section has area A = 20 + 9e + 4π mm². The first adds a 6 × 9 rectangle. The expected volume is 6(54 + 2A) = 564 + 108e + 48π mm³. The exterior area is 368 + 60e + 40π mm² after removing the two interface copies.

### Controls and regression

- Each extrusion builds by itself, renumbering the second as plan0 and body0.
- Increasing e to 0.004 in both sketches builds successfully. Replace 4.000004 with 4.004, 0.000004 with 0.004 and 2.82843112474619 with 2.83242712474619.
- Please retain both short runs and verify the volume, exterior area and valid STEP topology in both construction orders.

Executable SHA-256 `ca778d6997b20420bc1959c33edd2b95377f97ee59165a678b9c4af74a0f7e4f`.
