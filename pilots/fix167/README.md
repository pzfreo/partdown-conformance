# Overlapping prisms with separated spline walls

26 December 2026 UTC. PartUp 0.2.8 ad2bf54b9eface8e64f9b6b2e4629ddc90dc452f
on Linux x86-64 fixes both isolated #167 controls. Quiddity 0.7.3 measured
17.55559663745051 and 4.979385537375436 mm³ for those differences.

Change only the closing vertices to produce overlapping prisms. Run
`partup build curve.part -o curve.step` and `partup build point.part -o point.step`.
Both stop on the second extrusion with numerical failures on face 2 of
each operand. The first reports “intersection curve did not reach tolerance”
and the second “intersection point did not converge”.

Expected behaviour is a valid difference with positive volume strictly
below the first operand's volume. The solids overlap in their interiors
and a positive part of the first extends beyond the second. The named
spline walls cannot intersect.

| Example | First and second volumes (mm³) | First and second wall projection ranges (mm, rounded) | Interior axial positions (mm) |
|---|---|---|---|
| curve | 33.56927415, 16.24270353 | [−31.8624, −30.8013], [−28.7654, −27.7555] | 5.6361, 6.2139 |
| point | 21.67583198, 13.51777993 | [−8.6556, −8.2330], [−10.3709, −9.3454] | 3.8486, 5.8916 |

Build each extrusion alone. Quiddity finds all four solids geometrically
valid and agrees within 2e−13 mm³ with the integral of (x dy − y dx)/2
times height. Project the centripetal interpolating cubic's four Bernstein
controls onto the normalized cross product of the two extrusion axes.
The projection is constant along each generator. The second closing
vertices project to −29.86295 and −10.95139 respectively, so the first
wall in each example lies outside the entire second solid.

For an interior witness take the segment from each closing vertex to
the midpoint of its spline chord. Both open segments lie inside the
convex profiles. Select equal projections of −29.5 mm for curve and
−10.7 mm for point. The two generators meet strictly inside both height
intervals at the axial positions above.

## Springcraft follow-up

[PartUp #178](https://github.com/pzfreo/partup/issues/178) contains both
original reductions. Run `node check.mjs` and `node check.mjs --point`
for the independent mathematics. The three [selected IDs](selected.ids)
are the entire [separated wall group](../fix160/separated/README.md).
The [new report](report.json.gz) retains one refusal and two unsupported
marks with identical diagnostics. No final STEP was emitted for the
failed operations. No score changes.

GitHub Actions artifact 17934842526 at [ad2bf54](https://github.com/pzfreo/partup/commit/ad2bf54b9eface8e64f9b6b2e4629ddc90dc452f)
has the following SHA-256 digests.

| File | SHA-256 |
|---|---|
| ZIP | cfe807ea25a295ad20236e88099ced1631c2331f4cb56a2d3d1e2f4d8862971b |
| wheel | ebc04effcfaa48cd512ed669868617d83fd9cf286a9fcdbec65582c7c939e039 |
| partup | 3e51719013a2702307c254297c81acb10e71b1b30dc1cda23946aea9d72a9245 |

From the repository root with PARTUP set to this executable and OUT a fresh path

~~~bash
target/release/partdown-corpus run pilots/fix167/selected.ids "$OUT" --threads 2 \
  --cylinder --normals --closest --curvature --step-input --screw --sweep \
  --sweep-path --drawings --interference
~~~

## Union control for 4906a32766e17b8e

The [third reduction](union.part) preserves the two frames and heights,
rounds the relevant spline stations to four decimals and closes each
sector with straight sides. Its [independent volume calculation](union.md)
and [issue comment](https://github.com/pzfreo/partup/issues/178#issuecomment-8103512551)
show why lengthening a remote end cannot change the overlap.
This diagnostic uses no edited Springcraft cases. Run from this directory
with PARTUP set to the pinned CLI.

~~~bash
set -eu
node check.mjs --union
out=$(mktemp -d)
sed '/combined =/d' union.part > "$out/implicit.part"
sed 's/11\.51918564570174/12/' union.part > "$out/first.part"
sed 's/14\.51226835184033/15/' union.part > "$out/second.part"
sed 's/14\.51226835184033/15/' "$out/first.part" > "$out/both.part"
for name in first second both; do
  p="$out/$name.step"
  "$PARTUP" build "$out/$name.part" -o "$p"
  ../../target/release/examples/inspect_export "$p" | sed -n '1,3p'
  printf '%s\n' "$p" mass | ../../target/release/occt-measure
done
"$PARTUP" build "$out/implicit.part" -o "$out/implicit.step" || echo 'Check second extrusion diagnostic'
"$PARTUP" build union.part -o "$out/union.step"
~~~
