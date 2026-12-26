# Spline stock for 23 unequal chamfers

26 December 2026 UTC. The historical [selector audit](../../v3/cap-controls/arguments.csv)
had 29 of 102 two-distance requests without a base. Since the spline
translation, **96 have stock and six still need it** (three slabs and
three sweep paths). These 23 new Partdown 2 stock checks do not attempt
an edit, establish a Partdown 3 rule or change any Springcraft marks.

The [nine pilots](pilot.json) took the first, upper middle and last
eligible IDs for loft caps, prism rims and turned rims. The [14 remaining
checks](remaining.json) include eight single-step chains. The original
points come from the [argument exporter](../../../examples/chamfer_arguments.rs)
and are checked against frozen feature points where present.

All 23 built on [PartUp 57c7ebded](../README.md#reproduction). Quiddity
0.7.3 found one geometrically valid solid each. At the 1e−6 mm selector
distance the numerical edge search found one edge per point. Maximum
distance was below 4.55e−13 mm. OCCT 7.8.1 measured below 7e−15 mm on
the same files. Each reference point inverted onto exactly one trimmed
face within 6.47e−15 mm. The two newly available top-plane references,
1ff9cfc324a98ce0 and ff9c1f472a3a0af5, both have a directly incident cap.
This brings the earlier four top-plane candidates to six.

In ten cases the exported reference face bounds the selected edge
directly. In the other thirteen it does not. A smooth wall can span
multiple STEP faces. This diagnostic does not infer an invalid request
or switch to a neighbouring patch. [Springcraft](../../../upstream/doc/api.md#chamfer_two)
uses the face to assign the first setback. Both original points and both
distances must survive any future translation.

Run the first two commands offline from the repository root. To measure
fresh exports use the pinned PARTUP and build the OCCT helper as in the
[cubic checks](../../cubic/README.md). STEP timestamps can change hashes.

~~~bash
node pilots/fix160/references/measure.mjs pilot
node pilots/fix160/references/measure.mjs remaining
cargo build --release --locked --example edge_gap
export EDGE_GAP=target/release/examples/edge_gap
for group in pilot remaining; do
  out=$(mktemp -d)
  node pilots/fix160/references/measure.mjs "$group" "$out" > "$out/report.json"
done
~~~
