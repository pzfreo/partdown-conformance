#!/usr/bin/env bash
# From repository root, pass one or more recording roots. Emit a hash audit.
set -euo pipefail
for root in "$@"; do
    n=0
    while read -r id; do
        dir=("$root"/session-1/*/"$(printf %05d "$n")")
        test "${#dir[@]}" -eq 1
        n=$((n+1))
        for group in pilot37 round37 round66; do
            if grep -Fxq "$id" "results/$group/selection.ids"; then break; fi
        done
        test "$(jq -r --arg id "$id" '[.cases[] | select(.id==$id)] | length' "results/$group/comparison.json")" = 1
        hashes=$(jq -r --arg id "$id" '.cases[] | select(.id==$id) | .exports | to_entries[] | [.key,.value.sha256] | @tsv' "results/$group/comparison.json")
        if [[ $group == round66 ]]; then
            # The paired replay timed out before recording this export.
            hash=$(jq -er --arg id "$id" '.[] | select(.id==$id) | .sha256' results/round66/apple-points.json)
            for call in 0004 0011 0013 0014; do
                hashes+=$'\n'"$call"$'\t'"$hash"
            done
        fi
        while read -r call sha; do
            printf '%s  %s\n' "$sha" "${dir[0]}/$call/output.step" | sha256sum --quiet --check
            echo "$id,$call,$sha"
        done <<<"$hashes"
    done <"$root/order.ids"
done
