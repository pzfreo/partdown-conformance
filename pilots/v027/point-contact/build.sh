#!/usr/bin/env bash
set -euo pipefail
d=pilots/v027/point-contact
w=$1
mkdir -p "$w"
echo -e 'id\tpart_sha256\texit\tdiagnostic'
while read -r id; do
    input=$d/$id.part
    test ! -e "$w/$id.step"
    status=0
    "$PARTUP" build "$input" -o "$w/$id.step" >"$w/$id.out" 2>"$w/$id.err" || status=$?
    msg=$(cat "$w/$id.err")
    if [[ $status -eq 0 ]]; then
        test -s "$w/$id.step"
        msg=exported
    else
        test ! -e "$w/$id.step"
    fi
    printf '%s\t%s\t%s\t%s\n' "$id" "$(sha256sum "$input"|cut -d' ' -f1)" "$status" "${msg#"error: $input:"}"
done <"$d/selection.ids"
