# UpPart c310fa9 controls

[Supplied Linux wheel](https://raw.githubusercontent.com/pzfreo/uppart/2a48b9f34412c06cf486525484321b5361e4cc63/wheels/uppart_cli-0.1.0+gc310fa9ab6861a49434c8ad2daddef67e5749b8e-py3-none-manylinux_2_35_x86_64.whl) for commit `c310fa9ab6861a49434c8ad2daddef67e5749b8e`.
The following SHA-256 values were measured locally after download.

* Wheel `5ee536326c0c9697d544812afec078be6c1d1991dc3e9bb52beb78c3cd96675d`
* Executable `91a2d5f6d4f7d349c6f664c52180ff17a0e280cb4f841e778174c7044c897e65`

All nine original [issue controls](volumes.csv) now build. The
pinned reader reports one geometrically valid solid per fixture.
The largest absolute volume difference is below 1e−10 mm³.
The comparison uses the analytic formulas in each sibling issue.md.
The coil assumes rigid radial transport and the unary selector
assumes all edges. The straight spline tests collinearity only.
These checks neither establish general semantics nor score Springcraft.

Run from the repository root with the wheel installed in an isolated
Python environment and experimental options disabled.

```bash
set -eu
export UPPART="$(python3 -c 'import uppart_cli; print(uppart_cli.executable_path())')"
out=$(mktemp -d)
for fixture in helical-sweep/coil ellipse/oval spline-path/straight feature-pair/post pocket-rim/dish all-edges/block near/block side-wall/notch horn/horn
do
  "$UPPART" build "diagnostics/$fixture.part" -o "$out/${fixture%/*}.step"
done
cargo run --locked --release --manifest-path original/Cargo.toml --features observed --example controls -- "$out"
```
