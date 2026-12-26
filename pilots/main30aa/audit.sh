#!/usr/bin/env bash
# Verify each reached standalone source against the recorded worker inputs.
set -euo pipefail
echo id,programs,matched,compiled_calls
while read -r id group family;do
    r=$1/$group
    i=$(grep -nxF "$id" "$r/order.ids"|cut -d: -f1)
    dir=("$r"/session-1/*/"$(printf %05d "$((i-1))")")
    test "${#dir[@]}" -eq 1
    inputs=("${dir[0]}"/*/input.part)
    hashes=$(sha256sum "${inputs[@]}"|cut -d' ' -f1)
    n=0
    matched=0
    for f in suite/cases/"$id"/*.part;do
        n=$((n+1))
        if grep -Fxq "$(sha256sum "$f"|cut -d' ' -f1)" <<<"$hashes";then matched=$((matched+1));fi
    done
    echo "$id,$n,$matched,${#inputs[@]}"
done <pilots/main30aa/previous.txt
