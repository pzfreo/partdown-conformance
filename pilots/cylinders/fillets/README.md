# Fillets on crossed cylinders and pipe tees

The [nine pilots](record.json) use the three original pilot IDs per
family, Partdown 2, [PartUp 2e65acf4](../../../results/main2e65.md#binary)
and Quiddity 0.7.3. The [public tube form](../../../evidence/discovery/syntax-audit/cylinders.md)
takes the two axial endpoints and diameter.

| Case family | Pilot results | Follow-up | Primary record |
|---|---|---|---|
| Constant radius at surface contact | 3 passes | All 12 confirmed at 1e-7 | [Three](../../../results/pilot38/tube/fillets/) and [nine](../../../results/round38/tube/fillets/) |
| Variable radius at surface contact | 3 unsupported | [Five more unsupported](more/record.json) | All eight remain B |
| Pipe tee | 3 passes | Native probes only | Retain all ten original frame-preserving programs |

For the 12 constant-radius cases, calls 0009 and 0010 exactly match
the checked-in base and step-01 programs. The original [selector
test](../../../tests/selectors.rs) checks every coordinate and radius.
The variable-radius requests stopped before any modelling. Their
separate stock checks establish only the operands. No constant radius
stands in for a variable fillet.

## Independent stock checks

The [20 measurements](stock.csv) cover the two crossed-cylinder families.
From the [input dimensions](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crossed.rs#L239-L292),
take a half span of length 5. At axial station x between 0 and 5 the
curved cut leaves a square of side 12−q where q²=25−(x−5)².
The integrals of q and q² are 25π/4 and 250/3. The square sweeps
K=720−150π+250/3. Subtracting the cutters leaves K+6×18² per
half span including the solid end. Intersecting with them leaves
5×18²−K instead. The two-ended forms double those volumes.

For the surface check, the pair of curved strips contributes
2×5∫(12−5 sin θ)dθ from 0 to π/2 per half span. The remaining
rectangular side strips use the same integral of q as the volume.
At the middle plane the exposed square has area 49 for the difference,
or 324−49 for the intersection. It disappears on doubling. The
[offline check](../../../tests/results.rs) verifies both area and
volume to absolute error below 1e-8 for each stock.

## Why the pipe tees stay separate

Springcraft [rotates each cylinder frame](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L1516-L1564)
to vary where the seam meets the fillet. The [tube probes](tee) keep
the edge witness and radius, but two axial points cannot transmit
rotation about the axis. For example the first two tee stocks reduce
to identical tube programs despite different stem frames. Keep the
supplied Springcraft extrusion in the primary suite so that PartUp
receives the frame. This does not guarantee an exported seam location.
The three probe marks add no credit. Prior reader evidence refers to
the earlier exports only.

## Reproduction

Set PARTUP to the pinned binary. Run the following in Bash.

~~~bash
set -eu
cargo build --locked --release --bins
p=pilots/cylinders/fillets
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" fillets fillets-pilot38 fillets-round38
target/release/partdown-corpus run "$p/more/selection.ids" "$r/variable" \
  --cylinder --normals --closest --curvature --step-input --screw \
  --sweep --sweep-path --drawings --interference
while read -r id
do
  "$PARTUP" build "suite/cases/$id/base.part" -o "$r/$id.step"
done <"$p/stock.ids"
cargo run --quiet --locked --release --example tube_measure -- --stock "$p/stock.ids" suite "$r"
cargo test --locked --release --test results crossed_cylinder_stocks
~~~
