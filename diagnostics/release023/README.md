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

## Six-edge fillets and disappearing edges

[Samples](edges023.csv) use the minimum, upper median and maximum of
each sorted group, breaking ties by ID. Split the 20 setback corners at
setback/radius = 3 and sort by ratio. Sort the six insets by signed distance.
All [nine pilots](edges023/pilot/outcomes.csv) and then all
[17 additions](edges023/expand/outcomes.csv) passed live and standalone at
1e-7. Each stage wrote its results only after checking agreement. These
are stronger versions of existing direct cases and add zero distinct IDs.

For a radius r and setback s clip the high corner at sum of coordinates
equal to the original maximum sum minus k, with k = s + (2 − √3)r.
Inset the four planes by r to find the ball centres. The maximum box
sum drops by 3r and the clipping sum drops by √3 r, leaving a clip leg
k + √3 r − 3r = s − r. Thus the three axial centre lines end at depth s.
Select their original edges and the three new diagonals together in one
fillet. This produces the same spherical and cylindrical joins as the
[core construction](../../observed/families/setback.py).

Each inset starts from the actual pentagon. At signed offset d the
rectangle permits x+y up to 7+2d. The diagonal permits 6.4+√2 d.
Only the two d = −1.1 cases lose the diagonal. Both orders of the
Springcraft requests exercise the offset.

Run from the repository root with the pinned PartUp command on PATH.

~~~sh
cargo build --locked --release --manifest-path original/Cargo.toml --features observed \
  --bins --example operation_inputs
original/target/release/examples/operation_inputs | python3 -B diagnostics/release023/check_edges.py
work=$(mktemp -d)
for phase in pilot expand; do
  python3 -B observed/direct/exercise.py diagnostics/release023/edges023.csv "$work" "$phase"
done
~~~
