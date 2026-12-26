#!/usr/bin/env bash
set -eu
root=$1
shift
mkdir -p "$root"
test "$(sha256sum "$PARTUP"|cut -d' ' -f1)" = 7bb588f31384353a6310cd5457a9ab9ea752b4445d2485003e99bd79d5e81f6f
for group in "$@";do
    awk -v g="$group" '$2==g{print $1}' pilots/main30aa/previous.txt >"$root/$group.ids"
    test -s "$root/$group.ids"
    flags=(--normals --closest --screw --sweep)
    case "$group" in
        pilot18|round18b|round8) flags=();;
        *101|*103) flags+=(--sweep-path);;
        *110) flags+=(--sweep-path --cylinder);;
        *130|*131) flags+=(--sweep-path --cylinder --step-input);;
        *78|*79|*81|*82|*83) ;;
        *) exit 2;;
    esac
    target/release/partdown-corpus run "$root/$group.ids" "$root/$group" "${flags[@]}"
done
