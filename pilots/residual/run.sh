#!/usr/bin/env bash
set -eu
root=$1
group=$2
ids=$3
mkdir -p "$root"
flags=(--normals --closest --screw)
case $group in
    round2) flags=();;
    round74) ;;
    round81) flags+=(--sweep);;
    round85|round90|pilot99|round99) flags+=(--sweep --sweep-path);;
    *) exit 2;;
esac
target/release/partdown-corpus run "$ids" "$root/$group" "${flags[@]}"
