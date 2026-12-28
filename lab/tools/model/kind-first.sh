#!/bin/bash
# kind-first.sh: a new kind's first series, the boards run once for several new libraries (tools-v1.21.33; the
# reviewer's ruling of 2026-12-22; RUNBOOK 4.8). A flash bundle holds images of several libraries, so one add per
# library writes it once per library; here each bundle is written once. Only the boards are shared: each library then
# finishes through its own update.sh add, which stays as it is for one library alone, and its records are repeatable
# from its own branch without the others (the roll rebuilds them there).
#
# A LIB that has records of the kind already comes in with those of its configurations that have none, and with them alone
# (tools-v1.21.37, the reviewer, 2026-12-23): its recorded ones keep their records and slot lines and are not run; it is
# finished by update.sh update LIB PIN at its own pin, a new library by add. A LIB whose configurations all have a record
# is refused, and so is a first measurement of a configuration that has one, by name.
#
#   kind-first.sh slots  KIND LIB...
#       first slot lines for every LIB (its branch lib/LIB made by hand, RUNBOOK 4.7 steps 1 and 2, from the newest
#       tools tag, its new configurations with no record): the kind's sizes and slot program once over a tree of the
#       tools and these libraries, then the kind's whole table for all six boards, every placement of every configuration (the
#       descriptor's build lines per board, as kind-boards.sh builds them), and only when that passes each library's
#       own lines cut onto its branch (kinds.py slots). Without it, add gives every new
#       library the kind's first segment, since add's tree holds the pushable libraries only. A library that has its
#       lines keeps them.
#   kind-first.sh host   KIND LIB...
#       the joint measuring tree (the tools, the site part, these libraries' tips; nothing else), committed as
#       refs/measure/<date>-KIND-first-a<n> (no library's name: it belongs to none), the kind's builds and host tests
#       there, and the write plan per board. Its slot table must be the one the slots step gave.
#   kind-first.sh boards KIND --max-writes N [--boards LB,LB...] [--skip LB:LIB,...]
#       the plan against the cap N over all the boards (required; there is no default), then kind-boards.sh over the
#       joint tree. --skip: that library's images on that board are not run (it has its record there already); a
#       bundle it shares is still written. Boards with the same libraries go in one call, the nRF5340's first.
#   kind-first.sh take   KIND LIB
#       LIB's records out of the joint run into its own update.sh add, whose host stage must be done (add LIB PIN --to
#       compare). Refused, with nothing copied, unless both trees hold the same tools commit and, for every image of
#       LIB in its own tree on every board that the joint run measured, exactly one record is there (the joint run's,
#       or its own from add --boards) and names exactly those image checksums; what the joint run did not measure (a
#       configuration that has its record already) needs a stored record with a MATCH line in the ledger. Only then is the
#       boards stage marked done: without that marker, add would go on into the boards stage and write flash. Then add LIB PIN goes on with place.
#
#   kind-first.sh host KIND --again FB[,FB...] LIB... ; boards KIND --again ... ; take KIND --again LIB
#       the boards run once more for several libraries whose images a new tools version changed (the reviewer,
#       2026-12-24), on the named boards only (nrf5340, stm32h723, ...). host: their branches hold their slot lines
#       already (no slots step); every configuration of the kind whose images are not those of its newest record there, or
#       that has none there, is measured (kinds.py again). Refused when one has no record on a board that is not named.
#       take: a new record for each of them on each named board, never the old one instead; on each other board a stored
#       record with a MATCH line in the ledger. LIB is then finished by update.sh update LIB PIN at its own pin. Its host
#       known answers are not taken again: their records stay.
#
# Work directory: ${VL_UPDATE_DIR:-~/vl-scratch/update}/first-KIND (--again: again-KIND). The host lock, the library mirror and the paths:
# the lab branch's lab/model/host-env.sh, as update.sh. No board is touched except by boards. Exit 0; 2 refused or a
# failure of its own; 3 a board stopped (W/STOP).
set -u
export LC_ALL=C
[ $# -ge 2 ] || { sed -n '2,48p' "$0" >&2; exit 2; }
cmd=$1 KIND=$2; shift 2
AGAIN=; AFB=
if [ "${1:-}" = --again ]; then AGAIN=1; shift; [ "$cmd" != host ] || { AFB=${1:-}; shift; }; fi
HERE=$(cd "$(dirname "$0")" && pwd); KM=$HERE/kinds.py
REPO=${VL_REPO:-$HOME/vl-dev/newmodel}
PROJ=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
die() { echo "kind-first: $*" >&2; exit 2; }
if env_text=$(git -C "$REPO" show refs/heads/lab:lab/model/host-env.sh 2>/dev/null); then eval "$env_text"; fi
UD=${VL_UPDATE_DIR:-$HOME/vl-scratch/update}
SN=first; [ -z "$AGAIN" ] || SN=again
W=$UD/$SN-$KIND; mkdir -p "$W" || die "no $W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/first.log"; }
[ -f "$HERE/../../../kinds/$KIND/update.tsv" ] || die "no kinds/$KIND/update.tsv"
J() { if declare -F hostjob >/dev/null; then hostjob "$@"; else local t=$1 l=$2; shift 2; timeout "$t" "$@" > "$l" 2>&1; fi; }
lock() { [ -z "${VL_HOST_LOCK:-}" ] || { exec 8>"$VL_HOST_LOCK"; flock 8; }; }
fresh() { echo "$W/$1.$(date -u +%Y%m%dT%H%M%SZ).$$"; }   # a directory of its own per run: nothing is removed

