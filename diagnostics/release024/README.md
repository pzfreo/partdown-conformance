# PartUp 0.2.4 black-box controls

On 2026-12-25 UTC the [tagged CLI wheels run](https://github.com/pzfreo/partup/actions/runs/51825218332)
for v0.2.4 at `e6ebf4b71843872f512358eb67f0a4e665521980` supplied the
[Linux x86-64 ZIP](https://github.com/pzfreo/partup/actions/runs/51825218332/artifacts/17864556040).
The ZIP matched the GitHub digest and contained one wheel. To reproduce
while the artifact is available, download the ZIP as partup024.zip and
run the following in a fresh directory.

~~~sh
echo '82dd1f3feba6591d5bd26bd16bc621adff80fe529f47d660dfb3f9ac3aeab5c4  partup024.zip' | sha256sum -c - &&
unzip partup024.zip &&
echo '030b7f5e91f5e1dddfa02ceeb3923ba2945966618838a836e1e134ad0d727adb  partup-0.2.4-py3-none-linux_x86_64.whl' | sha256sum -c - &&
python3 -m venv env &&
env/bin/python -m pip install --no-index --no-deps ./partup-0.2.4-py3-none-linux_x86_64.whl
export PARTUP="$PWD/env/bin/partup"
"$PARTUP" --version
~~~

The executable reported 0.2.4. All probes here declare Partdown 2.
Copy this directory's .part files into an empty working directory, then run

~~~sh
for f in blank control plain vector placed simple exception tube barrel; do
  "$PARTUP" build "$f.part" -o "$f.step"
done
~~~

| Control that exported | Probe | Observed rejection |
|---|---|---|
| blank and control (sibling Partdown) | plain (sibling STEP) | expected sibling .part file |
| blank | vector and placed | expected closing parenthesis after filename |
| simple shell | exception | expected closing parenthesis after wall |
| tube | barrel | unsupported solid operation offset |

Results agree with 0.2.3. See [language evidence](../../evidence/discovery/edits/README.md)
and PartUp [#80](https://github.com/pzfreo/partup/issues/80),
[#50](https://github.com/pzfreo/partup/issues/50) and
[#53](https://github.com/pzfreo/partup/issues/53).
[Closed spline](../closed-spline/loop.part) and [window](../spline-window/window.part)
still fail on coincident endpoints and the standalone outline requirement.

## Sketch helix sweeps

[Release notes](https://github.com/pzfreo/partup/releases/tag/v0.2.4)
describe a geometry budget for sketch sweeps. The separate wire coil
limit remains 100. The [original #72 control](../transverse-helix/limit.md)
keeps a horizontal disk of radius 0.25 mm at every height from 0 to N.
Its volume is Nπ/16 mm³ by integration of the cross-sectional area.

| Turns | Expected volume | Measured volume (mm³) |
|---:|---:|---:|
| 100 | 19.634954084936 | 19.634954084810 |
| 101 | 19.831303625786 | 19.831303625661 |
| 128 | 25.132741228718 | 25.132741228524 |

Quiddity read each export as one geometrically valid solid without
unresolved faces. These are diagnostic controls outside Springcraft.
From the repository root, with the verified executable set above, run

~~~sh
cargo build --locked --release --manifest-path original/Cargo.toml --features observed --example oval_mass
work=$(mktemp -d)
for n in 100 101 128; do
  sed "s/turns:101/turns:$n/" diagnostics/transverse-helix/long.part > "$work/$n.part"
  "$PARTUP" build "$work/$n.part" -o "$work/$n.step" &&
    original/target/release/examples/oval_mass "$work/$n.step"
done
~~~
