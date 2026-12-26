#!/usr/bin/env bash
# Only the selected stand-alone base programs. No Springcraft judge calls.
set -euo pipefail
ids=${1:?ID list}
out=${2:?fresh output directory}
operations='move_faces|delete_faces|thicken'
if [[ ${3:-} = --finishes ]]; then
    operations='fillet_radii|fillet_faces|fillet_variable|fillet_g2|fillet_conic|fillet_setback|fillet_setback_g2|full_round|chamfer_two|chamfer_distances'
    node pilots/finish-stock/select.mjs
fi
mkdir "$out"
sha256sum "$PARTUP" | cut -d' ' -f1 > "$out/cli.sha256"
while read -r id; do
    [[ $id =~ ^[a-z0-9-]+-[a-f0-9]{16}$ ]]
    if [[ ${3:-} = --finishes && $id = chamfer-analytic-pairs-ring-ring-24458ab88e59df7e ]]; then
        grep -Eq "^$id,.*,Pass,.*,chamfer,2,$" results/cases.csv
    else
        grep -Eq "^$id,.*,B - No public evidence either way,.*,($operations),1,no direct ($operations) mapping$" results/cases.csv
    fi
    if grep -q "^$id," evidence/holds/lead-overlap.csv; then exit 1; fi
    src="suite/cases/$id/base.part"
    sha256sum "$src" >> "$out/inputs.sha256"
    "$PARTUP" build "$src" -o "$out/$id.step" > "$out/$id.log" 2>&1 || {
        cat "$out/$id.log" >&2
        exit 1
    }
    test -s "$out/$id.step"
done < "$ids"
