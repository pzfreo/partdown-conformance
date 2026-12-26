# Terminal bends and self-crossing arcs, 26 December 2026 UTC

> Historical three-point inputs. Reproduce these programs at revision
> `81117efc0`. The [shared-centre retests](../pilots/center/README.md)
> supersede the three retraced arc profiles.
> The [cylinder confirmations](../pilots/cylinders/crossings/README.md)
> supersede four sweep marks. Their [original inputs](../pilots/cylinders/crossings/previous)
> remain available for checking historical hashes.

Five additional passes at 1e-7. Two profiles still get unsupported at
B18. These targeted runs replace the [seven outstanding marks](../pilots/main2e65/previous.txt)
from [30aa4c30](main30aa.md) only. They use the same Partdown 2
programs and original Springcraft 3.1.1 judge with Quiddity 0.7.3.

## Binary

[Existing CLI wheels run 51910327303](https://github.com/pzfreo/partup/actions/runs/51910327303)
for main commit 2e65acf43ad71f5e08e0094afd1f70b7ebc0b0c5,
Linux artifact 17896893084. The executable still reports 0.2.5. The
ledger distinguishes it as 0.2.5+2e65acf4. Retain the wheel because
GitHub Actions archives expire. The ZIP matched GitHub's digest before installation.

| Item | SHA-256 |
|---|---|
| ZIP | `65ce22859394bb50e77c06b13755e7561d0d9e467d5fed8a8dbeb9df9e757026` |
| partup-0.2.5-py3-none-linux_x86_64.whl | `86872d0f826a2e2abbdd215546f821aaf0dd0c254954329d277fafadeabfd061` |
| Installed partup | `483781a6a1a9e7b833a5712e7f8bb0750131b9e412740a388628779dbf82c980` |

## Observations

In the [nine pilots](../pilots/main2e65/record.json), three terminal
sweeps and three valid touching profiles passed at 1e-7. The earlier
crossing control received its required refusal. Two retraced sectors
remained unsupported. No pilot adds to the primary counts.

The [three sweeps](pilot81/main2e65/record.json) and
[two others](round81/main2e65/record.json) passed with their original
flags. All [42 standalone inputs](../pilots/main2e65/sources.csv)
across both families match worker inputs byte for byte. For the
[3.4](../pilots/main30aa/short.part) and [3.1](../pilots/main30aa/shorter.part)
controls, the centred unit square sweeps through a straight length h − 0.5
and a radius-one arc with angle atan(4/3). Quiddity measured volumes
3.8272952180016127 and 3.5272952180016137 mm³. Both agree within
2e-15 mm³ with h − 0.5 + atan(4/3).

The [first profile](pilot103/main2e65/record.json) and
[second profile](round103/main2e65/record.json) traverse the
[same sector three times](pilot103/README.md). PartUp detects the
crossing but declines the request. Neither produces STEP. The original
[#111 control](../pilots/main30aa/symmetric.part) now gets invalid input.
The [new control](../pilots/main2e65/reverse.part) reproduces the
remaining diagnostic distinction. See [PartUp #112](https://github.com/pzfreo/partup/issues/112).

For through points (0, ±t) with t = 4.999999, the first and last
circles have centres (a, ±3a) where a = (25 − t²)/(2(5 + 3t)).
Their intersections on y = 0 have x = 5 and x = 2a − 5. The latter
lies inside both arcs. Their radius vectors (a − 5, ±3a) have nonzero
determinant. The crossing lies about 5e-7 mm from the middle arc on
this axis. At t = 4.99999 and at exactly 5 the CLI gives invalid input.
At t = 4.999999 and 4.999999999999999 it gives unsupported.

## Precision of the two original inputs

Springcraft specifies arcs by centre, radius and signed sweep. The
serializer prints the given segment evaluations at the endpoints and
midpoints using round-trip binary64 formatting. Exact retracing in the
generator does not imply identical supporting circles after serialization.

The following independent arithmetic check counts pairs with a second
intersection strictly inside both open arcs. Number the arcs 1, 2, 3
in source order. The binary64 column treats the correctly rounded
binary64 values of the literals as exact rationals. The decimal column
treats the literal strings as exact rationals without rounding.

| Input | Binary64 crossing pairs | Exact decimal crossing pairs |
|---|---|---|
| [364c5d433fc7b728](../suite/cases/self-crossing-curved-profiles-364c5d433fc7b728/make.part) | 1–2, 2–3, 3–1 | 2–3 |
| [4e5eeda4c78a4de4](../suite/cases/self-crossing-curved-profiles-4e5eeda4c78a4de4/make.part) | 2–3 | none |

To reproduce with rational arithmetic, solve for each centre C from
2 C · (B − A) = |B|² − |A|², first with B the through point and then
with B the end, using start A. For two distinct centres C and D and
shared endpoint V, let d be C − D rotated a quarter turn. The second
intersection is X = V + 2d ((C − V) · d) / (d · d). Require X ≠ V.
For each arc the determinant of its chord vector with X − A must have
the same nonzero sign as with the through point minus A. This side test
handles the major arcs as well as the minor one.

Both PartUp runs explicitly diagnose a crossing as unsupported. B18
scores that response on the original binary64 requests. The second
case is sensitive to number interpretation. Do not claim an exact
decimal crossing for it or infer how another compiler parses literals.
The separate #112 example has a proven crossing under both readings.

## Reproduction

Set PARTUP to the verified binary and run from the repository root.

~~~bash
set -eu
cargo build --release --locked --bins --example inspect_export
p=pilots/main2e65
r=$(mktemp -d)
bash "$p/run.sh" "$r" nine pilot81 round81 pilot103 round103
bash "$p/audit.sh" "$r" | cmp - "$p/sources.csv"
for f in short shorter; do
    "$PARTUP" build "pilots/main30aa/$f.part" -o "$r/$f.step"
done
target/release/examples/inspect_export "$r"/short*.step
"$PARTUP" build "$p/reverse.part" -o "$r/reverse.step"
~~~

The final command should currently exit with the unsupported diagnostic.
