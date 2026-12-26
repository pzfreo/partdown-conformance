#!/usr/bin/env bash
# Standalone diagnostic on the archived 0004 exports. No benchmark calls.
set -euo pipefail
: "${R128:?Set R128 to the original round128 run root}"
: "${P130:?Set P130 to the original pilot130 run root}"
cargo build --release --locked --example ring_points
work=$(mktemp -d target/ring-points.XXXXXXXX)
for group in round128 pilot130; do
    if [[ "$group" == round128 ]]; then
        files=("$R128"/session-1/*/00000/0004/output.step)
    else
        files=("$P130"/session-1/*/00001/0004/output.step)
    fi
    test "${#files[@]}" -eq 1
    points="$work/$group.json"
    target/release/examples/ring_points "results/$group/comparison.json" "${files[0]}" >"$points"
    jq -r --arg f "${files[0]}" '.misses | range(0;length;32) as $i |
        .[$i:$i+32] | $f,("classify 1e-7 "+(length|tostring)+" "+(map(.point[])|join(" ")))' \
        "$points" | target/release/occt-measure >"$work/$group.log"
    bash results/pilot130/ring-table.sh "$points" "$work/$group.log" >"$work/$group.csv"
    cmp "results/$group/ring-points.csv" "$work/$group.csv"
done
