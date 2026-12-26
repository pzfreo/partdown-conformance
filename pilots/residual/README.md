# Boundary measurement retests

The last 13 unresolved measurements involved seven families. All models
are unchanged Partdown 2 programs. PartUp 0.2.5 built the solids.
The worker reads only Quiddity 0.7.3 STEP geometry. Neither the requested
parameters nor any control values are inputs to its measurements.

## Selection and controls

The [nine pilots](selection.ids) cover two nearly coincident boxes and
a shallow cap, two wider crease scans and a horn torus, two large fillets
and a 128-turn sweep. The [four additional cases](expansion.ids) complete
the affected groups. Rounds 74 and 90 repeat their pilots with the
additional IDs. Their initial reports are [here](round74-initial.json)
and [here](round90-initial.json). The other pilot reports are under
each result group's residual directory. The second sweep has a separate
residual-extra report. Original failures and secondary marks remain in
the parent result groups.

* [Box shells](../../results/round2/boxes.md) provide independent signed
  volumes and areas. When planar mass properties are unavailable, sum
  oriented tetrahedra about the bounds centre. Check face senses against
  the STEP normals. This requires planar faces with single linear loops.
* [Cap witnesses](../../results/pilot90/thin-caps.json) test the midpoint
  between pole and disk. A single band with a pole and disk needs more
  than two boundary tolerances of height. The point tolerance is unchanged.
  For axial and radial semiaxes 6 and 3, integrating the elliptical
  sections gives volume π·9·h²/6·(1−h/18) at height h = 0.000006.
* [Crease scans](../../results/pilot99/crease.md) require the outer
  quarter of the spindle torus. Solve distance to its equatorial disk
  along the ray and restrict roots to the measured quarter patch.
  For the [horn union](../../results/pilot81/README.md), omit torus
  contacts internal to the capped cylinder. Both corrections require
  matching STEP trims. The two scans cover 16,299 membership questions.
* [Reader timeouts](../../results/reader-stages.md) occurred on large
  periodic spline faces. For a homogeneous monomial f of degree k,
  div(X f) = (3+k) f. Integrate oriented flux divided by 3+k for k
  from zero through two. Use the spline derivatives, eight-point Gaussian
  quadrature on knot spans, compensated sums and subdivision checks.
  Check vector area closure with the remaining analytic faces. Cache the
  resulting moments. For the long sweeps refine scalar area separately
  in each parameter. This numerical convergence check has an independent
  control for these two sweeps. With T = 256π the disc centre travels
  around radius 1.5 and rises 10/T per radian. The two ends and the
  side have area π/2 + (T/2) ∫₀²π hypot(10/T, 1.5 sin φ) dφ.
  A 65,536-point midpoint sum gives 2414.867600871 mm². Each export
  measures 2414.867600861 mm². The volume is 10π/4 mm³.

## Reproduce from the repository root

Use fresh recording directories with the pinned worker environment.
Run the first loop before the expansions and inspect the judge reports.
The scripts use the original group flags. The second loop reruns the
complete selected fillet and cap groups and only the remaining sweep.

```bash
set -eu
cargo build --locked --release --bins --example residual_measure
p=pilots/residual
a=target/final-nine
b=target/final-groups
mkdir -p "$a" "$b"
for g in round2 round90 pilot99 round99 round81 round74 round85; do
    grep -Fxf "$p/selection.ids" "results/$g/selection.ids" >"$a/$g.ids"
    bash "$p/run.sh" "$a" "$g" "$a/$g.ids"
done
for g in round74 round90 round85; do
    sub=residual
    if test "$g" = round85; then sub=residual-extra; fi
    bash "$p/run.sh" "$b" "$g" "results/$g/$sub/selection.ids"
done
bash "$p/check.sh" "$a" "$b" >target/checked-paths
wc -l target/checked-paths
jq -r '.[] | [.id,.call] | @tsv' "$p/controls.json" >target/witnesses
awk 'NR==FNR {want[$1,$2]=1; next} ($1,$3) in want' target/witnesses target/checked-paths >target/respaths
target/release/examples/residual_measure target/respaths >target/audit.json
jq 'sort_by(.id,.call)' target/audit.json >target/sorted.json
cmp target/sorted.json "$p/controls.json"
```

The audit checks 97 previously captured exports, including recovered
fillet calls. Later operations first reached during retest have no old
hash to compare. [paths.sh](paths.sh) locates the original local captures
if available. The [17 controls](controls.json) can also be checked offline
with the results tests. Only the original judge determines a pass.
