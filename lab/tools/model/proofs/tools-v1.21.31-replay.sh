#!/bin/bash
# proof (tools-v1.21.31, b and a): a shown ring buffer replayed as a new one through update.sh add. In a mirror clone that
# cannot push, lib/LIB without any record, copy or result (STRIP: whole units removed too, a scratch base of the ring
# buffer alone); the tools tip with the new rb-plan.py and update.sh laid over it, and update-board.sh and kind-boards.sh
# replaced by stubs that touch no board. add's stages pin to compare for real (host only; the library's URL served by
# the library mirror); the boards stage for real with --max-writes 0 (the planner's add plan, the bench carry, the write
# budget, which refuses: no board starts); overnight.sh's DRY_LIST order per board and ISR group in the measuring tree
# (HOME a scratch directory: nothing in ~/lab-runs), its runs per mode and code location against the stored newest-form
# records (a); then the stored real records laid as the boards' output (ISR: per board the newest stored campaign per code
# location; bench: the newest stored record per board and adapter), and add --from place --to writers. The results and
# use files against lib/LIB's: the fields that differ, by file.
set -u
L=$1 NAME=$2 STRIP=${3:-}
B=$HOME/vl-scratch/proof31/$L; SRC=$HOME/vl-dev/newmodel; TW=$HOME/vl-scratch/update/toolswt-a
source <(git -C "$SRC" show refs/heads/lab:lab/model/host-env.sh)
[ -e "$B" ] && { echo "$B exists"; exit 2; }
mkdir -p "$B/tools" "$B/home" "$B/stored"; R=$B/repo.git
git -C "$SRC" archive refs/heads/tools | tar -x -C "$B/tools"
cp "$TW/lab/tools/model/rb-plan.py" "$TW/lab/tools/model/update.sh" "$B/tools/lab/tools/model/"
for s in update-board.sh kind-boards.sh; do printf '#!/bin/bash\necho "proof stub: %s touches no board" >&2\nexit 2\n' "$s" > "$B/tools/lab/tools/model/$s"; done
git -C "$SRC" archive "refs/heads/lib/$L" "libs/$L" | tar -x -C "$B/stored"
git clone -q --mirror --local "$SRC" "$R"
git -C "$R" remote set-url --push origin /dev/null/no-push; git -C "$R" config remote.origin.mirror false
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
git -C "$R" config user.name verified-libs; git -C "$R" config user.email contact@verified-libs.org
BS=$B/base
git -C "$R" worktree add -q --detach "$BS" "refs/heads/lib/$L"
( cd "$BS" && for u in $STRIP; do git rm -q -r "libs/$L/$u"; done
  for d in $(git ls-files "libs/$L" | grep -E '^libs/[^/]+/[^/]+/[^/]+/(configs/[^/]+/(records|results)/|files/records/|files/verify/wrap/results/)' | sed -E 's#^(libs/[^/]+/[^/]+/[^/]+/(configs/[^/]+/(records|results)|files/records|files/verify/wrap/results))/.*#\1#' | sort -u); do
      git rm -q -r "$d"; done
  git -c core.hooksPath=/dev/null commit -q -m "scratch base: $L without its records, copies and results${STRIP:+ and without $STRIP} (a first measurement)" )
