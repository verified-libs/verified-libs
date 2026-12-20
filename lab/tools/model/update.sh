#!/bin/bash
# update.sh: a library's update, hold and show, as one driver (tools-v1.21; the reviewer's design of 2026-12-15).
#
#   update.sh update LIB PIN --version V [--old-version V] [--name LOCKNAME] [--from STAGE] [--to STAGE] [--boards B,B...] [--only B,B...] [--skip-isr B:GROUP,...] [--bench-all] [--max-writes N]
#       from "pin P" to "branch rolled and pushed". LIB is the branch name after lib/; PIN a commit of the library's
#       repository; LOCKNAME the libs.lock name to move (default: the branch's lock line whose name is LIB, else its
#       only line). Stages, in order, each with a done-marker in the work directory (a rerun continues after the last
#       one done; --from STAGE starts there again):
#         pin       a work ref refs/work/update/LIB from lib/LIB (never a branch under refs/heads: the release's
#                   history step counts a local head as a held branch; its worktree on a detached HEAD, the ref moved to
#                   the worktree's commit at every stage's end and at every start) with the lock lines at PIN (the library
#                   mirror fetches PIN) and every hand text naming the old pin moved to it (repin_texts.py: the quotes'
#                   commit, the version text V);
#         read      what a reader would check by hand: every quote of the library's own text in its use-read.tsv and
#                   configs.tsv rows still at the same place with the same words at PIN (stop d), and no public symbol
#                   or documented mode new at PIN that no configuration covers (stop e);
#         host      a release-style tree of every pushable library's tip with refs/work/update/LIB for lib/LIB (release.sh
#                   TREE_ONLY), committed as the measuring commit refs/measure/<date>-LIB-<pin8>-a<n>; there: the library's
#                   bench images build (stop a), its wrap unit in the three flavours, its contract rows, its size
#                   records; its GenMC lines in a tree of the tools and the library alone (release.sh's regenerate
#                   step may fail there: it needs every library's data; the tree is used as joined); per kind with a
#                   descriptor (kinds/<kind>/update.tsv): its images on every board, carried when byte-identical to the
#                   stored records; where they differ, the kind's slot program (only the library's slot lines may
#                   change; changed ones are committed and the stage runs again) and every other library's image in
#                   the bundles must carry (kinds.py: carry, slots, others);
#         compare   every host verdict against the result it replaces (wrap rows, GenMC checks, contract rows): the
#                   same verdict, or stop b (a changed count is no stop: it is the new pin's);
#         boards    the records it replaces, at the same code locations (decision rule 3): for each board, the bench
#                   v2 record's board and the stress campaigns' code locations; one worktree and build directory per
#                   board (rule 8); a shrunk smoke over every entry, then the real run, which must write nothing; the
#                   first fault on any board stops every board (stop c);
#         place     the records into the library's configurations (the campaigns as overnight.sh placed them, the
#                   bench records of onerecords.py, the size records, the wrap results); a kind's records by its
#                   descriptor's place rules (kinds.py place: dated per configuration from tools-v1.21.23, its sizes
#                   records per configuration from tools-v1.21.24) and, for a descriptor that still names "shared",
#                   each configuration's copies of its shared records (kind_copies.py);
#         writers   write_configs.py over the measuring tree with the stage's contract and GenMC logs; the library's
#                   own result and use files only (same_as_tree.py for every other library);
#         roll      lib/LIB fast-forwarded to refs/work/update/LIB, roll.sh onto the newest tools tag, pushed by name;
#                   the worktree and the work ref removed.
#       It stops only at these five, printed as "STOP (x): ..." with what it found, exit 3:
#         (a) the adapter or a harness no longer builds at PIN;
#         (b) a host verdict differs from the result it replaces;
#         (c) a board fault (a run with errors, a control not caught, a write in a real run, a build in a real run);
#         (d) a line of the library's text that a configuration quotes is not at its place with its words at PIN;
#         (e) a public symbol or a documented mode new at PIN that no configuration covers;
#         (f) the kinds with a descriptor (kinds/<kind>/update.tsv, lab/tools/model/kinds.py; tools-v1.21.21): a
#             configuration with no stored record; a re-slot or a rebuild that would move another library's slot lines
#             or image (named); a dated record that is there with other bytes (tools-v1.21.23). Their boards stage: lab/tools/model/kind-boards.sh (tools-v1.21.22), after the plan
#             (kinds-plan.txt) against the cap; a fault there is (c).
#       A choice made, update.sh update LIB PIN --from <the stage> goes on. Any other failure is a tool's: exit 2.
#
#   update.sh hold LIB --until YYYY-MM-DD --pointer PATH [--word WORD...]
#       the library held (LAYOUT.md; RUNBOOK 4.2): its units held in units/status.tsv (until, pointer), its branch out
#       of lab/model/pushable.txt, its words into lab/held/held-tokens.tsv; one lab commit, pushed by name. Nothing
#       else changes: no other branch, no record. The next release leaves it out (release.sh refuses an unpushable
#       branch); the site's held lists follow from units/status.tsv at that release (lab/tools/units.py write).
#
#   update.sh show LIB
#       the hold undone (RUNBOOK 4.3): the branch must have a passed check at its tip (release.sh's releasable), and
#       every findings entry its configurations name must be on the branch; its units shown, its branch back in
#       pushable.txt, its words out of held-tokens.tsv; one lab commit, pushed by name.
#
#   update.sh status LIB      the stages done, and the last stop.
#   update.sh abandon LIB     the update given up: its worktrees, its work ref and its work directory removed (lib/LIB,
#                             the measuring refs and the remote untouched). A stopped update is resumed by running
#                             update.sh update again: the stage markers decide where it goes on.
#
# Host: the lab branch's lab/model/host-env.sh (paths, the host lock, the capped hostjob), as tag.sh. Boards: the lab
# board runner of firmware/nrf5340-rb-stress (overnight.sh) and firmware/nrf5340-rb-bench (run-one.py).
set -u
export LC_ALL=C
PROJ=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
HERE=$(cd "$(dirname "$0")" && pwd)
die() { echo "update: $*" >&2; exit 2; }
bsel() { [ -z "$BOARDS" ] || case ",$BOARDS," in *",$1,"*) true ;; *) false ;; esac; }   # chosen by --boards
bdone() { [ "$(cat "$W/boards/$1/done" 2>/dev/null)" = "${MC:-}" ] && [ -n "${MC:-}" ]; }        # finished clean at this measuring commit
stop() { local k=$1; shift; echo "STOP ($k): $*" | tee -a "$W/stops.log"; exit 3; }
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/update.log"; }
[ $# -ge 2 ] || { sed -n '2,52p' "$0" >&2; exit 2; }
ARGS=("$@")   # as given: the host stage runs itself again after a slots commit (without --from and --to)
cmd=$1 LIB=$2; shift 2
REPO=${VL_REPO:-$HOME/vl-dev/newmodel}
BR=lib/$LIB
git -C "$REPO" rev-parse -q --verify "refs/heads/$BR" >/dev/null || die "no branch $BR"
if env_text=$(git -C "$REPO" show refs/heads/lab:lab/model/host-env.sh 2>/dev/null); then eval "$env_text"; fi
W=${VL_UPDATE_DIR:-$HOME/vl-scratch/update}/$LIB; mkdir -p "$W"
labcommit() {   # MESSAGE: commit lab's changed files from the lab worktree $LW, push by name
    git -C "$LW" add -A lab units 2>/dev/null
    git -C "$LW" "${PROJ[@]}" commit -q -m "$1" || die "lab commit failed"
    local n; n=$(git -C "$LW" rev-parse HEAD)
    git -C "$REPO" update-ref refs/heads/lab "$n" "$LAB0" || die "lab moved under the change; nothing pushed"
    git -C "$REPO" push -q private refs/heads/lab:refs/heads/lab || die "push of lab refused"
}
labtree() {     # a lab worktree at the lab tip, $LW
    LW=$W/lab; LAB0=$(git -C "$REPO" rev-parse refs/heads/lab)
    [ -d "$LW" ] || git -C "$REPO" worktree add -q --detach "$LW" refs/heads/lab || die "lab worktree"
    git -C "$LW" checkout -q --detach "$LAB0" || die "lab worktree checkout"
}

case $cmd in
abandon)
    # the update given up (RUNBOOK 4.1): its worktrees (W/wt, W/m-*, W/lab), its work ref refs/work/update/LIB (deleted
    # at its value), then W; lib/LIB, the measuring refs and the private remote stay. Refused while a process works in W.
    for p in /proc/[0-9]*; do
        c=$(readlink "$p/cwd" 2>/dev/null); case "$c" in "$W"|"$W"/*) die "a process works in $W (pid ${p#/proc/}): nothing removed" ;; esac
    done
    for d in "$W"/wt "$W"/m-* "$W"/lab; do [ -d "$d" ] && { git -C "$REPO" worktree remove --force "$d" || die "worktree remove $d"; echo "worktree removed: $d"; }; done
    if u=$(git -C "$REPO" rev-parse -q --verify "refs/work/update/$LIB"); then
        git -C "$REPO" update-ref -d "refs/work/update/$LIB" "$u" || die "update-ref -d refs/work/update/$LIB"
        echo "work ref removed: refs/work/update/$LIB (was ${u:0:12})"
    fi
    rm -rf -- "$W" && echo "removed: $W"
    exit 0 ;;
status)
    ls "$W"/*.done 2>/dev/null | sed 's#.*/##; s#\.done$##' | tr '\n' ' '; echo
    [ -f "$W/writes.txt" ] && cat "$W/writes.txt"
    for b in "$W"/boards/*/log/run.log; do [ -f "$b" ] && tail -n 1 "$b"; done
    [ -f "$W/stops.log" ] && tail -n 1 "$W/stops.log"; exit 0 ;;

hold|show)
    until= pointer= words=()
    while [ $# -gt 0 ]; do case $1 in
        --until) until=$2; shift 2 ;; --pointer) pointer=$2; shift 2 ;;
        --word) words+=("$2"); shift 2 ;; *) die "unknown argument $1" ;; esac; done
    labtree
    # the branch's units, as units/status.tsv names them: <kind>/<unit> of libs/<lib>/<kind>/<unit>/
    UNITS=$(git -C "$REPO" ls-tree -r --name-only "refs/heads/$BR" -- "libs/$LIB" | awk -F/ 'NF > 4 && $3 != "common" {print $3"/"$4}' | sort -u | tr '\n' ' ')
    [ -n "$UNITS" ] || die "$BR has no units"
    if [ "$cmd" = hold ]; then
        [ -n "$until" ] && [ -n "$pointer" ] || die "hold needs --until and --pointer"
        # a branch that was pushable (in a release, or about to be): "held, was shown", so that only the finding's words
        # (--word) are held, never the names already public (history.py, the output lock); a unit held before it was
        # ever shown stays "held" (the reviewer, 2026-12-16)
        hs=held; grep -qx "$BR" "$LW/lab/model/pushable.txt" && hs="held, was shown"
        python3 -I - "$LW/units/status.tsv" "$UNITS" "$hs" "$until" "$pointer" <<'PY' || die "units/status.tsv"
import sys
p, units, status, until, pointer = sys.argv[1:]; units = units.split()
rows = open(p).read().split("\n"); n = 0
cols = ["unit", "kind", "repo", "configs", "status", "until", "pointer", "held", "embargo", "note"]
for i, r in enumerate(rows):
    f = r.split("\t")
    if r.startswith("#") or len(f) < 7: continue
    if f[0] in units:
        f[4], f[5], f[6] = status, until, pointer; rows[i] = "\t".join(f); n += 1
if n != len(units): sys.exit(f"units/status.tsv: {n} of the units {units} found")
open(p, "w").write("\n".join(rows)); print(f"units/status.tsv: {n} units held")
PY
        grep -vx "$BR" "$LW/lab/model/pushable.txt" > "$W/pushable.new" && mv "$W/pushable.new" "$LW/lab/model/pushable.txt"
        for w in "${words[@]}"; do printf '%s\t%s\n' "$w" "$LIB" >> "$LW/lab/held/held-tokens.tsv"; done
        labcommit "lab: $LIB held until $until ($pointer): its units $hs, its branch out of the pushable list, its words held (update.sh hold)"
        echo "held: $LIB; the next release leaves it out" ;
    else
        # a passed check at the tip, and every findings entry its configurations name on the branch
        led=$(git -C "$REPO" log --first-parent --format='%H%x09%s' "refs/heads/$BR" | awk -F'\t' '/: ledger: (each record rebuilds identical at|no new line; the check passed at)/ {print $1; exit}')
        [ -n "$led" ] || die "$BR has no passed check; roll it first (update.sh update ... --from roll)"
        for c in $(git -C "$REPO" rev-list --first-parent "$led..refs/heads/$BR"); do
            git -C "$REPO" diff-tree --no-commit-id --name-only -r "$c^1" "$c" | grep -qvE '^libs/[^/]+/[^/]+/[^/]+/(page/|configs/|use-read\.tsv$|unit\.tsv$)' \
                && die "$BR: a commit after its last passed check changes more than page files ($c); roll it first"
        done
        for f in $(git -C "$REPO" ls-tree -r --name-only "refs/heads/$BR" -- libs | grep '/configs/.*/use.json$'); do
            for id in $(git -C "$REPO" show "refs/heads/$BR:$f" | python3 -I -c "import json,sys; print(' '.join(json.load(sys.stdin).get('findings') or []))"); do
                git -C "$REPO" ls-tree -r --name-only "refs/heads/$BR" -- libs | grep -q "files/verify/findings/$id/README.md$" \
                    || die "$BR: finding $id named by $f has no entry on the branch"
            done
        done
        python3 -I - "$LW/units/status.tsv" "$UNITS" <<'PY' || die "units/status.tsv"
