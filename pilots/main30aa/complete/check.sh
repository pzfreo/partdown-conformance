#!/usr/bin/env bash
# Compare original judge records, replay records and exact STEP hashes.
set -euo pipefail
d=pilots/main30aa/complete
a=${1:-$d}
b=${2:-$d}
secondary=occt.json
primary=record.json
if (( $# )); then
    primary=report.json
    secondary=report.json
    cmp "$d/selection.ids" "$a/order.ids"
    n=0
    while read -r id; do
        file=base.part
        if [[ $id == lofts-* ]]; then file=loft.part; fi
        cmp "suite/cases/$id/$file" "$a"/session-1/*/"$(printf %05d "$n")"/0001/input.part
        n=$((n+1))
    done <"$d/selection.ids"
fi
jq -e -s --rawfile ids "$d/selection.ids" '
  .[0].cases as $q | .[1].cases as $o | .[2].cases as $c |
  ($ids | split("\n") | map(select(length>0))) as $order |
  ($order|length)==9 and ($q|map(.id))==$order and
  ($o|map(.id))==$order[6:] and ($c|map(.id))==$order[6:] and
  all($q[:6][]; .outcome=="unsupported" and (.why|startswith("making the base:")) and
       (.why|contains("region crosses itself"))) and
  all([$q[6:],$o][]; all(.[]; .outcome=="fail") and
    [.[].checks[]|select(.clause=="Q7" and .ok==false)|.counts[0].got]==[24,24,8] and
    [.[].checks[]|select(.clause=="Q11")|.ok]==[false,true,false]) and
  all($c[]; .marks_differ==false and (.exports|length)==10)
' "$a/$primary" "$b/$secondary" "$b/comparison.json"
cmp <(jq -r '.cases[]|[.id,.exports["0001"].sha256]|join(",")' "$b/comparison.json") \
    <(grep -Ff "$d/selection.ids" results/pilot44/outline.csv | cut -d, -f1,2)
