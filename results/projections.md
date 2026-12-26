# Hidden-line projections, 26 December 2026 UTC

All 30 projections now pass B38. The [rim visibility review](../pilots/visibility/README.md) resolved the nine earlier disagreements. Fresh builds of all six cylinders and six drilled boxes passed. The other 18 results stand.

## Original measurements

All 30 IDs now have Springcraft B38 results. The [three pilots](pilot116/retest/record.json)
passed again in isolation. The [other 27](round116/retest/record.json)
gave 18 passes and nine failures. The earlier [mixed pilots](../pilots/drawings/README.md)
overlap this family. Each ID counts once. Keep all 21 primary passes
and all nine primary failures.

[OCCT](round116/retest/occt.json) passed all nine misses at 1e-7 on
the identical exports. The [comparison](round116/retest/comparison.json)
records exact STEP hashes, both marks and the B38 errors. For a Boolean
stock the last export is the one drawn. Each final input and output
matched the [stock hashes](measurement-inputs.csv). The two readers
disagree on the same model. Treat these as open measurement discrepancies
pending isolation of the visibility or sampling error. No PartUp defect
is established. No secondary result replaces a Quiddity failure.

For example, projections-42b538890cf4f4dd has a hidden vertex 0.0002549 mm
off the expected curve. B38 checks the vertices separately from chord
error. The chord bound of 0.01 mm does not excuse the vertex error.

## Reproduce

Use PartUp 0.2.5, Quiddity 0.7.3 and OCCT 7.8.1. Start with fresh
recording directories. The second opinion reads only saved misses.

~~~sh
cargo build --locked --release --bins
bash build-occt.sh
for group in pilot116 round116; do
  target/release/partdown-corpus run results/$group/retest/selection.ids target/project-$group --drawings --normals --closest --cylinder
done
target/release/partdown-corpus second-opinion target/project-round116 target/project-occt
~~~

The [secondary reader](../worker/occt.cpp) uses OCCT hidden-line removal
on the exported solid. It reads visibility intervals directly, skipping
vertical edges and smooth internal seams. It neither constructs a new
projected solid nor edits the export. The view normal points toward the
observer and its x axis is the judge's horizontal axis. For the line,
circle and ellipse intervals in this family it evaluates the curve
and projects the points. The second derivative bound for radius R
gives a chord error at most RΔθ²/8. The sampling target is one tenth
of the requested tolerance. Other curve types are declined.
