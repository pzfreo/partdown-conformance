#!/usr/bin/env bash
# Compare standalone source with judge calls, measure the six skipped inputs separately.
set -euo pipefail
mkdir -p "$3"
echo id,sha256,volume
for root in "$1" "$2";do
    i=0
    while read -r id;do
        d=("$root"/session-1/*/"$(printf %05d "$i")")
        i=$((i+1))
        base=suite/cases/$id/base.part
        if [[ $id == delete-closing-* ]];then
            file="$3/$id.step"
            "$PARTUP" build "$base" -o "$file" >&2
        else
            cmp "$base" "${d[0]}/0001/input.part"
            cmp "suite/cases/$id/edit.part" "${d[0]}/0002/input.part"
            file="${d[0]}/0001/output.step"
        fi
        target/release/examples/inspect_export "$file" >"$3/$id.txt"
        grep -Fq 'unresolved []' "$3/$id.txt"
        test "$(grep -c '^solid ' "$3/$id.txt")" = 1
        volume=$(sed -n 's/^solid 0 valid true geometric true mass Some((\([^,]*\),.*volume refused false bad faces \[\]$/\1/p' "$3/$id.txt")
        test -n "$volume"
        echo "$id,$(sha256sum "$file"|cut -d' ' -f1),$volume"
    done <"$root/order.ids"
done
