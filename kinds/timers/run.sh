#!/bin/bash
# The host tests of the software-timers kind (Makefile here): fetch the pinned
# libraries (host: git only, fetch.sh), then build and run them inside the
# toolchain image of benchmark version 2, as kinds/pools/run.sh does. No board
# is used. Exit 0 if every verdict is as its class expects.
set -euo pipefail
cd "$(dirname "$0")"
IMG=verified-libs/toolchain:2026-11-13
LIBS=${LIBS:-$HOME/vl-scratch/kind-timers-libs}
LIBS="$LIBS" bash fetch.sh >/dev/null
podman run --rm -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/timers "$IMG" \
  bash -c "make --no-print-directory LIBS=/libs ${*:-test}"
