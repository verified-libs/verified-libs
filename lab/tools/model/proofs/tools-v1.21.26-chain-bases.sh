#!/bin/bash
# tools-v1.21.26-chain-bases.sh: the clone and the scratch bases tools-v1.21.26-chain.sh runs on (kept in proofs/ for the
# template runner, the reviewer 2026-12-20): a mirror clone of the repository that cannot push, its tools at the tools
# commit under test (TOOLS: a worktree or commit), lib/crac without its update's records, copies and results (a first
# measurement), lib/app-timer as a dated update of v1.0.0 finds it (v0.9.0's fixed records, copies, tools.txt and
# results back: 994ce8b4b0^, 5ae685c618^), the clone's identity the project's.
set -eu
E=$HOME/vl-scratch/update/e2e; R=$E/repo.git; SRC=${SRC:-$HOME/vl-dev/newmodel}; TOOLS=${TOOLS:?a worktree of the tools under test}
rm -rf "$E"; mkdir -p "$E"
git clone -q --mirror --local "$SRC" "$R"
git -C "$R" remote set-url --push origin /dev/null/no-push; git -C "$R" config remote.origin.mirror false
git -C "$R" config user.name verified-libs; git -C "$R" config user.email contact@verified-libs.org
git -C "$R" fetch -q "$TOOLS" HEAD && git -C "$R" update-ref refs/heads/tools FETCH_HEAD
base() {   # LIB KIND: lib/LIB without its records, copies and results
    local L=$1 K=$2 U=libs/$1/$2/$1 B=$E/base-$1
    git -C "$R" worktree add -q --detach "$B" "refs/heads/lib/$L"
    ( cd "$B" && git rm -q -r "$U/files/records" && for c in "$U"/configs/*; do
          [ -d "$c/records" ] && git rm -q -r "$c/records"; ls "$c"/results/*.json >/dev/null 2>&1 && git rm -q "$c"/results/*.json; done
      if [ "$L" = app-timer ]; then
          git -C "$SRC" archive 994ce8b4b0^ "$U/files/records" "$U/configs/app-timer/records" | tar -x
          git -C "$SRC" ls-tree -r --name-only 5ae685c618^ -- "$U/configs" | grep -E 'results/.*2026-12-1[67]' | while read -r p; do
              mkdir -p "$(dirname "$p")"; git -C "$SRC" show "5ae685c618^:$p" > "$p"; done
          git add -A libs
      fi
      git -c core.hooksPath=/dev/null commit -q -m "scratch base: $L for the chain" )
    git -C "$R" update-ref "refs/heads/lib/$L" "$(git -C "$B" rev-parse HEAD)"; git -C "$R" worktree remove --force "$B"
}
base app-timer timers; base crac crc
echo "the clone $R: tools $(git -C "$R" rev-parse --short refs/heads/tools), lib/app-timer $(git -C "$R" rev-parse --short refs/heads/lib/app-timer), lib/crac $(git -C "$R" rev-parse --short refs/heads/lib/crac)"
