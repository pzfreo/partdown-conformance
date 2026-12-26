#!/usr/bin/env bash
# Consume the exact exports hashed by the Quiddity pass.
set -euo pipefail
echo name,step_sha256,reader,check,area_mm2
while IFS=, read -r name id conics area measured difference loop lines circles low high source digest; do
    if [[ $name == name ]]; then continue; fi
    path=$1/$name.step
    test "$(sha256sum "$path" | cut -d' ' -f1)" = "$digest"
    data=$(printf '%s\ncheck\n%s\nmass\n' "$path" "$path" | target/release/occt-measure)
    version=$(sed -n '1p' <<<"$data")
    test "$(sed -n '2p' <<<"$data")" = '[]'
    mass=$(sed -n '3p' <<<"$data" | jq -er '.[0] | numbers')
    echo "$name,$digest,$version,valid,$mass"
done < "$2"
