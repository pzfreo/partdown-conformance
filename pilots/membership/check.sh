#!/usr/bin/env bash
# First argument is a directory containing the seven recording roots
# named after their result groups. Emit the inputs to the read-only probe.
set -euo pipefail
while read -r id group call;do
    root=$1/$group
    line=$(grep -nxF "$id" "$root/order.ids" | cut -d: -f1)
    dir=("$root"/session-1/*/"$(printf %05d "$((line-1))")")
    test "${#dir[@]}" -eq 1
    hashes=$(jq -er --arg id "$id" '.cases[]|select(.id==$id)|.exports|to_entries[]|[.key,.value.sha256]|@tsv' "results/$group/comparison.json")
    while read -r n sha;do
        printf '%s  %s\n' "$sha" "${dir[0]}/$n/output.step" | sha256sum --quiet -c
    done <<<"$hashes"
    echo "$id $group $call ${dir[0]}/$call/output.step"
done <pilots/membership/archive.txt
