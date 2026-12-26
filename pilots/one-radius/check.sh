#!/usr/bin/env bash
set -euo pipefail
echo id,stock_sha256,edit_sha256,step_sha256
hash_file() { sha256sum "$1" | cut -d' ' -f1; }
for run in "$@"; do
    i=0
    while read -r id; do
        dir=("$run"/session-1/*/"$(printf %05d "$i")")
        i=$((i + 1))
        if grep -Fxq "$id" pilots/one-radius/all.ids; then
            cmp "$dir/0003/input.part" "suite/cases/$id/base.part"
            cmp "$dir/0004/input.part" "suite/cases/$id/step-01.part"
            echo "$id,$(hash_file "$dir/0003/input.part"),$(hash_file "$dir/0004/input.part"),$(hash_file "$dir/0004/output.step")"
        else
            grep -Fxq 'no direct fillet_radii mapping' "$dir"/*/unsupported.txt
        fi
    done < "$run/order.ids"
done
