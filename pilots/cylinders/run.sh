#!/usr/bin/env bash
set -euo pipefail
test "$(sha256sum "$PARTUP" | cut -d' ' -f1)" = 483781a6a1a9e7b833a5712e7f8bb0750131b9e412740a388628779dbf82c980
root=$1
shift
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
for group in "$@"; do
    if [[ $group == nine ]]; then
        selection=pilots/cylinders/selection.ids
    elif [[ $group =~ ^[a-z]+$ ]]; then
        selection=pilots/cylinders/$group/selection.ids
    elif [[ $group =~ ^(([a-z]+)-)?(pilot|round4b|(pilot|round)[0-9]+)$ ]]; then
        batch=${BASH_REMATCH[2]}
        group=${BASH_REMATCH[3]}
        selection=results/$group/tube/${batch:+$batch/}selection.ids
    else
        exit 2
    fi
    test -s "$selection"
    jq -cn --args '$ARGS.positional' -- run "$selection" "$root/$group" "${flags[@]}"
done | target/release/partdown-corpus series
