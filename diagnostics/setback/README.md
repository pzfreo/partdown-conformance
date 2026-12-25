# A tangent setback corner from an offset core

[Original program](patch.part) · [Protocol](../../upstream/protocol/src/lib.rs#L484-L493)

An independent check for the ordinary circular setback. A 12 mm cube
has three unit rounds meeting at its high corner. Each must end 3 mm
short of that corner. Construct the core of potential ball centres
by taking x,y,z ≤ 11 and x+y+z ≤ 31. Thicken by a unit ball and
restrict x,y,z to nonnegative values. The old axial core edges now
terminate at permutations of (9,11,11). Each outer quarter cylinder
ends in the plane through that point normal to its axis. On the new
corner the projection to the convex core is unique and continuous.
The unit vector from that projection to the surface gives the common
normal across all seams. This yields one connected tangent patch
assembled from planar, cylindrical and spherical faces, with the
three original edge fillets ending at exactly the specified setback.
Curvature can jump, so this argument excludes the G2 cases.

The program adds the prisms on the exposed core faces, the circular
sectors on the six edges and balls at the three vertices. Their
contributions outside earlier cells are the exterior normal cones.
At the three new edges the angle between outward normals is
θ = acos(1/√3). The vertex normal cones partition one octant.

| Contribution | Volume in mm³ | Exterior area in mm² |
| --- | --- | --- |
| Truncated core and low faces | 11³ − 2³/6 | 3(144 − 1 + π/4) |
| Three flats and one triangle | 3(121 − 2) + 2√3 | 3(121 − 2) + 2√3 |
| Six sectors | 27π/4 + 3√2 θ | 27π/2 + 6√2 θ |
| Three spherical portions | π/6 | π/2 |
| Total | 1715.913182622270 | 843.908723561860 |

Using [0.2.1](../release021/README.md) from the root

```sh
"$UPPART" build diagnostics/setback/patch.part -o target/setback.step
original/target/release/examples/oval_mass target/setback.step
```

Measured 1715.9131826222695 mm³ and 843.9087235618598 mm².
This is a construction control. It earns no benchmark or direct
fillet credit. The ordinary direct-command trials are separate.

## Actual edge rounds on 0.2.2

[rounds.part](rounds.part) replaces the three axial sectors by square
extensions followed by a fillet on the three exposed axial edges.
Each square overlaps the core and its two face strips. The corner
remaining outside them after the edit is exactly the quarter disk.
The volume and area on 0.2.2 are 1715.9131826222695 and 843.9087235618598
in mm³ and mm², in agreement with the independent calculation above.

A different cut plane with sum 33 and all six edges selected gives
the [minimal refusal](six.part) reported as [UpPart #69](https://github.com/pzfreo/uppart/issues/69).
The [reproduction and calculation](six.md) use d = √3. The sector
construction with r = 1 and s = 1 + √3 independently yielded
1717.1027977915653 mm³ on this build.
