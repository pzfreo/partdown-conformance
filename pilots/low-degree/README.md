# Nine periodic prism translations · Partdown 2

26 December 2026 UTC. All [nine inputs](selection.ids) passed at 1e-7 in
the [targeted judge report](report.json.gz) on the [frozen CLI](../main1ce7/README.md).
Each has eight standalone programs in suite/cases. These results concern
profile translation. They do not establish a native periodic spline call.

## Why this is a profile translation

Springcraft explicitly permits [translating a profile's segments into
kernel curves](../../upstream/doc/contract.md#what-an-adapter-may-do).
The [generator](../../upstream/suite/src/generate/hair.rs#L124-L203)
identifies both representations, including the uneven knots. No alternate
solid constructor is needed for the prism. Each program still calls
extrude once for it, using the supplied frame, height and ordered boundary.
The containing box uses Springcraft's own stand-in. All Boolean requests
are unchanged. No solid is approximated or built in the adapter.

* Three linear uniform and three linear alternating-knot loops. On a
  knot interval [a,b], set u = (t−a)/(b−a). The two linear basis functions
  are 1−u and u. Their image is the entire directed segment between the
  two controls. The [polygon](../../suite/cases/spline-prisms-low-degree-21dd50b96c73bf95/a.part)
  lists all 48 vertices once and closes the seam. The extrusion has no
  parameter-speed input. The original knot vectors remain in the report.
* Three uniform quadratic loops. On each span with controls A,B,C the
  polynomial has Bézier poles (A+B)/2, B, (B+C)/2. Its halfway point
  is (A+6B+C)/8. The regular control polygon gives equal legs and hence
  equal half chords. Use the [three-station parabolic form](../parabolic/README.md)
  once per span inside [one path](../../suite/cases/spline-prisms-low-degree-075c0c3cc32743fa/a.part).
  Its endpoints and halfway point determine the quadratic. The translator
  takes them from Springcraft's own spline evaluator. It checks input leg
  lengths for symmetry allowing 16 machine epsilons times coordinate scale
  for binary rounding. No point is moved and no judge tolerance changes.

The [offline check](check.mjs) verifies all original controls, knot
sequences, emitted stations and 252 judge checks. It also compares
measured volume against the polygon area or the midpoint polygon plus
two thirds of each corner triangle, multiplied by height. All nine agree
within 1e-9 mm³. Higher degrees remain open.

## Reproduce

From the repository root with the pinned upstream checkout and PARTUP,
use the first two commands for offline verification. The remaining
commands describe the original targeted run in a fresh directory.

~~~sh
node pilots/low-degree/check.mjs
node results/frozen/unsupported/progress.mjs
cargo build --release --locked --bins
target/release/partdown-corpus run pilots/low-degree/selection.ids target/low-degree \
  --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
~~~