import sys
p, units = sys.argv[1:]; units = units.split()
rows = open(p).read().split("\n"); n = 0
for i, r in enumerate(rows):
    f = r.split("\t")
    if r.startswith("#") or len(f) < 7: continue
    if f[0] in units:
        f[4], f[5], f[6] = "shown", "-", "-"; rows[i] = "\t".join(f); n += 1
if n != len(units): sys.exit(f"units/status.tsv: {n} of the units {units} found")
open(p, "w").write("\n".join(rows)); print(f"units/status.tsv: {n} units shown")
PY
        grep -qx "$BR" "$LW/lab/model/pushable.txt" || echo "$BR" >> "$LW/lab/model/pushable.txt"
        awk -F'\t' -v l="$LIB" '$2 != l' "$LW/lab/held/held-tokens.tsv" > "$W/tokens.new" && mv "$W/tokens.new" "$LW/lab/held/held-tokens.tsv"
        labcommit "lab: $LIB shown again: its units shown, its branch back in the pushable list, its words no longer held (update.sh show)"
        echo "shown: $LIB; the next release takes it at its tip ($(git -C "$REPO" rev-parse --short "refs/heads/$BR"))"
    fi
    exit 0 ;;

update) ;;
*) die "unknown command $cmd" ;;
esac

# ---------------------------------------------------------------- update
[ $# -ge 1 ] || die "update LIB PIN"
PIN=$1; shift; NAME=$LIB; FROM=; TO=; BOARDS=; ONLY=; SKIPISR=; BENCHALL=; MAXW=20; VERSION=; OLDVERSION=
while [ $# -gt 0 ]; do case $1 in
    --name) NAME=$2; shift 2 ;; --from) FROM=$2; shift 2 ;; --to) TO=$2; shift 2 ;; --boards) BOARDS=$2; shift 2 ;; --only) ONLY=$2; shift 2 ;; --skip-isr) SKIPISR=$2; shift 2 ;; --bench-all) BENCHALL=1; shift ;; --max-writes) MAXW=$2; shift 2 ;;
    --version) VERSION=$2; shift 2 ;; --old-version) OLDVERSION=$2; shift 2 ;;
    *) die "unknown argument $1" ;; esac; done
STAGES=(pin read host compare boards place writers roll)
[ -z "$FROM" ] || { printf '%s\n' "${STAGES[@]}" | grep -qx "$FROM" || die "no stage $FROM"; for s in "${STAGES[@]}"; do [ "$s" = "$FROM" ] && break; done
                    rm -f "$W/$FROM.done"; seen=0; for s in "${STAGES[@]}"; do [ "$s" = "$FROM" ] && seen=1; [ $seen = 1 ] && rm -f "$W/$s.done"; done; }
WT=$W/wt; UB=refs/work/update/$LIB
# the work ref follows its worktree's commit (a stage's commit, or one made by hand in the worktree between runs)
ubsync() { [ -d "$WT" ] || return 0; local h o; o=$(git -C "$REPO" rev-parse -q --verify "$UB") || return 0
    h=$(git -C "$WT" rev-parse HEAD) || die "$WT has no commit"; [ "$h" = "$o" ] || git -C "$REPO" update-ref "$UB" "$h" "$o" || die "$UB moved"; }
done_() { ubsync; touch "$W/$1.done"; log "stage $1 done"; [ "$1" != "${TO:-}" ] || { log "stopped after $1 (--to)"; exit 0; }; }
need() { [ -f "$W/$1.done" ] || die "stage $1 not done"; }
. "$W/vars.sh" 2>/dev/null || true
ubsync
savevar() { echo "$1=$(printf %q "$2")" >> "$W/vars.sh"; eval "$1=$(printf %q "$2")"; }
TOOLS_TAG=$(git -C "$REPO" tag -l 'tools-v*' --sort=-v:refname | head -n 1)

