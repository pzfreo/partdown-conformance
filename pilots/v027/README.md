# PartUp 0.2.7 pilot and diagnostic regression

The [release index](../../results/partup-0.2.7.csv) links the 220 confirmed retests and 37 new ledger cases to their reports. See the [publication review](../../results/publication.md) for the complete breakdown.

[Point-contact polygons](point-contact/README.md) added 16 new passes.
[Translated extrusions](translated/README.md) added six box unions.
[Translated cylinders](tube-repeat/README.md) added 15 ring unions.
[Invalid inputs](invalid/README.md) cover a separate diagnostic fix and 35 confirmed B18 verdicts.
[Oversized edits, invalid profiles and missed edges](rejections/README.md) confirm 41 more required refusals.
[Positive controls](positive/README.md) confirm 44 passes, including all 33 NIST STEP imports.

26 December 2026 UTC. We repeated the [nine 0.2.6 pilots](../main16b8/selection.ids)
on seed 1 under Springcraft 3.1.1, with Quiddity 0.7.3 as primary.
The [corrected recording](record.json) matches the earlier build's
per-clause verdicts at 1e-7. No case changes in the publication ledger.

| Three cases each | Original judge | Finding |
|---|---|---|
| Inscribed | Unsupported | The required difference still has no STEP export. |
| Line contact | Refused | The required union still has no STEP export. |
| Smooth loft | Fail | Q7 counts 24, 24 and 8 outline points off the boundary. |

The first two groups retain [#113](https://github.com/pzfreo/partup/issues/113).
The lofts retain [#114](https://github.com/pzfreo/partup/issues/114).
[OCCT 7.8.1](occt.json) replayed the first 0.2.7 run's loft exports.
[Both readers](comparison.json) agreed on the verdicts and first failure
reasons. All 36 loft export hashes matched across both recordings and
the earlier build, including auxiliary calls. No reader can score an
absent export. The [26 confirmations](confirm/README.md) complete the issue retest.

## Why the worker changed

The [release notes](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/CHANGELOG.md#027)
(Apache-2.0, accessed 26 December 2026 UTC) describe added source positions.
The [first recording](before.json) lost 45 checks because 16 operation
records treated an explicit empty Boolean as unsupported. For example,
[line contact](../../suite/cases/line-contact-4272c646e707206f/intersection.part)
produced this diagnostic with its recording directory omitted.

~~~text
error: input.part:8:3: kernel: solid2: boolean removed all material
~~~

The [worker](../../worker/main.rs) accepts positive line and column
numbers after the actual input filename for the exact named signal.
Only the final binding of an intersection or difference qualifies.
An unnamed located error, an intermediate binding or an unrelated
diagnostic cannot establish emptiness. The earlier generic unlocated
signal retains its existing guards. No geometry is inferred from the
test ID or expected result.

The second recording restored 15 zero-area, zero-volume results and
one classification with zero mismatches or excuses. For inscribed
cases the check count increased from 66 to 72. Line contact increased
from 30 to 69. These are checks inside cases, never extra passes.
The corrected run's [source list](../main16b8/sources.csv) and first
nine [call manifests](../main16b8/confirm/manifest.csv) matched 0.2.6.

## Reproduce

Use [GitHub artifact 17906366150](https://github.com/pzfreo/partup/actions/runs/51932276690/artifacts/17906366150)
at bfd49f5ea9fd4b231e33618274abbf58b44f2207. The downloaded ZIP
matched the GitHub digest before installation in an isolated environment.

| File | SHA-256 |
|---|---|
| ZIP | 8d5421f2cbfa8648e0968ac3778e5b36442d3d867e578251e57b05eb248afe13 |
| partup-0.2.7-py3-none-linux_x86_64.whl | fbc5f4b0bcffed7afbf4345da4ab3329914e4d95f6402fcb87f7c52ae70426ab |
| Installed partup | ac641b9821bff5ed134e6301818c54c276c4fb3af7e7e3851a3987519c83603c |

Run the two offline checks first. For a fresh recording set PARTUP
to that binary and build the OCCT helper per the repository README.
The initial worker was at 72df4fd49. The commands below use the fix.

~~~bash
set -euo pipefail
node pilots/v027/check.mjs
cargo test --locked --release --bin partup-springcraft exact_empty_signal
cargo build --locked --release --bins
d=pilots/main16b8
w=$(mktemp -d)
cli=target/release/partdown-corpus
"$cli" run "$d/selection.ids" "$w/pilot" --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
bash "$d/audit.sh" "$w/pilot" | cmp - "$d/sources.csv"
node "$d/replay.mjs" "$w" --v027-pilot | cmp - <(head -10 "$d/confirm/manifest.csv")
"$cli" second-opinion "$w/pilot" "$w/reader"
cargo run --locked --release --example loft_outline -- --selection "$d/lofts.ids" "$w/pilot" | cmp - "$d/outline.csv"
~~~

[Point-grid sewing](sew-grids/README.md) records nine unscored syntax probes, separate from the loose-face STEP requests.
