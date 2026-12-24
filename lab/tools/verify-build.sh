#!/bin/bash
# Rebuild the firmware of a result record and compare it with the record's
# fw_sha256: does the published number come from the code the record names?
# No board is needed and none is touched.
#
# Usage: lab/tools/verify-build.sh RECORD.json [RECORD.json ...]
#   Records of the benchmark (*-rb-bench-*), the ISR stress test
#   (*-rb-stress-*) and the two-interrupt stress test (*-rb-mp-stress-*).
#   Records of benchmark version 2 (records/bench-v2/<board>/<adapter>.json,
#   one image per configuration) are handed to
#   firmware/nrf5340-rb-bench/oneverify.sh, which says how they are compared.
#
# How: the source of the record's commit (source_commit / bench_commit) is
# copied into a fresh directory, from git (git archive) when the repository
# has that commit, or from a tree without history (the public export) whose
# EXPORTED_FROM file names it or whose SAME_SOURCES file lists it (a commit
# with the same firmware/ as the exported one: the records are committed
# after the commit they were made at). That commit's own run.sh then builds the
# firmware with the record's settings (board, set, mode, code location,
# optimisation, compiler, memcpy, extra -D flags), in the toolchain image the
# record names. run.sh stops at the first board access: PATH starts with a
# probe-rs (and openocd) that only exits with an error, so the build steps
# are exactly the ones the lab ran and the board steps never run.
# The image must be present locally under the record's name
# (toolchain/README.md has the recipes); its /etc/verified-libs/toolchain.json
# is compared with the record's "toolchain" too.
#
# Environment:
#   VL_REPO       repository or exported tree to take the source from
#                 (default: the one this script is in)
#   VL_LIBS_FROM  a firmware/nrf5340-rb-bench/build/libs directory to copy
#                 the library clones from before fetching (saves the
#                 downloads; fetch-libs.sh still checks out and verifies
#                 every pinned commit)
#   VL_COMMIT     the commit for records that do not name one (records
#                 before 2026-11-12 20:16 CET: the campaign's commit); used
#                 only when the record has no commit field, and reported
#   VL_TREE=1     build from the tree at hand (REPO: what is committed at
#                 HEAD, or an exported tree as it is) instead of from the
#                 record's commit: does this tree still build the image
#                 the record was measured from (method.html#log-2026-11-22-same-image)? For
#                 a stress record that differs, the libraries whose images
#                 differ are named; the others still match.
#   VL_KEEP=1     keep the build directory (it is printed)
# Exit: 0 if every record matched, 1 if one did not, 2 if one could not be
# checked (dirty or unknown commit, commit not available, missing image,
# build failed).
set -uo pipefail
export LC_ALL=C
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${VL_REPO:-$(cd "$HERE/../.." && pwd)}
[ $# -ge 1 ] || { sed -n '2,30p' "$0"; exit 2; }
command -v jq >/dev/null && command -v podman >/dev/null || { echo "needs jq and podman" >&2; exit 2; }

TMPROOT=${TMPDIR:-/tmp}
STUB=$(mktemp -d "$TMPROOT/vl-verify-stub.XXXXXX")
for t in probe-rs openocd; do
    printf '#!/bin/sh\necho "verify-build: no board access (%s)" >&2\nexit 97\n' "$t" > "$STUB/$t"
    chmod +x "$STUB/$t"
done
trap 'rm -rf "${STUB:?}"' EXIT

worst=0
note() { [ "$1" -gt "$worst" ] && worst=$1; }

# One image per library (images.kind per_library, both stress tests; the reviewer's ruling of 2026-12-14): every image
# the record names is rebuilt alone, at the base and in the bundle the record gives it (run.sh AT_BASES, common/bundle.py
# --at), from whatever this tree holds: a library whose sources are not here is named absent. A bundle (boot stub and
# images) is put together and compared only when the record names every image of it (AT_WHOLE: a campaign's own record,
# not a member's copy, firmware/common/member_record.py) and all of them were built; otherwise it is reported.
atbases() {
    env+=(AT_BASES="$(jq -r '.images.libs | to_entries | sort_by(.key | tonumber)
                            | map("\(.key)=\(.value.base):\(.value.bundle)") | join(",")' "$rec")")
    [ "$(jq -r '(.member_copy == null) and (([.images.bundles[].libs[] | tostring] - (.images.libs | keys)) | length == 0)' "$rec")" = true ] \
        && env+=(AT_WHOLE=1)
}

verify_one() {
    local rec=$1 base kind board mode commit img tree fwdir elf want got code runsh=run.sh
    base=$(basename "$rec" .json)
    case "$base" in
        *-rb-mp-stress-*) kind=mp ;;
        *-rb-stress-*|*-rb-nordic-stress-*) kind=stress ;;
        *-rb-bench-*)     kind=bench ;;
        *) echo "$base: not a benchmark or stress record"; return 2 ;;
    esac
    board=${base%%-rb-*}
    want=$(jq -r '.fw_sha256 // empty' "$rec")
    commit=$(jq -r '.source_commit // .bench_commit // empty' "$rec")
    local given=""
    if [ -z "$commit" ] && [ -n "${VL_COMMIT:-}" ]; then commit=$VL_COMMIT; given=" (commit given by VL_COMMIT, not in the record)"; fi
    img=$(jq -r '.toolchain_image // empty' "$rec")
    [ -n "$want" ] || { echo "$base: no fw_sha256"; return 2; }
    case "$commit" in
        "") echo "$base: the record names no commit (older record: set VL_COMMIT from its campaign)"; return 2 ;;
        unknown|*+dirty) echo "$base: commit '$commit' cannot be rebuilt (unknown, or uncommitted changes)"; return 2 ;; esac
    podman image exists "$img" || { echo "$base: toolchain image $img not present (see toolchain/README.md)"; return 2; }

    tree=$(mktemp -d "$TMPROOT/vl-verify.XXXXXX")
    local src="$commit"
    if [ "${VL_TREE:-0}" = 1 ]; then
        # The tree at hand, whatever commit the record names: what is
        # committed at HEAD if REPO is a git repository, else REPO as it is.
        if [ "$(git -C "$REPO" rev-parse --show-toplevel 2>/dev/null)" = "$REPO" ]; then
            git -C "$REPO" archive HEAD | tar -x -C "$tree"
            src="this tree at $(git -C "$REPO" rev-parse --short=12 HEAD), record made at $commit"
        else
            cp -a "$REPO/." "$tree/"
            src="this tree, record made at $commit"
        fi
    elif git -C "$REPO" cat-file -e "$commit^{commit}" 2>/dev/null; then
        git -C "$REPO" archive "$commit" | tar -x -C "$tree"
    elif { [ -f "$REPO/EXPORTED_FROM" ] && [ "$(cut -c1-12 "$REPO/EXPORTED_FROM")" = "${commit:0:12}" ]; } \
         || { [ -f "$REPO/SAME_SOURCES" ] && grep -qx "${commit:0:12}" "$REPO/SAME_SOURCES"; }; then
        cp -a "$REPO/." "$tree/"
    elif pub=$(jq -r --arg c "${commit:0:12}" '.series[] | select(.commit[0:12] == $c) | .public_commit' "$REPO/records/archived.json" 2>/dev/null) \
         && [ -n "$pub" ]; then
        # an archived series: its sources are those of the public commit it was published as
        if git -C "$REPO" cat-file -e "$pub^{commit}" 2>/dev/null; then
            git -C "$REPO" archive "$pub" | tar -x -C "$tree"
            src="$commit, archived series, public commit ${pub:0:12}"
        else
            echo "$base: commit $commit is of an archived series (records/archived.json): this needs the history of the public repository, where it is commit ${pub:0:12}"
            rm -rf "${tree:?}"; return 2
        fi
    elif [ -f "$REPO/RELEASE" ] && a=$(awk '$1 == "archive" && $2 == "v1" {print $3}' "$REPO/RELEASE") && [ -n "$a" ]; then
        # a release: version 1's records have no ledger; their sources are archive v1's. The stress records: the
        # release's own tools hold the stress tests (from tools-v1.4; lab/tools/model/from-archive.txt), so this tree
        # rebuilds them (VL_TREE=1), the flash bytes and addresses deciding; archive v1's tree rebuilds their ELFs
        if [ "$kind" = stress ] || [ "$kind" = mp ]; then
            echo "$base: commit $commit is not in $REPO; a stress record: rebuild it from this tree, VL_TREE=1 bash lab/tools/verify-build.sh ${rec#"$REPO"/} (the flash bytes and addresses decide), or its ELFs from archive v1's frozen tree: git -C $REPO worktree add ../vl-archive-v1 $a && cd ../vl-archive-v1 && VL_TREE=1 bash lab/tools/verify-build.sh ${rec#"$REPO"/}"
        else
        echo "$base: commit $commit is not in $REPO; this record is archive v1's, whose frozen tree is its source: git -C $REPO worktree add ../vl-archive-v1 $a && cd ../vl-archive-v1 && VL_TREE=1 bash lab/tools/verify-build.sh ${rec#"$REPO"/}"
        fi
        rm -rf "${tree:?}"; return 2
    else
        echo "$base: commit $commit is not in $REPO"; rm -rf "${tree:?}"; return 2
    fi
    if [ -n "${VL_LIBS_FROM:-}" ] && [ -d "$VL_LIBS_FROM" ]; then
        mkdir -p "$tree/firmware/nrf5340-rb-bench/build"
        cp -a "$VL_LIBS_FROM" "$tree/firmware/nrf5340-rb-bench/build/libs"
    fi

    # The record's settings as run.sh's environment and argument.
    local opt lto comp memcpy set loc flags env arg mpc
    opt=$(jq -r '.opt // "-O2"' "$rec")
    # MP_CONTROL: a record without mp_control (made before tools-v1.7) was built with the earlier two-interrupt control
    mpc=$(jq -r '.mp_control // "earlier"' "$rec")
    lto=$(jq -r 'if .lto == true then 1 else 0 end' "$rec")
    comp=$(jq -r '.compiler_libs // "gcc"' "$rec"); comp=${comp%% *}; [ "$comp" = arm-none-eabi-gcc ] && comp=gcc
    loc=$(jq -r '.code_location // "flash"' "$rec")
    flags=$(jq -r '.build_flags // ""' "$rec")
    case $kind in
        bench)
            set=$(jq -r '.set // "spsc"' "$rec")
            case "$(jq -r '.memcpy // ""' "$rec")" in
                "newlib memcpy-stub"*) memcpy=stub ;; "Rust compiler_builtins"*) memcpy=rust ;; *) memcpy=newlib ;; esac
            env=(SET="$set" MEMCPY="$memcpy" SHIFT="$(jq -r '.shift // 0' "$rec")"); arg=$loc
            fwdir=firmware/nrf5340-rb-bench; elf=build/$loc/fw.elf ;;
        stress)
            mode=${base#*-rb-stress-}; mode=${mode#*-rb-nordic-stress-}; mode=${mode%-*}
            # build_flags is the mode's -D flags followed by STRESS_PARAMS
            local sp="" tok
            for tok in $flags; do
                case "$tok" in -DBLOCK_MODE=1|-DDMA_MODE=1|-DSMP_MODE=1|-DSWEEP_MODE=1|-DSWEEP_MODE=2) ;; *) sp="$sp $tok" ;; esac
            done
            # params_at_runtime (since 2026-11-15): one image for every mode,
            # build_flags holds only what was compiled in
            # images.kind per_library (since 2026-11-15): one image per
            # library, fw_sha256 is that of build/bundle.json (it lists every
            # image's sha256; a mismatch names the libraries below)
            local ims=one; elf=build/fw.elf
            # images.kind combined (since 2026-11-17): the same images in one
            # bundle with the MP test's (run.sh IMAGES=combined)
            case "$(jq -r '.images.kind // ""' "$rec")" in
                per_library) ims=per_lib; elf=build/bundle.json ;;
                combined) ims=combined; elf=build/bundle.json ;; esac
            env=(CODE="$loc" STRESS_PARAMS="${sp# }" IMAGES="$ims"
                 PARAMS_AT_RUNTIME="$(jq -r 'if .params_at_runtime == true then 1 else 0 end' "$rec")"); arg=$mode
            # a campaign in parts (per_lib.bundle_of_libs, 2026-12-01: the bundle holds only the part's libraries,
            # so their places differ from the whole bundle's) and library 41's two-core image (per_lib.xcore,
            # 2026-12-02): run.sh's LIBS (the libraries run: the record's images less not_run), LIBS_BUNDLE,
            # CAMPAIGN_PART and XCORE as the run had them; PER_LIB and UART_TTY only so run.sh takes them (the
            # build is done before the serial port is opened). Only when the record carries them.
            local lb xc
            lb=$(jq -r 'if .per_lib.bundle_of_libs == true then 1 else 0 end' "$rec")
            xc=$(jq -r 'if .per_lib.xcore == true then 1 else 0 end' "$rec")
            if [ "$lb" = 1 ] || [ "$xc" = 1 ]; then
                env+=(PER_LIB=1 UART_TTY=/dev/null
                      LIBS="$(jq -r '([.images.libs | keys[] | tonumber] - (.per_lib.not_run // [])) | sort | map(tostring) | join(",")' "$rec")")
                [ "$lb" = 1 ] && env+=(LIBS_BUNDLE=1 CAMPAIGN_PART="$(jq -r '.per_lib.part // ""' "$rec")"
                                       BUNDLE_LIBS="$(jq -r '.per_lib.bundle_libs // [] | map(tostring) | join(",")' "$rec")")
                # a two-core record is made by the two-core copy of run.sh (run_xcore.sh, the reviewer's ruling of
                # 2026-12-03: library 41 and XCORE=1 are in that copy alone, run.sh stays at 40 libraries); until
                # 2026-12-06 this called run.sh, which stops at "LIBS: 41 is not a library index" (exit 3)
                [ "$xc" = 1 ] && { env+=(XCORE=1); runsh=run_xcore.sh; }
            fi
            # the bench's own rows (per_lib.own, OWN=1 since 2026-12-09) and Nordic's library (its records
            # *-rb-nordic-stress-*, NORDIC=1, the nRF5 SDK from NRF5_SDK as run.sh takes it)
            [ "$(jq -r '.per_lib.own // false' "$rec")" = true ] && env+=(OWN=1)
            # the bipartite buffers (per_lib.bip, BIP=1 since tools-v1.9): libraries 45-46
            [ "$(jq -r '.per_lib.bip // false' "$rec")" = true ] && env+=(BIP=1)
            # one more configuration (per_lib.dq, DQ=1 since the version after tools-v1.15): library 47
            [ "$(jq -r '.per_lib.dq // false' "$rec")" = true ] && env+=(DQ=1)
            # micoring's three further SPSC modes (per_lib.mi, MI=1): libraries 48-50
            [ "$(jq -r '.per_lib.mi // false' "$rec")" = true ] && env+=(MI=1)
            { case "$base" in *-rb-nordic-stress-*) true ;; *) false ;; esac || [ "$(jq -r '.per_lib.nordic // false' "$rec")" = true ]; } \
                && env+=(NORDIC=1 NRF5_SDK="${NRF5_SDK:-}")
            [ "$ims" = per_lib ] && [ "$runsh" = run.sh ] && atbases
            fwdir=firmware/nrf5340-rb-stress ;;
        mp)
            mode=${base#*-rb-mp-stress-}; mode=${mode%-*}
            # the name goes on after the mode: -extra, -lib<n>, -perlib,
            # -combined, and since 2026-11-17 -cov, -aim<a>w<n>, -norec
            mode=$(echo "$mode" | sed -E 's/^((smp-|oc-)?(mpsc|spmc|mpmc)).*$/\1/')
            env=(CODE="$loc" MP_PARAMS="$flags" WITH_EXTRA="$(jq -r 'if .with_extra == true then 1 else 0 end' "$rec")"); arg=$mode
            fwdir=firmware/rb-mp-stress; elf=build/fw.elf
            local only mpims
            only=$(jq -r '.only_lib // empty' "$rec")
            [ -z "$only" ] || { env+=(ONLY="$only"); elf=build/lib$only/fw.elf; }
            # per_lib (since 2026-11-17): one library per reset over the
            # serial port; UART_TTY only so run.sh gets past its check (the
            # build is done before the serial port is opened)
            mpims=$(jq -r '.per_lib.images // empty' "$rec")
            if [ -n "$mpims" ]; then
                env+=(PER_LIB=1 IMAGES="$mpims" UART_TTY=/dev/null)
                # the bench's own rows (per_lib.own, OWN=1 since 2026-12-09): a bundle of the libraries run only
                [ "$(jq -r '.per_lib.own // false' "$rec")" = true ] \
                    && env+=(OWN=1 LIBS="$(jq -r '.per_lib.libs_run | map(tostring) | join(",")' "$rec")"
                             BUNDLE_LIBS="$(jq -r '.per_lib.bundle_libs // [] | map(tostring) | join(",")' "$rec")")
                # BUNDLE_LIBS without OWN (tools-v1.6, CONFIGS): the bundle the record names, the libraries it ran
                [ "$(jq -r '.per_lib.own // false' "$rec")" != true ] && [ -n "$(jq -r '.per_lib.bundle_libs // empty' "$rec")" ] \
                    && env+=(LIBS="$(jq -r '.per_lib.libs_run | map(tostring) | join(",")' "$rec")"
                             BUNDLE_LIBS="$(jq -r '.per_lib.bundle_libs | map(tostring) | join(",")' "$rec")")
                # pxq's cross-core-lock forms (per_lib.xlock, XLOCK=1 since tools-v1.9): their MP library indices
                [ "$(jq -r '.per_lib.xlock // false' "$rec")" = true ] && env+=(XLOCK=1)
                # embassy-sync Channel (per_lib.embch, EMBCH=1 since tools-v1.10.6): MP library 18
                [ "$(jq -r '.per_lib.embch // false' "$rec")" = true ] && env+=(EMBCH=1)
                # a bundle with mode 3 (per_lib.mpmc, MPMC=1 since tools-v1.9), whatever mode the record ran
                [ "$(jq -r '.per_lib.mpmc // false' "$rec")" = true ] && env+=(MPMC=1)
                # the bounded drain (per_lib.drain_bound, DRAIN_BOUND=1 since tools-v1.10.4); without it, as built before
                [ "$(jq -r '.per_lib.drain_bound // false' "$rec")" = true ] && env+=(DRAIN_BOUND=1)
                case "$mpims" in per_lib) elf=build/bundle.json; atbases ;; combined) elf=../nrf5340-rb-stress/build/bundle.json ;; esac
            fi ;;
    esac

    # run.sh builds, then fails at its first probe-rs call (exit 97 from the stub).
    ( cd "$tree/$fwdir" && PATH="$STUB:$PATH" BOARD="$board" OPT="$opt" LTO="$lto" COMPILER="$comp" \
        OUTDIR="$tree/out" MP_CONTROL="$mpc" env "${env[@]}" bash "$runsh" "$arg" ) > "$tree/verify.log" 2>&1
    code=$?
    if [ ! -f "$tree/$fwdir/$elf" ]; then
        echo "$base: build failed ($runsh exit $code), log: $tree/verify.log"
        return 2
    fi
    got=$(sha256sum "$tree/$fwdir/$elf" | cut -d' ' -f1)
    local tc_rec tc_img tcnote=""
    tc_rec=$(jq -cS '.toolchain // empty' "$rec")
    tc_img=$(podman run --rm "$img" cat /etc/verified-libs/toolchain.json 2>/dev/null | jq -cS . 2>/dev/null)
    [ -z "$tc_rec" ] || [ "$tc_rec" = "$tc_img" ] || tcnote=" (image $img reports other tool versions than the record)"
    local r=0 keep=${VL_KEEP:-0} flash=""
    # A record of one image per library (a bundle) whose bundle.json differs: the flash bytes and addresses decide
    # (the reviewer's ruling (A), 2026-12-09, as for the bench, pools-isr, timers-isr and timers records: before, the
    # ELF checksums decided, and a tree whose ELFs differ only in their debug part, e.g. the line numbers of the
    # bench's bench.h since its declarations are one line per library, never matched a stored record). The flashed
    # thing is each bundle's ELF, one loadable segment with the boot stub and every image at its address and no debug
    # part (common/bundle.py): its checksum, its length and its libraries, and every library's address, length and
    # bundle (and its image_sha256, the bytes it puts in flash, where the record has it) must be the record's. The
    # libraries whose ELF differs are named.
    if [ "$got" != "$want" ] && [ "${elf##*/}" = bundle.json ]; then
        flash=$(python3 -I - "$rec" "$tree/$fwdir/$elf" "$kind" <<'PY'
import json, sys
whole, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
rec = whole["images"]
bad, elf = [], []
rb, gb = rec.get("bundles") or [], b.get("bundles") or []
if "at" in b:
    # rebuilt image by image at the record's bases (bundle.py --at): every image the record names that this tree
    # holds must be the record's; a member's copy names its own image and the control, and both must be here; a
    # bundle is compared when it was put together, reported otherwise
    control = {"stress": "35", "mp": "71"}[sys.argv[3]]
    absent = {str(x) for x in b["at"]["absent"]}
    copy = whole.get("member_copy") is not None
    seen = []
    for l, x in sorted((rec.get("libs") or {}).items(), key=lambda t: int(t[0])):
        if l in absent:
            if copy:
                bad.append(f"library {l}: not in this tree (a member's copy: its images must be)")
            continue
        y = (b.get("libs") or {}).get(l)
        if y is None:
            bad.append(f"library {l}: not rebuilt"); continue
        for k in ("base", "bytes", "bundle") + (("image_sha256",) if "image_sha256" in x else ()):
            if x.get(k) != y.get(k):
                bad.append(f"library {l}: {k}")
        if x.get("sha256") != y.get("sha256"):
            elf.append(f"library {l}")
        if l != control:
            seen.append(l)
    if not seen and not bad:
        bad.append("no library of the record is in this tree")
    done = {y.get("bundle"): y for y in gb}
    told = []
    for x in rb:
        y = done.get(x.get("bundle"))
        if y is None:
            told.append(str(x.get("bundle"))); continue
        for k in ("sha256", "flash_bytes", "libs"):
            if x.get(k) != y.get(k):
                bad.append(f"bundle {x.get('bundle')}: {k}")
        if x.get("boot_sha256") != y.get("boot_sha256"):
            elf.append(f"boot stub {x.get('bundle')}")
    if bad:
        print("DIFFERS " + "; ".join(bad))
    else:
        why = "a member's copy" if copy else ("absent: libraries " + ",".join(sorted(absent, key=int)) if absent else "")
        print(f"MATCH {len(seen)} library image(s) ({','.join(seen)}) and the control at their recorded addresses: the same flash "
              f"bytes; {len(rb) - len(told)} bundle(s) compared" + (f", bundle(s) {','.join(told)} reported, not put together ({why})" if told else "")
              + "; ELF file " + (f"differs outside the flashed bytes: {len(elf)} of them" if elf else "same"))
    sys.exit(0)
if not rb or len(rb) != len(gb):
    bad.append(f"bundles: {len(rb)} in the record, {len(gb)} rebuilt")
for x, y in zip(rb, gb):
    for k in ("sha256", "flash_bytes", "libs"):
        if x.get(k) != y.get(k):
            bad.append(f"bundle {x.get('bundle')}: {k}")
    if x.get("boot_sha256") != y.get("boot_sha256"):
        elf.append(f"boot stub {x.get('bundle')}")
for l, x in sorted((rec.get("libs") or {}).items(), key=lambda t: int(t[0])):
    y = (b.get("libs") or {}).get(l)
    if y is None:
        bad.append(f"library {l}: not rebuilt"); continue
    for k in ("base", "bytes", "bundle") + (("image_sha256",) if "image_sha256" in x else ()):
        if x.get(k) != y.get(k):
            bad.append(f"library {l}: {k}")
    if x.get("sha256") != y.get("sha256"):
        elf.append(f"library {l}")
if bad:
    print("DIFFERS " + "; ".join(bad))
else:
    print(f"MATCH {len(rb)} bundle(s) (boot stub and every image at its address) and {len(rec.get('libs') or {})} images: "
          f"the same flash bytes and addresses; ELF file " + (f"differs outside the flashed bytes: {len(elf)} of them" if elf else "same"))
PY
)
    fi
    if [ "$got" = "$want" ]; then
        printf '%s: MATCH\n  %s\n' "$base" "$got  ($src, $img)$tcnote$given"
    elif [ "${flash%% *}" = MATCH ]; then
        printf '%s: MATCH\n  %s\n' "$base" "$(sed 's/^MATCH //; s/; ELF file .*//' <<<"$flash")  ($src, $img)$tcnote$given"
        [[ "$flash" != *"; ELF file differs"* ]] || echo "  note: the ELF file differs ${flash##*; ELF file differs }; the flash bytes are the same, and they decide"
    else
        printf '%s: DIFFERS\n  %s\n' "$base" "record $want, rebuilt $got  ($src, $img)$tcnote$given"; r=1; keep=1
        [ -z "$flash" ] || echo "  ${flash#DIFFERS }"
        if [ -z "$flash" ] && [ "$elf" = build/bundle.json ]; then
            # per library: which images differ (the others still match)
            jq -r --slurpfile b "$tree/$fwdir/$elf" '.images.libs | to_entries[]
                | select(.value.sha256 != ($b[0].libs[.key].sha256 // "")) | "  library \(.key): image differs"' "$rec"
        fi
    fi
    if [ "$keep" = 1 ]; then echo "  build kept in $tree"; else rm -rf "${tree:?}"; fi
    return $r
}

# records of benchmark version 2 (one image per configuration) are rebuilt
# board by board, by the tool beside their build: oneverify.sh
two=(); declare -A SEEN=() SEENBY=() SEENRC=()
for rec in "$@"; do
    if case "$(jq -r '.schema // empty' "$rec" 2>/dev/null)" in rb-bench/2|rb-bench/3) true ;; *) false ;; esac; then two+=("$rec"); continue; fi
    # With VL_TREE=1 one build serves every record of the same build (a campaign's runs: one image per library for
    # every mode, the run parameters sent at run time): the record's images, bundle checksum, settings and layout
    # are the key; a record with the key of one already rebuilt here gets that rebuild's result.
    k=""
    if [ "${VL_TREE:-0}" = 1 ] && k=$(jq -cS --arg b "$(basename "$rec" .json)" '{fw_sha256, images, code_location, opt, lto,
            compiler_libs, toolchain_image, build_flags, with_extra, only_lib, params_at_runtime,
            per_lib: (.per_lib | if type == "object" then {bundle_of_libs, own, xcore, part, images, libs_run, not_run} else . end),
            board: ($b | sub("-rb-.*$"; "")), test: ($b | capture("-(?<t>rb-(mp-|nordic-)?stress)-(?<m>(smp-|oc-)?)") // null)}' "$rec" 2>/dev/null | sha256sum | cut -c1-32) \
       || k=""; [ -n "$k" ] && [ -n "${SEEN[$k]:-}" ]; then
        b=$(basename "$rec" .json); line=${SEEN[$k]}
        printf '%s: %s\n  note: the same build as %s\n' "$b" "${line#*: }" "${SEENBY[$k]}"; note "${SEENRC[$k]}"; continue
    fi
    out=$(verify_one "$rec"); rc=$?; printf '%s\n' "$out"; note $rc
    if [ "${VL_TREE:-0}" = 1 ] && [ -n "${k:-}" ]; then
        # the verdict with the lines under it, but not where its build was kept
        SEEN[$k]=$(printf '%s\n' "$out" | sed -n '/^[^ ]*: \(MATCH\|DIFFERS\)$/,$p' | grep -v '^  build kept in ' || true)
        SEENBY[$k]=$(basename "$rec" .json); SEENRC[$k]=$rc
        [ -n "${SEEN[$k]}" ] || unset "SEEN[$k]"
    fi
done
if [ ${#two[@]} -gt 0 ]; then
    VL_REPO=$REPO bash "$HERE/../../firmware/nrf5340-rb-bench/oneverify.sh" "${two[@]}"; note $?
fi
exit $worst
