# B22 STEP translation supplement

All **110 generated STEP input cases** passed at 1e-7 live and in
standalone replay with [PartUp 0.2.3](../../diagnostics/release023/README.md)
and the original Springcraft 3.1.1 judge. These exercise a restricted
STEP reader in this repository followed by standard Partdown 2 compilation.
They establish no native STEP input support in PartUp. The [documented
imports](../../evidence/discovery/partup-reference.md) include Partdown and STL.
No STL conversion, meshing of analytic faces or new language constructs
are needed here.

| Input | Pilots | Additional | Total |
|---|---:|---:|---:|
| Planar B-rep | 3 | 42 | 45 |
| Cylinders and conical frusta | 3 | 42 | 45 |
| Triangulated AP242 | 3 | 17 | 20 |

[Selection](selection.csv) · [Pilot live](pilot/live.csv) · [Pilot replay](pilot/outcomes.csv) · [Expansion live](expand/live.csv) · [Expansion replay](expand/outcomes.csv)

The [reader](reader.py) receives only the STEP text issued by the
[upstream writer](../../upstream/suite/src/step.rs). It does not receive
the generator, shape parameters, expected properties or case ID. The
adapter binds each request to the SHA-256 of its original STEP payload.
Each standalone case contains one ordinary Partdown program. Replay
looks up the same request and bypasses translation. The judge checks
validity, area, volume and point classification on the resulting export.

* For a planar solid, walk the oriented loops and require paired uses of
  each edge in opposite directions. Check the lines through their actual
  vertices and the plane of each face. Identify two congruent parallel
  rings and one rectangular wall per rim edge. This proves a right extrusion.
* Two circular ends and a straight seam on a matching cylinder or cone
  establish the radius at each end. Verify the axial separation, cap
  normals and slope before emitting a disk extrusion or a revolved trapezoid.
* For a closed, consistently oriented triangle mesh, cancel shared
  interior edges within each coplanar group. Trace the remaining boundary
  and apply the same right-prism test. This preserves the input facets'
  geometry. The 1e-9 mm incidence test is internal to translation.

This subset targets the generated files only. It does not claim general
STEP validation, malformed-input rejection, NIST coverage or round trips.
The 69 other exchange cases remain separate. The combined benchmark
and its original exclusion flags are unchanged.

~~~sh
cargo build --release --locked --manifest-path original/Cargo.toml --features observed --bins
python3 -B observed/exchange/test_reader.py
python3 -B observed/exchange/check.py observed/exchange audit
python3 -B observed/exchange/check.py target/exchange-new pilot
python3 -B observed/exchange/check.py target/exchange-new expand
~~~

## Fillet chain round trips

[Selection](chains/selection.csv) · [Nine pilots](chains/pilot/outcomes.csv) · [Eleven additions](chains/expand/outcomes.csv)

All 20 passed at 1e-7 live and in standalone replay. For polygons with
four, five to six, or seven to eight corners, build the prism and apply
a fillet to the requested upright edges. The [worker](../../suite/roundtrip.py)
checks that the judge returns exactly the bytes of the filleted STEP.
It writes a separate file for a fresh Quiddity read in the adapter.
No cached solid or reconstruction from the prism parameters is used
for that read. Run `python3 -B observed/exchange/check.py observed/exchange/chains audit chains`.

[Published Partdown 2 designs](../../evidence/discovery/edits/README.md)
establish direct STEP import. [PartUp 0.2.3 rejects that form](https://github.com/pzfreo/partup/issues/80).
All 130 exchange passes here involve the adapter.
