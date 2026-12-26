# Complete ellipses, screw sweeps and partial turns

All nine pilots passed at 1e-7 on PartUp 0.2.5 and Quiddity 0.7.3.
All 51 checked-in sources matched the corresponding compiled inputs.
The sorted first, middle and last IDs of helices and equal curved lofts
cover a circular and polygonal screw section, two elliptical lofts and
one circular loft. The three tangent-to-axis pilots exhaust the remaining
historical partial-revolution IDs with complete source profiles.

* A rational quarter has weight cos(π/4). The tangent intersection is
  the control point. All endpoint coordinates, control coordinates and
  weights must match Springcraft's four-quarter encoding exactly, with
  any cyclic start. The radii 6 and 3 give Partdown diameters 12 and 6.
  Equal sections at distance h enclose 18πh. B0 compares the loft with
  the supplied prism. A single conic segment still lacks this form.
* An axial section rotated by θ advances by rise × θ. Each full turn
  advances by 2π × rise. The number of turns is angle / (2π). The
  generated frame uses the original origin and axis. The independent
  helix motion does not require tessellation or constructing a path.
* A partial revolution preserves the local angle convention and the
  supplied profile, including tangent contact at the axis.

[Language sources and all historical IDs](../../evidence/discovery/syntax-audit/README.md)

~~~sh
target/release/partdown-corpus run results/pilot69/selection.ids target/repeat-pilot69 --normals --closest --screw
target/release/partdown-corpus run results/round69/selection.ids target/repeat-round69 --normals --closest --screw
~~~

The expansion verified 221 more input files. All 27 remaining helices
and all five remaining curved lofts passed at 1e-7. The combined result
is 30 helical sweeps, eight curved lofts and three partial turns passed.
