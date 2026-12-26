#!/usr/bin/env bash
# Run from repository root against archived STEP files only.
set -euo pipefail
: "${P90:?Set P90 to the pilot run directory}"
: "${R90:?Set R90 to the expansion run directory}"
cargo build --locked --release --example classification_probe
work=$(mktemp -d target/point90.XXXXXXXX)
for group in pilot90 round90; do
    root=$P90
    if [[ "$group" == round90 ]]; then root=$R90; fi
    report=results/$group
    cmp "$report/selection.ids" "$root/order.ids"
    while read -r id; do
        line=$(grep -nxF "$id" "$root/order.ids" | cut -d: -f1 || true)
        if [[ -z "$line" ]]; then continue; fi
        index=$(printf %05d "$((line-1))")
        if [[ "$id" == spheroids-* ]]; then
            calls=(0004)
        else
            calls=(0008 0010)
            if jq -e --arg id "$id" '.cases[] | select(.id==$id) |
                any(.checks[]; .clause=="B15" and .ok==false)' "$report/record.json" >/dev/null; then
                calls=(0002 "${calls[@]}")
            fi
        fi
        for call in "${calls[@]}"; do
            files=("$root"/session-1/*/"$index/$call/output.step")
            test "${#files[@]}" -eq 1
            hash=$(jq -er --arg id "$id" --arg call "$call" \
                '.cases[] | select(.id==$id) | .exports[$call].sha256' "$report/comparison.json")
            printf '%s  %s\n' "$hash" "${files[0]}" | sha256sum --quiet --check
            target/release/examples/classification_probe "$report/record.json" "$id" "${files[0]}" \
                >"$work/$id-$call.json"
        done
    done < <(awk -F, '$10=="point failure"{print $1}' results/pilot90/mass.csv | sort -u)
done
jq -n '[inputs | . + {call: (input_filename | split("-") | last | split(".")[0])}] | sort_by(.id,.call)' \
    "$work"/*.json >"$work/points.json"
cmp results/pilot90/points.json "$work/points.json"
