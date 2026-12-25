# Can a stretched sphere or ring be turned?

The [offline check](../../original/examples/affine_axes.rs) uses
Springcraft's seed-one input geometry and linear maps. It omits the
within-limit near similarities covered in round 23. It runs no judge.

```sh
cargo run --locked --offline -q --release --manifest-path original/Cargo.toml \
  --features observed --example affine_axes
```

A stretched sphere has semiaxes proportional to the singular values
of its map. The generator uses a scaled diagonal matrix with at most
one shear before rotation. Diagonalize the corresponding two-column
Gram block and take the square root of all three eigenvalues. All
eight spheres have three distinct values. The smallest separation
exceeds 0.332. None is a spheroid.

For a torus with major and minor radii R and r, the support function
after centering and applying an invertible matrix M is

    h(n) = R hypot(n·u,n·v) + r |Mᵀn|

where u and v are the images of the original radial frame axes.
Indeed, maximize first over the ball of radius r at each point of
the generating circle, then over that circle. This also gives the
support of the convex hull. Any axial symmetry must preserve h.
The only nonsmooth directions on the unit sphere are the poles
normal to both u and v, so they fix the only candidate axis.

At a pole, sum the two one-sided slopes in opposite transverse
directions d and −d. The smooth second term cancels, leaving
2R hypot(d·u,d·v). In axial symmetry this must be constant over
all unit transverse d. The two eigenvalues of the Gram matrix of
u,v must therefore agree. The check prints their separation

    hypot(|u|² − |v|², 2 u·v).

All six ordinary ring stretches have separation above 0.29. Even
the two past-limit rings have separations 1.64 and 1.65 times
10⁻⁶. Their first-row perturbations have magnitudes 1.16 and
0.864 times 10⁻⁶. The distinction matters because treating these
as exact similarities would discard part of the request.

This rules out a single revolution for all 16 inputs. A general
affine operation or independently justified alternative is still
needed. No change to tolerances or scores.
