# Positive controls on PartUp 0.2.7

26 December 2026 UTC. All [nine pilots](pilot.json) and [35 confirmations](remaining.json)
passed Springcraft 3.1.1 seed 1 using [PartUp 0.2.7](../README.md#reproduce)
and Quiddity 0.7.3. The selection uses the first, middle and last sorted
executable IDs of each family, followed by all other executable requests.
These are confirmations of previous passes. They add no ledger credit.

| Partdown 2 request | Pilot | Expansion | What was checked |
|---|---:|---:|---|
| [Inward shelf closure](../../offset/closing/README.md) | 3 | 2 | Side offset in the stock frame, placement and STEP round trip |
| [Equal-radius closed chain](../../closed-rim/README.md) | 3 | 3 | Direct cylinder, point-selected fillet and STEP round trip |
| [NIST STEP import](../../../upstream/suite/src/run.rs#L5466-L5524) | 3 | 30 | Q1 read the original file and Q2 found a valid result |

The 19 outward closures remain open. All NIST inputs went through the
ordinary PartUp build command with the original STEP as input.step.
Springcraft reports agreement for all 15 files with comparable declared
properties. The other 18 have no agreement field. Q1 and Q2 do not score
agreement with declared mass properties. No missed case needed a second
reader.

The [call table](calls.csv) covers 157 builds, including auxiliary calls.
The [checker](check.mjs) matches 60 primary programs to the suite, all
33 external STEP inputs to the original benchmark files, and 36 internal
STEP imports to the preceding export. It reads STEP files only as bytes.

## Reproduce

Set PARTUP as in the pinned wheel instructions. Run the first check
offline with the Springcraft submodule and its NIST fixtures present.

~~~bash
set -euo pipefail
d=pilots/v027/positive
node "$d/check.mjs"
cargo build --locked --release --bins
w=$(mktemp -d)
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/pilot" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
node "$d/check.mjs" "$w" | cmp - "$d/calls.csv"
~~~
