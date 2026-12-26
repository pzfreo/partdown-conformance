#!/usr/bin/env bash
# Verify every standalone program and each declined export in the selected run.
set -euo pipefail
run=$1
case ${2:-pilot} in
    pilot) selection=pilots/main16b8/selection.ids ;;
    confirm) selection=pilots/main16b8/confirm/selection.ids ;;
    *) exit 2 ;;
esac
cmp "$selection" "$run/order.ids"
echo id,source,sha256,first_call
i=0
while read -r id; do
    folders=("$run"/session-1/*/"$(printf %05d "$i")")
    test "${#folders[@]}" = 1
    i=$((i+1))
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
    reason='cannot export a retraced planar inner wire at a non-manifold contact'
    case "$id" in
        inscribed-*) call=0006; name=difference ;;
        line-contact-*) call=0003; name=union ;;
        fillet-crowned-bar-on-a-hub-in-two-calls-*)
            call=0006; name=step-03
            reason='a rolling-ball fillet whose faces are parallel'
            ;;
        lofts-smooth-*) continue ;;
        *) exit 1 ;;
    esac
    dir=${folders[0]}/$call
    cmp "$dir/input.part" "suite/cases/$id/$name.part"
    grep -qF "$reason" "$dir/stderr.txt"
    test ! -e "$dir/output.step"
done <"$run/order.ids"
