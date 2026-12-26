#!/usr/bin/env bash
# Preserve the original enabled operations and batch order.
set -euo pipefail
run_group() {
    local group=$1
    local flags=()
    case $group in
        pilot71) flags=(--normals --closest --screw);;
        round128|pilot130)
            flags=(--normals --closest --screw --sweep --sweep-path --cylinder)
            if [[ $group == pilot130 ]];then flags+=(--step-input);fi
            ;;
    esac
    target/release/partdown-corpus run "results/$group/membership/selection.ids" "$root/$group" "${flags[@]}"
}
root=$1
mkdir -p "$root"
for group in pilot40 round40 pilot71 round8 round34 round128 pilot130;do
    run_group "$group"
done
