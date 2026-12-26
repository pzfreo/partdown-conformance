#!/usr/bin/env bash
set -euo pipefail
test "$(sha256sum "$PARTUP" | cut -d' ' -f1)" = 483781a6a1a9e7b833a5712e7f8bb0750131b9e412740a388628779dbf82c980
root=$1
shift
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
for group in "$@"; do
    case "$group" in
        nine) selection=pilots/cylinders/selection.ids;;
        limits) selection=pilots/cylinders/limits/selection.ids;;
        contact) selection=pilots/cylinders/contact/selection.ids;;
        joints) selection=pilots/cylinders/joints/selection.ids;;
        bores) selection=pilots/cylinders/bores/selection.ids;;
        ranges) selection=pilots/cylinders/ranges/selection.ids;;
        profiles) selection=pilots/cylinders/profiles/selection.ids;;
        profiles-pilot4|profiles-round4|profiles-pilot33|profiles-round33|profiles-pilot84|profiles-round84) group=${group#profiles-}; selection=results/$group/tube/profiles/selection.ids;;
        ranges-pilot2|ranges-round2|ranges-pilot15|ranges-round15|ranges-pilot40|ranges-round40) group=${group#ranges-}; selection=results/$group/tube/ranges/selection.ids;;
        pilot3|round3|pilot4|round4|pilot9|round9|pilot13|round13|pilot15|round15|pilot5|round5|pilot25|round25|pilot33|round33|pilot12|round12|pilot21|round21|pilot39|round39) selection=results/$group/tube/selection.ids;;
        *) exit 2;;
    esac
    jq -cn --args '$ARGS.positional' -- run "$selection" "$root/$group" "${flags[@]}"
done | target/release/partdown-corpus series
