#!/bin/bash
# Fetch the cryptographic-primitives kind's libraries at their pinned commits into LIBS (default ~/vl-scratch/kind-crypto-libs), one
# directory each, sparse; git only (the sources are compiled inside the toolchain image: run.sh). Prints "name commit"
# per library, for the record of a run. As kinds/crc/fetch.sh.
set -euo pipefail
cd "$(dirname "$0")"
LIBS=${LIBS:-$HOME/vl-scratch/kind-crypto-libs}
mkdir -p "$LIBS"
grep -v '^\s*#' libs.lock | while read -r name url commit paths; do
  [ -z "$name" ] && continue
  d="$LIBS/$name"
  if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null)" != "$commit" ]; then
    rm -rf "$d"
    git init -q "$d"
    git -C "$d" remote add origin "$url"
    git -C "$d" sparse-checkout set --no-cone $paths
    timeout 600 git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$commit"
    git -C "$d" checkout -q FETCH_HEAD
  fi
  echo "$name $(git -C "$d" rev-parse HEAD)"
done
