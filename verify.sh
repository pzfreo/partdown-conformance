#!/usr/bin/env bash
# Regenerate inputs only. No compiler, adapter or benchmark invocation.
set -euo pipefail
cd "$(dirname "$0")"
test "$(git -C upstream rev-parse HEAD)" = a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
git -C upstream diff --quiet HEAD --
mkdir -p target
work=$(mktemp -d target/check.XXXXXXXX)
# One complete export uses about 54,000 filesystem entries.
trap 'rm -rf -- "$work"' EXIT
cargo test --locked --release
cargo run --quiet --locked --release --example status >"$work/families.csv"
cmp results/families.csv "$work/families.csv"
# The mixed-build case index predates later translator changes.
gzip -dc results/frozen/inventory.csv.gz >"$work/inventory.csv"
cargo run --quiet --locked --release --example case_index -- "$work/inventory.csv" >"$work/cases.csv"
cmp results/cases.csv "$work/cases.csv"
cargo run --quiet --locked --release --example publication >"$work/publication.md"
cargo run --quiet --locked --release --example publication -- --cases | cmp - results/partup-0.2.7.csv
sed -n '/^<!-- accounting -->$/,/^<!-- end accounting -->$/p' results/publication.md | sed '1d;$d' | cmp - "$work/publication.md"
cargo run --quiet --locked --release --example release_review >"$work/releases.md"
cmp results/releases.md "$work/releases.md"
cargo run --quiet --locked --release --example reader_review >"$work/readers.md"
cmp results/readers.md "$work/readers.md"
cargo run --quiet --locked --release --example evidence_gaps >"$work/evidence-gaps.md"
cmp results/evidence-gaps.md "$work/evidence-gaps.md"
cargo run --quiet --locked --release --example evidence_gaps -- --families >"$work/evidence-families.md"
cmp results/evidence-families.md "$work/evidence-families.md"
cargo run --quiet --locked --release --example face_offsets >"$work/face-offsets.csv"
cmp results/face-offsets.csv "$work/face-offsets.csv"
cargo run --quiet --locked --release --example spheroid_mass >"$work/mass.csv"
cmp results/pilot90/mass.csv "$work/mass.csv"
cargo run --quiet --locked --release --example input_audit >"$work/input-audit.csv"
cmp evidence/discovery/syntax-audit/path-and-matrix-inputs.csv "$work/input-audit.csv"
if [[ ${VERIFY_IN_BATCHES:-0} == 1 ]]; then
    cargo run --locked --release -- check-inputs suite
else
    cargo run --locked --release -- export "$work/suite"
    diff --recursive --brief --no-dereference suite "$work/suite"
fi
test "$(find suite/cases -name index.json | wc -l)" -eq 5217
test "$(find suite/cases -name '*.part' | wc -l)" -eq 42720
python3 results/public_syntax.py check suite/cases
python3 results/face_picks.py --suite suite/cases
echo "Matched the pinned Springcraft input set and all checked-in programs."
cargo run --quiet --locked --release --example pilots_v3 -- "$work/v3" >"$work/pilot.ids"
diff --recursive --brief --no-dereference pilots/v3/chamfers "$work/v3/chamfers"
diff --recursive --brief --no-dereference pilots/v3/shells "$work/v3/shells"
diff --recursive --brief --no-dereference pilots/v3/drafts "$work/v3/drafts"
tail -n +2 pilots/v3/outcomes.csv | cut -d, -f1 | sort >"$work/recorded.ids"
sort "$work/pilot.ids" | cmp - "$work/recorded.ids"
test "$(wc -l <"$work/pilot.ids")" -eq 27
echo "Matched the 27 separate Partdown 3 pilot programs."
cargo run --quiet --locked --release --example pilots_v3 -- "$work/remaining" --remaining-shells >"$work/shells.ids"
cmp results/round124/selection.ids "$work/shells.ids"
diff --recursive --brief --no-dereference pilots/v3/remaining "$work/remaining"
echo "Matched the five additional canonical Partdown 3 shell programs."
