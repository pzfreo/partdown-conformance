#!/usr/bin/env bash
# Standalone companion diagnostics. No transformation, scoring or replay.
set -euo pipefail
d=pilots/companions
batch=${1:?pilot or remaining}
out=${2:?fresh output directory}
case "$batch" in pilot|remaining) ;; *) exit 2 ;; esac
mkdir "$out"
while IFS= read -r id; do
    "$PARTUP" build "suite/cases/$id/b.part" -o "$out/$id.step" >&2
done < "$d/$batch.ids"
node "$d/check.mjs" "$batch" "$out"