git -C "$R" update-ref "refs/heads/lib/$L" "$(git -C "$BS" rev-parse HEAD)"; git -C "$R" worktree remove --force "$BS"
echo "base: lib/$L $(git -C "$R" rev-parse --short "refs/heads/lib/$L"): $(git -C "$R" ls-tree -r --name-only "refs/heads/lib/$L" -- "libs/$L" | grep -cE '/(records|results)/') record or result files"
LK=$(git -C "$R" ls-tree -r --name-only "refs/heads/lib/$L" -- "libs/$L" | grep 'frag/firmware/nrf5340-rb-bench/libs.lock$' | head -n 1)
read -r URL PIN < <(git -C "$R" show "refs/heads/lib/$L:$LK" | awk -F'\t' -v n="$NAME" '{split($2,f," "); if (f[1]==n) print f[2], f[3]}')
RN=$(basename "$URL" .git); MIR=$(ls -d "$VL_LIB_MIRROR"/*-"$RN".git | head -n 1)
echo "lock: $NAME $URL $PIN (mirror $(basename "$MIR"))"
A=(env VL_REPO="$R" VL_UPDATE_DIR="$B/u" VL_ROLL_DIR="$B/rolls" GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="url.file://$MIR.insteadOf" GIT_CONFIG_VALUE_0="$URL"
   bash "$B/tools/lab/tools/model/update.sh" add "$L" "$PIN" --name "$NAME")
"${A[@]}" --to compare > "$B/add1.out" 2>&1; echo "add --to compare: exit $? ($(tail -n 1 "$B/add1.out"))"
W=$B/u/$L
"${A[@]}" --from boards --to boards --max-writes 0 > "$B/add2.out" 2>&1; echo "add --from boards --max-writes 0: exit $? ($(tail -n 1 "$B/add2.out"))"
echo "== the plan"; cut -f1,3- "$W/boards.plan"
echo "== the budget"; cat "$W/writes.txt"
echo "== the bench carry"; cut -d: -f2- "$W/host/bench-carried.txt" | sort | uniq -c
# (a) the DRY_LIST order per board and group, as update-board.sh makes it, against the stored newest-form records
T=$W/host/m/tree; [ -f "$T/lab/boards.conf" ] || { echo "(the measuring tree has no lab/boards.conf: the lab branch's laid there for the dry lists)"; mkdir -p "$T/lab"; git -C "$SRC" show refs/heads/lab:lab/boards.conf > "$T/lab/boards.conf"; }
DRY=$B/dry; mkdir -p "$DRY"
while IFS=$'\t' read -r LB FB BADS CFGS CODES _ _; do
    [ -n "$CFGS" ] || continue
    for g in ${CFGS//;/ }; do GC=${g%@*}; GCODES=${g#*@}; GCODES=${GCODES//+/ }
        ex=(); [ "$FB" = rp2350 ] && ex=(GROUP_PASSES=1 NO_CACHE_OFF=1)
        run() { ( cd "$T/firmware/nrf5340-rb-stress" && timeout 300 env HOME="$B/home" BOARD="$LB" CONFIGS="$GC" CODES="$GCODES" DRY_LIST=1 OUTDIR_TAG="$1" "${@:2}" bash overnight.sh 16 ) > /dev/null 2>&1
                 ls -d "$B/home/lab-runs/overnight-"*"-$1" 2>/dev/null | sort | tail -n 1; }
        dl=$(run "$LB-$GC-dry" "${ex[@]}")
        if [ ! -s "$dl/order.tsv" ] && grep -q 'GROUP_PASSES=1 needs ROTATION_SMP=1' "$dl/campaign.log" 2>/dev/null; then dl=$(run "$LB-$GC-dry1" NO_CACHE_OFF=1); fi
        cp "$dl/order.tsv" "$DRY/$LB-$GC.tsv" 2>/dev/null || echo "$LB $GC: no order ($dl)"
    done
done < "$W/boards.plan"
python3 -I - "$B/stored" "$L" "$DRY" <<'PY'
import collections, glob, json, os, re, sys
st, lib, dry = sys.argv[1:]
LAB = {"nRF5340 DK": "nrf5340dk", "NUCLEO-G0B1RE": "nucleo-g0b1re", "NUCLEO-G474RE": "nucleo-g474re",
       "NUCLEO-H723ZG": "nucleo-h723zg", "SAM D20 Xplained Pro": "sam-d20-xpro", "Raspberry Pi Pico 2 H": "pico2"}
print("== (a) DRY_LIST against the stored newest-form records (per board: total; mode@code:runs)")
for f in sorted(glob.glob(os.path.join(dry, "*.tsv"))):
    lb, cid = None, None
    for b in LAB.values():
        if os.path.basename(f).startswith(b + "-"): lb, cid = b, os.path.basename(f)[len(b) + 1:-4]
    d = collections.Counter((l.split("\t")[2], l.split("\t")[3].strip()) for l in open(f) if l.strip())
    camp = {}
    for r in glob.glob(os.path.join(st, "libs", lib, "rb", "*", "configs", cid, "records", "overnight-*", "*-stress-*.json")):
        j = json.load(open(r))
        if LAB.get(j.get("board")) != lb: continue
        m = re.match(r".*-rb-stress-(.*)-\d{8}T\d{6}Z\.json$", os.path.basename(r)).group(1)
        camp.setdefault(j.get("code_location"), {}).setdefault(os.path.basename(os.path.dirname(r)), collections.Counter())[(m, j.get("code_location"))] += 1
    s = collections.Counter()
    for c, ds in camp.items(): s += ds[sorted(ds)[-1]]
    fmt = lambda x: " ".join(f"{m}@{c}:{n}" for (m, c), n in sorted(x.items()))
    print(f"{lb} {cid}: dry {sum(d.values())}, stored {sum(s.values())}: {'SAME' if d == s else 'DIFF'}")
    if d != s: print(f"   dry    {fmt(d)}\n   stored {fmt(s)}")
    else: print(f"   {fmt(d)}")
PY
# the boards' output: the stored real records, as update-board.sh and onerecords.py leave them
python3 -I - "$B/stored" "$L" "$W" <<'PY'
import glob, json, os, re, shutil, sys
st, lib, w = sys.argv[1:]
LAB = {"nRF5340 DK": "nrf5340dk", "NUCLEO-G0B1RE": "nucleo-g0b1re", "NUCLEO-G474RE": "nucleo-g474re",
       "NUCLEO-H723ZG": "nucleo-h723zg", "SAM D20 Xplained Pro": "sam-d20-xpro", "Raspberry Pi Pico 2 H": "pico2"}
n = {"isr": 0, "bench": 0}
for l in open(os.path.join(w, "boards.plan")):
    lb, fb, bads, cfgs = l.rstrip("\n").split("\t")[:4]
    for g in filter(None, cfgs.split(";")):
        cid = g.split("@")[0]
        camp = {}
        for r in glob.glob(os.path.join(st, "libs", lib, "rb", "*", "configs", cid, "records", "overnight-*", "*-stress-*.json")):
            j = json.load(open(r))
            if LAB.get(j.get("board")) == lb: camp.setdefault(j.get("code_location"), set()).add(os.path.dirname(r))
        for c, ds in camp.items():
            d = sorted(ds)[-1]; rel = os.path.relpath(d, st)
            dst = os.path.join(w, "boards", lb, "isr", cid + "-real", "lib_" + lib, rel)
            if not os.path.isdir(dst): shutil.copytree(d, dst); n["isr"] += 1
    for ad in filter(None, bads.split(",")):
        c = []
        for f in glob.glob(os.path.join(st, "libs", lib, "rb", "*", "configs", "*", "records", "bench-v2-*", fb + ".json")):
            if json.load(open(f)).get("adapter") == ad: c.append((os.path.basename(os.path.dirname(f)), f))
        c += [("bench-v2-0000", f) for f in glob.glob(os.path.join(st, "libs", lib, "rb", "*", "files", "records", "bench-v2", fb, ad + ".json"))]
        if not c: print(f"{lb} {ad}: no stored bench record"); continue
        os.makedirs(os.path.join(w, "boards", lb, "rb-records", fb), exist_ok=True)
        shutil.copy(sorted(c)[-1][1], os.path.join(w, "boards", lb, "rb-records", fb, ad + ".json")); n["bench"] += 1
print(f"laid as the boards' output: {n['isr']} stored ISR campaign directories, {n['bench']} stored bench records")
PY
touch "$W/boards.done"
"${A[@]}" --from place --to writers > "$B/add3.out" 2>&1; echo "add --from place --to writers: exit $? ($(tail -n 1 "$B/add3.out"))"
python3 -I - "$SRC" "$R" "$L" <<'PY'
import collections, json, subprocess, sys
N, E, L = sys.argv[1:]
def ls(repo, ref):
    return set(subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", ref, "--", f"libs/{L}/rb"], capture_output=True, text=True, check=True).stdout.split())
def show(repo, ref, p):
    return subprocess.run(["git", "-C", repo, "show", f"{ref}:{p}"], capture_output=True, check=True).stdout
pick = lambda s: {p for p in s if "/results/" in p or p.endswith("/use.json")}
a, b = pick(ls(N, f"refs/heads/lib/{L}")), pick(ls(E, f"refs/work/update/{L}"))
print(f"== {L}: lib/{L} {len(a)} result and use files, add {len(b)}")
for t, s in (("only in lib/" + L, sorted(a - b)), ("only in add", sorted(b - a))):
    print(f"  {t}: {len(s)}"); [print("    " + p.split('/configs/')[-1]) for p in s]
diffs, ex = collections.Counter(), {}
for p in sorted(a & b):
    x, y = show(N, f"refs/heads/lib/{L}", p), show(E, f"refs/work/update/{L}", p)
    if x == y: diffs[("byte-equal",)] += 1; continue
    o, n = json.loads(x), json.loads(y)
    k = tuple(sorted(f for f in set(o) | set(n) if o.get(f) != n.get(f)))
    key = (o.get("test", "use"),) + k; diffs[key] += 1
    ex.setdefault(key, (p, {f: (o.get(f), n.get(f)) for f in k if f != "source"}))
for k, v in sorted(diffs.items(), key=str): print(f"  {v:4d}  {k}")
for k, (p, d) in sorted(ex.items(), key=str): print(f"  e.g. {p.split('/configs/')[-1]}: {json.dumps(d)[:400]}")
PY
