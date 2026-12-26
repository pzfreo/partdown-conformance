#!/usr/bin/env bash
# Audit all previously captured exports, including recovered timeout calls.
set -euo pipefail
while read -r id group; do
    root=$1/$group
    if grep -Fxq "$id" "$2/$group/order.ids" 2>/dev/null; then root=$2/$group; fi
    line=$(grep -nxF "$id" "$root/order.ids" | cut -d: -f1)
    dir=("$root"/session-1/*/"$(printf %05d "$((line-1))")")
    test "${#dir[@]}" -eq 1
    hashes=$(jq -ers --arg id "$id" '
      [ (.[0].cases[]|select(.id==$id)|.exports|to_entries[]|[.key,.value.sha256]),
        (.[1][]|select(.id==$id)|[.call,.sha256]) ]
      | unique[] | @tsv' "results/$group/comparison.json" pilots/residual/controls.json)
    while read -r n sha;do
        printf '%s  %s\n' "$sha" "${dir[0]}/$n/output.step" | sha256sum --quiet -c
        echo "$id $group $n ${dir[0]}/$n/output.step"
    done <<<"$hashes"
done <pilots/residual/archive.txt
