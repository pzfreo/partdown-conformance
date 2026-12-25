PartUp 0.2.4, Linux x86-64, e6ebf4b71843872f512358eb67f0a4e665521980.

The CLI finds the exact crossing of a self-intersecting sketch but
classifies it as unsupported. Could this specific diagnostic use
the invalid-input category when the kernel establishes a proper
crossing? This is a diagnostic classification request. The refusal
to build the solid is correct.

Save as `cross.part` and run in a fresh directory.

```text
partdown 2
part "Diagonal crossing" {
  sketch plan on xy(0) {
    border = path([0,0],line([8,0]),line([0,3]),line([8,3]))
  }
  block = extrude(plan,2)
}
```

```sh
partup build cross.part -o cross.step
sed 's/line(\[0,3\]),line(\[8,3\])/line([8,3]),line([0,3])/' cross.part >control.part
partup build control.part -o control.step
```

Observed exit 1 with no STEP and `unsupported: the region crosses itself near (4.000000, 1.500000)`. The control exports successfully.

The two diagonals run along (8−8t,3t) and (8s,3s). They meet at
s=t=1/2 in both open segments. Their determinant is −48, so this is a
transverse crossing of a single boundary. The control has a simple
8 × 3 rectangle and depth 2, predicting volume 48 and area 92.

An explicit invalid-input category would distinguish a proven
geometric error from a missing operation in Springcraft B18. Please
keep unsupported operations and ambiguous near contacts separate.
No request to accept the crossed contour or to change tolerances.
