# Missing mass on spheroids and cap finishes

The [call table](mass.csv) covers **68 explicit mass failures in
24 IDs** from the [nine pilots](record.json) and [expansion](../round90/record.json).
On 26 December 2026 UTC the read-only probe rechecked each saved
STEP against its SHA-256 and reproduced a missing Quiddity 0.7.3
solid mass in every call. A blank value in an export log alone does
not establish a failed request. The table requires both the volume
and area errors in a named Springcraft operation. It excludes later
checks such as seam rotations outside the operation list.

| Evidence per case | IDs | Interpretation |
|---|---:|---|
| mass only | 13 | Measuring fault. All failed checks have missing mass, a NaN value or bound, or a B7 comparison against a missing operand volume. OCCT passed the original checks and both scalar calculations support its measurements. |
| point failure | 9 | Four B9 cases and five B15 or B43 cases have additional point failures. A mass calculation cannot settle those. |
| secondary miss | 2 | The [thin caps](README.md#expansion-reader-comparison) also trouble OCCT. Keep the two marks separate. |

[B7](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L5026-L5030)
requires exact equality with the earlier volumes. NaN fails even a
comparison with itself. None of the 13 measuring faults counts as
a pass. A successful primary replay is still required. No PartUp
defect follows from these missing values.

OCCT returned both scalars for 67 calls on the same files. Maximum
absolute differences from the independent calculations were
9.93 × 10⁻¹⁰ mm³ and 1.12 × 10⁻⁹ mm², both for the oblate chamfer
at call 0002. These are observations, without any new acceptance
threshold. For spheroids-2046dd0e32e52398 call 0010 neither reader
returned mass for the moved intersection. Its predicted volume is
about 1.69646 × 10⁻¹⁰ mm³.

## Independent calculations

The [probe](../../examples/spheroid_mass.rs) takes only dimensions,
relative placements and operation parameters from the input. It
does not read expected measurements or construct geometry. For
[semiaxes a and c](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L36-L166)
write u = z/c. Integrating discs of radius a√(1 − u²) from c − h
to c gives πa²h²(1 − h/(3c))/c. Integrate the surface element
2πa√(1 + ((a/c)² − 1)u²) dz over the same heights. A whole
spheroid has h = 2c. Add the disc to close an intersection cap.
For a box with the cap removed, subtract that disc from the box
area and add the exposed curved surface. The box dimensions along
its common axes determine the cut height. Equal spheroids with
centre distance two after scaling the axes to unit radius touch
only at a point. Their volumes and areas add in a union. Coincident
spheroids contribute one copy.

For a [finished rim](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L560-L636)
the base is at c/2. Solve for the contact height by bisection.
For equal chamfer distances d the chord to the rim is d. Add the
frustum between that contact and the inset base. For a fillet the
contact minus d times the outward unit normal has height c/2 + d.
If its radius is R, the rounded strip has radial coordinate
R + d cos θ, from −π/2 to the normal angle. Integrate πr² dz for
volume and 2πr d dθ for area, including the closing disc separately.
The numerical integrals use composite Simpson sums with 4,096 and
8,192 intervals as a convergence check. Rigid moves preserve both
scalars.

## Replay

Regenerate the call table offline. The optional second command also
reads the original archived exports from the two session directories.
Run from the repository root. Set P90 and R90 to the two run roots.
A new build with different STEP bytes must be audited separately.

~~~sh
cargo run --locked --release --example spheroid_mass >target/mass.csv
cmp results/pilot90/mass.csv target/mass.csv
target/release/examples/spheroid_mass "$P90"/session-1/* "$R90"/session-1/* >target/rechecked.csv
cmp results/pilot90/mass.csv target/rechecked.csv
~~~
