# Keyed plate cam

The public cam has 16 uniform cubic spans. The first three controls
repeat at the end. For a span written as coordinate polynomials x and y,
integrate (x y′ − y x′)/2 over [0,1]. The area contribution of coefficients
i and j is j(xᵢ yⱼ − yᵢ xⱼ)/(2(i+j)) for j positive. The station test
separately checks the projected sections in the generated cutting tools.

Project each span's four controls along the second control's radial
direction. Every projected distance exceeds the hub radius. By convexity
each whole span clears that disk. The key tip corners lie inside the hub.
For bore radius r, key half width w, intersection abscissa a and tip
abscissa u, replace the small circular segment by its bounding rectangle.
The removed area is r²(π − asin(w/r)) + aw + 2w(u − a). Multiply by
the full height and subtract from the plate and hub volumes.

After building the original curve_inputs example, run from the repository root

```sh
id=part-machined-plate-cam-315138f8918478c7
echo "$id" | original/target/release/examples/curve_inputs --first |
  python3 -B diagnostics/drive/check_cam.py "observed/families/coverage/round103/cases/$id"
```

The integral predicts 5660.255761354492 mm³. The extra check does not
replace any step in the original judge.

## Round 103 verification

The other two drive plates are meshing gear pairs. Their individual
gear programs built, but the union reached the 60 second limit in
both modes. Two sharp lens edits were refused and the third exceeded
the limit in both modes. The cam passed at 1e-7 in each mode. The
largest projected station error was below 1.67 × 10⁻¹³ mm.

For the helical group the 0.2.4 wheel accepts the long twisted
sweeps in a single operation, avoiding a join at the intermediate
turn. The helical gear still uses the repeated tooth-space cutter.
See [selection](selection.csv) for the reserved left-hand gear.
Expansion requires three strict passes in each mode.
