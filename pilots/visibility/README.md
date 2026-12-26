# Circular rim visibility, 26 December 2026 UTC

The [nine B38 misses](selection.ids) comprised six cylinders and three
drilled boxes. Three bores missed hidden lines only. Two cylinders
missed hidden lines only and four missed both visible and hidden lines.
All [nine pilots](record.json) passed at 1e-7 on PartUp 0.2.5 with
Quiddity 0.7.3. All twelve affected models passed fresh builds in
[the first batch](../../results/pilot116/visibility/record.json) and
[the second batch](../../results/round116/visibility/record.json).
The three controls had no split to refine. They retained the existing
Quiddity result. The ledger counts the twelve repeats once. All other
projections keep their original marks.

## What changed

The [original comparison](../../results/round116/retest/comparison.json)
records nine Quiddity failures and OCCT passes. The hidden arc of
projections-42b538890cf4f4dd ended at approximately (−0.825676, 0.267067).
The exported far rim becomes tangent at (−0.825676, 0.266812), a shift
of 0.000255 mm. This agrees with the original hidden vertex error.
The [audit](measurements.json) records both sets of endpoints. An arc
crossing the parameter seam can have an extra pair of coincident endpoints.

The [worker](../../worker/rim_visibility.rs) starts from Quiddity's
hidden-line removal with edge and face identifiers. It refines a split
only on the farther of two whole coaxial circular rims of a cylinder
or through bore. It retains the reader's other edges and traced silhouettes.
The worker has the STEP and view, with no access to Springcraft's expected
curves. It uses the following visibility tests for the far rim.

* On a convex cylinder, the cap faces away. The rim is visible where
  Quiddity's outward wall normal points towards the viewer. The boundary
  occurs where their dot product vanishes.
* In a straight through bore the sightline must stay within the empty
  cylindrical channel until it reaches the opposite opening. The channel
  is convex. Quiddity intersects the ray with the near cap plane. The
  visibility change occurs where the distance to the opening centre equals
  the radius. A tangent to the interior wall alone cannot establish this.

For both tests the two extrema along the transverse viewing direction
bracket one transition per half turn. The worker bisects each bracket
56 times. It samples Quiddity's actual STEP edge over the measured
intervals, then maps each point with Quiddity's view. Orthogonal
projection cannot enlarge the second derivative of a circle of radius
R. The interpolation error is at most RΔθ²/8. The sampling target is
0.001 mm, one tenth of the original chord tolerance. This method is
limited to these simple stocks. It does not handle extra occluding
features, partial rims or multiple bores.

## Independent check

The [audit](../../examples/visibility_audit.rs) checks final source
and STEP hashes against the [original exports](../../results/measurement-inputs.csv).
In projection both rims are equal ellipses. Choose s along the line
between their centres, starting at the far centre, and t perpendicular
to it. With centre separation D and minor radius b, the far ellipse
satisfies (s/b)² + (t/R)² = 1. Tangencies to the cylinder's projected
generators lie at s = 0. For the bore the second ellipse has s replaced
by s − D, so intersection requires s = D/2. The audit verifies both
endpoints against the ellipse and their respective s condition and
requires opposite signs of t. These equations supply no worker samples.

## Reproduce

Use fresh directories and the pinned tools with PARTUP configured.

~~~sh
cargo build --release --locked --bins --example visibility_audit
target/release/partdown-corpus run pilots/visibility/selection.ids target/check-nine --drawings --normals --closest --cylinder
for g in pilot116 round116; do
  target/release/partdown-corpus run results/$g/visibility/selection.ids target/check-$g --drawings --normals --closest --cylinder
done
target/release/examples/visibility_audit target/check-pilot116 target/check-round116 >target/transitions.json
cmp pilots/visibility/measurements.json target/transitions.json
~~~
