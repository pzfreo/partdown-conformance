#!/usr/bin/env bash
# Expose the same executable name for current builds and pinned early releases.
set -euo pipefail
root=${1:?usage: build_partup.sh COMPILER_DIRECTORY [CARGO_OPTIONS...]}
shift
bin="$root/target/release"
cargo build --locked --release --manifest-path "$root/Cargo.toml" --bins "$@"
if [[ ! -x "$bin/partup" ]]; then
  test -x "$bin/uppart"
  ln -s uppart "$bin/partup"
fi
