#!/usr/bin/env bash
set -euo pipefail
d=$(dirname "$0")
w=$1
mkdir "$w"
while read -r name teeth module backlash; do
    "$PARTUP" build "$d/$name.part" -o "$w/$name.step"
done < "$d/inputs.tsv"
