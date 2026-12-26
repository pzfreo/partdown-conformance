#!/usr/bin/env bash
# Linux diagnostic only. Run from the repository root after building both helpers.
set -euo pipefail
root=${1:-target/cli025}
work=$(mktemp -d target/stages.XXXXXXXX)
echo "Stage logs: $work" >&2
probe() {
    local id=$1 path=$2 reader=$3 op=$4 log code=0
    log="$work/$id.$reader.$op"
    target/release/examples/reader_stage "$reader" "$op" "$path" >"$log" || code=$?
    if [[ $code != 0 && $code != 124 ]]; then return "$code"; fi
    echo "$id $reader $op exit $code" >&2
    jq -sce --arg reader "$reader" --arg op "$op" --argjson code "$code" '
        if ($code==124 and last.timeout_seconds==60) or ($code==0 and (last|has("result")))
        then {reader:$reader,operation:$op,trace:.}
        else error("incomplete reader trace") end' "$log" >"$log.json"
}
export work
export -f probe
for batch in 74 85; do
    if [[ $batch == 74 ]]; then
        first=recovered74 second=second74 call=0004 source=step-01.part
    else
        first=exp85 second=secondexp85 call=0001 source=a.part
    fi
    j=0
    while read -r i id; do
        printf -v key '%05d' "$i"
        printf -v other '%05d' "$j"
        a=("$root/$first"/session-1/*/"$key/$call")
        b=("$root/$second"/session-1/*/"$other/$call")
        [[ ${#a[@]} == 1 && ${#b[@]} == 1 ]]
        [[ $(sed -n "$((i+1))p" "$root/$first/order.ids") == "$id" ]]
        [[ $(sed -n "$((j+1))p" "$root/$second/order.ids") == "$id" ]]
        cmp "$a/input.part" "suite/cases/$id/$source"
        cmp "$a/input.part" "$b/input.part"
        cmp "$a/output.step" "$b/output.step"
        hash=$(sha256sum "$a/output.step" | cut -d' ' -f1)
        jq -n --arg id "$id" --arg call "$call" --arg hash "$hash" \
            --argjson bytes "$(wc -c <"$a/output.step")" --argjson faces "$(grep -c '=ADVANCED_FACE(' "$a/output.step")" \
            '{id:$id,call:$call,sha256:$hash,bytes:$bytes,faces:$faces}' >"$work/$id.meta"
        for op in check mass; do
            for reader in quiddity occt; do
                printf '%s\0' "$id" "$a/output.step" "$reader" "$op" >>"$work/jobs"
            done
        done
        ((j+=1))
    done < <(jq -r '.cases|to_entries[]|select(.value.outcome=="timeout")|[.key,.value.id]|@tsv' "results/round$batch/record.json")
done
xargs -0 -n4 -P "${JOBS:-1}" bash -ec 'probe "$@"' _ <"$work/jobs"
for meta in "$work"/*.meta; do
    jq -s '.[0] + {queries:.[1:]}' "$meta" "${meta%.meta}".*.json
done | jq -s .
