# PartUp 0.2.3 black-box controls

25 December 2026 UTC, Linux x86-64. The official
[tagged CLI wheels run](https://github.com/pzfreo/partup/actions/runs/51811064913)
identifies v0.2.3 at `a4ad44b6d6618b089539006d73cc3136ea0f8f26`.
The [Ubuntu ZIP](https://github.com/pzfreo/partup/actions/runs/51811064913/artifacts/17859240422)
had the SHA-256 reported by GitHub. The only archive member was
`partup-0.2.3-py3-none-linux_x86_64.whl`. The wheel installs the
`partup` command directly. The wheel's SHA-256 also matches
the [pinned binary snapshot](https://github.com/pzfreo/partup/blob/7d42337078e004f40e067b65a4eed70b48cdf796/wheels/v0.2.3/SHA256SUMS).
Install directly from that snapshot.

~~~sh
work=$(mktemp -d)
python3 -m venv "$work/env"
"$work/env/bin/python" -m pip install 'https://raw.githubusercontent.com/pzfreo/partup/7d42337078e004f40e067b65a4eed70b48cdf796/wheels/v0.2.3/partup-0.2.3-py3-none-linux_x86_64.whl#sha256=b926f014dd08fea486ecfc9b793019381f92affa93ab42f22055c9387bf0e78e'
export PARTUP="$work/env/bin/partup"
"$PARTUP" --version
~~~

## Original controls

All volumes below are in mm³. Quiddity 0.7.3 read the STEP exports.
The volume checks are independent of Springcraft scoring.

| Control | Calculation | Measured |
|---|---:|---:|
| [#68 short edge disappears](../direct-operations/shrink.md) | 8 × 6 × 4 | 192.00000000000003 |
| [#69 six unit rolls](../setback/six.md) | 1717.1027977915653 | 1717.1027977915653 |
| [#70 inner parallel](../oval-parallel/README.md) | 140.426811483491 | 140.42681148348856 |
| [#70 drafted ellipse](../oval-parallel/README.md) | 60.579981648061 | 60.57998164806059 |
| [Straight base and drafted cap](cap.part) | 72π + 60.579981648061 | 286.7746527065257 |

The single [closed spline](../closed-spline/issue.md) still rejects the
coincident endpoints (#71). A [spline window](../spline-window/issue.md)
still requires a standalone outline (#55). The [101-turn helix](../transverse-helix/issue.md)
retains the explicit maximum of 100 (#57). The 100-turn control exported and both 101 and 128 were rejected. [Follow-up #72](../transverse-helix/limit.md) requests removal of the cap.

~~~sh
for f in direct-operations/shrink setback/six oval-parallel/inset oval-parallel/draft release023/cap closed-spline/loop spline-window/window transverse-helix/long; do
  out="$work/${f##*/}.step"
  if "$PARTUP" build "diagnostics/$f.part" -o "$out"; then
    original/target/release/examples/oval_mass "$out" | tail -1
  fi
done
~~~

## Replaying the same pilots

[Round 91](../../observed/families/coverage/README.md#partdown-2-round-91)
used byte-identical Partdown files on 0.2.2 and 0.2.3. The older
[recording](previous/live.csv) and [standalone replay](previous/outcomes.csv)
stopped at the elliptical drafts. For the six drums the earlier
[request indexes](previous) contain the same first four requests.
On 0.2.3 the judge issued additional requests after those succeeded.
The three corner indexes matched throughout.
