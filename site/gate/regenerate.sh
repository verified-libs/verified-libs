#!/bin/bash
# regenerate.sh TREE --lab LAB: at the release, before its commit, the committed generator output of the release tree
# made again from that tree (the reviewer's ruling, 2026-12-08): the release gate's steps join-pages, contract and
# generators run on a copy of TREE (the same code the gate runs), and each file of TREE that the copy then has otherwise
# is copied into TREE and named (site/gate/generated_same.py copy-back). Files the generators make that TREE does not
# have (site/data/*.json and the like) stay out: they are build output. The gate's step generated-same then finds the
# committed files as the generators make them. The counts and name lists in RESULTS.md's prose (between the markers
# <!-- v:NAME -->) are written here too, after the generators, whose data they count; the gate's step prose-counts only
# compares them. LAB: the lab's checkout, as the gate's (the contract's stored run, the units).
# Exit 1 if a generator or the counts fail (TREE is then unchanged).
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
TREE=$(realpath "${1:?TREE}"); [ "${2:-}" = --lab ] || { sed -n '2,10p' "$0"; exit 2; }; LAB=$(realpath "${3:?LAB}")
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:?}/regenerate.XXXXXX")
cp -a "$TREE" "$W/tree"
if ! bash "$W/tree/site/gate/release-gate.sh" "$W/tree" "$W/out" --lab "$LAB" --only join-pages,contract,generators > "$W/gate.txt" 2>&1; then
    cat "$W/gate.txt"; echo "regenerate: a generator failed; $TREE unchanged; logs in $W/out/logs"; exit 1
fi
if ! VL_TREE="$W/tree" VL_LAB="$LAB" python3 -I "$LAB/lab/tools/prose_counts.py" --write; then
    echo "regenerate: the counts in RESULTS.md failed; $TREE unchanged"; exit 1
fi
python3 -I "$HERE/generated_same.py" copy-back "$TREE" "$W/tree"
rm -rf "${W:?}"
