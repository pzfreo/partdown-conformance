# PartUp 0.2.2 black-box checks

25 December 2026 UTC. Linux x86-64 build
7d12454cb62d1c1c8df58aae1028d05ea97ebbe1. The supplied
[wheel directory](https://github.com/pzfreo/partup/tree/de2fb4be6b12e9b2cd190b0ee7b15f0da304786c/wheels)
pins the distribution separately from the build. The installed package
metadata and SHA-256 matched. Use a fresh environment.

~~~sh
python3 -m pip install 'https://raw.githubusercontent.com/pzfreo/partup/de2fb4be6b12e9b2cd190b0ee7b15f0da304786c/wheels/uppart_cli-0.2.2+g7d12454cb62d1c1c8df58aae1028d05ea97ebbe1-py3-none-manylinux_2_35_x86_64.whl#sha256=7406467f981e39464dd351b68b28af4e6e6eaeac1948f14eeaf165d708a2ddee'
export PARTUP="$(python3 -c 'import uppart_cli; print(uppart_cli.executable_path())')"
# Expose the versioned executable under the current command name.
mkdir -p target/bin
ln -sf "$PARTUP" target/bin/partup
export PATH="$PWD/target/bin:$PATH"
cargo build --locked --release --manifest-path original/Cargo.toml --features observed \
  --bins --example oval_mass --example trace_point
bash diagnostics/release022/controls.sh
~~~

## Independent controls

| Test | Observation on 0.2.2 |
| --- | --- |
| [Nested cutter](../nested-cutter/issue.md), #61 | Now builds, 348.00000000000006 mm³, expected 348. |
| [Placed draft](../placed-draft/README.md), #63 | Now builds, 257.68464670045415 mm³, expected 372 − 66√3. |
| [Placed loft](../placed-loft/issue.md), #20 | Still rejects parallel planes. |
| [Shell selector](../shell-face/README.md), #64 | Proximity still rejected. Tilted right opening still missing. |
| [Offset](../arc-offset/README.md) | Still refuses the disappearing arc. |
| [Loft reflection](../loft-reflection/issue.md), #66 | Up builds, down still fails at a periodic seam. |
| [Loft shell](../loft-wall/issue.md), #67 | Loft still gives 292.429916 mm³. The turned control gives the required 307.970698 mm³. |
| [Loft mass](../loft-mass/README.md) | Reader still returns no mass for brief.part. |
| [Groove](../groove-classify/README.md) | Reader still returns In at radius 7.27, z = 6.03. |

## Tapered shell replay

Use the original [manifest](../../observed/direct/tapers.csv) and the
unchanged Springcraft judge. Record separately from the 0.2.1 inventory.
The nine regenerated pilot programs and their request indexes matched
the earlier archive byte for byte. All nine B43 failures now pass
live and standalone at 1e-7.

~~~sh
work=$(mktemp -d)
for phase in pilot expand; do
  python3 -B observed/direct/exercise.py observed/direct/tapers.csv "$work" "$phase"
  diff -u "diagnostics/release022/tapers/$phase/outcomes.csv" "$work/$phase/outcomes.csv"
done
diff -qr observed/direct/tapers/pilot/cases "$work/pilot/cases"
~~~

[9/9 pilots](tapers/pilot/outcomes.csv) and [7/7 expansion](tapers/expand/outcomes.csv)
passed both modes. Use the [original pilot files](../../observed/direct/tapers/pilot/cases)
and the [seven additional standalone cases](tapers/expand/cases).
All 16 IDs already have a separately verified turned construction, so
the new runs add no distinct geometry or operation IDs.

## Imported patterns and earlier limits

The original [spun imported cutter](../spun-import/issue.md) in #62
now matches four independent cuts, 384 mm³ and 496 mm². The [loft
pattern](../spun-cut/README.md) of #59 gives 394.3008881569226 mm³,
as predicted by 432 − 12π. A separate [helical slot](../helical-ports/README.md)
also works with one imported cutter and a four-copy spin.

The [101-turn helix](../transverse-helix/issue.md) in #57 now gives
the documented 100-turn limit explicitly. The [window](../spline-window/issue.md)
in #55 still reports that spline paths need a standalone outline.
