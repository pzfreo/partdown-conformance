#!/usr/bin/env bash
# Regenerate inputs only. No compiler, adapter or benchmark invocation.
set -euo pipefail
cd "$(dirname "$0")"
test "$(git -C upstream rev-parse HEAD)" = a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
git -C upstream diff --quiet HEAD --
mkdir -p target
work=$(mktemp -d target/check.XXXXXXXX)
cargo test --locked --release
cargo run --quiet --locked --release --example status >"$work/families.csv"
cmp results/families.csv "$work/families.csv"
cargo run --locked --release -- export "$work/suite"
diff --recursive --brief --no-dereference suite "$work/suite"
test "$(find suite/cases -name index.json | wc -l)" -eq 5217
test "$(find suite/cases -name '*.part' | wc -l)" -eq 16921
echo "Matched the pinned Springcraft input set and all checked-in programs."
cargo run --quiet --locked --release --example chamfers_v3 -- "$work/v3" >"$work/pilot.ids"
diff --recursive --brief --no-dereference pilots/v3/chamfers "$work/v3"
test "$(wc -l <"$work/pilot.ids")" -eq 9
echo "Matched the nine separate Partdown 3 pilot programs."
