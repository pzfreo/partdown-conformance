# Limits of the round 90 interpolation construction

These are exact tests for the geometry in the public contracts.
They do not restrict what another representation could implement.

## Generalized blend sections

The [blend definition](../../upstream/doc/api.md#L205-L213) applies
directly to the 24 [G2 prism](../../upstream/suite/src/generate/blends.rs#L79-L155)
cases and the straight portions of all 20
[G2 setbacks](../../upstream/doc/api.md#fillet_setback_g2).
The two further surface-pair inputs below use the same function
with negative thumbweight. All these sections have independent legs,
order n at least two and w less than one.

| Surface-pair suffix | n | w |
|---|---:|---:|
| 27ef7435cbd0795b | 3 | −0.3065041064038968 |
| 77c4901027456ee0 | 2 | −0.24085078201981652 |

In affine coordinates X = 1−α, Y = β near the first contact, the
formula gives

    X = t/(1−w) + O(t²)
    Y = (1−w)t^(n+2) + O(t^(n+3)).

Indeed 1−f starts at order n+1 and the second fraction p₂ has
linear term (1−w)t. Consequently XⁱYʲ starts at order i+(n+2)j.
These orders are distinct for all i+j ≤ 3 because n+2 ≥ 4.
The first nonzero term of any nonzero polynomial of total degree
at most three therefore survives substitution. A polynomial identity
on even a short interior arc would extend to the first contact by
clearing the rational denominators.

A polynomial or rational parametric cubic lies on a plane curve of
degree at most three. For example, a generic line substituted into
its homogeneous parameterization gives at most three intersections
counted with multiplicity, bounding the degree of the image.
Thus no finite sequence of such sketch segments, including the
[four-point cubic spans](../cubic-spans/README.md), represents
these sections exactly. This also explains why preserving removed
area with a circular round cannot supply the specified G2 profile.
The argument does not concern the free part of a corner patch.

## Eight extruded ridges

For the [two spans](README.md#which-open-inputs-reduce-to-simpler-curves)
reflect or reverse the second span so that each is of the form
P(t) = (L t, 3+2t³) in its section plane, with L positive.
A polynomial cubic tracing any subarc must use an affine parameter
change since the first coordinate determines t and the second has
degree three in t. The squared secant speed between a and b is

    L² + 4(a²+ab+b²)².

For a < b < c the difference of the nonnegative expressions inside
the squares is (a−c)(a+b+c). Equality of speeds forces a+b+c = 0.
A second equality for b < c < d would force d = a. Therefore no
four ordered points work, even on the extended cubic. This rules
out using the round 90 interpolant and then trimming off the ends.
It also rules out splitting each ridge into smaller independent
four-point commands. The height-field audit shows that the
extrusion direction itself is correct.

## Variable-radius contact curves

For the eight [arc cases](../../upstream/suite/src/generate/tight.rs#L552-L576)
the flat contact has polar radius A+Bθ with nonzero B. If a
polynomial vanished on this spiral arc, analytic continuation in θ
would give an identity for all real θ. At every fixed angle modulo
2π the polynomial would have infinitely many radial zeros, so it
would vanish identically on every radial line. No finite union of
algebraic sketch segments supplies this spiral. The companion helix
alone does not determine the required section between the contacts.

In the eight [crossed-cylinder cases](../../upstream/suite/src/generate/crossed.rs#L368-L405)
the first contact has coordinates (A+A cos θ, A sin θ, −(A+r)sin θ).
Any plane containing it must contain both tangent-limit endpoints
for the two-ended case. More generally, the contact on an open
interval determines r from −z/sin θ−A wherever sin θ is nonzero.
A constant-radius transition would therefore require constant r
on that interval, contradicting the specified nonzero rate per
unit of edge length. The two contact laws are distinct and both
must be retained. No claim about arbitrary variable sweeps follows.
