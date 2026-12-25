# A point 3 mm from a sleeve wall returns Unknown

Original non-scoring example for Quiddity 0.7.3. From the repository
root, using the [0.2.0 wheel](../v020/README.md) and the pinned reader:

```sh
folder=$(mktemp -d)
"$PARTUP" build diagnostics/thin-tube/sleeve.part -o "$folder/sleeve.step"
cargo run --offline --quiet --locked --release --manifest-path original/Cargo.toml \
  --features observed --example trace_point -- 0 0 10 "$folder/sleeve.step"
python3 diagnostics/thin-tube/check.py
```

Expected Out. Both STEP cylinders have axis Z, with radii 3 and 3.0001
and ends at heights 0 and 20. The centre of the bore is in air.
Observed Unknown. The seven ray directions in the
[reader](https://github.com/pzfreo/quiddity/blob/9560a340fb0f10f02105d82a583f545da4dca1d3/crates/haecceity/src/classify.rs#L15-L26)
(haecceity 0.7.3, Apache-2.0) each give two transverse crossings.
Their greatest spacing is 0.00016734 mm. The reader's
[clean_hits](https://github.com/pzfreo/quiddity/blob/9560a340fb0f10f02105d82a583f545da4dca1d3/crates/haecceity/src/rays.rs#L436-L448)
requires consecutive crossings to be farther apart than edge_tol,
at least four times the chord tolerance, or 0.0008 mm.

For the two [round 69](../../observed/families/coverage/round69) B9
traces, run the same point diagnostic on each 04-intersection export
with the corresponding world coordinates in check.py. Both returned
Unknown. The points are 1.684581 and 1.959634 mm from the respective
axes, inside the 2 mm bores. Solving both cylinder quadratics for each
normalised ray gives seven positive hit pairs within the finite height.
The maximum separations are 0.00075745 and 0.00053330 mm. No change to
the meridian of an exact cylinder can separate those hits. No score
uses this calculation.
