#!/bin/bash
# test_contract.sh TREE: the contract check (verify/contract/run.sh) run once in a release-style tree (TREE, its changed
# tools files replaced by this checkout's, as test_ground.sh lays them), for one C configuration (lwrb) and one Rust one
# (heapless spsc::Queue): both pass, and the crates' shared symbols hold no library's own code (rust_shared.py: own 0).
# tools-v1.19.2 (the reviewer, 2026-12-15): from tools-v1.19.0 the script could not build the Rust adapters in any joined
# tree (one crate per library), and no test of tag.sh ran it, so the break was not seen at the tag. Builds in podman;
# the library mirror's environment is passed through.
set -u
H=$(cd "$(dirname "$0")/../../.." && pwd)
[ $# = 1 ] || { sed -n '2,7p' "$0"; exit 2; }
src=$(cd "$1" && pwd); base=$(awk '$1 == "tools" {print $3}' "$src/RELEASE")
[ -n "$base" ] || { echo "test_contract: $src/RELEASE names no tools commit"; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/test-contract.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
cp -a "$src" "$T/tree" || exit 2
for f in $(git -C "$H" diff --name-only "$base" HEAD -- . ':!*.tools' ':!libs'); do
    if [ -f "$H/$f" ]; then mkdir -p "$(dirname "$T/tree/$f")"; cp "$H/$f" "$T/tree/$f"; else rm -f "$T/tree/$f"; fi
done
out=$(cd "$T/tree/verify/contract" && bash run.sh lwrb "heapless spsc::Queue (Rust)" 2>&1); rc=$?
echo "$out" | grep -E '^rust_shared|^(lwrb|heapless spsc::Queue \(Rust\)) ' | sed 's/^/     /'
n=0; fail=0; nf=0
c() { n=$((n+1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; nf=$((nf+1)); fi; }
c "the check builds and runs (rc 0)" '[ $rc = 0 ]'
c "lwrb: pass" 'echo "$out" | grep -qE "^lwrb +capacity .* pass$"'
c "heapless spsc::Queue (Rust): pass" 'echo "$out" | grep -qE "^heapless spsc::Queue \(Rust\) +capacity .* pass$"'
c "the crates share no library's own code (own 0)" 'echo "$out" | grep -qE "^rust_shared: .*, own 0$"'
echo "test_contract: $((n - nf)) of $n"; [ $fail = 0 ]
