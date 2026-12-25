#!/bin/bash
# Fetch the cryptographic-primitives kind's libraries at their pins into LIBS (default ~/vl-scratch/kind-crypto-libs),
# one directory each; nothing is compiled or run here (the sources are compiled inside the toolchain image: run.sh).
# Prints "name pin" per line, for the record of a run.
#   a git library:  name url commit paths...   sparse, at the commit
#   a Rust crate:   name-version https://static.crates.io/crates/<name>/<name>-<version>.crate sha256 -
#                   the .crate archive from the library mirror (${VL_LIB_MIRROR:-~/vl-scratch/lib-mirror}/crates/)
#                   where it is, else downloaded; its sha256 checked before it is unpacked into LIBS/crates/<name-
#                   version>/ with the .cargo-checksum.json cargo's directory source needs (offline builds:
#                   bench/hostbuild.py, bench/onecrypto.py). A crate two libraries both name is fetched once.
# fetch.sh --vectors [all]: instead of the libraries, the host test's vector files that are not in the repository
# (vectors/vectors.lock), those of the primitives in build.txt, or all: from the library mirror's vectors/ where they are
# there, else downloaded; the sha256 checked before a file is put in its place. The board builds never ask for them.
# ONLY=<adapter ...>: those of these configurations' primitives alone (cryptohostverify.sh, make test).
# When this script changes: bash lab/tools/model/test_fetch_paths.sh (no network, no build).
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = --vectors ]; then
  VECTORS_FROM=${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}/vectors
  LINES_OF=$(awk -F'\t' -v o=" ${ONLY:-} " 'o ~ /^ *$/ || index(o, " " $1 " ")' build.txt)
  grep -v '^\s*#' vectors/vectors.lock | while read -r path url sum prim; do
    [ -z "$path" ] && continue
    [ "${2:-}" = all ] || grep -q "$(printf '\t')prim=$prim$(printf '\t')" <<<"$LINES_OF" || continue
    if [ "$(sha256sum "vectors/$path" 2>/dev/null | cut -d' ' -f1)" != "$sum" ]; then
      mkdir -p "$(dirname "vectors/$path")"
      t=$(mktemp "$(dirname "vectors/$path")/.new.XXXXXX")
      if [ -f "$VECTORS_FROM/$(basename "$path")" ]; then cp "$VECTORS_FROM/$(basename "$path")" "$t"
      else timeout 600 curl -fsSL --max-filesize 50000000 -o "$t" "$url" || { echo "$path: not fetched from $url" >&2; rm -f "$t"; exit 1; }; fi
      [ "$(sha256sum "$t" | cut -d' ' -f1)" = "$sum" ] || { echo "$path: the file's sha256 is not the pinned one" >&2; rm -f "$t"; exit 1; }
      chmod 644 "$t"; mv "$t" "vectors/$path"
    fi
    echo "$path $sum"
  done
  exit 0
fi
LIBS=${LIBS:-$HOME/vl-scratch/kind-crypto-libs}
CRATES_FROM=${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}/crates
mkdir -p "$LIBS"
grep -v '^\s*#' libs.lock | sort -u | while read -r name url commit paths; do
  [ -z "$name" ] && continue
  case "$url" in
  *.crate)
    d="$LIBS/crates/$name"
    if [ "$(cat "$d/.vl-sha256" 2>/dev/null)" != "$commit" ]; then
      rm -rf "$d"; mkdir -p "$d"
      t=$(mktemp "$LIBS/.crate.XXXXXX")
      if [ -f "$CRATES_FROM/$name.crate" ]; then cp "$CRATES_FROM/$name.crate" "$t"
      else timeout 300 curl -fsSL --max-filesize 50000000 -o "$t" "$url"; fi
      [ "$(sha256sum "$t" | cut -d' ' -f1)" = "$commit" ] || { echo "$name: the .crate's sha256 is not the pinned one" >&2; rm -f "$t"; exit 1; }
      tar -xzf "$t" -C "$d" --strip-components=1 --no-same-owner
      rm -f "$t"
      printf '{"files":{},"package":"%s"}\n' "$commit" > "$d/.cargo-checksum.json"
      echo "$commit" > "$d/.vl-sha256"
    fi
    echo "$name $commit" ;;
  *)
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
    echo "$name $(git -C "$d" rev-parse HEAD)" ;;
  esac
done
