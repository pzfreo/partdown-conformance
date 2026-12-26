# Nine Partdown 2 controls, 2026-12-26 UTC

[Public evidence](../../../evidence/discovery/dec26/phoenix/README.md)
supports the operations. All fixtures here are original. These are diagnostic
tests outside the Springcraft suite. A rejection leaves geometry untested.

Run from the repository root with [PartUp 0.2.7 bfd49f5e](../README.md)
(executable SHA-256 ac641b9821bff5ed134e6301818c54c276c4fb3af7e7e3851a3987519c83603c)
and Quiddity 0.7.3. The [runner](../../../examples/phoenix.rs) creates a
fresh output directory. It returns nonzero on rejection or failed checks.

```sh
PARTUP=/path/to/partup cargo run --locked --release --example phoenix -- "$(mktemp -d)/exports"
```

| File | Expected volume in mm³ | Observed |
|---|---:|---|
| [import-keep](import-keep.part) | 144 | L6:29 expected "origin" [#141](https://github.com/pzfreo/partup/issues/141) |
| [import-remove](import-remove.part) | 216 | pass |
| [apex-keep](apex-keep.part) | 89.6 | L6:26 expected ")" [#142](https://github.com/pzfreo/partup/issues/142) |
| [apex-offset](apex-offset.part) | 89.6 | same rejection |
| [apex-remove](apex-remove.part) | 678.4 | same rejection |
| [turn-keep](turn-keep.part) | 21π | pass [#143 documentation](https://github.com/pzfreo/partup/issues/143) |
| [turn-major](turn-major.part) | 49π | pass |
| [turn-remove](turn-remove.part) | 79π | pass |
| [ring](ring.part) | bounded below and above as described below | L6:94 unsupported gear arcs convention [#51](https://github.com/pzfreo/partup/issues/51#issuecomment-8093040129) |

Each successful build must give one valid, geometrically valid solid, no
unresolved faces and matching volume and centroid at 1e-7 scaled by
max(1, absolute expected value). The ring has separate section checks.

* Keep [window.part](window.part) beside either import control. The 6 × 8
  mask spans all 3 mm of the 10 × 12 plate. Both the common and residual
  regions have centroid (0,0,1.5).
* Between z=2 and 6 the pyramid section area is 60(1−z/10)².
  Integrating area and z times area gives 89.6 and 320. The shifted
  apex moves the section centre by (4,2)z/10. For subtraction the plate
  has volume 768 and first moment 3072.
* The strip crosses the whole 4 mm axial length. Inside the cylinder it
  covers radii 2 through 5. For angle θ in radians the common volume is
  4(25−4)θ/2. Integrating the radial first moments gives (Y,Z) moments
  4(125−8)/3 times (sin θ, 1−cos θ). For subtraction negate those moments
  and subtract the sector volume from 100π.
* Pitch radius is 36 × 0.8 / 2. With standard internal addendum m and
  dedendum 1.25m, radii are 13.6 and 15.4. Bound the ring volume between
  the two corresponding annuli of outer radius 20 and height 3. Check
  rotational balance, concentric arcs at both limits and circular flanks.
  This does not certify exact tooth shape or resolve the [eight Springcraft
  gear IDs](../../gear-profiles/README.md).
