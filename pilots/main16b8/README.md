# PartUp 0.2.6 main-branch pilots, 26 December 2026 UTC

Nine targeted retests of existing Partdown 2 cases. All retained their
previous Springcraft 3.1.1 marks at 1e-7. The [26 confirmations](confirm/README.md) complete the issue retest. The ledger is unchanged.
This selection cannot estimate the performance of a whole release.

| Family | Selection from issue IDs | Judge | Evidence |
|---|---|---|---|
| Inscribed | First, upper middle and last of six sorted IDs | 3 unsupported | Difference failed to export |
| Line contact | All three | 3 refused | Union failed to export |
| Smooth lofts | Three original pilots of 24 | 3 failed | Both readers failed Q7 |

The [51 standalone files](sources.csv) matched inputs to the actual
PartUp calls. See the [primary report](record.json). The six failed
Boolean calls declined export of a retraced planar inner wire at a
non-manifold contact. No output STEP exists for those calls. The
[contact analysis](../cylinders/contact/README.md) and
[PartUp #113](https://github.com/pzfreo/partup/issues/113) still apply.

For the lofts, the [STEP hashes and both readers' marks](comparison.json)
match on the same bytes. [OCCT](occt.json) and Quiddity both failed Q7
on 24, 24 and 8 points respectively. Both failed Q11 on the first and
third loft only. The [direct measurements](outline.csv) match the
[earlier measurements](../../results/pilot44/outline.csv) including
all three STEP hashes. All 56 points are within 8e-15 mm of both faces.
The adjacent unit normals differ by at least 0.016 in Euclidean norm.
That crease explains the missing unique normal at the outline. See
[Q7 analysis](../../results/pilot44/README.md#normal-enabled-retest) and
[PartUp #114](https://github.com/pzfreo/partup/issues/114).

## Reproduce

[Existing Linux artifact 17904009921](https://github.com/pzfreo/partup/actions/runs/51928816363/artifacts/17904009921)
from main commit 16b827ee1a7bc162c9f6db216d6eee8de505e744.
Verified the ZIP against the digest supplied by GitHub before installing
the wheel with pip in a separate virtual environment. CLI reports 0.2.6.

| File | SHA-256 |
|---|---|
| GitHub ZIP | 7c2145b2ec5e110ec9b7bc6a739a048ac17ed0029d887eafc70bde8ef41e0821 |
| partup-0.2.6-py3-none-linux_x86_64.whl | da7724162736e3ecbae9082f04eeb1a3b280968254d3e3928c8d683aa6a0d825 |
| Installed partup | 77c9a0febf2356f7247f4d57f6b08c5cd9d359e5a53fc2ba4316992d114f300f |

Set PARTUP to that executable, build the release binaries and OCCT
helper per the repository README, then run from the root.

~~~sh
set -eu
d=pilots/main16b8
w=$(mktemp -d)
cli=target/release/partdown-corpus
"$cli" run "$d/selection.ids" "$w/pilot" --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
bash "$d/audit.sh" "$w/pilot" | cmp - "$d/sources.csv"
"$cli" second-opinion "$w/pilot" "$w/reader"
cargo run --locked --release --example loft_outline -- --selection "$d/lofts.ids" "$w/pilot" > "$w/outline.csv"
cmp "$w/outline.csv" "$d/outline.csv"
~~~

Without an explicit selection the outline diagnostic still requires
the full smooth-loft family. With a selection every listed loft must
occur exactly once and no other smooth loft is allowed.
