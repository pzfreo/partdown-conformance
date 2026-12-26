#!/usr/bin/env bash
# Same STEP second opinion for a missing Quiddity mass.
set -euo pipefail
id=chamfer-spheroid-cap-rim-1fcb12b18346089c
path="${1:?pilot6 recording directory}/$id.step"
sha=$(sha256sum "$path" | cut -d' ' -f1)
printf '%s\nmass\n' "$path" | target/release/occt-measure |
  node -e 'const [version,line]=require("fs").readFileSync(0,"utf8").split("\n")
    const [volume,area]=JSON.parse(line)
    console.log(JSON.stringify({id:process.argv[1],sha:process.argv[2],version,volume,area}))' "$id" "$sha"
