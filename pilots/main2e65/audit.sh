#!/usr/bin/env bash
# Verify that the published standalone files are exactly what the worker built.
set -euo pipefail
echo id,source,sha256,first_call
while read -r id group family; do
    run=$1/$group
    i=$(grep -nxF "$id" "$run/order.ids" | cut -d: -f1)
    folders=("$run"/session-1/*/"$(printf %05d "$((i-1))")")
    test "${#folders[@]}" = 1
    for file in suite/cases/"$id"/*.part; do
        found=false
        for input in "${folders[0]}"/*/input.part; do
            if cmp -s "$file" "$input"; then
                echo "$id,${file##*/},$(sha256sum "$file" | cut -d' ' -f1),$(basename "$(dirname "$input")")"
                found=true
                break
            fi
        done
        "$found"
    done
done <pilots/main2e65/previous.txt