# ---- pin
if [ ! -f "$W/pin.done" ]; then
    : > "$W/vars.sh"
    # a work ref at lib/LIB's commit with its worktree clean or gone (a pin stage that stopped before its commit, or an
    # update finished by hand and fast-forwarded into lib/LIB): both go and the stage starts again; a work ref with
    # commits of its own is an update under way
    if u=$(git -C "$REPO" rev-parse -q --verify "$UB") && [ "$u" = "$(git -C "$REPO" rev-parse "refs/heads/$BR")" ] && \
       { [ ! -d "$WT" ] || [ -z "$(git -C "$WT" status --porcelain 2>/dev/null)" ]; }; then
        log "pin: $UB is at $BR's commit and its worktree clean or gone (an earlier pin stage stopped, or an update finished by hand): both removed"
        [ ! -d "$WT" ] || git -C "$REPO" worktree remove --force "$WT" || die "worktree remove $WT"
        git -C "$REPO" update-ref -d "$UB" "$u" || die "update-ref -d $UB"
    fi
    git -C "$REPO" rev-parse -q --verify "$UB" >/dev/null && die "$UB exists (an update under way: update.sh status $LIB)"
    git -C "$REPO" rev-parse -q --verify "refs/heads/update/$LIB" >/dev/null && die "refs/heads/update/$LIB exists (an update of the old form: move it to $UB, RUNBOOK 4.1)"
    git -C "$REPO" worktree add -q --detach "$WT" "refs/heads/$BR" || die "worktree $WT"
    git -C "$REPO" update-ref "$UB" "$(git -C "$REPO" rev-parse "refs/heads/$BR")" "" || die "update-ref $UB"
    # every lock file of the branch with a line named NAME: a library in several kinds has one per kind (ThreadX:
    # pools and timers), all at one pin, all moved together (the reviewer, 2026-12-17)
    locks=$(cd "$WT" && for f in $(git ls-files 'libs/*/frag/firmware/nrf5340-rb-bench/libs.lock' 'libs/*/frag/kinds/*/libs.lock'); do
        awk -F'\t' -v n="$NAME" '{split($2,f," "); if (f[1]==n) {print FILENAME; exit}}' "$f"; done)
    [ -n "$locks" ] || die "$BR has no libs.lock line named $NAME (--name)"
    lock=$(echo "$locks" | head -n 1)
    old=$(cd "$WT" && for f in $locks; do awk -F'\t' -v n="$NAME" '{split($2,f," "); if (f[1]==n) print f[3]}' "$f"; done | sort -u)
    [ "$(echo "$old" | wc -l)" = 1 ] || die "the lock lines named $NAME are at different pins: $(echo $old)"
    url=$(awk -F'\t' -v n="$NAME" '{split($2,f," "); if (f[1]==n) print f[2]}' "$WT/$lock")
    savevar OLD "$old"; savevar URL "$url"; savevar LOCK "$lock"; savevar PIN "$PIN"
    # the mirror gets the new pin the ordinary way (lib-mirror.py fill's fetch)
    mr=$(ls -d "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}"/*-"$(basename "$url" .git)".git 2>/dev/null | head -n 1)
    [ -n "$mr" ] || die "no mirror repository for $url"
    savevar MR "$mr"
    git -C "$mr" fetch -q --depth 1 "$url" "$PIN" || die "fetch of $PIN from $url"
    full=$(git -C "$mr" rev-parse "$PIN^{commit}") || die "$PIN is no commit of $url"
    git -C "$mr" update-ref "refs/pins/$full" "$full"
    savevar PINFULL "$full"
    if [ "$old" = "$full" ]; then
        savevar SAMEPIN 1; log "the same pin ${full:0:8}: measured again (the bench cells of byte-identical images must come out equal)"
    else
    for lk in $locks; do
    python3 -I - "$WT/$lk" "$NAME" "$old" "$full" <<'PY' || die "the lock line was not changed ($lk)"
import sys
p, n, old, new = sys.argv[1:]
rows = open(p).read().split("\n"); k = 0
for i, r in enumerate(rows):
    key, _, c = r.partition("\t"); f = c.split()
    if len(f) >= 3 and f[0] == n and f[2] == old:
        rows[i] = key + "\t" + c.replace(old, new, 1); k += 1
if k != 1: sys.exit(f"{k} lines of {n} at {old}")
open(p, "w").write("\n".join(rows))
PY
    git -C "$WT" add "$lk" || die "git add $lk"
    done
    # every hand text of the branch that names the old pin names the new one (the reviewer, 2026-12-17: ThreadX's and
    # NuttX's quotes and version stayed at the old pin): the commit in the quotes' locations, the version text
    [ -n "$VERSION" ] || die "the pin moves: --version (the version text of $PIN, as the page shows it) is required"
    python3 -I "$HERE/repin_texts.py" "$WT/libs/$LIB" "$old" "$full" "$VERSION" ${OLDVERSION:+--old-version "$OLDVERSION"} \
        | tee -a "$W/update.log" || die "repin_texts.py"
    git -C "$WT" add -A "libs/$LIB" || die "git add libs/$LIB"
    git -C "$WT" "${PROJ[@]}" commit -q -m "libs/$LIB: pinned at ${full:0:8} (was ${old:0:8}), version $VERSION" || die "commit of the pin"
    fi
    done_ pin
fi
. "$W/vars.sh"
P8=${PINFULL:0:8}

# ---- read: quotes (d) and new symbols or modes (e)
if [ ! -f "$W/read.done" ]; then
    python3 -I - "$WT" "$LIB" "$MR" "$OLD" "$PINFULL" > "$W/read.txt" <<'PY'; rc=$?
import os, re, subprocess, sys
wt, lib, mr, old, new = sys.argv[1:]
def show(rev, path):
    r = subprocess.run(["git", "-C", mr, "show", f"{rev}:{path}"], capture_output=True)
    return r.stdout.decode("utf-8", "replace").split("\n") if r.returncode == 0 else None
quotes = []
for root, _, fs in os.walk(os.path.join(wt, "libs", lib)):
    for f in fs:
        if f in ("use-read.tsv", "configs.tsv") or root.endswith("frag/verify/wrap"):
            p = os.path.join(root, f)
            for n, line in enumerate(open(p, errors="replace"), 1):
                for m in re.finditer(r"([\w./-]+\.(?:md|h|hpp|c|cpp|rs|txt)):(\d+)(?:-(\d+))?", line):
                    quotes.append((os.path.relpath(p, wt), n, m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))))
moved = []
for src, n, path, a, b in sorted(set(quotes)):
    o, w = show(old, path), show(new, path)
    if o is None: continue                       # not a file of this repository (a quote of another source)
    if w is None: moved.append(f"{src}:{n}: {path} is gone at the new pin"); continue
    if o[a - 1:b] != w[a - 1:b]: moved.append(f"{src}:{n}: {path}:{a}-{b} changed at the new pin")
def syms(rev):
    files = subprocess.run(["git", "-C", mr, "ls-tree", "-r", "--name-only", rev], capture_output=True, text=True).stdout.split()
    out = set()
    for f in files:
        if not re.search(r"\.(h|hpp)$", f) or re.search(r"(^|/)(test|tests|example|examples|benchmark)s?/", f): continue
        for l in show(rev, f) or []:
            m = re.match(r"^\s*(?:static\s+)?(?:inline\s+)?(?:[A-Za-z_][\w:<>,* ]*\s+\**)([a-z_][\w]*)\s*\(", l)
            if m and not l.strip().startswith(("#", "//", "*", "return")): out.add(m.group(1))
    return out
newsyms = sorted(syms(new) - syms(old))
for m in moved: print("quote:", m)
for s in newsyms: print("symbol:", s)
sys.exit(3 if moved or newsyms else 0)
PY
    case $rc in
        0) done_ read ;;
        3) grep -q '^quote:' "$W/read.txt" && stop d "$(grep -c '^quote:' "$W/read.txt") quoted lines moved or changed ($W/read.txt): read them and change the quotes, then --from read"
           stop e "$(grep -c '^symbol:' "$W/read.txt") public symbols new at ${P8} ($W/read.txt): a configuration for them, or none, then touch $W/read.done and --from host" ;;
        *) die "the read step failed" ;;
    esac
fi

# ---- host
if [ ! -f "$W/host.done" ]; then
    # the host stage is one heavy job: it holds the host lock (lab/model/host-env.sh's VL_HOST_LOCK) until its end;
    # the boards stage does not (each board's runner is its own)
    if [ -n "${VL_HOST_LOCK:-}" ]; then exec 8>"$VL_HOST_LOCK"; log "host: waiting for the host lock"; flock 8; fi
    H=$W/host; rm -rf "${H:?}"; mkdir -p "$H"
    # the library under its own name at its work ref's commit (TIPS_MAP), so the site's lists see it as they see it now
    git -C "$REPO" show refs/heads/lab:lab/model/pushable.txt > "$H/pushable.txt"
    grep -qx "$BR" "$H/pushable.txt" || echo "$BR" >> "$H/pushable.txt"   # a held library is measured as well
    TREE_ONLY=1 TIPS=1 TIPS_MAP="$BR:$UB" bash "$HERE/release.sh" "$REPO" "$H/m" "$H/pushable.txt" refs/scratch/unused > "$H/tree.log" 2>&1 || die "the measuring tree ($H/tree.log)"
    T=$H/m/tree
    # the measuring commit, so that every result names a commit
    git -C "$T" init -q && git -C "$T" add -A >/dev/null && git -C "$T" "${PROJ[@]}" commit -q -m "measuring tree for $LIB at $P8: $TOOLS_TAG and every pushable library's tip" || die "measuring commit"
    MC=$(git -C "$T" rev-parse HEAD)
    # the measuring ref: <date>-<lib>-<pin8>-a<attempt>, the first attempt number not taken (nothing is overwritten)
    a=1; while git -C "$REPO" rev-parse -q --verify "refs/measure/$(date -u +%F)-$LIB-$P8-a$a" >/dev/null; do a=$((a + 1)); done
    git -C "$REPO" fetch -q "$T" "HEAD:refs/measure/$(date -u +%F)-$LIB-$P8-a$a" || die "measuring ref"
    savevar MC "$MC"; savevar T "$T"
    ME=$(python3 -I "$T/lab/tools/lib-mirror.py" env "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}") || die "lib-mirror env (the mirror lacks a pin: lib-mirror.py fill)"
    eval "$ME"   # an eval of a failed $(...) would pass (2026-12-19: memx missing, the run went on over the network)
    (cd "$T/firmware/nrf5340-rb-bench" && bash fetch-libs.sh > "$H/fetch.log" 2>&1) || die "fetch-libs ($H/fetch.log)"
    # the library's adapters (its configs.txt lines) and configurations
    ADS=$(cat "$WT"/libs/"$LIB"/*/*/frag/firmware/nrf5340-rb-bench/configs.txt 2>/dev/null | cut -f2 | awk '{print $1}' | grep '^adapter' | sort -u | tr '\n' ',' | sed 's/,$//')
    savevar ADS "$ADS"
    J() { if declare -F hostjob >/dev/null; then hostjob "$@"; else local t=$1 l=$2; shift 2; timeout "$t" "$@" > "$l" 2>&1; fi; }
    # the bundle numbers first, in a clean build/: onebundle.py's Board asks make for each board's flash, and make
    # refuses while build/ holds another board's objects (a build below leaves them)
    if [ -n "$ADS" ]; then
        # the bench v2 bundles that hold the library's images, per board (segment / the board's segments per bundle)
        (cd "$T/firmware/nrf5340-rb-bench" && python3 -I -c '
import sys; sys.path.insert(0, "."); import onebundle as ob
ads = set(sys.argv[1].split(","))
segs = {s for a, p, s, o, n in ob.read_slots() if a in ads}
import subprocess
for b in ("nrf5340", "stm32g0b1", "stm32g474", "stm32h723", "samd20", "rp2350"):
    # make marks build/ for the board of any call, a print too (Makefile: build/.board): clean before each board
    subprocess.run(["make", "-s", "clean"], check=True, capture_output=True)
    per = ob.Board([f"BOARD={b}"]).per_bundle
    print(b, ",".join(str(x) for x in sorted({s // per for s in segs})))
subprocess.run(["make", "-s", "clean"], check=True, capture_output=True)' "$ADS") > "$H/bundles.txt" || die "the bundle numbers"
    fi
    # the measuring tree's commits (the place stage's tools tag reads it): for every library, adapters or none
    awk '$1=="tools"{print "tools",$3} $1=="lib"{print "lib/"$2,$3}' "$T/RELEASE" > "$H/commits.txt"
    if [ -n "$ADS" ]; then
        (cd "$T/firmware/nrf5340-rb-bench" && ONLY=$ADS OUT=$H/size BUILT_AS=$TOOLS_TAG MEASURED_BY=$TOOLS_TAG COMMITS=$H/commits.txt \
            J 3600 "$H/size.log" bash rbsize.sh) || stop a "the size build of $ADS failed at $P8 ($H/size.log)"
    fi
    if [ -n "$ADS" ]; then
        while read -r b n; do
            [ -n "$n" ] || continue
            (cd "$T/firmware/nrf5340-rb-bench" && BUNDLE=$n J 3600 "$H/bench-$b.log" bash onebuild.sh table "$b") || stop a "the bench images of $ADS do not build for $b at $P8 ($H/bench-$b.log)"
        done < "$H/bundles.txt"
    fi
    if [ -f "$T/verify/wrap/units/$LIB.sh" ]; then
        for af in x86_64:plain i386:plain x86_64:asan; do a=${af%:*} f=${af#*:}; fast=; [ $f = asan ] && fast=1
            (cd "$T/verify/wrap" && J 21600 "$H/wrap-$a-$f.out" env ARCH=$a FLAVOUR=$f ${fast:+WRAP_FAST=1} BUILD=$H/wb-$a-$f OUT=$H/wrap-$a-$f bash run.sh "$LIB")
            grep -q 'gate met' "$H/wrap-$a-$f/$LIB.log" 2>/dev/null || { grep -qiE 'error:|failed' "$H/wrap-$a-$f/$LIB.log" && stop a "the wrap unit does not build at $P8 ($H/wrap-$a-$f/$LIB.log)"; die "wrap $a $f: no gate line ($H/wrap-$a-$f/$LIB.log)"; }
            python3 -I "$T/verify/wrap/results.py" "$H/wrap-$a-$f/$LIB.log" "$H/$(date -u +%F)-$LIB-$a-$f.tsv" "$H/wrap-$a-$f.held.tsv" > /dev/null || die "results.py $a $f"
        done
    elif grep -qs '^# wrap check results, machine-written by verify/wrap/results.py from rust.log' "$WT"/libs/"$LIB"/*/*/files/verify/wrap/results/*-"$LIB"-*-plain.tsv; then
        # a Rust library: its rows come from the tools' one "rust" unit (plain only, x86_64 and i386); the run split
        # (results.py split=), this library's file kept. A stored file measured at this pin (its commit's lock) is the
        # result already (compare says so), so the unit is not run again for it.
        own=$(grep -hv '^#' "$WT"/libs/"$LIB"/*/*/files/verify/wrap/results/*-"$LIB"-*-plain.tsv | cut -f1 | grep -vx 'control\|library' | sort -u | paste -sd,)
        [ -n "$own" ] || die "no library rows in $LIB's stored Rust wrap files"
        for a in x86_64 i386; do f=plain
            s=$(ls "$WT"/libs/"$LIB"/*/*/files/verify/wrap/results/*-"$LIB"-$a-$f.tsv 2>/dev/null | sort | tail -n 1)
            c=$(grep -v '^#' "$s" 2>/dev/null | awk -F'\t' 'NR==1{for(i=1;i<=NF;i++) if($i=="commit") k=i; next} k{print $k; exit}'); c=${c%+dirty}
            if [ -n "$c" ] && git -C "$REPO" show "$c:firmware/nrf5340-rb-bench/libs.lock" 2>/dev/null | awk -v n="$NAME" -v p="$PINFULL" '$1==n && index(p, substr($3,1,12))==1 {f=1} END{exit !f}'; then
                echo "wrap rust $a $f: $(basename "$s") was measured at this pin: not run again" >> "$H/wrap-rust.txt"; continue
            fi
            (cd "$T/verify/wrap" && J 21600 "$H/wrap-$a-$f.out" env ARCH=$a FLAVOUR=$f BUILD=$H/wb-$a-$f OUT=$H/wrap-$a-$f bash run.sh rust)
            grep -q 'gate met' "$H/wrap-$a-$f/rust.log" 2>/dev/null || { grep -qiE 'error:|failed' "$H/wrap-$a-$f/rust.log" && stop a "the Rust wrap unit does not build at $P8 ($H/wrap-$a-$f/rust.log)"; die "wrap rust $a $f: no gate line ($H/wrap-$a-$f/rust.log)"; }
            python3 -I "$T/verify/wrap/results.py" "$H/wrap-$a-$f/rust.log" "$H/wrap-$a-$f/all.tsv" "$H/wrap-$a-$f/all.held.tsv" > /dev/null || die "results.py rust $a $f"
            sp=$(grep -v '^#' "$H/wrap-$a-$f/all.tsv" | tail -n +2 | cut -f1 | grep -vx control | sort -u | while read -r n; do
                case ",$own," in *",$n,"*) echo "$n:$LIB" ;; *) echo "$n:other" ;; esac; done | paste -sd,)
            python3 -I "$T/verify/wrap/results.py" "$H/wrap-$a-$f/rust.log" "$H/wrap-$a-$f/{lib}.tsv" "$H/wrap-$a-$f.held.tsv" "split=$sp" > /dev/null || die "results.py rust split $a $f"
            cp "$H/wrap-$a-$f/$LIB.tsv" "$H/$(date -u +%F)-$LIB-$a-$f.tsv" || die "no $LIB rows in the Rust unit's run ($a $f)"
        done
    fi
    if grep -rqs . "$WT/libs/$LIB"/*/*/frag/verify/genmc/run.sh; then
        # in a tree of the tools and this library alone (its own checks and the tools' controls only)
        TREE_ONLY=1 TIPS=1 TIPS_MAP="$BR:$UB" bash "$HERE/release.sh" "$REPO" "$H/one" "$H/pushable.txt" refs/scratch/unused "$BR" > "$H/one.log" 2>&1
        [ -d "$H/one/tree/verify/genmc" ] || die "the one-library tree ($H/one.log)"
        (cd "$H/one/tree/verify/genmc" && J 14400 "$H/genmc.log" bash run.sh) || { grep -q 'got fail' "$H/genmc.log" || stop a "GenMC does not build at $P8 ($H/genmc.log)"; }
    fi
    # no adapter (a library of other kinds only): no contract row is its, none runs (an empty pattern matched every row)
    names=; [ -n "$ADS" ] && names=$(grep -h "&\(${ADS//,/\\|}\)\b" "$T/verify/contract/contract.cpp" 2>/dev/null | grep -o '{ "[^"]*"' | sed 's/{ "//; s/"$//' | sort -u)
    if [ -n "$names" ]; then
        mapfile -t na <<< "$names"
        (cd "$T/verify/contract" && J 3600 "$H/contract.log" bash run.sh "${na[@]}") || stop a "the contract check does not build at $P8 ($H/contract.log)"
    fi
    # the contract's own tables (verify/contract/own, own2: contract.cpp with another table, their own run.sh): their
    # rows of the library's adapters too (lwrb + PRIMASK lock is in own2's), each run's lines added to contract.log
    for od in own own2; do
        [ -n "$ADS" ] && [ -f "$T/verify/contract/$od/targets.inc" ] || continue
        on=$(grep -h "&\(${ADS//,/\\|}\)\b" "$T/verify/contract/$od/targets.inc" | grep -o '{ "[^"]*"' | sed 's/{ "//; s/"$//' | sort -u)
        [ -n "$on" ] || continue
        mapfile -t oa <<< "$on"
        (cd "$T/verify/contract" && J 3600 "$H/contract-$od.log" bash "$od/run.sh" "${oa[@]}") || stop a "the contract check's $od table does not build at $P8 ($H/contract-$od.log)"
        cat "$H/contract-$od.log" >> "$H/contract.log"
    done
    # the kinds with a descriptor (kinds/<kind>/update.tsv, lab/tools/model/kinds.py; tools-v1.21.21; the reviewer's
    # shape of 2026-12-20): per kind of the library, its libraries at the tree's pins, its images on every board, and
    # each adapter's images against its stored records (carried when byte-identical). A kind whose images differ: its
    # slot program on the new sizes (only the library's slot lines may change: kinds.py slots; changed lines are
    # committed on the work ref and the host stage runs again, a new measuring commit), then every other library's
    # image in the bundles that hold the library's must carry byte-identical (kinds.py others); either failing stops as
    # (f), naming the library. The kinds that differ go to the boards stage's plan (kinds-differ.txt).
    KM=$HERE/kinds.py
    python3 -I "$KM" list "$T" "$LIB" > "$H/kinds.txt" || die "kinds.py list"
    : > "$H/kinds-differ.txt"
    while read -r KIND KADS; do
        kd() { python3 -I "$KM" get "$T" "$KIND" "$1"; }
        lf=$(kd libs_from); var=${lf%%$'\t'*}; def=${lf#*$'\t'}; def=${def/#\~/$HOME}
        KL=$H/$KIND-libs; rm -rf "${KL:?}"; cp -a "${!var:-$def}" "$KL" || die "the $KIND libraries"
        while IFS= read -r c; do
            (cd "$T/kinds/$KIND" && LIBS=$KL bash -c "$c") >> "$H/$KIND-fetch.log" 2>&1 < /dev/null || die "$KIND fetch ($H/$KIND-fetch.log)"
        done < <(kd fetch)
        i=0
        while IFS= read -r c; do
            i=$((i + 1))
            (cd "$T/kinds/$KIND" && LIBS=$KL J 7200 "$H/$KIND-build-$i.log" bash -c "${c//\{FB\}/}") < /dev/null || stop a "the $KIND images do not build at $P8 ($H/$KIND-build-$i.log)"
        done < <(kd build)
        python3 -I "$KM" carry "$T" "$KIND" "$KADS" > "$H/$KIND-carry.txt"; kc=$?
        tee -a "$W/update.log" < "$H/$KIND-carry.txt"
        [ $kc = 0 ] && { touch "$H/kind-carried"; continue; }
        [ $kc = 3 ] || die "kinds.py carry $KIND ($H/$KIND-carry.txt)"
        grep -q ': no stored record to carry$' "$H/$KIND-carry.txt" && stop f "$KIND: a configuration of $LIB has no stored record to replace ($H/$KIND-carry.txt): a new configuration is added by hand (RUNBOOK 4.7)"
        # the slots: the kind's sizes, its slot program, and the library's lines alone may change
        tbl=$(kd slot_table)
        cp "$T/kinds/$KIND/$tbl" "$H/$KIND-slots.before" || die "the $KIND slot table"
        (cd "$T/kinds/$KIND" && LIBS=$KL J 7200 "$H/$KIND-sizes.log" bash -c "$(kd sizes)") < /dev/null || stop a "the $KIND sizes do not build at $P8 ($H/$KIND-sizes.log)"
        (cd "$T/kinds/$KIND" && bash -c "$(kd slots)") > "$H/$KIND-slots.log" 2>&1 < /dev/null || die "the $KIND slot program ($H/$KIND-slots.log)"
        python3 -I "$KM" slots "$T" "$WT" "$LIB" "$KIND" "$H/$KIND-slots.before" > "$H/$KIND-slots.txt"; ks=$?
        [ $ks = 3 ] && stop f "re-slotting $LIB's $KIND images would move another library's slot lines ($(grep '^MOVED' "$H/$KIND-slots.txt" | paste -sd';')): the reviewer's ruling"
        [ $ks = 0 ] || die "kinds.py slots $KIND ($H/$KIND-slots.txt)"
        if [ "$(cat "$H/$KIND-slots.txt")" != unchanged ]; then
            git -C "$WT" add -A "libs/$LIB" && git -C "$WT" "${PROJ[@]}" commit -q -m "libs/$LIB: its $KIND slot lines for ${P8} ($(kd slots | awk '{print $3}'), only its own lines; update.sh)" || die "the slots commit"
            ubsync
            log "slots: $LIB's $KIND slot lines changed ($H/$KIND-slots.txt), committed; the host stage again on a new measuring commit"
            mapfile -t RA < <(printf '%s\n' "${ARGS[@]}" | awk 'skip {skip = 0; next} $0 == "--from" || $0 == "--to" {skip = 1; next} {print}')
            exec bash "$0" "${RA[@]}"
        fi
        python3 -I "$KM" others "$T" "$KIND" "$KADS" > "$H/$KIND-others.txt"; ko=$?
        tee -a "$W/update.log" < "$H/$KIND-others.txt"
        [ $ko = 3 ] && stop f "$LIB's new $KIND images would move another library's image ($(grep '^MOVED' "$H/$KIND-others.txt" | paste -sd';')): the reviewer's ruling"
        [ $ko = 0 ] || die "kinds.py others $KIND ($H/$KIND-others.txt)"
        echo "$KIND $KADS" >> "$H/kinds-differ.txt"
    done < "$H/kinds.txt"
    done_ host
    [ -z "${VL_HOST_LOCK:-}" ] || exec 8>&-
fi

# ---- compare (b): driven from the results the update replaces (the reviewer, 2026-12-16): every stored host result of
# the library (wrap rows, GenMC checks, contract rows) must have a new verdict, the same, or it is stop (b) ("no new
# result for <row>": a step that matched nothing cannot pass); a same-pin wrap file of today counts as the new result
if [ ! -f "$W/compare.done" ]; then
    python3 -I - "$W" "$WT" "$LIB" "$REPO" "$NAME" "$PINFULL" > "$W/compare.txt" <<'PY'; rc=$?
import csv, glob, json, os, re, subprocess, sys
w, wt, lib, repo, lockname, pin = sys.argv[1:]
if len(pin) < 12: sys.exit("compare: no pin given")
def pinned_at(commit):
    """the library's pin in a measuring commit's lock (its joined libs.lock), or None"""
    r = subprocess.run(["git", "-C", repo, "show", f"{commit}:firmware/nrf5340-rb-bench/libs.lock"], capture_output=True, text=True)
    for l in r.stdout.split("\n"):
        f = l.split()
        if len(f) >= 3 and f[0] == lockname: return f[2]
    return None
H = os.path.join(w, "host"); bad, ok = [], []
def strip(s): return re.sub(r"\b[0-9a-f]{8,40}\b", "<pin>", s)
U = os.path.join(wt, "libs", lib)
# wrap: per arch and flavour, the newest stored file's rows against the host run's file (or, at the same pin, a file of today)
stored = {}
for f in glob.glob(os.path.join(U, "*", "*", "files", "verify", "wrap", "results", f"*-{lib}-*-*.tsv")):
    m = re.match(r"(\d{4}-\d\d-\d\d)-.+-(x86_64|i386)-(plain|asan)\.tsv$", os.path.basename(f))
    if m: stored.setdefault((m[2], m[3]), []).append((m[1], f))
rd = lambda p: {(r["library"], strip(r["configuration"])): r for r in csv.DictReader([l for l in open(p) if not l.startswith("#")], delimiter="\t") if r["library"] != "control"}
for (arch, fl), fs in sorted(stored.items()):
    fs.sort(); od, of = fs[-1]
    new = glob.glob(os.path.join(H, f"*-{lib}-{arch}-{fl}.tsv"))
    if new: nf = new[0]
    elif (lambda c: c and (pinned_at(c) or "").startswith(pin[:12]))(next(iter(csv.DictReader([l for l in open(of) if not l.startswith("#")], delimiter="\t")), {}).get("commit", "").removesuffix("+dirty")):
        ok.append(f"wrap {arch} {fl}: the stored {os.path.basename(of)} was measured at this pin (its commit's lock): it counts as the new result"); continue
    else:
        bad.append(f"wrap {arch} {fl}: no new result for its {len(rd(of))} rows ({os.path.basename(of)})"); continue
    base = of
    o, n = rd(base), rd(nf)
    for k in o:
        if k not in n: bad.append(f"wrap {arch} {fl}: no new result for {k[1]}")
        elif (o[k]["verdict"], o[k]["cap"]) != (n[k]["verdict"], n[k]["cap"]):
            bad.append(f"wrap {arch} {fl}: {k[1]}: {o[k]['verdict']} cap {o[k]['cap']} -> {n[k]['verdict']} cap {n[k]['cap']}")
    ok.append(f"wrap {arch} {fl}: {len(o)} rows compared")
# GenMC: every stored check (by label, the pin masked) needs a line of the new run
gl = os.path.join(H, "genmc.log"); got = {}
if os.path.exists(gl):
    for l in open(gl, errors="replace"):
        m = re.match(r"^(.+?)\s+expect (\S+)\s+got (\S+)", l)
        if m:
            got[strip(m.group(1).strip())] = (m.group(2), m.group(3))
            if m.group(2) != m.group(3): bad.append(f"GenMC: {m.group(1).strip()}: expected {m.group(2)}, got {m.group(3)}")
for f in glob.glob(os.path.join(U, "*", "*", "configs", "*", "results", "genmc-*.json")):
    v = json.load(open(f))["values"]; k = strip(v.get("check", ""))
    if k not in got: bad.append(f"GenMC: no new result for {v.get('check')} ({os.path.basename(f)})")
    elif got[k][1] != v["verdict"]: bad.append(f"GenMC: {v.get('check')}: {v['verdict']} -> {got[k][1]}")
    else: ok.append(f"GenMC: {v.get('check')}: {got[k][1]}")
# contract: every configuration with a stored contract result needs its row in the new run, the same verdict
cl = os.path.join(H, "contract.log"); rows = {}
if os.path.exists(cl):
    for l in open(cl, errors="replace"):
        m = re.match(r"^(.+?)\s+capacity\s+\d+\s+(\d+) trials\s+(\S+)", l)
        if m: rows[m.group(1).strip()] = (m.group(3), m.group(2))
for f in glob.glob(os.path.join(U, "*", "*", "configs", "*", "results", "contract-*.json")):
    name = json.load(open(os.path.join(os.path.dirname(os.path.dirname(f)), "use.json")))["config"]
    v = json.load(open(f))["values"]
    # a contract row drops the language (write_configs.py's canon): "lwrb" is the configuration "lwrb (C)"
    if name not in rows:
        bare = re.sub(r" \((C|C\+\+|Rust)\)$", "", name)
        if bare in rows: rows[name] = rows[bare]
    if name not in rows: bad.append(f"contract: no new result for {name} ({os.path.basename(f)})")
    elif rows[name][0] != v["verdict"]: bad.append(f"contract: {name}: {v['verdict']} -> {rows[name][0]}")
    else: ok.append(f"contract: {name}: {rows[name][0]} ({rows[name][1]} trials; stored {v.get('trials')})")
for o in ok: print("ok", o)
for b in bad: print("DIFF", b)
sys.exit(3 if bad else 0)
PY
    case $rc in
        0) cat "$W/compare.txt" | tee -a "$W/update.log"; done_ compare ;;
        3) stop b "$(grep -c '^DIFF' "$W/compare.txt") host results differ from or have no successor to the results they replace ($W/compare.txt): a finding to read, an expected change to name, or a step that ran nothing; then --from boards or --from host" ;;
        *) die "the compare step failed" ;;
    esac
fi

# ---- boards (c): the records it replaces, at the same code locations; one worktree and build directory per board
if [ ! -f "$W/boards.done" ]; then
    . "$W/vars.sh"
    # the plan: what the records it replaces measured, read from every record form (an update writes the newest form
    # only, so a library leaves the older ones at its first update; the reviewer, 2026-12-15)
    # the whole plan; --boards and the per-board done markers choose which of its boards run now
    # --only LIST: the update covers these boards alone (the others' records stay at their dates; the reviewer, lwrb
    # 2026-12-16); give it at every start of the boards stage
    python3 -I - "$WT" "$LIB" "$ONLY" "${VL_LAB_RUNS:-$HOME/lab-runs}" "$ADS" > "$W/boards.plan" <<'PY' || die "the board plan"
import csv, glob, json, os, sys
wt, lib, only, runs, ads = sys.argv[1:]; ads = set(ads.split(",")) - {""}
LAB = {"nRF5340 DK": "nrf5340dk", "NUCLEO-G0B1RE": "nucleo-g0b1re", "NUCLEO-G474RE": "nucleo-g474re",
       "NUCLEO-H723ZG": "nucleo-h723zg", "SAM D20 Xplained Pro": "sam-d20-xpro", "Raspberry Pi Pico 2 H": "pico2"}
FW = {"nrf5340dk": "nrf5340", "nucleo-g0b1re": "stm32g0b1", "nucleo-g474re": "stm32g474", "nucleo-h723zg": "stm32h723",
      "sam-d20-xpro": "samd20", "pico2": "rp2350"}
OF = {v: k for k, v in FW.items()}
P = {b: {"bench": set(), "isr": {}, "mp": {}} for b in FW}   # isr/mp: config id -> {code: runs}
# ISR's source campaigns (the reviewer, 2026-12-16: one campaign per stored source campaign; a shared-image source becomes
# the library's own campaign of the same configurations and code locations): (board, config id) -> [(stamp, source, codes)]
SRC = {}
def src(b, cid, key, codes):
    import re as _re
    st = max(_re.findall(r"\d{8}T\d{6}Z", key) or _re.findall(r"\d{8}", key) or [""])
    SRC.setdefault((b, cid), []).append((st, key, set(codes)))
U = os.path.join(wt, "libs", lib)
def add(kind, b, cid, code, n):
    d = P[b][kind].setdefault(cid, {}); d[code] = max(d.get(code, 0), n)
# bench v2: configs/<id>/records/bench-v2-<date>/<fwboard>.json and the unit's files/records/bench-v2/<fwboard>/<adapter>.json
for f in glob.glob(os.path.join(U, "*", "*", "configs", "*", "records", "bench-v2-*", "*.json")):
    a = json.load(open(f)).get("adapter"); b = OF.get(os.path.basename(f)[:-5])
    if b and a: P[b]["bench"].add(a)
for f in glob.glob(os.path.join(U, "*", "*", "files", "records", "bench-v2", "*", "*.json")):
    b = OF.get(os.path.basename(os.path.dirname(f))); a = os.path.basename(f)[:-5]
    if b and (not ads or a in ads): P[b]["bench"].add(a)
for cfg in glob.glob(os.path.join(U, "*", "*", "configs", "*")):
    cid = os.path.basename(cfg)
    # ISR stress, the newest form: each record names its board and code location; the newest campaign per (board, code)
    camp = {}
    for f in glob.glob(os.path.join(cfg, "records", "overnight-*", "*-stress-*.json")):
        d = json.load(open(f)); b = LAB.get(d.get("board"))
        if b and d.get("code_location"): camp.setdefault((b, d["code_location"]), {}).setdefault(os.path.dirname(f), 0)
    for (b, c), ds in camp.items():
        newest = sorted(ds)[-1]
        n = sum(1 for f in glob.glob(os.path.join(newest, "*-stress-*.json")) if json.load(open(f)).get("code_location") == c)
        add("isr", b, cid, c, n); src(b, cid, os.path.basename(newest), [c])
    # ISR stress, the older forms (a shared image's campaign): per-board summaries naming their campaign directories;
    # the code locations and run counts from those directories' runs.tsv (the lab's run archive)
    olds = sorted(glob.glob(os.path.join(cfg, "records", "campaign-*")))
    for f in (glob.glob(os.path.join(olds[-1], "*.json")) if olds else []):
        b = os.path.basename(f)[:-5]
        if b not in FW: continue
        for c in json.load(open(f)).get("campaigns", []):
            rt = os.path.join(runs, c, "runs.tsv")
            if not os.path.exists(rt): sys.exit(f"{f}: campaign {c} has no runs.tsv in {runs}")
            for code, n in __import__("collections").Counter(r["code"] for r in csv.DictReader(open(rt), delimiter="\t")).items():
                add("isr", b, cid, code, n); src(b, cid, "+".join(sorted(json.load(open(f)).get("campaigns", []))), [code])
    # MP stress (rb-mp-stress/campaign.sh): records with board and code location; the newest campaign per (board, code)
    camp = {}
    for f in glob.glob(os.path.join(cfg, "records", "mp-campaign-*", "*-rb-mp-stress-*.json")):
        if f.endswith(".cov.json"): continue
        d = json.load(open(f)); b = LAB.get(d.get("board"))
        if b and d.get("code_location"): camp.setdefault((b, d["code_location"]), set()).add(os.path.dirname(f))
    for (b, c), ds in camp.items():
        newest = sorted(ds)[-1]
        n = sum(1 for f in glob.glob(os.path.join(newest, "*-rb-mp-stress-*.json"))
                if not f.endswith(".cov.json") and json.load(open(f)).get("code_location") == c)
        add("mp", b, cid, c, n)
# a unit's files/records/campaign/<date>/<lib>/<board>.json (the shared image's member summaries): their configurations
for f in glob.glob(os.path.join(U, "*", "*", "files", "records", "campaign", "*", "*", "*.json")):
    b = os.path.basename(f)[:-5]
    if b not in FW: continue
    d = json.load(open(f))
    # only the ISR summaries: the MP ones ("two interrupts (MPSC/SPMC)", campaign/mp-<date>/) are read from the
    # configurations' mp-campaign records above
    if not str(d.get("test", "")).startswith("ISR"): continue
    # each entry: its key the configuration's full name (a use file's "config", exact), its "configuration" an older
    # short name (lwrb's summaries: "lwrb" for "lwrb + PRIMASK lock (C)"): the full name first
    names = {(k, v.get("configuration")) for m in d.get("modes", {}).values() for k, v in m.get("libraries", {}).items()}
    # the summaries name a configuration by its display name or its id: the id of the use file whose name is or begins with it
    ids = {}
    for u in glob.glob(os.path.join(U, "*", "*", "configs", "*", "use.json")):
        ids[os.path.basename(os.path.dirname(u))] = json.load(open(u)).get("config", "")
    cids = set()
    for k, n in names:
        hit = [i for i, c in ids.items() if c == k]
        if not hit and n: hit = [i for i, c in ids.items() if n == i or c == n or c.startswith(n + " ")]
        if len(hit) != 1: sys.exit(f"{f}: configuration {k!r} ({n!r}): {len(hit)} use files match")
        cids.add(hit[0])
    for c in d.get("campaigns", []):
        rt = os.path.join(runs, c, "runs.tsv")
        if not os.path.exists(rt): sys.exit(f"{f}: campaign {c} has no runs.tsv in {runs}")
        for code, n in __import__("collections").Counter(r["code"] for r in csv.DictReader(open(rt), delimiter="\t")).items():
            for cid in cids: add("isr", b, cid, code, n); src(b, cid, "+".join(sorted(d.get("campaigns", []))), [code])
for b in sorted(P):
    if only and b not in only.split(","): continue
    v = P[b]
    if not (v["bench"] or v["isr"] or v["mp"]): continue
    codes = sorted({c for d in v["isr"].values() for c in d}); mpc = sorted({c for d in v["mp"].values() for c in d})
    mpn = ",".join(f"{c}:{max(d.get(c, 0) for d in v['mp'].values())}" for c in mpc)
    # the ISR field: one group per source campaign, "cid,cid@code+code;..." (each configuration in its newest source only)
    grp = {}
    for cid in v["isr"]:
        ss = SRC.get((b, cid), [])
        if not ss: sys.exit(f"{b} {cid}: an ISR configuration without a source campaign")
        st = max(s[0] for s in ss); keys = {s[1] for s in ss if s[0] == st}
        codes_c = set().union(*[s[2] for s in ss if s[1] in keys])
        g = grp.setdefault("+".join(sorted(keys)), [set(), set()]); g[0].add(cid); g[1] |= codes_c
    isrf = ";".join(",".join(c) + "@" + "+".join(k) for c, k in sorted((sorted(c), sorted(k)) for c, k in grp.values()))
    print("\t".join([b, FW[b], ",".join(sorted(v["bench"])), isrf, " ".join(codes) or "-",
                     ",".join(sorted(v["mp"])) or "-", mpn or "-"]))
PY
    # the kinds with a descriptor whose images differ (the host stage's kinds-differ.txt): their writes per board, each
    # bundle that holds a differing image once, the boot stub where the kind's runners share one (kinds.py plan)
    : > "$W/kinds-plan.txt"
    if [ -s "$W/host/kinds-differ.txt" ]; then
        while read -r KIND KADS; do
            python3 -I "$HERE/kinds.py" plan "$T" "$KIND" "$KADS" "$W/host/$KIND-carry.txt" > "$W/host/$KIND-plan.txt" || die "kinds.py plan $KIND"
            sed "s/^/$KIND /" "$W/host/$KIND-plan.txt" >> "$W/kinds-plan.txt"
        done < "$W/host/kinds-differ.txt"
        KW=$(awk '{s += $3} END {print s + 0}' "$W/kinds-plan.txt")
        { cat "$W/kinds-plan.txt"; echo "the kinds: up to $KW writes (the cap: $MAXW)"; } | tee -a "$W/update.log"
        [ "$KW" -le "$MAXW" ] || die "the kinds' plan can make $KW writes, above the cap of $MAXW ($W/kinds-plan.txt): --max-writes N to raise it"
        # the kinds' boards and records (kind-boards.sh, tools-v1.21.22): the nRF5340 first, then the other boards; any fault
        # stops every board (c); each board's records into W/boards/<labboard>/records-<kind>/ for the place stage
        [ -s "$W/boards.plan" ] && die "$LIB has ring-buffer records and a kind's whose images differ: not driven together yet (the reviewer's word)"
        KB_BOARDS=$BOARDS bash "$HERE/kind-boards.sh" "$W" 2>&1 | tee -a "$W/update.log"; kb=${PIPESTATUS[0]}
        [ "$kb" = 3 ] && stop c "a board stopped ($W/STOP; the board logs W/boards/<labboard>/log/kinds.log): every board has stopped"
        [ "$kb" = 0 ] || die "kind-boards.sh failed ($W/update.log)"
        [ -n "$BOARDS" ] && { log "boards: the kinds' boards of --boards $BOARDS done; the others at the next start"; exit 0; }
        done_ boards
    fi
    if [ ! -s "$W/boards.plan" ] && [ -f "$W/host/kind-carried" ]; then
        log "boards: none (no ring-buffer records; the kinds' images carried: $(cd "$W/host" && ls *-carry.txt 2>/dev/null | paste -sd' '))"; done_ boards
    fi
    [ -f "$W/boards.done" ] || [ -s "$W/boards.plan" ] || die "no board records to replace (the library has none: its update is host only; touch $W/boards.done)"
    # a bench image byte-identical to the one its stored record names is carried, not measured again (the reviewer,
    # 2026-12-16: a result carries with its image): per board, an adapter whose every placement's image_sha256, and the
    # bundle's fixed and boot images, equal its newest stored record's leaves the plan; bundles-run.txt lists the
    # bundles holding the adapters still to measure. --bench-all measures them anyway.
    python3 -I - "$WT" "$LIB" "$T/firmware/nrf5340-rb-bench/build/v2" "$W/boards.plan" "$W/host/bundles-run.txt" "${BENCHALL:-}" > "$W/host/bench-carried.txt" <<'PY' || die "the bench carry"
import glob, json, os, sys
wt, lib, v2, plan, out, everything = sys.argv[1:]
U = os.path.join(wt, "libs", lib)
def stored(fb, ad):
    c = []
    for f in glob.glob(os.path.join(U, "*", "*", "configs", "*", "records", "bench-v2-*", fb + ".json")):
        d = json.load(open(f))
        if d.get("adapter") == ad: c.append((os.path.basename(os.path.dirname(f)), f, d))
    f = glob.glob(os.path.join(U, "*", "*", "files", "records", "bench-v2", fb, ad + ".json"))
    if f: c.append(("bench-v2-0000", f[0], json.load(open(f[0]))))
    return sorted(c, key=lambda x: x[0])[-1] if c else None
rows, keep = [], []
for l in open(plan):
    w = l.rstrip("\n").split("\t")
    lb, fb, ads = w[0], w[1], [a for a in w[2].split(",") if a]
    built = {}
    for bj in glob.glob(os.path.join(v2, fb, "bundle*.json")):
        b = json.load(open(bj))
        for im in b.get("images", []):
            if im.get("adapter") in ads:
                e = built.setdefault(im["adapter"], {"places": {}, "fixed": b.get("fixed_sha256"), "boot": b.get("boot_image_sha256"), "bundles": set()})
                e["places"][im["place"]] = im["image_sha256"]; e["bundles"].add(b["bundle"])
    run = []
    for ad in ads:
        s = stored(fb, ad); e = built.get(ad)
        if e is None: sys.exit(f"{lb} {ad}: no built bench image")
        same = s is not None and {i["place"]: i["image_sha256"] for i in s[2].get("images", [])} == e["places"] \
            and s[2].get("fixed_sha256") == e["fixed"] and s[2].get("boot_image_sha256") == e["boot"]
        print(f"{lb} {ad}: {'carried, byte-identical to ' + os.path.relpath(s[1], wt) if same else 'to measure' + ('' if s else ' (no stored record)')}")
        if not same or everything: run.append(ad)
    bundles = sorted({n for ad in run for n in built[ad]["bundles"]})
    keep.append(f"{fb} {','.join(str(n) for n in bundles)}")
    w[2] = ",".join(run); rows.append("\t".join(w))
open(plan, "w").write("".join(r + "\n" for r in rows))
open(out, "w").write("".join(k + "\n" for k in keep))
PY
    cat "$W/host/bench-carried.txt" | tee -a "$W/update.log"
    # the wear budget: the writes this plan can make (each bench bundle and each code location's stress bundle, once
    # per board, if the board does not hold it already), printed into status before any write; refused above the cap
    total=0; : > "$W/writes.txt"
    while IFS=$'\t' read -r LB FB BADS CFGS CODES MPCFGS MPCODES; do
        bsel "$LB" || continue
        bdone "$LB" && { echo "$LB: done earlier at ${MC:0:8}: not run again" >> "$W/writes.txt"; continue; }
        [ "$CODES" = - ] && CODES=; [ "$MPCODES" = - ] && MPCODES=
        nb=0; [ -n "$BADS" ] && nb=$(awk -v b="$FB" '$1 == b {print $2}' "$W/host/bundles-run.txt" | tr ',' '\n' | grep -c .)
        nc=0; for g in ${CFGS//;/ }; do gn=${g%@*}; case " ${SKIPISR//,/ } " in *" $LB:${gn//,/_} "*) continue ;; esac; [ "$g" = "${g#*@}" ] || nc=$((nc + $(echo "${g#*@}" | tr '+' ' ' | wc -w))); done; nm=$(echo ${MPCODES//,/ } | wc -w); n=$((nb + nc + nm)); total=$((total + n))
        echo "$LB: up to $n writes (bench bundles ${nb}; ISR stress at ${CODES:-none}; MP stress at ${MPCODES:-none})" >> "$W/writes.txt"
    done < "$W/boards.plan"
    echo "in total: up to $total writes (the cap: $MAXW)" >> "$W/writes.txt"
    cat "$W/writes.txt" | tee -a "$W/update.log"
    [ "$total" -le "$MAXW" ] || die "the plan can make $total writes, above the cap of $MAXW ($W/writes.txt): --max-writes N to raise it"
    rm -f "$W/STOP"   # a board's directory is emptied only when that board runs (below); a done board's stays
    pids=()
    while IFS=$'\t' read -r LB FB BADS CFGS CODES MPCFGS MPCODES; do
        bsel "$LB" || continue; bdone "$LB" && continue
        BW=$W/boards/$LB; mkdir -p "$BW"   # update-board.sh empties only the steps it reruns (its step markers)
        git -C "$REPO" worktree add -q --detach "$W/m-$LB" "$MC" 2>/dev/null || git -C "$W/m-$LB" checkout -q --detach "$MC" || die "worktree m-$LB"
        # only the library checkout and this board's bench bundles: no other board's build state (item 54)
        BB=$W/m-$LB/firmware/nrf5340-rb-bench/build; rm -rf "${BB:?}"; mkdir -p "$BB/v2"
        cp -a "$T/firmware/nrf5340-rb-bench/build/libs" "$BB/" || die "the library checkout for $LB"
        [ -d "$T/firmware/nrf5340-rb-bench/build/gen" ] && cp -a "$T/firmware/nrf5340-rb-bench/build/gen" "$BB/"
        [ -d "$T/firmware/nrf5340-rb-bench/build/v2/$FB" ] && cp -a "$T/firmware/nrf5340-rb-bench/build/v2/$FB" "$BB/v2/"
        # 30 s between the boards' starts: their probes do not all open in the same second (the G474's option read
        # timed out once with five starting together, 2026-12-16)
        [ ${#pids[@]} -gt 0 ] && sleep 30
        # --skip-isr B:group,...: these boards' ISR groups stay at their stored dates (the reviewer, lwrb 2026-12-16)
        VL_SKIP_ISR="${SKIPISR//,/ }" setsid bash "$HERE/update-board.sh" "$W" "$LB" "$FB" "$BADS" "$CFGS" "$CODES" "$MPCFGS" "$MPCODES" > "$BW/run.out" 2>&1 &
        pids+=($!)
    done < "$W/boards.plan"
    for p in "${pids[@]}"; do wait "$p"; done
    [ -e "$W/STOP" ] && stop c "$(head -n 1 "$W/STOP") ($W/boards/*/log/run.log); every board stopped"
    left=$(while IFS=$'\t' read -r LB _; do bdone "$LB" || echo "$LB"; done < "$W/boards.plan" | paste -sd,)
    if [ -n "$left" ]; then echo "$(date -u +%FT%TZ) boards done so far; still to run: $left (--boards, or none for all)" | tee -a "$W/update.log"; exit 0; fi
    done_ boards
fi

# ---- place, writers, roll
if [ ! -f "$W/place.done" ]; then
    D=$(date -u +%F)
    # the measuring tree's tools tag (its RELEASE's tools commit): a placed bench record's tools.txt
    MT=$(git -C "$REPO" tag --points-at "$(git -C "$REPO" rev-parse "$(awk '$1=="tools"{print $2}' "$W/host/commits.txt")^{commit}")" -l 'tools-v*' | sort -V | tail -n 1)
    [ -n "$MT" ] || die "the measuring tree's tools commit has no tools tag ($W/host/commits.txt)"
    for r in "$W"/boards/*/; do LB=$(basename "$r")
        # the real campaigns' records, as overnight.sh placed them (RECORDS_TO, place_records.sh): the tree's layout
        for cf in "$r"isr/*-real "$r"mp/*-real; do [ -d "$cf/lib_$LIB/libs" ] || continue   # ISR and MP (campaign.sh: RECORDS_TO too)
            cp -a "$cf/lib_$LIB/libs/." "$WT/libs/" || die "placing $cf"
        done
    done
    # a configuration's directory for an adapter: its configs.txt line's name is the use file's "config"
    cfgdir() { python3 -I - "$WT" "$LIB" "$1" <<'PY'
import glob, json, os, sys
wt, lib, ad = sys.argv[1:]
name = None
for f in glob.glob(os.path.join(wt, "libs", lib, "*", "*", "frag", "firmware", "nrf5340-rb-bench", "configs.txt")):
    for l in open(f):
        c = l.split("\t", 1)[-1].split(None, 2)
        if len(c) == 3 and c[0] == ad: name = c[2].strip()
for u in glob.glob(os.path.join(wt, "libs", lib, "*", "*", "configs", "*", "use.json")):
    if name and json.load(open(u)).get("config") == name: print(os.path.dirname(u)); break
PY
    }
    for r in "$W"/boards/*/; do
        for rb in "$r"rb-records/*/*.json; do [ -f "$rb" ] || continue
            ad=$(basename "$rb" .json); fb=$(basename "$(dirname "$rb")"); cfg=$(cfgdir "$ad")
            [ -n "$cfg" ] || die "no configuration for $ad"
            RD=$(python3 -I -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['images'][0]['runs'][0]['time'][:10])" "$rb" 2>/dev/null || echo "$D")
            mkdir -p "$cfg/records/bench-v2-$RD"; cp "$rb" "$cfg/records/bench-v2-$RD/$fb.json"
            echo "$MT" > "$cfg/records/bench-v2-$RD/tools.txt"   # the writers' placed_tools(): the tools the run's tree had
        done
    done
    for s in "$W"/host/size/*/*.json; do [ -f "$s" ] || continue
        ad=$(basename "$s" .json); b=$(basename "$(dirname "$s")"); cfg=$(cfgdir "$ad")
        [ -n "$cfg" ] || die "no configuration for $ad"
        mkdir -p "$cfg/records/rb-size-$D"; cp "$s" "$cfg/records/rb-size-$D/$b.json"
    done
    for s in "$W"/host/*-"$LIB"-*-*.tsv; do [ -f "$s" ] || continue
        u=$(ls -d "$WT"/libs/"$LIB"/*/*/files/verify/wrap/results 2>/dev/null | head -n 1); [ -n "$u" ] && cp "$s" "$u/"
    done
    # the kinds with a descriptor (tools-v1.21.21): each board's records stage output (W/boards/<labboard>/records-<kind>/:
    # records/... in the tree's layout) laid for the library's adapters by each series' place rule (kinds.py place;
    # tools-v1.21.23: dated, configs/<id>/records/<dir>-<date>/<board>.json with tools.txt beside it; tools-v1.21.24: the
    # sizes records per configuration, sizes_record); after the records commit, where a descriptor names "shared", each
    # configuration's copies of the kind's shared records, cut in
    # a tree joined at that commit (kind_copies.py), as CRaC's were made by hand (2026-12-18)
    KCOPY=
    if [ -s "$W/host/kinds-differ.txt" ]; then
        while read -r KIND KADS; do
            KA=$W/kind-$KIND-records; rm -rf "${KA:?}"; mkdir -p "$KA"
            for d in "$W"/boards/*/records-"$KIND" "$W/kind-$KIND-shared"; do [ -d "$d/records" ] && cp -a "$d/records" "$KA/"; done
            python3 -I "$HERE/kinds.py" place "$WT" "$LIB" "$KIND" "$KA" "$MC" "$MT" > "$W/kind-$KIND-placed.txt"; kp=$?
            [ $kp = 3 ] && stop f "$KIND: a dated record of $LIB is there with other bytes ($W/kind-$KIND-placed.txt): an existing record is never rewritten"
            [ $kp = 0 ] || die "kinds.py place $KIND ($W/kind-$KIND-placed.txt)"
            log "place: $KIND, $(wc -l < "$W/kind-$KIND-placed.txt") files laid"
            [ -n "$(python3 -I "$HERE/kinds.py" get "$WT" "$KIND" shared)" ] && KCOPY="$KCOPY $KIND"
        done < "$W/host/kinds-differ.txt"
    fi
    git -C "$WT" add -A libs
    if git -C "$WT" diff --cached --quiet; then log "place: nothing to lay (every record carried)"; else
    git -C "$WT" "${PROJ[@]}" commit -q -m "libs/$LIB: records at ${P8} (bench v2, ISR and MP stress, size, wrap; measuring commit ${MC:0:8})" || die "records commit"
    fi
    if [ -n "$KCOPY" ]; then
        ubsync
        CT=$W/ctree; rm -rf "${CT:?}"
        TREE_ONLY=1 TIPS=1 TIPS_MAP="$BR:$UB" bash "$HERE/release.sh" "$REPO" "$CT" "$W/host/pushable.txt" refs/scratch/unused > "$W/ctree.log" 2>&1 \
            || die "the copies' tree ($W/ctree.log)"
        for KIND in $KCOPY; do
            S=$W/kind-$KIND-copies; rm -rf "${S:?}"; mkdir -p "$S"
            python3 -I "$HERE/kind_copies.py" "$CT/tree" "$WT" "$LIB" "$KIND" "$W/kind-$KIND-records" "$S" > "$W/kind-$KIND-copies.txt" \
                || die "kind_copies.py $KIND ($W/kind-$KIND-copies.txt)"
            log "place: $KIND, $(wc -l < "$W/kind-$KIND-copies.txt") copies of its shared records"
        done
        git -C "$WT" add -A libs
        git -C "$WT" diff --cached --quiet || git -C "$WT" "${PROJ[@]}" commit -q -m "libs/$LIB: each configuration's copies of the shared records ($KCOPY; kind_copies.py, cut by shared_copies.py; measuring commit ${MC:0:8})" || die "copies commit"
    fi
    done_ place
fi
if [ ! -f "$W/writers.done" ]; then
    GA=(); [ -f "$W/host/genmc.log" ] && GA=(--genmc "$W/host/genmc.log" "verify/genmc/run.sh, its log of $(date -u +%F)" "$(date -u +%F)" "$TOOLS_TAG")
    CA=(); [ -f "$W/host/contract.log" ] && CA=(--contract "$W/host/contract.log" "verify/contract/run.sh, its run of $(date -u +%F)" "$(date -u +%F)" "$TOOLS_TAG")
    rm -rf "$W/wout"
    # the writers on a tree joined after the place stage, with the records just laid (TIPS_MAP: the work ref as lib/<lib>)
    WTREE=$W/wtree; rm -rf "${WTREE:?}"
    TREE_ONLY=1 TIPS=1 TIPS_MAP="$BR:$UB" bash "$HERE/release.sh" "$REPO" "$WTREE" "$W/host/pushable.txt" refs/scratch/unused > "$W/wtree.log" 2>&1 \
        || die "the writers' tree ($W/wtree.log)"
    python3 -I "$WTREE/tree/lab/tools/model/write_configs.py" "$WTREE/tree" "$W/wout" "${CA[@]}" "${GA[@]}" > "$W/writers.log" 2>&1 || die "write_configs ($W/writers.log)"
    # a byte-identical image measured again must give the same shown numbers (the reviewer, 2026-12-15): each new speed
    # result against the same board's previous one, where every image its records name has the same sha256
    python3 -I - "$W/wout" "$WT" "$WTREE/tree" "$LIB" > "$W/same-image.txt" <<'PY'; src=$?
import glob, json, os, re, sys
out, wt, tree, lib = sys.argv[1:]
def shas(res, root):
    s = set()
    for r in res.get("source", []):
        p = os.path.join(root, r) if not os.path.isabs(r) else r
        if not os.path.exists(p): p = os.path.join(tree, r)
        if os.path.exists(p):
            d = json.load(open(p)); s |= {i.get("image_sha256") for i in d.get("images", [])}
    return s
bad = 0
for n in glob.glob(os.path.join(out, "libs", lib, "*", "*", "configs", "*", "results", "speed-*.json")):
    rel = os.path.relpath(n, out); cdir = os.path.dirname(os.path.join(wt, rel))
    # only a result this update adds: a stored pair that already differs is no finding of this update (lwrb's Pico 2,
    # 2026-12-08 and -13; the reviewer, 2026-12-16: a stored result carries with its image)
    if os.path.exists(os.path.join(wt, rel)): continue
    m = re.match(r"speed-(.+)-(\d{4}-\d\d-\d\d)\.json$", os.path.basename(n))
    if not m: continue
    olds = sorted(f for f in glob.glob(os.path.join(cdir, f"speed-{m[1]}-*.json")) if f != os.path.join(wt, rel))
    if not olds: continue
    o, w = json.load(open(olds[-1])), json.load(open(n))
    so, sn = shas(o, tree), shas(w, out)
    if not so or so != sn: continue
    if o.get("values") != w.get("values"):
        bad += 1
        for k in sorted(set(o.get("values", {})) | set(w.get("values", {}))):
            if o["values"].get(k) != w["values"].get(k): print(f"{rel}: {k}: {o['values'].get(k)} -> {w['values'].get(k)}")
sys.exit(3 if bad else 0)
PY
    [ $src = 0 ] || { [ $src = 3 ] && stop c "the same images measured again give other numbers ($W/same-image.txt): nothing committed, not rolled"; die "the same-image compare failed"; }
    # only result files the branch does not have, and use.json where the writers changed it; an existing result file
    # is never rewritten (a record keeps its tools version: no restamping; the reviewer, 2026-12-15)
    : > "$W/writers-taken.txt"
    (cd "$W/wout" && find "libs/$LIB" -type f) | while read -r f; do
        case $f in
            */results/*) [ -e "$WT/$f" ] || { mkdir -p "$(dirname "$WT/$f")"; cp "$W/wout/$f" "$WT/$f"; echo "new $f" >> "$W/writers-taken.txt"; } ;;
            */use.json) cmp -s "$W/wout/$f" "$WT/$f" || { cp "$W/wout/$f" "$WT/$f"; echo "changed $f" >> "$W/writers-taken.txt"; } ;;
        esac
    done
    # the fixed-path kinds (timers, pools, CRC, protobuf): a result whose record was replaced at its path by a newer
    # one goes (drop_replaced.py: an older result of the same test, board, mode, cores and source paths; RUNBOOK 4.1)
    python3 -I "$HERE/drop_replaced.py" "$WT" "$LIB" > "$W/writers-dropped.txt" || die "drop_replaced.py"
    sed 's/^/dropped /' "$W/writers-dropped.txt" >> "$W/writers-taken.txt"
    git -C "$WT" add -A libs
    if git -C "$WT" diff --cached --quiet; then log "writers: nothing new (every result carried)"; else
    git -C "$WT" "${PROJ[@]}" commit -q -m "libs/$LIB: the writers' results at ${P8} (write_configs.py)" || die "writers commit"
    fi
    done_ writers
fi
if [ ! -f "$W/roll.done" ]; then
    rw=$HOME/vl-dev/newmodel-roll/lib_$LIB
    ub0=$(git -C "$REPO" rev-parse "$UB") || die "no $UB"   # the work ref as the roll takes it (roll.sh adds commits to $BR)
    [ -z "$(git -C "$rw" status --porcelain)" ] || die "$rw not clean"
    git -C "$REPO" merge-base --is-ancestor "refs/heads/$BR" "$UB" \
        || die "$BR moved during the update: merge it into $UB by hand ($WT), then update.sh update $LIB $PIN --from writers"
    git -C "$REPO" update-ref "refs/heads/$BR" "$(git -C "$WT" rev-parse HEAD)" "$(git -C "$REPO" rev-parse "refs/heads/$BR")" || die "$BR moved"
    git -C "$rw" checkout -q -f "$BR" 2>/dev/null; git -C "$rw" reset -q --hard "refs/heads/$BR"
    tag=$TOOLS_TAG; git -C "$rw" merge-base --is-ancestor "$tag" HEAD && tag=-
    WORK=$W/roll bash "$HERE/roll.sh" "$REPO" "$rw" "$tag" > "$W/roll.log" 2>&1 || die "the roll ($W/roll.log)"
    # the push without the host stage's library mirror environment (lib-mirror.py env: GIT_ALLOW_PROTOCOL=file, which
    # refused the remote's ssh in a run from host to roll in one go, 2026-12-20)
    env -u GIT_ALLOW_PROTOCOL git -C "$REPO" push -q private "refs/heads/$BR:refs/heads/$BR" "refs/measure/*:refs/measure/*" || die "push"
    git -C "$REPO" worktree remove --force "$WT" && git -C "$REPO" update-ref -d "$UB" "$ub0" || die "the worktree or $UB not removed"
    for m in "$W"/m-*; do [ -d "$m" ] && git -C "$REPO" worktree remove --force "$m"; done
    done_ roll
    echo "updated: $BR at ${P8}, rolled ($(tail -n 1 "$W/roll.log" | cut -c1-120)), pushed"
fi
