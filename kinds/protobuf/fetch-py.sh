#!/bin/bash
# Fetch the Python packages of pywheels.lock into LIBS/py (default ~/vl-scratch/kind-protobuf-libs/py): each wheel is
# downloaded, checked against its sha256 and unzipped (a wheel is a zip; nothing of it runs here). The generators add
# exactly LIBS/py to sys.path under python3 -I. Prints "name version sha256" per wheel, for the record of a run.
set -euo pipefail
cd "$(dirname "$0")"
LIBS=${LIBS:-$HOME/vl-scratch/kind-protobuf-libs}
W="$LIBS/wheels"; P="$LIBS/py"
mkdir -p "$W"
grep -v '^\s*#' pywheels.lock | while read -r name version file sha url; do
  [ -z "$name" ] && continue
  if [ ! -f "$W/$file" ] || [ "$(sha256sum < "$W/$file" | cut -d' ' -f1)" != "$sha" ]; then
    timeout 600 curl -sSf -A 'Mozilla/5.0 (compatible; wheel-fetch)' -o "$W/$file.part" "$url"
    echo "$sha  $W/$file.part" | sha256sum -c --quiet - || { rm -f "$W/$file.part"; echo "$file: sha256 differs" >&2; exit 1; }
    mv "$W/$file.part" "$W/$file"
  fi
  echo "$name $version $sha"
done
rm -rf "$P" && mkdir -p "$P"
grep -v '^\s*#' pywheels.lock | while read -r name version file sha url; do
  [ -z "$name" ] && continue
  python3 -I -m zipfile -e "$W/$file" "$P"
done
