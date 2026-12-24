#!/bin/bash
# Fetch the libraries of the software-timers kind at their pinned commits into LIBS (default
# ~/vl-scratch/kind-timers-libs), one directory each, sparse. Only git runs here;
# the sources are compiled and run inside the toolchain image (run.sh).
# Prints "name commit" per library, for the record of a run.
# When this script changes: bash lab/tools/model/test_fetch_paths.sh (no network, no build).
set -euo pipefail
set -f   # the sparse paths are patterns for git, never for the shell (a path "/*" is the whole tree)
cd "$(dirname "$0")"
LIBS=${LIBS:-$HOME/vl-scratch/kind-timers-libs}
mkdir -p "$LIBS"
grep -v '^\s*#' libs.lock | while read -r name url commit paths; do
  [ -z "$name" ] && continue
  d="$LIBS/$name"
  # another commit, or the same with another list of paths: fetched afresh
  if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null) $(git -C "$d" sparse-checkout list 2>/dev/null | tr '\n' ' ')" != "$commit $paths " ]; then
    rm -rf "$d"
    git init -q "$d"
    git -C "$d" remote add origin "$url"
    git -C "$d" sparse-checkout set --no-cone $paths
    timeout 600 git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$commit"
    git -C "$d" checkout -q FETCH_HEAD
  fi
  echo "$name $(git -C "$d" rev-parse HEAD)"
done
