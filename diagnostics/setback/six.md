# Support six unit fillets meeting at a clipped cube corner

PartUp 0.2.2, Linux x86-64 build 7d12454cb62d1c1c8df58aae1028d05ea97ebbe1.
Save this original example as six.part and run
`"$PARTUP" build six.part -o six.step` in an empty directory.

```
partdown 2
part "Clipped cube" {
  sketch base on xy(0) { square = rect(12,12,center:[6,6]) }
  block = extrude(base,12)
  sketch bevel on place(origin:[11,11,11],z:[-1,-1,-1],x:[0,-1,1]) {
    plane = rect(50,50,center:[0,0])
  }
  clip = cut(bevel,depth:10)
  patch = fillet(edges(near: [4,12,12]) + edges(near: [12,4,12]) + edges(near: [12,12,4]) + edges(near: [12,10.5,10.5]) + edges(near: [10.5,12,10.5]) + edges(near: [10.5,10.5,12]),1)
}
```

The CLI reports `unsupported: fillets meeting at a corner their ball does not stand back from`.
Without the last operation the clipped volume is 1723.5 mm³,
as expected for a cube less a tetrahedron of leg 3.

The last three witnesses lie at the midpoints of the triangular
face edges. Each of the first three lies on an original edge that
now ends at that triangle. Each new vertex has three selected edges.

For radius 1, intersect x,y,z ≤ 11 and x+y+z ≤ 33 − √3.
These are the four inward parallel planes of the selected faces.
Set d = √3. The centre triangle has vertices given by the permutations
of (11−d,11,11). All three edges have length √2 d and all three
axial centre lines have length 11−d in the positive octant. A unit
ball at each vertex touches all three incident faces, remains inside
the fourth and has distinct contacts. Thus the unit parallel of
this core, trimmed at the three unchanged coordinate planes, gives
a connected tangent solution without overlapping fillets.

Expected volume in mm³, by disjoint nearest-point regions of the core

    11³ − d³/6                                      core
    + 3(121 − d²/2) + √3 d²/2                       face prisms
    + 3(11−d)π/4 + 3√2 d acos(1/√3)/2               axial and diagonal sectors
    + π/6                                           vertex sectors
    = 1717.1027977915653

The vertex normal cones together cover one octant. The other three
faces of the cube stay flat and unrounded.
