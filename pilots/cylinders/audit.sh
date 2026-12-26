#!/usr/bin/env bash
# Each source must match the corresponding real CLI invocation in order.
set -euo pipefail
echo id,program,call,sha256
root=$1
shift
if (( !$# )); then set -- pilot3 round3 pilot4 round4 pilot9 round9; fi
for group in "$@"; do
    batch=tube
    if [[ $group == ranges-* ]]; then group=${group#ranges-}; batch=tube/ranges; fi
    if [[ $group == profiles-* ]]; then group=${group#profiles-}; batch=tube/profiles; fi
    dir=$root/$group
    cmp "$dir/order.ids" "results/$group/$batch/selection.ids"
    i=0
    while read -r id; do
        cases=("$dir"/session-1/*/"$(printf %05d "$i")")
        test "${#cases[@]}" = 1
        i=$((i+1))
        for item in 0001:a 0002:b 0003:union 0004:intersection 0005:reverse-intersection 0006:difference 0007:reverse-difference 0010:moved-intersection; do
            call=${item%:*}
            file=${item#*:}.part
            cmp "suite/cases/$id/$file" "${cases[0]}/$call/input.part"
            echo "$id,$file,$call,$(sha256sum "suite/cases/$id/$file" | cut -d' ' -f1)"
        done
    done <"$dir/order.ids"
done
