#!/usr/bin/env bash
set -euo pipefail
d=results/frozen/lofts
w=$(mktemp -d)
for path in "$d"/lofts-equal-sections-*;do
  for call in 0003 0012;do
    gzip -dc "$path/$call.step.gz" > "$w/export.step"
    target/release/examples/inspect_export "$w/export.step" > "$w/${path##*/}-$call.log"
  done
done
node "$d/corners.mjs" "$w"
