#!/usr/bin/env bash
# Read the two raw run directories in pilot, expansion order.
set -euo pipefail
echo id,stock_sha256,edit_sha256,step_sha256
hash_file() { sha256sum "$1" | cut -d' ' -f1; }
for run in "$@"; do
    i=0
    while read -r id; do
        dirs=("$run"/session-1/*/"$(printf %05d "$i")")
        test "${#dirs[@]}" -eq 1
        dir=${dirs[0]}
        i=$((i + 1))
        if grep -Fxq "$id" pilots/one-wall/all.ids; then
            jq -e --arg id "$id" '.cases[] | select(.id==$id) | .outcome=="pass" and .result=="1e-7"' "$run/report.json" >/dev/null
            cmp "$dir/0003/input.part" "suite/cases/$id/base.part"
            cmp "$dir/0004/input.part" "suite/cases/$id/step-01.part"
            echo "$id,$(hash_file "$dir/0003/input.part"),$(hash_file "$dir/0004/input.part"),$(hash_file "$dir/0004/output.step")"
        else
            jq -e --arg id "$id" '.cases[] | select(.id==$id) | .outcome=="unsupported"' "$run/report.json" >/dev/null
            if [[ $id != fillet-setbacks-g2-* ]]; then
                grep -Fxq 'no direct fillet_setback mapping' "$dir"/*/unsupported.txt
            fi
        fi
    done < "$run/order.ids"
done