checklibs() {   # LIB...: branches, tools tag, not held, no record, no update under way
    local l u f
    TAG=$(git -C "$REPO" tag -l 'tools-v*' --sort=-v:refname | head -n 1); [ -n "$TAG" ] || die "no tools tag"
    [ $# -gt 0 ] || die "no library named"
    git -C "$REPO" show refs/heads/lab:units/status.tsv > "$W/status.tsv" || die "the lab's units/status.tsv"
    git -C "$REPO" show refs/heads/lab:lab/held/held-tokens.tsv > "$W/held-tokens.tsv" || die "the lab's held-tokens.tsv"
    for l in "$@"; do
        git -C "$REPO" rev-parse -q --verify "refs/heads/lib/$l" >/dev/null || die "no branch lib/$l"
        git -C "$REPO" merge-base --is-ancestor "$TAG" "refs/heads/lib/$l" || die "lib/$l does not hold $TAG"
        awk -F'\t' -v l="$l" '$2 == l {f = 1} END {exit !f}' "$W/held-tokens.tsv" && die "lib/$l is held"
        for f in $(git -C "$REPO" ls-tree -r --name-only "refs/heads/lib/$l" -- "libs/$l" | grep -E '^libs/[^/]+/[^/]+/[^/]+/unit\.tsv$'); do
            for u in $(git -C "$REPO" show "refs/heads/lib/$l:$f" | grep -v '^#' | cut -f1); do
                awk -F'\t' -v u="$u" '$1 == u && $5 != "shown" {f = 1} END {exit !f}' "$W/status.tsv" && die "lib/$l: its unit $u is not shown (units/status.tsv)"
            done
        done
    done
}
jointree() {   # OUT LIB...: the tools, the site part and these libraries, at their tips
    local out=$1 l; shift
    { echo tools; echo site; for l in "$@"; do echo "lib/$l"; done; } > "$out.pushable"
    # the site's generators may fail without every library's data: the tree is used as joined (as update.sh's GenMC tree)
    TREE_ONLY=1 TIPS=1 bash "$HERE/release.sh" "$REPO" "$out" "$out.pushable" refs/scratch/unused > "$out.log" 2>&1 \
        || grep -q 'regenerate.sh failed' "$out.log" || die "the joint tree ($out.log)"
    [ -f "$out/tree/RELEASE" ] || die "the joint tree has no RELEASE ($out.log)"
    [ "$(grep -c '^lib ' "$out/tree/RELEASE")" = $# ] && ! grep -q '^archive ' "$out/tree/RELEASE" \
        || die "the joint tree holds other parts than the tools, the site and the $# libraries ($out/tree/RELEASE)"
}
kd() { python3 -I "$KM" get "$T" "$KIND" "$1"; }
newads() {   # LIB: in T, the library's configurations of the kind that have no record, a comma list
    local all new; all=$(python3 -I "$KM" list "$T" "$1" | awk -v k="$KIND" '$1 == k {print $2}'); [ -n "$all" ] || die "$1 has no configuration of $KIND"
    new=$(python3 -I "$KM" norecord "$T" "$KIND" "$all") || die "kinds.py norecord $1"
    [ -n "$new" ] || die "$1: every configuration of $KIND has a record ($all): nothing to measure for the first time"
    echo "$new"
}
fetchlibs() {   # T -> KL, the libraries at the tree's pins, from the mirror
    local lf var def c me
    lf=$(kd libs_from); var=${lf%%$'\t'*}; def=${lf#*$'\t'}; def=${def/#\~/$HOME}
    KL=$1; cp -a "${!var:-$def}" "$KL" || die "the $KIND libraries"
    me=$(python3 -I "$T/lab/tools/lib-mirror.py" env "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}") || die "lib-mirror env (lib-mirror.py fill)"
    eval "$me"
    while IFS= read -r c; do (cd "$T/kinds/$KIND" && LIBS=$KL bash -c "$c") >> "$KL.fetch.log" 2>&1 < /dev/null || die "$KIND fetch ($KL.fetch.log)"; done < <(kd fetch)
}

case $cmd in
slots)
    [ -z "$AGAIN" ] || die "--again has no slots step: the lines are on the branches"
    checklibs "$@"; lock
    for l in "$@"; do git -C "$REPO" rev-parse -q --verify "refs/work/update/$l" >/dev/null && die "an update of $l is under way (refs/work/update/$l)"; done
    D=$(fresh slots); jointree "$D" "$@"; T=$D/tree
    fetchlibs "$D/libs"
    tbl=$(kd slot_table); [ -n "$tbl" ] && [ -n "$(kd slots)" ] || die "$KIND has no slot program"
    (cd "$T/kinds/$KIND" && LIBS=$KL J 14400 "$D/sizes.log" bash -c "$(kd sizes)") < /dev/null || die "the sizes ($D/sizes.log)"
    (cd "$T/kinds/$KIND" && bash -c "$(kd slots)") > "$D/slots.log" 2>&1 < /dev/null || die "the slot program ($D/slots.log)"
    cat "$D/slots.log"
    # the sizes build one placement; what differs between placements (the layout check) shows only in the whole table,
    # so it is built before any line is committed (tools-v1.21.35; the first joint run stopped there, 2026-12-22)
    for b in nrf5340 rp2350 samd20 stm32g0b1 stm32g474 stm32h723; do
        i=0
        while IFS= read -r c; do
            i=$((i + 1))
            (cd "$T/kinds/$KIND" && LIBS=$KL J 7200 "$D/table-$b-$i.log" bash -c "${c//\{FB\}/$b}") < /dev/null || die "the table of $b ($D/table-$b-$i.log): no slot line committed"
        done < <(kd build)
        log "slots: $b: every image of the table builds"
    done
    for l in "$@"; do   # the table as it would be without this library's new lines: only those are new to kinds.py slots
        new=$(newads "$l") || exit 2; echo "$new" | tr ',' '\n' > "$D/$l.ads"
        awk 'NR == FNR {a[$1] = 1; next} !($1 in a)' "$D/$l.ads" "$T/kinds/$KIND/$tbl" > "$D/$l.before"
        old=$(git -C "$REPO" rev-parse "refs/heads/lib/$l")
        git -C "$REPO" worktree add -q --detach "$D/wt-$l" "$old" || die "a worktree of lib/$l"
        python3 -I "$KM" slots "$T" "$D/wt-$l" "$l" "$KIND" "$D/$l.before" > "$D/$l.slots" || die "kinds.py slots $l ($D/$l.slots)"
        git -C "$D/wt-$l" add -A "libs/$l"
        if git -C "$D/wt-$l" diff --cached --quiet; then log "slots: $l: its lines unchanged"
        else
            git -C "$D/wt-$l" "${PROJ[@]}" commit -q -m "libs/$l: its first $KIND slot lines (kind-first.sh slots, with $# libraries; only its own lines)" || die "the slots commit of $l"
            git -C "$REPO" update-ref "refs/heads/lib/$l" "$(git -C "$D/wt-$l" rev-parse HEAD)" "$old" || die "lib/$l moved"
            log "slots: $l: $(grep -c '^+' "$D/$l.slots") lines on lib/$l"
        fi
        git -C "$REPO" worktree remove --force "$D/wt-$l" || die "worktree remove $D/wt-$l"
    done
    cp "$T/kinds/$KIND/$tbl" "$W/slots.table" || die "$W/slots.table"
    log "slots: done ($D)" ;;

host)
    checklibs "$@"; [ -n "$AGAIN" ] || [ -s "$W/slots.table" ] || die "the slots step first"
    [ ! -e "$W/host" ] || die "$W/host is there (a joint run under way)"
    lock; mkdir "$W/host"; H=$W/host
    jointree "$H/m" "$@"; T=$H/m/tree
    # the same lines; their order may differ: a library with lines already has its new ones after those, not at the end
    [ -n "$AGAIN" ] || cmp -s <(sort "$T/kinds/$KIND/$(kd slot_table)") <(sort "$W/slots.table") || die "the joint tree's slot table is not the slots step's ($W/slots.table)"
    git -C "$T" init -q && git -C "$T" add -A -f . >/dev/null && git -C "$T" "${PROJ[@]}" commit -q -m "measuring tree of $KIND's $([ -n "$AGAIN" ] && echo "series again on $AFB" || echo "first series"): $TAG and $*" || die "the measuring commit"
    MC=$(git -C "$T" rev-parse HEAD)
    a=1; while git -C "$REPO" rev-parse -q --verify "refs/measure/$(date -u +%F)-$KIND-$SN-a$a" >/dev/null; do a=$((a + 1)); done
    REF=refs/measure/$(date -u +%F)-$KIND-$SN-a$a
    git -C "$REPO" fetch -q "$T" "HEAD:$REF" || die "$REF"
    { printf 'MC=%q\nT=%q\nREF=%q\n' "$MC" "$T" "$REF"; } > "$W/vars.sh"
    awk '$1=="tools"{print "tools",$3} $1=="lib"{print "lib/"$2,$3}' "$T/RELEASE" > "$H/commits.txt"
    fetchlibs "$H/$KIND-libs"
    : > "$H/libs.ads"; for l in "$@"; do new=$(if [ -n "$AGAIN" ]; then python3 -I "$KM" list "$T" "$l" | awk -v k="$KIND" '$1 == k {print $2}'; else newads "$l"; fi) && [ -n "$new" ] || exit 2; printf '%s\t%s\n' "$l" "$new" >> "$H/libs.ads"; done
    ALL=$(cut -f2 "$H/libs.ads" | paste -sd,); i=0
    while IFS= read -r c; do
        i=$((i + 1))
        (cd "$T/kinds/$KIND" && LIBS=$KL KB_ADAPTERS=$ALL J 28800 "$H/$KIND-build-$i.log" bash -c "${c//\{FB\}/}") < /dev/null || die "the builds or host tests ($H/$KIND-build-$i.log)"
    done < <(kd build)
    if [ -n "$AGAIN" ]; then
        python3 -I "$KM" again "$T" "$KIND" "$ALL" "$AFB" > "$H/$KIND-carry.txt" || die "kinds.py again ($H/$KIND-carry.txt)"
        grep -q ': DIFFERS$' "$H/$KIND-carry.txt" || die "every image on $AFB is its record's: nothing to measure again"
        echo "$AFB" > "$W/again.boards"
    else python3 -I "$KM" first "$T" "$KIND" "$ALL" > "$H/$KIND-carry.txt" && [ -s "$H/$KIND-carry.txt" ] || die "kinds.py first ($H/$KIND-carry.txt)"; fi
    python3 -I "$KM" plan "$T" "$KIND" "$ALL" "$H/$KIND-carry.txt" || die "kinds.py plan"
    touch "$W/host.done"; log "host: done, $REF ${MC:0:12}" ;;

boards)
    MAXW= BOARDS= SKIP=
    while [ $# -gt 0 ]; do case $1 in --max-writes) MAXW=$2; shift 2 ;; --boards) BOARDS=$2; shift 2 ;; --skip) SKIP=$2; shift 2 ;; *) die "unknown argument $1" ;; esac; done
    [[ $MAXW =~ ^[0-9]+$ ]] || die "boards needs --max-writes N"
    [ -f "$W/host.done" ] || die "the host step first"
    . "$W/vars.sh"; H=$W/host
    # per board its adapters (without the skipped libraries'), and the plan for those; every board counts, whichever run now
    python3 -I - "$H/libs.ads" "$SKIP" "$BOARDS" ${AGAIN:+"$H/$KIND-carry.txt"} > "$W/boards.ads" <<'PY' || die "the boards' adapters"
import sys
BOARDS = "nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20".split()
libs = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
skip = [tuple(x.split(":", 1)) for x in sys.argv[2].split(",") if x]
run = [x for x in sys.argv[3].split(",") if x]
names = [b.split(":")[0] for b in BOARDS]
for x in skip:
    if len(x) != 2 or x[0] not in names or x[1] not in [l for l, _ in libs]:
        sys.exit(f"--skip {':'.join(x)}: BOARD:LIB of this run")
if set(run) - set(names):
    sys.exit(f"--boards: unknown {sorted(set(run) - set(names))}")
again = None
if len(sys.argv) > 4:   # --again: per board the configurations whose images differ there
    again = {tuple(l.split(":")[0].split()[::2]) for l in open(sys.argv[4]) if l.rstrip().endswith("DIFFERS")}
for b in BOARDS:
    lb, fb = b.split(":")
    if again is not None:
        libs = [(l, ",".join(x for x in a.split(",") if (x, fb) in again)) for l, a in (q.rstrip("\n").split("\t") for q in open(sys.argv[1]))]
    print(lb, fb, ",".join(a for l, a in libs if a and (lb, l) not in skip) or "-", "run" if not run or lb in run else "later", sep="\t")
PY
    : > "$W/plan.txt"
    while IFS=$'\t' read -r lb fb ads when; do
        [ "$ads" != - ] || continue
        python3 -I "$KM" plan "$T" "$KIND" "$ads" "$H/$KIND-carry.txt" > "$W/plan-$lb.txt" || die "kinds.py plan ($W/plan-$lb.txt)"
        awk -v b="$fb" -v k="$KIND" '$1 == b {print k, $0}' "$W/plan-$lb.txt" >> "$W/plan.txt"
        if [ -f "$W/boards/$lb/kinds.done" ] && [ "$(cat "$W/boards/$lb/first.ads" 2>/dev/null)" != "$ads" ]; then die "$lb is done with other adapters ($W/boards/$lb/first.ads)"; fi
    done < "$W/boards.ads"
    n=$(awk '{s += $3} END {print s + 0}' "$W/plan.txt"); cat "$W/plan.txt"
    log "boards: up to $n writes over all boards (the cap: $MAXW)"
    [ "$n" -le "$MAXW" ] || die "the plan can make $n writes, above the cap of $MAXW ($W/plan.txt): no board started"
    while IFS= read -r ads; do
        set=$(awk -F'\t' -v a="$ads" '$3 == a && $4 == "run" {print $1}' "$W/boards.ads" | paste -sd,)
        [ -n "$set" ] || continue
        echo "$KIND $ads" > "$H/kinds-differ.txt"
        awk -F'\t' -v a="$ads" '$3 == a {print $2}' "$W/boards.ads" > "$W/set.txt"
        awk 'NR == FNR {b[$1] = 1; next} $2 in b' "$W/set.txt" "$W/plan.txt" > "$W/kinds-plan.txt"
        for lb in ${set//,/ }; do mkdir -p "$W/boards/$lb"; echo "$ads" > "$W/boards/$lb/first.ads"; done
        KB_BOARDS=$set bash "$HERE/kind-boards.sh" "$W" 2>&1 | tee -a "$W/first.log"; rc=${PIPESTATUS[0]}
        [ "$rc" = 0 ] || exit "$rc"
    done < <(awk -F'\t' '$3 != "-" && !s[$3]++ {print $3}' "$W/boards.ads")
    log "boards: done ($(awk -F'\t' '$3 != "-" && $4 == "run" {print $1}' "$W/boards.ads" | paste -sd' '))" ;;

take)
    LIB=${1:-}; [ -n "$LIB" ] && [ $# = 1 ] || die "take KIND LIB"
    U=$UD/$LIB
    [ -f "$W/host.done" ] || die "no joint run ($W)"
    [ -f "$U/host.done" ] && [ -f "$U/compare.done" ] || die "$LIB's own host stage first (update.sh add, or update for a library with records, $LIB PIN --to compare)"
    [ ! -f "$U/boards.done" ] || die "$LIB's boards stage is done already ($U/boards.done)"
    lt=$(awk '$1 == "tools" {print $2}' "$U/host/commits.txt"); jt=$(awk '$1 == "tools" {print $2}' "$W/host/commits.txt")
    [ -n "$lt" ] && [ "$lt" = "$jt" ] || die "$LIB's tree holds the tools at ${lt:-?}, the joint run's at ${jt:-?}: nothing taken"
    [ "$(cut -d' ' -f1 "$U/host/kinds-differ.txt")" = "$KIND" ] || die "$LIB's update does not measure $KIND alone ($U/host/kinds-differ.txt)"
    ADS=$(cut -d' ' -f2 "$U/host/kinds-differ.txt")
    # the ledger of the library's own branch, as check-lib.sh gives it to stays.py; what the joint run measured
    mkdir -p "$U/host/take-parts"; ln -sfn "$U/wt" "$U/host/take-parts/own"; AF=$W/host/$KIND-carry.txt; [ -s "$AF" ] || die "no $AF"
    python3 -I - "$HERE" "$W" "$U" "$KIND" "$ADS" "$LIB" "$AF" "$AGAIN" > "$U/first-take.txt" <<'PY' || { cat "$U/first-take.txt"; die "$LIB: nothing taken"; }
import glob, json, os, re, shutil, sys
here, w, u, kind, ads, lib, af, again = sys.argv[1:]
sys.path.insert(0, here)
import kinds, stays
measured = {tuple(l.split(":")[0].split()[::2]) for l in open(af) if l.rstrip().endswith("DIFFERS")}
named = open(os.path.join(w, "again.boards")).read().strip().split(",") if again else []
v = lambda d: dict(re.findall(r"^(\w+)=(\S+)$", open(os.path.join(d, "vars.sh")).read(), re.M))
jmc, own = v(w)["MC"], v(u)["T"]
d = kinds.descriptor(own, kind)
LAB = dict(b.split(":")[::-1] for b in "nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20".split())
bad, take, n = [], [], 0
for ad in ads.split(","):
    images = 0
    for name, build, recs in kinds.series(d):
        rel = next((x for x in reversed(recs) if "{A}" in x), None)
        if rel is None:
            sys.exit(f"series {name} has no record path of its own per adapter: not a kind this step knows")
        for fb in kinds.BOARDS:
            want = kinds.built(own, kind, build, fb, ad)[0].get(ad, set())
            if not want:
                continue
            images += 1
            if (ad, fb) not in measured:   # not measured in the joint run: its stored record, and what it rests on
                f = kinds.records_of(own, recs, fb, ad)[-1:]
                rel_ = os.path.relpath(f[0], own) if f else ""
                at = stays.last_match(os.path.join(u, "host", "take-parts"), rel_) if f else None
                if not f or not at:
                    bad.append(f"{ad} {name} {fb}: {'its stored record has no MATCH line in the ledger' if f else 'no stored record'}, and the joint run did not measure it")
                elif fb in named and kinds.shas(json.load(open(f[0])), set()) != want:
                    bad.append(f"{ad} {name} {fb}: a named board, its stored record is not of these images, and the joint run did not measure it")
                else:
                    n += 1
                    print(f"{ad} {name} {fb}: its stored record stays ({rel_}, {at})")
                continue
            r = os.path.join(f"records-{kind}", rel.format(FB=fb, A=ad))
            src = [os.path.join(x, "boards", LAB[fb], r) for x in (w, u)]
            there = [os.path.isfile(s) for s in src]
            if sum(there) != 1:
                bad.append(f"{ad} {name} {fb}: {'two records, the joint run and its own' if sum(there) else 'no record'}")
                continue
            if there[0]:
                done = os.path.join(w, "boards", LAB[fb], "kinds.done")
                if not os.path.isfile(done) or open(done).read().strip() != jmc:
                    bad.append(f"{ad} {name} {fb}: the joint run's board is not done"); continue
            got = kinds.shas(json.load(open(src[0] if there[0] else src[1])), set())
            if got != want:
                bad.append(f"{ad} {name} {fb}: the record's {len(got)} images are not the {len(want)} built from the library's own tree ({len(got & want)} the same)")
                continue
            n += 1
            print(f"{ad} {name} {fb}: {len(got)} images as built from its own tree ({'the joint run' if there[0] else 'its own run'})")
            if there[0]:
                take.append((src[0], src[1]))
    if not images:
        bad.append(f"{ad}: no image in the library's own tree")
shared = os.path.join(w, f"kind-{kind}-shared")
sz = [kinds.out_pattern([x.split("\t")[0]]) for x in d.get("sizes_record", [])]
for f in sorted(glob.glob(os.path.join(shared, "records", "**", "*.json"), recursive=True)) if not again else []:
    m = next((m for p in sz for m in [p.match(os.path.relpath(f, shared))] if m), None)
    if m and m.group("a") in ads.split(","):
        take.append((f, os.path.join(u, f"kind-{kind}-shared", os.path.relpath(f, shared))))
for b in bad:
    print("REFUSED:", b)
if bad:
    sys.exit(1)
for a, b in take:
    os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)
print(f"{n} records checked, {len(take)} files taken from the joint run {jmc[:12]}")
PY
    cat "$U/first-take.txt" | tee -a "$U/update.log"
    # the joint measuring commit is the one the records name (the place stage's commit message)
    printf 'MC=%q\n' "$(sed -n 's/^MC=//p' "$W/vars.sh")" >> "$U/vars.sh"
    touch "$U/boards.done"
    log "take: $LIB: $(tail -n 1 "$U/first-take.txt"); its boards stage marked done: update.sh $(sed -n 's/^UMODE=//p' "$U/vars.sh" | tail -n 1) $LIB PIN goes on with place" ;;
*) die "unknown command $cmd" ;;
esac
exit 0
