#!/usr/bin/env bash
# Run at the repository root. Inspect only requested inputs and the inventory.
set -euo pipefail
index=results/cases.csv
echo id,request,input,parameter
awk -F, '$5 ~ /^B - / && ($12=="periodic control spline" || $12=="no direct offset mapping" || $12=="no direct slab constructor" || $12=="rational conic"){print $6}' "$index" | sort -u |
while read -r file; do
    rows=$(awk -F, -v f="$file" '$6==f && $5 ~ /^B - / {print $1 "\t" $10 "\t" $12}' "$index" | jq -Rn '[inputs | split("\t") | {key:.[0],value:.[1:]}] | from_entries')
    jq -r --argjson rows "$rows" '
    .cases[] | .id as $id | $rows[$id] as $r | $r[1] as $gap |
    (if $gap=="periodic control spline" then
        [.a|..|objects|.spline.degree? // empty]|unique|
        if length==0 then error($id) else ["periodic spline degree",join("+")] end
    elif $gap=="no direct slab constructor" then
        if ([.a|..|objects|select(.kind=="slab")]|length)==0 then error($id) else [.a|..|objects|select(.kind=="slab")|[.knots_u,.knots_v][]|.[4:-4]|group_by(.)[]|length]|
        ["bicubic maximum interior knot multiplicity",max // 0] end
    elif $gap=="rational conic" then
        [.a|..|objects|.conic.w? // empty]|
        if length==0 then error($id) elif all(.==1) then ["parabolic",length]
        elif all(.>1) then ["hyperbolic",length]
        elif all(.>0 and .<1) then ["elliptic",length] else error($id) end
    elif $gap=="no direct offset mapping" then
        ["whole solid offset count",($r[0]|split(" + ")|map(select(.=="offset"))|length)]
    else empty end) as $row |
    [$id,$r[0],$row[]]|join(",")' "results/$file"
done | LC_ALL=C sort
