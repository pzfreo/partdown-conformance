#!/bin/sh
# Run at repository root with a disposable upstream checkout.
set -eu
upstream=${1:-upstream}
out=${2:-expanded}
revision=a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
test "$(git -C "$upstream" rev-parse HEAD)" = "$revision" || {
    echo "Expected brep-conformance $revision" >&2
    exit 1
}
mkdir -p "$upstream/suite/examples"
cp tools/export_suite.rs "$upstream/suite/examples/"
raw=$(mktemp)
trap 'rm -f "$raw"' EXIT
cargo run --locked --release --manifest-path "$upstream/Cargo.toml" -p brep-conformance --example export_suite > "$raw"
python3 tools/translate.py "$raw" "$upstream/nist/validation.json" "$out"
diff -u coverage.tsv "$out/coverage.tsv"
