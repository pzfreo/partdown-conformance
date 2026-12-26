#!/usr/bin/env bash
# Run from the repository root. Each invocation requires a fresh destination.
set -euo pipefail
dest=${1:?new recording directory}
: "${PARTUP:?set PARTUP to the frozen Linux CLI}"
test "$(git -C upstream rev-parse HEAD)" = a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
echo "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba  $PARTUP" | sha256sum -c -
mkdir "$dest"
cut -d, -f1 suite/inventory.csv | tail -n +2 > "$dest/all.ids"
test "$(sort -u "$dest/all.ids"|wc -l)" = 5217
cargo build --locked --release --bins
cli=target/release/partdown-corpus
"$cli" check-inputs suite
sha256sum "$PARTUP" "$cli" target/release/partup-springcraft > "$dest/binaries.sha256"
"$cli" run "$dest/all.ids" "$dest/run" --threads 4 --cylinder --normals --closest \
  --curvature --step-input --screw --sweep --sweep-path --drawings --interference
sha256sum -c "$dest/binaries.sha256"
