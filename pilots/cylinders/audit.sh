#!/usr/bin/env bash
# Each source must match the corresponding real CLI invocation in order.
set -euo pipefail
echo id,program,call,sha256
root=$1
shift
if (( !$# )); then set -- pilot3 round3 pilot4 round4 pilot9 round9; fi
for group in "$@"; do
    [[ $group =~ ^(([a-z]+)-)?(pilot|round4b|(pilot|round)[0-9]+)$ ]] || exit 2
    batch=${BASH_REMATCH[2]}
    group=${BASH_REMATCH[3]}
    dir=$root/$group
    cmp "$dir/order.ids" "results/$group/tube/${batch:+$batch/}selection.ids"
    i=0
    while read -r id; do
        cases=("$dir"/session-1/*/"$(printf %05d "$i")")
        test "${#cases[@]}" = 1
        i=$((i+1))
        # One call per primitive and per Boolean in each operand. The
        # judge then asks for five combinations, rebuilds both operands
        # in the moved frames, and requests one final intersection.
        a=$(grep -cE '^  solid[0-9]+ = ' "suite/cases/$id/a.part")
        b=$(grep -cE '^  solid[0-9]+ = ' "suite/cases/$id/b.part")
        total=$((a+b))
        calls=("$a" "$total" "$((total+1))" "$((total+2))" "$((total+3))"
               "$((total+4))" "$((total+5))" "$((2*total+6))")
        names=(a b union intersection reverse-intersection difference reverse-difference moved-intersection)
        for j in "${!names[@]}"; do
            printf -v call '%04d' "${calls[j]}"
            file=${names[j]}.part
            cmp "suite/cases/$id/$file" "${cases[0]}/$call/input.part"
            echo "$id,$file,$call,$(sha256sum "suite/cases/$id/$file" | cut -d' ' -f1)"
        done
    done <"$dir/order.ids"
done
