#!/usr/bin/env bash
set -euo pipefail
root=$1
shift
test "$(sha256sum "$PARTUP" | cut -d' ' -f1)" = 483781a6a1a9e7b833a5712e7f8bb0750131b9e412740a388628779dbf82c980
p=pilots/main2e65
mkdir -p "$root"
for group in "$@"; do
    flags=(--normals --closest --screw --sweep)
    case "$group" in
        nine) cp "$p/selection.ids" "$root/$group.ids"
              flags+=(--sweep-path);;
        pilot81|round81|pilot103|round103)
            awk -v g="$group" '$2==g{print $1}' "$p/previous.txt" >"$root/$group.ids"
            if [[ $group == *103 ]]; then flags+=(--sweep-path); fi;;
        *) exit 2;;
    esac
    target/release/partdown-corpus run "$root/$group.ids" "$root/$group" "${flags[@]}"
done
