#!/usr/bin/env bash
set -euo pipefail
root=$1
echo id,program,call,input_sha256,step_sha256
for group in pilot16 round10 round16; do
    dir=$root/$group
    cmp "$dir/order.ids" "results/$group/tube/bounds/selection.ids"
    i=0
    while read -r id; do
        runs=("$dir"/session-1/*/"$(printf %05d "$i")")
        test "${#runs[@]}" = 1
        i=$((i+1))
        programs=(a)
        call=1
        if [[ $id == self-booleans-* ]]; then
            programs+=(union intersection difference)
        elif grep -q ' = union(' "suite/cases/$id/a.part"; then
            call=3
        fi
        for name in "${programs[@]}"; do
            printf -v n '%04d' "$call"
            path=${runs[0]}/$n
            cmp "$path/input.part" "suite/cases/$id/$name.part"
            if [[ $name == difference ]]; then
                test ! -e "$path/output.step"
                grep -Fxq "error: $path/input.part: kernel: solid1: boolean removed all material" "$path/stderr.txt"
                step=empty
            else
                test -s "$path/output.step"
                step=$(sha256sum "$path/output.step" | cut -d' ' -f1)
            fi
            echo "$id,$name,$n,$(sha256sum "$path/input.part" | cut -d' ' -f1),$step"
            call=$((call+1))
        done
    done <"$dir/order.ids"
done
