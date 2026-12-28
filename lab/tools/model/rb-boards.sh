#!/bin/bash
# rb-boards.sh W WT LIB T REPO MC MAXW BOARDS SKIPISR BENCHALL: the ring buffers' driver (kinds/rb/update.tsv;
# tools-v1.21.25, moved verbatim from update.sh's boards stage, its variables now arguments): over W/boards.plan (the
# planner's), the bench carry (an adapter whose images are byte-identical to its newest stored record's leaves the plan;
# W/host/bench-carried.txt, W/host/bundles-run.txt; BENCHALL: measure them anyway), the write budget (W/writes.txt,
# refused above MAXW), then every chosen board's update-board.sh side by side, 30 s between their starts, and the Pico 2's
# last and alone, when the others are through: a write to it can stop a short probe read on another board (BOARDS: --boards;
# SKIPISR: --skip-isr). Exit 0 every board done; 4 boards left to run (said, update.sh exits 0); 3 a board stopped
# (W/STOP; update.sh: stop c); 2 a failure of its own ("update: ..." as update.sh's die).
set -u
export LC_ALL=C
[ $# = 10 ] || { sed -n '2,9p' "$0" >&2; exit 2; }
W=$1 WT=$2 LIB=$3 T=$4 REPO=$5 MC=$6 MAXW=$7 BOARDS=$8 SKIPISR=$9 BENCHALL=${10}
HERE=$(cd "$(dirname "$0")" && pwd)
die() { echo "update: $*" >&2; exit 2; }
bsel() { [ -z "$BOARDS" ] || case ",$BOARDS," in *",$1,"*) true ;; *) false ;; esac; }   # chosen by --boards
bdone() { [ "$(cat "$W/boards/$1/done" 2>/dev/null)" = "${MC:-}" ] && [ -n "${MC:-}" ]; }        # finished clean at this measuring commit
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
    # the wear budget: the writes this plan can make (each bench bundle and each code location's stress bundle once per
    # board, if the board does not hold it already; and in an ISR campaign each location but the last of its smoke once
    # more: the smoke runs them backwards and ends where the real campaign begins, which then writes the others again;
    # tools-v1.21.36), printed into status before any write; refused above the cap
    total=0; : > "$W/writes.txt"
    while IFS=$'\t' read -r LB FB BADS CFGS CODES MPCFGS MPCODES; do
        bsel "$LB" || continue
        bdone "$LB" && { echo "$LB: done earlier at ${MC:0:8}: not run again" >> "$W/writes.txt"; continue; }
        [ "$CODES" = - ] && CODES=; [ "$MPCODES" = - ] && MPCODES=
        nb=0; [ -n "$BADS" ] && nb=$(awk -v b="$FB" '$1 == b {print $2}' "$W/host/bundles-run.txt" | tr ',' '\n' | grep -c .)
        nc=0; for g in ${CFGS//;/ }; do gn=${g%@*}; case " ${SKIPISR//,/ } " in *" $LB:${gn//,/_} "*) continue ;; esac; [ "$g" = "${g#*@}" ] || nc=$((nc + 2 * $(echo "${g#*@}" | tr '+' ' ' | wc -w) - 1)); done; nm=$(echo ${MPCODES//,/ } | wc -w); n=$((nb + nc + nm)); total=$((total + n))
        echo "$LB: up to $n writes (bench bundles ${nb}; ISR stress at ${CODES:-none}; MP stress at ${MPCODES:-none})" >> "$W/writes.txt"
    done < "$W/boards.plan"
    echo "in total: up to $total writes (the cap: $MAXW)" >> "$W/writes.txt"
    cat "$W/writes.txt" | tee -a "$W/update.log"
    [ "$total" -le "$MAXW" ] || die "the plan can make $total writes, above the cap of $MAXW ($W/writes.txt): --max-writes N to raise it"
    rm -f "$W/STOP"   # a board's directory is emptied only when that board runs (below); a done board's stays
    pids=()
    while IFS=$'\t' read -r LB FB BADS CFGS CODES MPCFGS MPCODES; do
        bsel "$LB" || continue; bdone "$LB" && continue
        if [ "$FB" = rp2350 ]; then for p in "${pids[@]}"; do wait "$p"; done; [ -e "$W/STOP" ] && break; fi
        BW=$W/boards/$LB; mkdir -p "$BW"   # update-board.sh empties only the steps it reruns (its step markers)
        git -C "$REPO" worktree add -q --detach "$W/m-$LB" "$MC" 2>/dev/null || git -C "$W/m-$LB" checkout -q --detach "$MC" || die "worktree m-$LB"
        # only the library checkout and this board's bench bundles: no other board's build state (item 54)
        BB=$W/m-$LB/firmware/nrf5340-rb-bench/build; rm -rf "${BB:?}"; mkdir -p "$BB/v2"
        cp -a "$T/firmware/nrf5340-rb-bench/build/libs" "$BB/" || die "the library checkout for $LB"
        [ -d "$T/firmware/nrf5340-rb-bench/build/gen" ] && cp -a "$T/firmware/nrf5340-rb-bench/build/gen" "$BB/"
        [ -d "$T/firmware/nrf5340-rb-bench/build/v2/$FB" ] && cp -a "$T/firmware/nrf5340-rb-bench/build/v2/$FB" "$BB/v2/"
        # 30 s between the boards' starts: their probes do not all open in the same second (the G474's option read
        # timed out once with five starting together, 2026-12-16)
        [ ${#pids[@]} -gt 0 ] && [ "$FB" != rp2350 ] && sleep 30
        # --skip-isr B:group,...: these boards' ISR groups stay at their stored dates (the reviewer, lwrb 2026-12-16)
        VL_SKIP_ISR="${SKIPISR//,/ }" setsid bash "$HERE/update-board.sh" "$W" "$LB" "$FB" "$BADS" "$CFGS" "$CODES" "$MPCFGS" "$MPCODES" > "$BW/run.out" 2>&1 &
        pids+=($!)
    done < <(awk -F'\t' '$2 != "rp2350"' "$W/boards.plan"; awk -F'\t' '$2 == "rp2350"' "$W/boards.plan")
    for p in "${pids[@]}"; do wait "$p"; done
    [ -e "$W/STOP" ] && exit 3
    left=$(while IFS=$'\t' read -r LB _; do bdone "$LB" || echo "$LB"; done < "$W/boards.plan" | paste -sd,)
    if [ -n "$left" ]; then echo "$(date -u +%FT%TZ) boards done so far; still to run: $left (--boards, or none for all)" | tee -a "$W/update.log"; exit 4; fi
    exit 0
