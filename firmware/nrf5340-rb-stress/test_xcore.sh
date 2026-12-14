#!/bin/bash
# A test of the host side of library 41, pxq's two-core form on the RP2350 (2026-12-02; run_xcore.sh XCORE=1), on
# the two-core copies (2026-12-03: run_xcore.sh, decode_xcore.py, merge_words_xcore.py, uart_host_xcore.py,
# main_xcore.c, Makefile_xcore; the shared run.sh, decode.py, merge_words.py, ../common/uart_host.py, main.c and
# Makefile as on main) and overnight.sh's two-core passes (tools-v1.10.5: the campaign driver's copy merged back):
#   - overnight.sh GROUP_PASSES=1 (with ROTATION_SMP=1, 34 runs): the same 34 runs as the two passes in their own
#     order (mode and code location of each, the second pass's two-core modes included), grouped by code location
#     over both passes: flash, then SRAM (GROUP_ORDER=reverse: SRAM, then flash); refused without ROTATION_SMP;
#   - merge_words_xcore.py: on blocks of 40 libraries (made up, sweep and not) the same result as merge_words.py of
#     3fd09d8; a 42-library block (library 41's image) merged beside 40-library ones: each library's rows, capacity
#     and sweep arrays from its own block, library 40 zero, the length of a 42-library block; a 42-library block in a
#     40-library merge and a short block refused;
#   - run_xcore.sh refuses XCORE=1 on another board;
#   - each copy's difference from its shared original is the one kept in xcore-diffs/.
# Usage: bash test_xcore.sh    exit 0: as expected
set -uo pipefail
cd "$(dirname "$0")"
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-xcore.XXXXXX"); trap 'rm -rf "$T"' EXIT
fails=0
list() {   # BOARD [ENV...]: overnight.sh's order.tsv of a dry listing
    local board=$1; shift
    local h=$T/home-$RANDOM; mkdir -p "$h/vl-dev" "$h/lab-runs"
    env HOME="$h" BOARD="$board" DRY_LIST=1 "$@" bash overnight.sh 1 > /dev/null 2>&1
    cat "$h"/lab-runs/*/order.tsv 2>/dev/null
}
check() {   # NAME COND
    if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fails=$((fails + 1)); fi
}
codes() { awk -F'\t' '{print $NF}' | uniq | paste -sd' '; }
d=$(list pico2 ROTATION_SMP=1 NO_CACHE_OFF=1 MAX_RUNS=34)
g=$(list pico2 ROTATION_SMP=1 NO_CACHE_OFF=1 MAX_RUNS=34 GROUP_PASSES=1)
r=$(list pico2 ROTATION_SMP=1 NO_CACHE_OFF=1 MAX_RUNS=34 GROUP_PASSES=1 GROUP_ORDER=reverse)
check "two passes as before: 34 runs, groups 'flash sram flash sram'" \
    '[ "$(grep -c . <<<"$d")" = 34 ] && [ "$(codes <<<"$d")" = "flash sram flash sram" ]'
check "the second pass's modes are the two-core ones" \
    '[ "$(sed -n 18,34p <<<"$d" | cut -f3 | grep -c smp)" -gt 0 ] && [ "$(sed -n 1,17p <<<"$d" | cut -f3 | grep -c smp)" = 0 ]'
check "GROUP_PASSES: 34 runs, groups 'flash sram'" '[ "$(grep -c . <<<"$g")" = 34 ] && [ "$(codes <<<"$g")" = "flash sram" ]'
check "GROUP_PASSES reverse: groups 'sram flash'" '[ "$(codes <<<"$r")" = "sram flash" ]'
check "GROUP_PASSES: the same 34 runs (mode, code) as the two passes" \
    '[ "$(cut -f2- <<<"$d" | sort)" = "$(cut -f2- <<<"$g" | sort)" ] && [ "$(cut -f2- <<<"$d" | sort)" = "$(cut -f2- <<<"$r" | sort)" ]'
check "GROUP_PASSES: within a group the first pass, then the second, each in rotation order" \
    '[ "$(awk -F"\t" "\$4==\"flash\"" <<<"$g" | cut -f2-)" = "$(awk -F"\t" "\$4==\"flash\"" <<<"$d" | cut -f2-)" ]'
h=$T/home-n; mkdir -p "$h/vl-dev" "$h/lab-runs"
env HOME="$h" BOARD=pico2 DRY_LIST=1 GROUP_PASSES=1 MAX_RUNS=34 bash overnight.sh 1 > "$T/o" 2>&1; rc=$?
check "GROUP_PASSES without ROTATION_SMP refused (exit $rc)" '[ $rc = 2 ] && cat "$T/o" "$h"/lab-runs/*/campaign.log 2>/dev/null | grep -q "needs ROTATION_SMP"'
BOARD=stm32g474 XCORE=1 bash run_xcore.sh single > "$T/o" 2>&1; rc=$?
check "run.sh XCORE=1 on another board refused (exit $rc)" '[ $rc = 3 ] && grep -q "RP2350 only" "$T/o"'
# merge_words.py against 3fd09d8's
git show 3fd09d8:firmware/nrf5340-rb-stress/merge_words.py > "$T/old_merge.py" 2>/dev/null \
    || { echo "FAIL no merge_words.py of 3fd09d8"; exit 1; }
python3 -I - "$T" "$PWD/merge_words_xcore.py" <<'EOF' || fails=$((fails + 1))
import os, random, subprocess, sys
T, new = sys.argv[1], sys.argv[2]
old = os.path.join(T, "old_merge.py")
R, fails = 16, 0
rnd = random.Random(20261202)


def block(n, sweep, cw=1024):
    w = [0x564C5331, 0x202 if sweep else 0x002, 1, 300000, n, 2]
    w += [rnd.randrange(1 << 20) for _ in range(n * R)]
    w += [rnd.randrange(1 << 32) for _ in range(5)] + [3, 170_000_000]
    if sweep:
        w += [16, 0x08000000, cw, rnd.randrange(100)]
        w += [rnd.randrange(256) for _ in range(n)]
        w += [rnd.randrange(1 << 16) for _ in range(8 * n * 2)]
        w += [rnd.randrange(1 << 32) for _ in range(cw)]
    return w


def wr(name, w):
    p = os.path.join(T, name)
    open(p, "w").write("".join(f"{x:08x}\n" for x in w))
    return p


def rd(p):
    return [int(x, 16) for x in open(p).read().split()]


def merge(script, n, files):
    out = os.path.join(T, "out.txt")
    r = subprocess.run([sys.executable, "-I", script, str(n), out] + files, capture_output=True, text=True)
    return r.returncode, (rd(out) if r.returncode == 0 else None), r.stderr.strip()


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


for sweep in (False, True):
    t = "sweep" if sweep else "plain"
    files = [wr(f"{t}{l}.txt", block(40, sweep)) for l in range(40)]
    for tag, fs in (("all", files), ("subset", [f if l in (0, 7, 35) else "-" for l, f in enumerate(files)])):
        a, b = merge(old, 40, fs), merge(new, 40, fs)
        check(f"merge, {t}, {tag}: as 3fd09d8's", a[0] == 0 and b[0] == 0 and a[1] == b[1])
    w41 = block(42, sweep)
    fs = [files[0] if l == 0 else files[35] if l == 35 else "-" for l in range(40)] + ["-", wr(f"{t}41.txt", w41)]
    rc, m, err = merge(new, 42, fs)
    ok = rc == 0 and m[4] == 42 and len(m) == len(w41)
    if ok:
        b0, b35 = rd(files[0]), rd(files[35])
        ok = (m[6:6 + R] == b0[6:6 + R] and m[6 + 35 * R:6 + 36 * R] == b35[6 + 35 * R:6 + 36 * R]
              and m[6 + 40 * R:6 + 41 * R] == [0] * R and m[6 + 41 * R:6 + 42 * R] == w41[6 + 41 * R:6 + 42 * R])
        if sweep:
            q40, q42 = 6 + 40 * R + 7, 6 + 42 * R + 7
            cap40, cap42 = q40 + 4, q42 + 4
            ok = ok and m[cap42 + 0] == b0[cap40 + 0] and m[cap42 + 41] == w41[cap42 + 41] and m[cap42 + 40] == 0
            for k in range(8):
                a40, a42 = cap40 + 40 + k * 80, cap42 + 42 + k * 84
                ok = ok and m[a42 + 70:a42 + 72] == b35[a40 + 70:a40 + 72] and m[a42 + 82:a42 + 84] == w41[a42 + 82:a42 + 84]
            cov = cap42 + 42 + 8 * 84
            c0, c35, c41 = (x[-1024:] for x in (b0, b35, w41))
            ok = ok and m[cov:] == [a | b | c for a, b, c in zip(c0, c35, c41)]
    check(f"merge, {t}: a 42-library block beside 40-library ones ({err})", ok)
    bad = ["-"] * 40
    bad[3] = fs[41]
    rc, _, err = merge(new, 40, bad)
    check(f"merge, {t}: a 42-library block in a 40-library merge refused ({err})", rc != 0)
    bad = ["-"] * 40
    bad[1] = wr("short.txt", rd(files[1])[:-3])
    rc, _, err = merge(new, 40, bad)
    check(f"merge, {t}: a short block refused ({err})", rc != 0)
sys.exit(1 if fails else 0)
EOF
# each two-core copy against its shared original: the difference must be the one kept in xcore-diffs/ (so a change to
# the original or to the copy shows here, the reviewer's ruling 2026-12-03)
for p in "run.sh run_xcore.sh" "decode.py decode_xcore.py" "merge_words.py merge_words_xcore.py" \
         "../common/uart_host.py uart_host_xcore.py" "main.c main_xcore.c" \
         "Makefile Makefile_xcore"; do
    set -- $p; orig=$1 copy=$2
    diff -u --label "$orig" --label "$copy" "$orig" "$copy" > "$T/now.diff"
    check "$copy: its difference from $orig is the one in xcore-diffs/$copy.diff" 'cmp -s "$T/now.diff" "xcore-diffs/$copy.diff"'
done
echo "$fails cases not as expected"
[ $fails = 0 ]
