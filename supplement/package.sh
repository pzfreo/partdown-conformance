#!/bin/sh
# From the conformance root, after generation. External NIST assets stay local.
set -eu
python3 -B supplement/audit.py "$1" supplement/coverage.tsv
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner --mode='u+rwX,go+rX,go-w' \
    --exclude='exchange/step-nist-*.step' -czf supplement/programs.tar.gz -C "$1" \
    index.json basic direct exchange point-edges precision
(cd supplement && sha256sum coverage.tsv programs.tar.gz > SHA256SUMS)
