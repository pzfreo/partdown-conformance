#!/usr/bin/env bash
# Pair the reader replies in sample order. Reject incomplete or null batches.
set -euo pipefail
test "$(head -1 "$2")" = "OCCT 7.8.1"
tail -n +2 "$2" | jq -sr --slurpfile probe "$1" '
    (if any(.[];type!="array") then error("missing batch") else add end) as $states |
    $probe[0].misses as $points |
    if ($states|length)!=($points|length) then error("point count") else
    "batch,index,x,y,z,expected,quiddity,occt",
    (range(0;($points|length)) as $i |
      $points[$i] | [.group,.index,.point[],.expected,.quiddity,
        (if $states[$i]==1 then "In" elif $states[$i]==-1 then "Out"
         elif $states[$i]==0 then "On" else error("unknown state") end)] | join(","))
    end'
