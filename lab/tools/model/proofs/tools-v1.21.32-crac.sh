#!/bin/bash
# proof (tools-v1.21.32; first tools-v1.21.30-crac.sh): a past first measurement replayed through update.sh add. CRaC (pstolarz/CRaC 2883217a, measured
# by hand on six boards, tools-v1.21.13): in a mirror clone that cannot push, lib/crac without its records, copies and
# results (as tools-v1.21.26-chain-bases.sh made it: a first measurement's state); add's stages pin to compare for real
# (host only; the library's URL served by the library mirror); the boards stage replaced by the saved real runs'
# records-stage output (~/vl-scratch/update/replay/out-crac; the shared sizes records of s1/p3, as the v1.21.26 chain);
# then add --from place --to writers. The results and use files against lib/crac's: the fields that differ, by file.
set -u
B=$HOME/vl-scratch/proof32/crac; SRC=$HOME/vl-dev/newmodel; RP=$HOME/vl-scratch/update/replay; S1=$HOME/vl-scratch/update/s1
source <(git -C "$SRC" show refs/heads/lab:lab/model/host-env.sh)
# (no lock here: update.sh add takes the host lock for its host stage itself)
[ -e "$B" ] && { echo "$B exists"; exit 2; }
mkdir -p "$B/tools"; R=$B/repo.git
git -C "$SRC" archive "${VL_TOOLS:-refs/heads/tools}" | tar -x -C "$B/tools"
git clone -q --mirror --local "$SRC" "$R"
git -C "$R" remote set-url --push origin /dev/null/no-push; git -C "$R" config remote.origin.mirror false
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
git -C "$R" config user.name verified-libs; git -C "$R" config user.email contact@verified-libs.org
L=crac U=libs/crac/crc/crac BS=$B/base
git -C "$R" worktree add -q --detach "$BS" refs/heads/lib/crac
( cd "$BS" && git rm -q -r "$U/files/records" && for c in "$U"/configs/*; do
      [ -d "$c/records" ] && git rm -q -r "$c/records"; ls "$c"/results/*.json >/dev/null 2>&1 && git rm -q "$c"/results/*.json; done
  git -c core.hooksPath=/dev/null commit -q -m "scratch base: crac without its records, copies and results (a first measurement)" )
git -C "$R" update-ref refs/heads/lib/crac "$(git -C "$BS" rev-parse HEAD)"; git -C "$R" worktree remove --force "$BS"
echo "base: lib/crac $(git -C "$R" rev-parse --short refs/heads/lib/crac): $(git -C "$R" ls-tree -r --name-only refs/heads/lib/crac -- libs/crac | grep -cE '/(records|results)/') record or result files"
MIR=$(ls -d "$VL_LIB_MIRROR"/*-CRaC.git | head -n 1)
PIN=2883217a993904140ec7a991ab601bab34b4a5a7
A=(env VL_REPO="$R" VL_UPDATE_DIR="$B/u" GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="url.file://$MIR.insteadOf" GIT_CONFIG_VALUE_0=https://github.com/pstolarz/CRaC.git
   bash "$B/tools/lab/tools/model/update.sh" add crac "$PIN")
"${A[@]}" --to compare > "$B/add1.out" 2>&1; echo "add --to compare: exit $? ($(tail -n 1 "$B/add1.out"))"
W=$B/u/crac
cat "$W/host/crc-first.txt" 2>/dev/null | awk '{print $3}' | sort | uniq -c | paste -sd' ' | sed 's/^/first (per board): /'
cat "$W/host/crc-others.txt" "$W/host/crc-slots.txt" 2>/dev/null | head -n 3
# the boards stage: the saved real runs' records-stage output, as the v1.21.26 chain laid it
for p in nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20; do
    O=$W/boards/${p%:*}/records-crc; mkdir -p "$O"; cp -a "$RP/out-crac/${p%:*}/records" "$O/"; rm -rf "$O/records/timers/sizes"
done
mkdir -p "$W/kind-crc-shared/records/crc-sizes"; cp -a "$S1/p3/crc/." "$W/kind-crc-shared/records/crc-sizes/"
touch "$W/boards.done"
"${A[@]}" --from place --to writers > "$B/add2.out" 2>&1; echo "add --from place --to writers: exit $? ($(tail -n 1 "$B/add2.out"))"
python3 -I - "$SRC" "$R" <<'PY'
import collections, json, subprocess, sys
N, E = sys.argv[1:]
def ls(repo, ref):
    return set(subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", ref, "--", "libs/crac"], capture_output=True, text=True, check=True).stdout.split())
def show(repo, ref, p):
    return subprocess.run(["git", "-C", repo, "show", f"{ref}:{p}"], capture_output=True, check=True).stdout
pick = lambda s: {p for p in s if "/results/" in p or p.endswith("/use.json")}
a, b = pick(ls(N, "refs/heads/lib/crac")), pick(ls(E, "refs/work/update/crac"))
print(f"crac: lib/crac {len(a)} result and use files, add {len(b)}; only in lib/crac: {sorted(a - b)[:4]}; only in add: {sorted(b - a)[:4]}")
diffs, ex = collections.Counter(), {}
for p in sorted(a & b):
    x, y = show(N, "refs/heads/lib/crac", p), show(E, "refs/work/update/crac", p)
    if x == y:
        diffs["byte-equal"] += 1; continue
    o, n = json.loads(x), json.loads(y)
    k = tuple(sorted(f for f in set(o) | set(n) if o.get(f) != n.get(f)))
    diffs[(o.get("test", "use"),) + k] += 1
    ex.setdefault((o.get("test", "use"),) + k, (p, {f: (o.get(f), n.get(f)) for f in k if f != "source"}))
for k, v in sorted(diffs.items(), key=str):
    print(f"  {v:4d}  {k}")
for k, (p, d) in sorted(ex.items(), key=str):
    print(f"  e.g. {p}: {json.dumps(d)[:300]}")
PY
