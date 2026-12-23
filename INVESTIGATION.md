# What failed in the earlier Partdown run?

This investigation describes the [1,400-pass baseline](https://github.com/pzfreo/partdown-conformance/tree/b96dd868dfb5d32550a74d2a454a70334871a300). The 21 failing IDs are unchanged. See [the new trial](EDGES.md) for the updated unsupported counts.

[Results](RESULTS.md) · [Earlier case index](https://github.com/pzfreo/partdown-conformance/blob/b96dd868dfb5d32550a74d2a454a70334871a300/springcraft.csv) · [Adapter method](ORIGINAL.md)

The scored run uses UpPart and Quiddity throughout. The diagnostic runs below change how the same exported geometry is measured. They do not change the published score. All runs use Springcraft 3.1.1, seed 1. No tolerance was relaxed.

## The 54 repaired cases

B45 asks for the same fillets or chamfers applied in reverse order and one edge at a time. The adapter used to lose the original selection after the first edit. It now retains distinct corners or opposite circular rims of equal-size edits and compiles every intermediate design. The final sketch or rim selector expresses the accumulated edits. This is a translation test. It cannot distinguish how a kernel implements separate in-memory edits.

All [54 original failures](original/edge-regression.ids) now pass both B45 comparisons. The same change moved 20 more cases in the two-calls-as-one family from unsupported to strict passes. No other case changed verdict against the [previous run](https://github.com/pzfreo/partdown-conformance/blob/38192a040eae29e93e9974982a552236c5a9a022/springcraft.csv).

## What the other 21 failures tell us

| Cases | Evidence from the STEP output |
|---:|---|
| 11 | Replacing point classification and ray intersections with OCCT via OCP 7.8.1.1.post1 in a diagnostic run produced strict passes. These cover seven lemons-and-apples solids, two clear-inside-the-box cases, a horn torus and a revolution. |
| 2 | OCCT also supplied missing mass properties, centroid and inertia for two other lemons-and-apples cases. Both passed the original checks. |
| 6 | The general classifiers struggled near an almost completely rounded cylinder end. Checking the actual trimmed surfaces analytically passed all six cases. |
| 1 | For the random chain, OCCT resolved both the ambiguous points and the extra ray hit. The reversed operation still requires a composite right operand the adapter cannot express. All executed checks passed. Overall coverage remains incomplete. |
| 1 | An exactly tangent cavity produced a STEP boundary that OCCT rejected. The same problem reproduced with SpringRep alone. |

These results give no confirmed Partdown translation error among the 21. The tangent cavity is a real interoperability problem for an UpPart user. The other results point to reader or adapter limitations. They do not prove that every aspect of every file is correct.

### Why the six fillets need a separate test

The top fillet radius is almost the cylinder radius. The exported surface is a trimmed torus with a very small major radius. General point-in-solid queries disagreed even when OCCT reported a valid shape. The [section test](diagnostics/rim.py) reads the two end planes, cylinder and quarter torus from the STEP via OCCT. It checks axes, bounds, orientation and that the surfaces meet. It only handles that specific geometry.

Above the shoulder, the outside radius at height h is a + √(r² − (h − z)²), where a and r are the measured major and minor radii and z is the shoulder height. Below the shoulder it is the measured cylinder radius. The diagnostic used these measurements to classify 149,376 point requests across the six cases, including repeats. It never read expected dimensions from the suite. Springcraft judged the answers. This specialised check is deliberately separate from the general scorer.

### Reproducing the invalid tangent cavity

In `void-touching-skin-71580825a19fb56d`, a radius 2 mm cylindrical cavity in a 10 mm cube touches a side along a line. The exported volume is correct at 1,000 − 24π mm³. OCCT reports an unorientable face and a self-intersecting wire. The [standalone Rust reproducer](diagnostics/tangent.rs) constructs the operands with SpringRep 2.6.1 and writes STEP directly. The result has the same two errors. Moving the tool by 0.001 mm in either direction produces valid solids. This isolates the failure to the SpringRep construction or export path, subject to OCCT’s interpretation of the contact. The nominal design should stay fixed when investigating a repair.

Run from the repository root with Rust, Python and cadquery-ocp 7.8.1.1.post1 installed. Use a fresh directory for the generated crate.

```sh
cargo new --bin tangent-check
cp diagnostics/tangent.rs tangent-check/src/main.rs
cd tangent-check
cargo add springrep@=2.6.1
cargo run --release
python3 ../diagnostics/inspect_step.py touch.step inward.step outward.step
```

The reverse subtraction in the same test empties the solid. Even a reader able to measure the tangent cavity encounters that separate refusal.

## Why 2,796 cases are unsupported

This is a count of whole Springcraft cases. A case can require many operations. One missing capability can prevent the entire case from passing even when several files were built correctly. An unsupported case does not establish that UpPart rejected a valid Partdown program.

| First reported obstacle | Cases |
|---|---:|
| Required API missing before any operation or check was recorded | 1,430 |
| Edge selection on modified bodies, curved profiles or mixed edge sets | 809 |
| Spline, conic or other unmapped profile segments | 227 |
| Compound shape on the right of a Boolean operation | 156 |
| Varying or unsupported blend sizes | 123 |
| Transforming a composite or applying a nonuniform transform | 29 |
| Screw, slab or path sweep without a mapping | 22 |
| **Total** | **2,796** |

The 1,430 cases with no recorded operations comprise 502 modifications, 277 queries, 262 fillets, 226 constructions, 154 chamfers, five engineering parts and four Booleans. Examples include face offsets, variable fillets, lofts, nearest-point queries and plane sections. Some features already exist in UpPart but lack a faithful mapping in this adapter. Some queries need a separate geometry API. The case index names the upstream test when the runner gave no more specific reason.

The largest explicit translation gap is selecting edges after previous features, including 451 composite-body cases. That is a useful next target. These counts describe the first visible obstacle and cannot predict how many cases would pass once it is removed.
