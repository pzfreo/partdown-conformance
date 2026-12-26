#!/usr/bin/env bash
# Run from repository root with PartUp 0.2.5 and the OCCT helper installed.
set -euo pipefail
work=$(mktemp -d target/contact82.XXXXXXXX)
base=results/pilot82
id=void-touching-skin-71580825a19fb56d
sed 's/center: \[1, 4\]/center: [1.5, 4]/' "$base/contact.part" >"$work/clear.part"
"$PARTUP" build "$base/contact.part" -o "$work/contact.step" >&2
"$PARTUP" build "$work/clear.part" -o "$work/clear.step" >&2
if (($#)); then
    original=$1/0006/output.step
    for call in 0006 0013; do
        cmp "$1/$call/input.part" "suite/cases/$id/difference.part"
        cmp "$original" "$1/$call/output.step"
    done
else
    original=$work/original.step
    "$PARTUP" build "suite/cases/$id/difference.part" -o "$original" >&2
fi
probe() {
    local path=$1 label=$2 expected=$3 records=$4 hash
    hash=$(sha256sum "$path" | cut -d' ' -f1)
    if [[ $hash != "$expected" ]]; then
        echo "$label export changed. Recheck the STEP entity references." >&2
        exit 1
    fi
    printf '%s\ncheck\n%s\nwire_trace\n%s\nmass_trace\n' "$path" "$path" "$path" |
        target/release/occt-measure >"$work/readings"
    jq -Rn --arg label "$label" --arg hash "$hash" \
        --rawfile lines <(grep -E "$records" "$path" || true) \
        '{label:$label,sha256:$hash,occt:input,issues:(input|fromjson),
          wires:(input|fromjson),volume:(input|fromjson|.signed_volume),
          entities:($lines|split("\n")|map(select(length>0)))}' <"$work/readings"
}
{
    probe "$original" "$id" "$(jq -r '.cases[0].exports["0006"].sha256' results/round82/comparison.json)" \
        '^#(45|47|301|302|303|304|305|306|307|320|321|322|323|324|337|338|339|340|341|342|431)='
    probe "$work/contact.step" contact 495097658f198df65bd0672f48714b903f8b31c389ea04eeac221f4fa2ce480c \
        '^#(16|38|293|294|295|296|297|298|311|312|313|314|315|328|329|330|331|332|333|423)='
    probe "$work/clear.step" clear 578b80d9955a6cfe5ec5c3aa83a21b0e97499c489d20fcf6a61197cd5942bc58 '=FACE_BOUND\('
} | jq -s .
