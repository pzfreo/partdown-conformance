The Linux x86-64 0.2.1 wheel at e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc rejects a drafted rectangular extrusion on the identity frame. The equivalent xy(0) sketch builds.

Save this original control as placed.part and run `uppart build placed.part -o placed.step` with default settings.

```text
partdown 2
part "Draw block" {
  sketch footprint on place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]) {
    base = rect(12,10,center:[0,0])
  }
  taper = extrude(footprint,3,draft:30 deg)
}
```

Observed twice, exit 1 with `draft needs one linear pull below 90 degrees`. The input has one positive extrusion, no reverse or both flag, and a 30° draft. Replace only the support with `xy(0)` for a successful control.

The local axes are X, Z × X = Y, Z, and the origin is zero. This placement preserves every section. At height z in [0,3], the rectangle measures (12 − 2z/√3) × (10 − 2z/√3). Both dimensions remain positive. Integration gives 372 − 66√3 = 257.6846467004541 mm³. The xy control measures 257.68464670045415 mm³. Please allow the placed equivalent or explicitly identify unsupported sketch placement.

Public Partdown 2 examples establish the components independently. [Positive draft on a pad](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/boulder-climbing-rover/source/blanket.part.txt#L25) at fa2d53449a3dfe7c8356695c60f2af1f716740a7, 23 December 2026 UTC, MIT. [Placed sketch](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L31) at 7beab763981e05a3464361725a39c6c428eeb160, 24 December 2026 UTC, no root licence detected.
