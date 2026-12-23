#!/bin/bash
# test_fetch_paths.sh: a kind's fetch.sh with a copy that is already there, at the pinned commit but with a shorter list of files (as after an
# earlier release, whose lock line named fewer): the new files must come, a file no longer named must go, and a second run must change nothing.
# Before tools-v1.21.38 the scripts of crypto, crc and pools left such a copy as it was, and the build failed with a missing file (2026-12-23).
# A library of our own in a temporary directory; no network, no build.
set -u
T=$(cd "$(dirname "$0")/../../.." && pwd); W=$(mktemp -d "${TMPDIR:-/tmp}/fp.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
G=(git -C "$W/up" -c user.name=t -c user.email=t@t -c core.hooksPath=/dev/null)
git init -q "$W/up"; mkdir "$W/up/src"; for f in a b c d; do echo "$f" > "$W/up/src/$f.c"; done; "${G[@]}" add -A; "${G[@]}" commit -qm lib; C=$("${G[@]}" rev-parse HEAD)
"${G[@]}" config uploadpack.allowFilter true; "${G[@]}" config uploadpack.allowAnySHA1InWant true
for k in crc crypto pools protobuf timers; do
    d=$W/$k; mkdir -p "$d/kinds/$k" "$d/libs"; cp "$T/kinds/$k/fetch.sh" "$d/kinds/$k/"
    run() { printf 'lib file://%s %s %s\n' "$W/up" "$C" "$1" > "$d/kinds/$k/libs.lock"; (cd "$d/kinds/$k" && GIT_ALLOW_PROTOCOL=file LIBS=$d/libs bash fetch.sh) > "$d/out" 2>&1; }
    have() { (cd "$d/libs/lib/src" 2>/dev/null && ls | tr '\n' ' '); }
    run "/src/a.c /src/b.c" || { bad "$k: the first fetch ($(tail -n 1 "$d/out"))"; continue; }; [ "$(have)" = "a.c b.c " ] || { bad "$k: the first fetch gives '$(have)'"; continue; }
    run "/src/b.c /src/c.c" && [ "$(have)" = "b.c c.c " ] && ok "$k: the same commit, another list: the files follow it" || bad "$k: a copy with an older list stays '$(have)' ($(tail -n 1 "$d/out"))"
    run "/src/a.c" || true; "${G[@]}" config uploadpack.allowFilter false; export GIT_NO_LAZY_FETCH=1; run "/src/a.c /src/d.c" && [ "$(have)" = "a.c d.c " ] && ok "$k: the same from a mirror, where no file may come later by itself" || bad "$k: with GIT_NO_LAZY_FETCH: '$(have)' ($(tail -n 1 "$d/out"))"; unset GIT_NO_LAZY_FETCH; "${G[@]}" config uploadpack.allowFilter true
    run "/src/b.c /src/c.c"; run "/src/b.c /src/c.c" && [ "$(have)" = "b.c c.c " ] && [ -z "$(git -C "$d/libs/lib" status --porcelain)" ] && ok "$k: again: nothing changes" || bad "$k: again: '$(have)'"
done
exit $fail
