#!/usr/bin/env bash
# Compare actual CLI inputs and the local-to-world STEP handoffs.
set -euo pipefail
run=$1
cmp "$(dirname "$0")/all.ids" "$run/order.ids"
digest() { sha256sum "$1" | cut -d' ' -f1; }
echo id,call,part_sha256,step_sha256
i=0
while read -r id; do
    paths=("$run"/session-1/*/"$(printf %05d "$i")")
    test "${#paths[@]}" = 1
    dir=${paths[0]}
    i=$((i+1))
    cmp "suite/cases/$id/base.part" "$dir/0001/input.part"
    cmp "suite/cases/$id/edit-local.part" "$dir/0002/input.part"
    cmp "suite/cases/$id/edit.part" "$dir/0003/input.part"
    cmp "$dir/0002/output.step" "$dir/0003/input.step"
    cmp "$dir/0005/output.step" "$dir/0006/input.step"
    for call in "$dir"/????; do
        echo "$id,${call##*/},$(digest "$call/input.part"),$(digest "$call/output.step")"
    done
done <"$run/order.ids"
