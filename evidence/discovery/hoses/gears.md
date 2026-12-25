Public Partdown 3 gear evidence. [Sun](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/model/sun.part.txt#L9), [planet](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/model/planet.part.txt#L9), [ring](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/model/ring_gear.part.txt#L9) and [published STEP](https://github.com/sergiudanstan/robotic-gripper/blob/9b884be1c850bbd46358aa21b575eabab88762df/robotic-gripper.step). Commit 9b884be1c850bbd46358aa21b575eabab88762df, 2026-12-25 19:50:10 UTC. Checked 2026-12-25. No root licence found. No compiler build is involved.

All three use module 1 mm and backlash 0.08 mm. Traverse the STEP edges to VERTEX_POINT in each MANIFOLD_SOLID_BREP and inspect the lower transverse plane. Ignore the planet bore and outer ring cylinder.

| Solid | z (mm) | Tooth count | Radial range (mm) | Tooth vertices |
|---|---:|---:|---:|---:|
| #22169 | −93 | 12 | 4.75 to 7 | 144 |
| #27654 | −92.5 | 18 | 7.75 to 10 | 216 |
| #11890 | −93.5 | 48 internal | 23 to 25.25 | 480 |

### Reconstruction check for external teeth

Use radians. R = n/2, α = 20°, B = R cos α. Use five equally spaced roll parameters t from zero to √(((R+1)/B)²−1). The predicted radius is B√(1+t²). The absolute angle relative to the nearest tooth centre is

    π/(2n) + tan α − α − (t − atan t) − 0.08/(2R).

Add the root station R−1.25 at the base angle. The 360 external vertices match within 2 × 10⁻¹⁵ mm radially and 7 × 10⁻¹⁴ degrees angularly. This checks the sampled vertices, not the curves joining them.

### Internal control

The ring names inside and a half-pitch turn of 3.75°. Sample five equally spaced roll parameters between the values for radii 23 and 25.25. All 480 radial errors are below 1.1 × 10⁻¹⁴ mm. Reversing the involute term while retaining the external backlash deduction predicts absolute angles larger than observed by 0.02073704375° at every station, measured against the nearest multiple of 7.5°. The constant difference is an observation, not a universal correction or evidence of a PartUp defect. More internal profiles would help resolve the convention.
