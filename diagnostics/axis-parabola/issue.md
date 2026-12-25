UpPart CLI 0.2.0 at 20a73caa3a9642e2a360c5671e3bf658e283296c on Linux x86-64 with default options. Related to #13 and #15, here the surface is a spline revolution with a parabolic meridian. The cut depends on the position of the revolution seam.

Save as spout.part and run `uppart build spout.part -o spout.step`.

```text
partdown 2
part "Spout" {
  sketch meridian on xz(0) {
    profile = path([3,2],spline([[0,0],[3,-2]]))
  }
  body = revolve(meridian,axis:y,at:0)
  sketch mask on xy(0) {
    side = rect(16,8,center:[0,-4])
  }
  trim = cut(mask,from:-8,depth:16)
}
```

Observed twice with fresh output paths, exit 1 with `trim: numerical failure: face split: a hole lies in no region, on the revolution face 1 of solid 0 of input 0 about (0.0000, 0.0000, -0.0000)`.

Rotate just the mask a quarter turn by replacing `rect(16,8,center:[0,-4])` with `rect(8,16,center:[-4,0])`. This builds, and an independent STEP reader measures 45.23893421169304 mm³. Omitting the trim entirely gives 90.47786842338604 mm³. Both diametral cuts must halve the full volume by axial symmetry, independent of the interpolation law.

For the symmetric quadratic passing through the three points, inner radius at height z is 3z²/4. Integrating π(9 − 9z⁴/16) from −2 to 2 gives 144π/5 mm³. Each half has volume 72π/5. Their cross-sections have the same axis contact. Shifting the middle sample to [1,0] removes the contact and the original cut builds.

The source is an original control. Public Partdown 2 point-list example [shuttlecock outline](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L26), 7beab763981e05a3464361725a39c6c428eeb160, 24 December 2026 UTC, no detected root licence.
