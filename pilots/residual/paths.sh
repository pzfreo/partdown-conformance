#!/usr/bin/env bash
set -eu
while read -r id g;do
    r=target/cli025/${g/pilot/p}
    r=${r/round/exp}
    case $g in
        round2) r=target/cli024/exp2; calls='0006 0007';;
        round74) r=target/cli025/recovered74;calls=0004;;
        round85) calls=0001;;
        round90) calls='0004 0010';;
        round81) calls=0003;;
        *99) calls=0005;;
    esac
    i=$(grep -nxF "$id" "$r/order.ids"|cut -d: -f1)
    for c in $calls;do
        f=("$r"/session-1/*/"$(printf %05d "$((i-1))")/$c/output.step")
        test -f "${f[0]}"
        echo "$id $g $c ${f[0]}"
    done
done <pilots/residual/archive.txt
