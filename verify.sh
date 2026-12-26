#!/usr/bin/env bash
# Regenerate inputs only. No compiler, adapter or benchmark invocation.
set -euo pipefail
cd "$(dirname "$0")"
test "$(git -C upstream rev-parse HEAD)" = a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
git -C upstream diff --quiet HEAD --
mkdir -p target
work=$(mktemp -d target/check.XXXXXXXX)
# One complete export uses about 31,000 filesystem entries.
trap 'rm -rf -- "$work"' EXIT
cargo test --locked --release
cargo run --quiet --locked --release --example status >"$work/families.csv"
cmp results/families.csv "$work/families.csv"
cargo run --quiet --locked --release --example case_index >"$work/cases.csv"
cmp results/cases.csv "$work/cases.csv"
cargo run --quiet --locked --release --example release_review >"$work/releases.md"
cmp results/releases.md "$work/releases.md"
cargo run --quiet --locked --release --example reader_review >"$work/readers.md"
cmp results/readers.md "$work/readers.md"
cargo run --quiet --locked --release --example evidence_gaps >"$work/evidence-gaps.md"
cmp results/evidence-gaps.md "$work/evidence-gaps.md"
cargo run --quiet --locked --release --example spheroid_mass >"$work/mass.csv"
cmp results/pilot90/mass.csv "$work/mass.csv"
cargo run --quiet --locked --release --example input_audit >"$work/input-audit.csv"
cmp evidence/discovery/syntax-audit/path-and-matrix-inputs.csv "$work/input-audit.csv"
if [[ ${VERIFY_IN_BATCHES:-0} == 1 ]]; then
    # Keep the same directory and byte checks on filesystems short of inodes.
    test "$(ls -A suite)" = "$(printf 'cases\ninventory.csv')"
    test -d suite/cases && test ! -L suite/cases
    test -f suite/inventory.csv && test ! -L suite/inventory.csv
    tail -n +2 suite/inventory.csv | cut -d, -f1 >"$work/ids"
    LC_ALL=C ls -A suite/cases | cmp - "$work/ids"
    split -l 2609 "$work/ids" "$work/batch-"
    for ids in "$work"/batch-*; do
        cargo run --locked --release -- export "$ids" "$work/suite"
        head -n 1 "$work/suite/inventory.csv" | cmp - <(head -n 1 suite/inventory.csv)
        tail -n +2 "$work/suite/inventory.csv" >>"$work/rows"
        while read -r id; do
            test ! -L "suite/cases/$id"
            diff --recursive --brief --no-dereference "suite/cases/$id" "$work/suite/cases/$id"
        done <"$ids"
        rm -rf -- "$work/suite"
    done
    cmp "$work/rows" <(tail -n +2 suite/inventory.csv)
else
    cargo run --locked --release -- export "$work/suite"
    diff --recursive --brief --no-dereference suite "$work/suite"
fi
test "$(find suite/cases -name index.json | wc -l)" -eq 5217
test "$(find suite/cases -name '*.part' | wc -l)" -eq 20409
echo "Matched the pinned Springcraft input set and all checked-in programs."
cargo run --quiet --locked --release --example pilots_v3 -- "$work/v3" >"$work/pilot.ids"
diff --recursive --brief --no-dereference pilots/v3/chamfers "$work/v3/chamfers"
diff --recursive --brief --no-dereference pilots/v3/shells "$work/v3/shells"
diff --recursive --brief --no-dereference pilots/v3/drafts "$work/v3/drafts"
tail -n +2 pilots/v3/outcomes.csv | cut -d, -f1 | sort >"$work/recorded.ids"
sort "$work/pilot.ids" | cmp - "$work/recorded.ids"
test "$(wc -l <"$work/pilot.ids")" -eq 27
echo "Matched the 27 separate Partdown 3 pilot programs."
