# Support regular inward parallels of an ellipse for offset and draft

UpPart 0.2.2 Linux x86-64 build 7d12454cb62d1c1c8df58aae1028d05ea97ebbe1.
Both examples need the same regular family of parallel curves.
This is a request to extend supported inputs. The public examples
establish the command syntax independently, without establishing
which combinations of shapes a compiler must support.

Save as inset.part and draft.part respectively.

```
partdown 2
part "Oval inset" {
  sketch face on xy(0) {
    oval = ellipse(12,8,center:[0,0])
    inner = offset(oval,-1)
  }
  body = extrude(face,3)
}
```

```
partdown 2
part "Oval inset" {
  sketch face on xy(0) {
    oval = ellipse(12,8,center:[0,0])
  }
  body = extrude(face,1,draft:45 deg)
}
```

Run with fresh destinations.

```sh
"$UPPART" build inset.part -o inset.step
"$UPPART" build draft.part -o draft.step
```

The first reports `expected ellipse or axis-aligned rectangle` even
though the argument is an ellipse. The second reports
`unsupported: drafting an extrusion face`. Removing the draft gives
24π mm³. Replacing ellipse(12,8, with circle(r:4, gives 27π mm³
and 37π/3 mm³ respectively, consistent with a unit inward movement.

The ellipse has semiaxes 6 and 4. Its minimum curvature radius is
16/6, so all inward parallels through distance 1 are regular.
Let L be the integral from 0 to 2π of
√(36 sin² θ + 16 cos² θ), about 31.73087917858118 mm.
An inward displacement t removes a strip with area Lt − πt²,
by integration of the normal Jacobian 1 − κt and total curvature 2π.
The new area is A(t) = 24π − Lt + πt².

* Extrude the inset over height 3. Volume 3A(1) ≈ 140.426811483491 mm³.
* For a constant 45° wall, t = z. Integrate A(z) from 0 to 1 for
  24π − L/2 + π/3 ≈ 60.579981648061 mm³.

Subtracting 1 from both semiaxes would produce a different boundary.

Public Partdown 2 syntax sources include
[negative offset](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L34-L35)
at 0dfba3935868e6745859b5e3118919f703664e51, 25 December 2026 UTC,
no detected root licence, and
[extrusion draft](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/boulder-climbing-rover/source/blanket.part.txt#L22-L28)
at fa2d53449a3dfe7c8356695c60f2af1f716740a7, 23 December 2026 UTC, MIT.
