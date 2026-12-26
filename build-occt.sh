#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p target/release
libs=()
for lib in TKHLR TKDESTEP TKXSBase TKTopAlgo TKGeomAlgo TKBRep TKGeomBase TKG3d TKG2d TKMath TKernel; do
    libs+=("-l:lib${lib}.so${OCCT_SUFFIX:-}")
done
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -isystem "${OCCT_INCLUDE:-/usr/include/opencascade}" worker/occt.cpp "${libs[@]}" -o target/release/occt-measure
