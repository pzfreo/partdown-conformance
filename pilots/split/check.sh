#!/usr/bin/env bash
# Pin all reached source files and check the four per-case STEP handoffs.
set -euo pipefail
echo id,program,part_sha256,step_sha256
digest() { sha256sum "$1" | cut -d' ' -f1; }
for batch in pilot70 round70; do
    dir=$1-$batch
    cmp "results/$batch/plane/selection.ids" "$dir/order.ids"
    n=0
    while read -r id; do
        folders=("$dir"/session-1/*/"$(printf %05d "$n")")
        test "${#folders[@]}" = 1
        path=${folders[0]}
        n=$((n+1))
        step=0
        for name in base positive-local positive negative-local negative; do
            step=$((step+1))
            call=$path/$(printf %04d "$step")
            case "$step" in
                2|4) cmp "$path/0001/output.step" "$call/input.step";;
                3) cmp "$path/0002/output.step" "$call/input.step";;
                5) cmp "$path/0004/output.step" "$call/input.step";;
            esac
            cmp "suite/cases/$id/$name.part" "$call/input.part"
            echo "$id,$name,$(digest "$call/input.part"),$(digest "$call/output.step")"
        done
    done <"$dir/order.ids"
done
