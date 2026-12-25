#!/usr/bin/env bash
# Only original, unscored controls. Keep failures visible and continue.
set -u
cd "$(dirname "$0")/../.." || exit 1
"$PARTUP" --version || exit 1
dir=$(mktemp -d)
echo "$dir"
for f in spun-import/ports spun-import/four spun-cut/plate transverse-helix/long spline-window/window placed-loft/frustum nested-cutter/frame placed-draft/placed shell-face/side shell-face/right-tilt arc-offset/grown loft-reflection/up loft-reflection/down loft-wall/loft loft-wall/turned loft-mass/brief groove-classify/lip;do
 out="$dir/${f//\//-}.step"
 echo "$f"
 if "$PARTUP" build "diagnostics/$f.part" -o "$out" >/dev/null;then
  original/target/release/examples/oval_mass "$out"|tail -1
  if [[ $f == groove* ]];then original/target/release/examples/trace_point 4.362 5.816 6.03 "$out";fi
 fi
done
