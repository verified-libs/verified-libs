#!/bin/bash
# The cryptographic-primitives kind: fetch the pinned libraries (host: git only), then build and run the checks inside the toolchain
# image of benchmark version 2. No board is used. As kinds/crc/run.sh.
#   bash run.sh               every target (test)
#   bash run.sh test ...      only these targets (Makefile)
set -euo pipefail
cd "$(dirname "$0")"
IMG=localhost/verified-libs/toolchain:2026-12-02
LIBS=${LIBS:-$HOME/vl-scratch/kind-crypto-libs}
LIBS="$LIBS" bash fetch.sh
bash fetch.sh --vectors
TARGETS=${*:-test}
podman run --rm --network none -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/crypto "$IMG" \
  bash -c "make clean >/dev/null && make --no-print-directory LIBS=/libs $TARGETS"
