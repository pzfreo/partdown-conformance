#!/usr/bin/env bash
set -euo pipefail
digest() { sha256sum "$1" | cut -d' ' -f1; }
echo id,call,part_sha256,step_sha256
for batch in pilot17 round17; do
    dir=$1-$batch
    cmp "results/$batch/side/selection.ids" "$dir/order.ids"
    n=0
    while read -r id; do
        folders=("$dir"/session-1/*/"$(printf %05d "$n")")
        test "${#folders[@]}" = 1
        path=${folders[0]}
        n=$((n+1))
        cmp "suite/cases/$id/base.part" "$path/0001/input.part"
        cmp "suite/cases/$id/edit.part" "$path/0002/input.part"
        cmp "$path/0004/output.step" "$path/0005/input.step"
        cmp "$path/0006/output.step" "$path/0007/input.step"
        for call in "$path"/????; do
            echo "$id,${call##*/},$(digest "$call/input.part"),$(digest "$call/output.step")"
        done
    done <"$dir/order.ids"
done
