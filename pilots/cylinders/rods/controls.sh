#!/usr/bin/env bash
set -euo pipefail
root=$1
shift
manifest=$(mktemp)
trap 'rm -f "$manifest"' EXIT
for group in "$@"; do
    i=0
    while read -r id; do
        if [[ $id == ball-beside-rod-* ]] && grep -Fxq "$id" pilots/membership/selection.ids; then
            steps=("$root/$group"/session-1/*/"$(printf %05d "$i")"/0004/output.step)
            test "${#steps[@]}" = 1
            echo "$id native-rod 0004 ${steps[0]}" >>"$manifest"
        fi
        i=$((i+1))
    done <"$root/$group/order.ids"
done
test "$(wc -l <"$manifest")" = 2
cargo run --locked --release --quiet --example membership -- "$manifest"
