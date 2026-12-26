# Required refusals on PartUp 0.2.7

26 December 2026 UTC. Source positions in the CLI errors made all
[nine initial pilots](before.json) unsupported in the worker at
8025e7bee. After matching specific located errors to their operations,
the [same nine](pilot.json) and [32 remaining programs](remaining.json)
passed [Springcraft B18](../../../upstream/suite/src/run.rs#L3830-L3846).
All 41 were required refusals. The judge results confirm earlier passes.
They add no cases to the ledger.

| Family | Pilot | Expansion | Reason |
|---|---:|---:|---|
| [Invalid acts](../../../upstream/suite/src/generate.rs#L9587-L9618) | 3 | 15 | Seven fillets and six chamfers exceed at least one adjoining width. Five open shells leave no interior because the thickness exceeds min(w/2, d/2, h). |
| [Invalid constructions](../../../upstream/suite/src/generate.rs#L9532-L9585) | 3 | 9 | Four profiles cross at (s/2, s/2), four revolutions straddle the axis and four screws advance less than their profile height per turn. |
| [Invalid points](../../../upstream/suite/src/generate.rs#L9841-L9864) | 3 | 8 | Five fillets and six chamfers select the centre of a box cap. Its distance to the closest edge is min(w,d)/2, strictly positive. |

The [selection](selection.ids) takes the first sorted executable request
for each act and each constructor, plus the first, middle and last
executable point requests. The remaining eight construction inputs need
direct torus or raw loop support. Seven more points request face offsets.
All 15 stay B.

## Checks

The [worker](../../../worker/main.rs) recognises specific CLI errors only
for the corresponding commands. It preserves the earlier distinction
between invalid input and a failed edge lookup. For a located lookup
failure the final feature name and exact three coordinates must match.
A parser error or unsupported result earns no B18 credit.

The [audit](check.mjs) checks the original input arrays, independently
checks the conditions above, and compares the earlier judge diagnostic
after removing just the source position from the new report. The crossing
coordinates are printed to six decimals. That formatting check does not
affect the judge. The [evidence](calls.json) contains primary Partdown
hashes, stock STEP hashes and CLI messages with the run directory removed.
All 15 primary calls match across the two pilot runs. The 41 corrected
cases include 70 primary calls. The refused operations produced no STEP
for an OCCT second opinion.

## Reproduce

Use [the pinned 0.2.7 CLI](../README.md#reproduce) and Quiddity 0.7.3.
The first two checks run offline. The remaining commands regenerate the
two corrected recordings. For the optional final comparison include the
original recording from 8025e7bee under the same root as before/, using
selection.ids and identical flags.

~~~bash
set -euo pipefail
d=pilots/v027/rejections
node "$d/check.mjs"
cargo test --locked --release --bin partup-springcraft
cargo build --locked --release --bins
w=$(mktemp -d)
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/pilot" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
# With the initial worker recording also available at "$w/before"
node "$d/check.mjs" "$w" | cmp - "$d/calls.json"
~~~
