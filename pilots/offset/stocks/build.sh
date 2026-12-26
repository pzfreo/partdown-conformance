#!/usr/bin/env bash
# Build unchanged Partdown stock only. Compare selection before executing.
set -euo pipefail
d=pilots/offset/stocks
batch=${1:?pilot or remaining}
out=${2:?fresh output directory}
case "$batch" in pilot|remaining) ;; *) exit 2 ;; esac
echo "3e51719013a2702307c254297c81acb10e71b1b30dc1cda23946aea9d72a9245  $PARTUP" | sha256sum -c - >&2
mkdir "$out"
node results/frozen/unsupported/progress.mjs --csv >"$out/register.csv"
node "$d/select.mjs" "$out/register.csv" "$batch" | cmp - "$d/$batch.ids"
while read -r id; do
    src="suite/cases/$id/base.part"
    sha256sum "$src" >>"$out/sources.sha256"
    "$PARTUP" build "$src" -o "$out/$id.step" >&2
done <"$d/$batch.ids"
