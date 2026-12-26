# Crossing cubic walls · 26 December 2026 UTC

[PartUp #174](https://github.com/pzfreo/partup/issues/174) reproduces the
three remaining convergence errors on [57c7ebded](../README.md#reproduction).
Each Partdown 2 diagnostic keeps one spline from each profile and closes
it radially to the sketch origin. The last two use four-decimal stations.
These independent examples carry no Springcraft marks. All three original
requests remain unsupported.

| Original spline-prisms suffix | Reduced file | Original projected overlap (mm) | Reduced overlap (mm) | Isolated volumes (mm³) |
|---|---|---:|---:|---|
| a580ac270c1073a3 | [a580](a580.part) | 1.338252 | 1.338252 | 24.61051346 and 49.34000455 |
| d990bfc36091e95a | [d990](d990.part) | 0.290397 | 0.290334 | 65.24868355 and 12.81342059 |
| e67cf3971d9561b8 | [e67c](e67c.part) | 0.521704 | 0.521737 | 16.48161167 and 17.40893784 |

The CLI reports intersection curve convergence failure on the second
extrusion in all three examples, even after omitting the final intersection.
Each isolated extrusion builds. Quiddity 0.7.3 reports six geometrically
valid solids. Volumes agree within 2e−13 mm³ with the area integral
½∫(x dy − y dx) times height. Radial lines contribute zero to the integral.
Rounding the a580 stations to four decimal places lost that reproduction.
No original test was changed.

## Why the walls cross

[The offline check](check.mjs) evaluates the selected original uniform
B-spline spans using the [diagnostic indices](../separated/README.md)
and separately interpolates each control example with the documented
[four-station rule](../../../evidence/discovery/dec26/knob/README.md).
In each reduced sketch the ordered Bézier controls have positive pairwise
determinants about the origin. Their angular order and common open half
plane keep the cubic inside the radial closing rays. Its projection
below is strictly monotone, so it cannot cross itself.

Project both base curves onto n = unit(z₀ × z₁) for extrusion axes z₀ and z₁.
Successive differences of projected Bézier controls have one strict sign
on each wall. The derivative is a positive weighted average of those
differences times three. Every shared coordinate therefore selects a
unique pair of base points p,q. Solve p + s z₀ = q + t z₁ by projecting
q − p onto z₁ × n and z₀ × n respectively and dividing by |z₀ × z₁|.
The 16 control pairs bound these linear functions. For every pair of
walls both heights stay more than 0.24 mm from either cap throughout
the overlap. A common tangent plane would contain both extrusion axes
and thus be perpendicular to n, contradicting the nonzero projected
derivatives. The crossing is transverse and gives positive common volume.

## Reproduce from the root

Use the pinned PARTUP binary and a fresh OUT directory. The three combined
builds currently fail. The six individual ones should succeed.

~~~bash
d=pilots/fix160/crossed
node "$d/check.mjs"
for file in "$d"/*.part; do
  name=$(basename "$file" .part)
  "$PARTUP" build "$file" -o "$OUT/$name.step" || echo "Combined build failed for $name"
  for k in 0 1; do
    p="$OUT/$name-$k"
    sed -n "1,2p;/^  sketch plan${k}_/,/^  solid$k =/p;/^}/p" "$file" > "$p.part"
    "$PARTUP" build "$p.part" -o "$p.step"
    target/release/examples/inspect_export "$p.step"
  done
done
~~~
