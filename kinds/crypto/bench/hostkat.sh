#!/bin/bash
# hostkat.sh [FB]: the cryptographic-primitives kind's host known answers in update.sh's host stage (update.tsv: a build
# line, run before any board; FB empty there): the configurations of KB_ADAPTERS (the library's, a comma list; every configuration when it is
# empty), inside the toolchain image: make test (x86_64, x86_64 with the sanitizers, i386) and make large (x86_64).
# Writes build/host/host-kat.json and host-large.json (bench/hostrecords.py makes the records of them after the
# boards). Exit 1 on a set that fails or a sanitizer that stops a test: update.sh stops (a) before any board is
# written; the failure is a possible defect, reduced to a minimal sequence for the reviewer (RUNBOOK 5.3).
set -euo pipefail
cd "$(dirname "$0")/.."
# a board's build (kind-boards.sh runs the build lines per board, {FB} its board): the host test is the host stage's
[ -n "${1:-}" ] && { echo "hostkat: $1: a board's build; the host known answers ran in the host stage"; exit 0; }
IMG=localhost/verified-libs/toolchain:2026-12-02
LIBS=${LIBS:?LIBS: the libraries, fetched}
bash fetch.sh --vectors
ONLY=$(echo "${KB_ADAPTERS:-}" | tr ',' ' ')
podman run --rm --network none -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/crypto "$IMG" \
  bash -c "make --no-print-directory LIBS=/libs ONLY='$ONLY' test large"
