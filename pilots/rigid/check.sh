#!/usr/bin/env bash
# Verify the exact programs and the STEP handoff before recording hashes.
set -euo pipefail
echo id,program,part_sha256,step_sha256
digest() { sha256sum "$1" | cut -d' ' -f1; }
for batch in pilot86 round86; do
    dir=$1-$batch
    cmp "results/$batch/rigid/selection.ids" "$dir/order.ids"
    n=0
    while read -r id; do
        path=("$dir"/session-1/*/"$(printf %05d "$n")")
        test "${#path[@]}" = 1
        n=$((n+1))
        for name in base moved; do
            call=$path/0001
            if [[ $name == moved ]]; then
                call=$path/0002
                if [[ ! -e suite/cases/$id/moved.part ]]; then
                    grep -Fxq "STEP placement requires a proper rigid motion" "$call/unsupported.txt"
                    test ! -e "$call/output.step"
                    continue
                fi
                cmp "$path/0001/output.step" "$call/input.step"
            fi
            cmp "suite/cases/$id/$name.part" "$call/input.part"
            echo "$id,$name,$(digest "$call/input.part"),$(digest "$call/output.step")"
        done
    done <"$dir/order.ids"
done
