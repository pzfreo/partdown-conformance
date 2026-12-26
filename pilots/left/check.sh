#!/usr/bin/env bash
set -euo pipefail
root=$1
echo id,program,call,part_sha256,step_sha256
digest() { sha256sum "$1"|cut -d' ' -f1; }
i=0
while read -r id; do
    folders=("$root"/session-1/*/"$(printf %05d "$i")")
    i=$((i+1))
    [[ $id == part-insert-* ]] || continue
    test "${#folders[@]}" = 1
    steps=(base step-01 step-02 step-03 step-04 step-05)
    calls=(0001 0003 0005 0009 0011 0013)
    for k in "${!steps[@]}"; do
        stem=${steps[k]}
        call=${calls[k]}
        folder=${folders[0]}/$call
        cmp "suite/cases/$id/$stem.part" "$folder/input.part"
        source_hash=$(digest "$folder/input.part")
        step_hash=$(digest "$folder/output.step")
        echo "$id,$stem,$call,$source_hash,$step_hash"
    done
done <"$root/order.ids"
