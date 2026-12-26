#!/usr/bin/env bash
# Reuse one OCCT process to check the same exports as Quiddity.
set -euo pipefail
d=$(dirname "$0")
w=$1
files=("$d"/*.part)
test "${#files[@]}" = 9
for f in "${files[@]}"; do
    p="$w/$(basename "$f" .part).step"
    printf '%s\ncheck\n%s\nmass\n' "$p" "$p"
done | target/release/occt-measure > "$w/second.txt"
exec 3<"$w/second.txt"
read -r version <&3
echo name,part_sha256,step_sha256,quiddity_mm3,second_reader,second_mm3
for f in "${files[@]}"; do
    name=$(basename "$f" .part)
    p="$w/$name.step"
    report=$(target/release/examples/inspect_export "$p")
    test "$(grep -c '^solid ' <<<"$report")" = 1
    mass=$(sed -n 's/^solid 0 valid true geometric true mass Some((\([^,]*\),.*volume refused false bad faces \[\]$/\1/p' <<<"$report")
    test -n "$mass"
    read -r check <&3
    test "$check" = '[]'
    read -r other <&3
    echo "$name,$(sha256sum "$f"|cut -d' ' -f1),$(sha256sum "$p"|cut -d' ' -f1),$mass,$version,$(jq -er '.[0] | numbers' <<<"$other")"
done
