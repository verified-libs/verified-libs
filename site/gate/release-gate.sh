#!/bin/bash
# The release gate of the branch model (site branch): everything a release tree must pass that no library's own check
# sees. Run on the lab host; nothing is pushed or published.
#   release-gate.sh TREE OUT --lab LAB [--repo GIT --commit RELEASE_COMMIT --held-branches FILE] [--no-ledgers]
# TREE: the release tree (RELEASE at its root); OUT: a new directory for the site and the logs; LAB: the lab's checkout
# (its lists: site/embargo.txt, site/held-names.txt, lab/held/findings-register.tsv, lab/held/output-lock-allow.tsv;
# units/ for the prose counts; lab/tools/output-lock.py and prose_counts.py). --repo/--commit/--held-branches: the
# release commit's parents are checked against RELEASE and no held branch's tip is in its history (without them that
# step says so and is not run). --no-ledgers: a tree without the libraries' ledgers (a stand-in): that step says so.
# --contract-same-as REV (with --repo): the contract step also proves site/data/contract.json byte-identical to REV's
# (once, on the first full release: bbfebf3, the pages before the model).
# --previous PREV_TREE [--public-changes LIST]: the public-tree step compares the release tree, as the steps before it
# made it, with the previous public tree (site/gate/public_tree.py; the first release: the export of bbfebf3, then the
# previous release's tree). The reviewed list of the paths dropped or changed: the tree's site/gate/public-tree-changes.tsv
# (public) and LIST (default LAB/lab/held/public-tree-changes.tsv: the rows about held libraries' paths). Without
# --previous that step fails: no release passes unseen.
# The old chain's checks on the way to a publication, kept (the reviewer's ruling, 2026-12-07; the table:
# ~/vl-scratch/review/old-checks-vs-gate.md): licence (site/gate/licence.py: the GPL-3.0-only files both ways; the
# header list is held: --gpl-headers FILE, else read from --repo's held helper branch), site-links (site/check_links.py
# on the built site), session-names (site/gate/session_names.py over the tree and the site), history (site/gate/
# history.py: what pushing the branches publishes beyond the tree; --public REV, default d88de5b, what is public
# already), word-grep (publish.sh's grep of the embargoed words and held names, no allow rows), lists (site/gate/
# lists.py: the old pre-flight's 1b, no rule list weakened since --lists-base REV, default bbfebf3, unless
# lab/held/lists-reviewed.tsv has it), repeat (the tools tag's message holds test_ground.sh's pass line: the repeat by
# the ledger from a public clone; no build), ground (site/gate/ground_sample.py: the tree's own lab/tools/ground.py, run
# on the tree itself, finds a ground for one record of every series a reader rebuilds), generated-same (site/gate/generated_same.py: no committed file differs from
# what join-pages, contract and generators make of the tree; the release makes them with site/gate/regenerate.sh).
# A step whose input is missing fails.
# --only STEP,STEP: run only those steps (site/gate/test-release-gate.sh, the gate's own test).
# Every step runs, with its wall time; the gate exits 1 if any step fails, 0 if all pass.
set -u
TREE=$(realpath "${1:?TREE}"); OUT=${2:?OUT}; shift 2
LAB= REPO= COMMIT= HELD= LEDGERS=1 ONLY= SAME= PREV= CHANGES= GPL= PUBLIC=d88de5b LISTS_BASE=bbfebf3
while [ $# -gt 0 ]; do case $1 in
    --lab) LAB=$(realpath "$2"); shift 2;; --repo) REPO=$2; shift 2;; --commit) COMMIT=$2; shift 2;;
    --held-branches) HELD=$2; shift 2;; --contract-same-as) SAME=$2; shift 2;; --no-ledgers) LEDGERS=0; shift;;
    --previous) PREV=$(realpath "$2"); shift 2;; --gpl-headers) GPL=$(realpath "$2"); shift 2;; --public) PUBLIC=$2; shift 2;; --lists-base) LISTS_BASE=$2; shift 2;; --public-changes) CHANGES=$(realpath "$2"); shift 2;; --only) ONLY=",$2,"; shift 2;;
    *) echo "unknown option $1"; exit 2;; esac; done
[ -n "$LAB" ] || { echo "--lab is needed (the lists of the output lock)"; exit 2; }
# the output lock names a hit <DIR's name>/<path> and its allow rows are written for tree/... and site/...
[ "$(basename "$TREE")" = tree ] || { echo "the release tree's directory must be named tree (the output lock's allow rows)"; exit 2; }
[ -e "$OUT" ] && { echo "$OUT exists"; exit 2; }
mkdir -p "$OUT/logs"; OUT=$(realpath "$OUT")
export HOME="$OUT/home" LC_ALL=C; mkdir -p "$HOME"     # nothing from a home directory (no ~/lab-runs)
cd "$TREE" || exit 2
fails=0; t0=$(date +%s.%N)
step() {   # step NAME CMD...: run, time, log (--only a,b: only those steps; for the gate's own test)
    local name=$1; shift; local s=$(date +%s.%N)
    if [ -n "$ONLY" ] && [[ "$ONLY" != *",$name,"* ]]; then return 0; fi
    "$@" > "$OUT/logs/$name.log" 2>&1; local rc=$?
    local secs=$(echo "$(date +%s.%N) - $s" | bc)
    if [ $rc = 0 ]; then printf 'ok   %-26s %7.1f s\n' "$name" "$secs"
    else printf 'FAIL %-26s %7.1f s  rc %s: %s\n' "$name" "$secs" "$rc" "$(tail -1 "$OUT/logs/$name.log" | cut -c1-160)"; fails=$((fails + 1)); fi
}
note() { printf 'note %-26s %s\n' "$1" "$2"; }
release_file() {   # LAYOUT.md: tools <tag> <commit> / site <commit> / lib <lib> <commit> <tag> / archive <name> <commit>
    [ -f RELEASE ] || { echo "no RELEASE"; return 1; }
    [ "$(grep -cE '^tools [^ ]+ [0-9a-f]{7,40}$' RELEASE)" = 1 ] || { echo "not one tools line"; return 1; }
    [ "$(grep -cE '^site [0-9a-f]{7,40}$' RELEASE)" = 1 ] || { echo "not one site line"; return 1; }
    local bad=$(grep -vE '^(tools [^ ]+ [0-9a-f]{7,40}|site [0-9a-f]{7,40}|lib [^ /]+ [0-9a-f]{7,40} [^ ]+|archive [^ ]+ [0-9a-f]{7,40})$' RELEASE)
    [ -z "$bad" ] || { echo "lines not of the form: $bad"; return 1; }
    echo "$(grep -c '^lib ' RELEASE) libraries, tools $(awk '$1=="tools"{print $2}' RELEASE)"
}
ledgers() {   # every unit of every RELEASE library passed its own check at the tools tag RELEASE names: one ledger per
    # unit (LAYOUT.md: libs/<lib>/<kind>/<unit>/ledger.tsv, copied by the release to records/ledger/libs/<lib>/<kind>/<unit>.tsv)
    local n=0 bad=0 lib tag u f
    while read -r _ lib _ tag; do
        local units=$(cd libs/"$lib" 2>/dev/null && ls -d */*/unit.tsv 2>/dev/null | sed 's|/unit.tsv$||')
        [ -n "$units" ] || { echo "$lib: no unit (libs/$lib/<kind>/<unit>/unit.tsv) in the tree"; bad=$((bad + 1)); continue; }
        for u in $units; do
            f=records/ledger/libs/$lib/$u.tsv
            if [ ! -f "$f" ]; then echo "$lib: no ledger $f"; bad=$((bad + 1)); continue; fi
            # columns: record, image checksum, measured with, rebuilds identical at, tools tag, flash, ELF, wall s, date
            local lines=$(awk -F'\t' '!/^#/ && NF' "$f" | wc -l)
            local wrong=$(awk -F'\t' -v t="$tag" '!/^#/ && NF && ($6 != "MATCH" || $5 != t)' "$f" | wc -l)
            [ "$lines" -gt 0 ] || { echo "$lib: $f has no line"; bad=$((bad + 1)); }
            [ "$wrong" = 0 ] || { echo "$lib: $wrong ledger lines of $u not MATCH at $tag"; bad=$((bad + 1)); }
            n=$((n + 1))
        done
    done < <(grep '^lib ' RELEASE)
    echo "$n unit ledgers"; [ $bad = 0 ]
}
parents() {   # the release commit's parents are RELEASE's commits (and the release before); no held branch in it
    local want=$(awk '$1=="tools"||$1=="lib"||$1=="archive"{print $3} $1=="site"{print $2}' RELEASE | sort -u)
    local p bad=0
    for p in $(git -C "$REPO" rev-parse "$COMMIT^@"); do
        if ! grep -q "^${p:0:7}" <<<"$(for w in $want; do git -C "$REPO" rev-parse "$w"; done)" \
           && ! git -C "$REPO" cat-file -e "$p:RELEASE" 2>/dev/null; then
            echo "parent $p is no commit of RELEASE and no earlier release"; bad=$((bad + 1)); fi
    done
    while read -r b; do
        [ -n "$b" ] || continue
        if git -C "$REPO" rev-parse -q --verify "$b" >/dev/null && git -C "$REPO" merge-base --is-ancestor "$b" "$COMMIT"; then
            echo "held branch $b is in the release's history"; bad=$((bad + 1)); fi
    done < "$HELD"
    echo "parents checked"; [ $bad = 0 ]
}
generators() {
    local g
    for g in "site/crc_data.py --write" "site/crc_tables.py --write site/content/results-crc.md" "site/pools_data.py --write" \
             "site/timers_data.py --write" "site/protobuf_data.py --write" "site/protobuf_data.py --page --write" \
             "site/gen_libdata.py" "site/results_tables.py" "site/mp_table.py" "site/pools_tables.py --write site/content/results-pools.md" \
             "site/timers_tables.py --write site/content/results-timers.md" "site/kinds_page.py --write"; do
        echo "== $g"; python3 -I $g || { echo "FAILED: $g"; return 1; }
    done
}
contract() {   # site/data/contract.json from the stored run by the allow list (verify/contract/summary.py): the run names
    # held configurations, so it is kept on lab and never in the tree; its checksum must be STORED's. Without it in the
    # tree or on lab: contract.json as the tree has it (a note, as before)
    local rel lab
    rel=$(python3 -I -c "import sys; sys.path.insert(0, 'verify/contract'); import summary; print(summary.STORED['path'])") || return 1
    if python3 -I -c "import sys; sys.path.insert(0, 'verify/contract'); import summary; sys.exit(not hasattr(summary, 'STORED_RUNS'))"; then
        # a list of stored runs (tools-v1.3.5, the reviewer, 2026-12-09): each read from lab and checked against its
        # checksum by summary.py, each configuration from exactly one run; site/data/contract-run.tsv one line per run
        lab=$LAB/verify/contract
        if [ ! -f "$lab/$rel" ] && [ ! -f "verify/contract/$rel" ]; then
            echo "the stored run is neither in the tree nor on lab: contract.json as the tree has it"; return 0; fi
        [ -f "verify/contract/$rel" ] && lab=verify/contract
        python3 -I verify/contract/summary.py --stored --from "$lab" --json site/data/contract.json \
            --runs-tsv site/data/contract-run.tsv || return 1
        same_as || return 1
        return 0
    fi
    if [ -f "verify/contract/$rel" ]; then (cd verify/contract && python3 -I summary.py --stored --check); return; fi
    lab=$LAB/verify/contract/$rel
    if [ ! -f "$lab" ]; then echo "the stored run is neither in the tree nor on lab: contract.json as the tree has it"; return 0; fi
    python3 -I - "$lab" <<'PY' || return 1
import hashlib, subprocess, sys
sys.path.insert(0, "verify/contract")
import summary
s, src = summary.STORED, sys.argv[1]
if hashlib.sha256(open(src, "rb").read()).hexdigest() != s["sha256"]:
    sys.exit(f"{src}: not the stored run (its checksum differs from STORED)")
cmd = [sys.executable, "-I", "verify/contract/summary.py", src, "--commit", s["commit"], "--date", s["date"],
       "--json", "site/data/contract.json"] + (["--single"] if s["single"] else [])
rc = subprocess.run(cmd).returncode
if rc == 0:   # which run the file came from, beside it in the release tree (the reviewer's condition, 2026-12-07)
    open("site/data/contract-run.tsv", "w", encoding="utf-8").write(
        "# the stored run site/data/contract.json was made from (verify/contract/summary.py STORED): path under\n"
        "# verify/contract, sha256, commit, date; written by site/gate/release-gate.sh\n"
        f"{s['path']}\t{s['sha256']}\t{s['commit']}\t{s['date']}\n")
sys.exit(rc)
PY
    same_as
}
same_as() {   # once, on the full release: the file as the pages had it before the model (bbfebf3). With later stored runs
    # (contract.json "runs"), the file less "runs" and less the entries of every run after the first must be
    # byte-identical to it: what was there is unchanged, only the later runs' configurations are added
    [ -n "$SAME" ] || return 0
    git -C "$REPO" show "$SAME:site/data/contract.json" > "$OUT/contract-same-as.json" || return 1
    python3 -I site/gate/contract_same.py site/data/contract.json "$OUT/contract-same-as.json" "$SAME"
}
prose() { VL_TREE="$TREE" VL_LAB="$LAB" python3 -I "$LAB/lab/tools/prose_counts.py" --write \
          && VL_TREE="$TREE" VL_LAB="$LAB" python3 -I "$LAB/lab/tools/prose_counts.py" --check; }
public_tree() {   # the reviewer's rule (2026-12-07): nothing public disappears or changes at a release unseen
    [ -n "$PREV" ] || { echo "no --previous: the release tree was not compared with the previous public tree"; return 1; }
    python3 -I site/gate/public_tree.py "$PREV" "$TREE" site/gate/public-tree-changes.tsv \
        "${CHANGES:-$LAB/lab/held/public-tree-changes.tsv}"; }
licence() {   # the header list is held (the held helper branch), never in a release
    local h=$GPL
    if [ -z "$h" ] && [ -n "$REPO" ]; then
        h="$OUT/gpl-headers.txt"
        git -C "$REPO" show "refs/heads/held+protobuf:libs/held+protobuf/-/files/kinds/protobuf/held/gpl-headers.txt" > "$h" \
            || { echo "no --gpl-headers, and the held helper branch has no list"; return 2; }
    fi
    [ -n "$h" ] || { echo "no --gpl-headers and no --repo: the licence check cannot run"; return 2; }
    python3 -I site/gate/licence.py "$TREE" "$h"; }
branch_history() {
    [ -n "$REPO" ] && [ -n "$HELD" ] || { echo "no --repo/--held-branches: the branches' history was not checked"; return 2; }
    python3 -I site/gate/history.py "$REPO" "$LAB" "$HELD" --public "$PUBLIC" ${COMMIT:+--tip "$COMMIT"}; }
repeat_case() {   # the repeat case (a public clone, a record whose measured-with commit is not in it): the tools tag's
    # own run of lab/tools/model/test_ground.sh, read from the tag's message, all its cases passed; no build here (the
    # reviewer's ruling, 2026-12-07: nothing test_ground reads changes between the tag and the release)
    [ -n "$REPO" ] || { echo "no --repo: the tools tag's message cannot be read"; return 2; }
    local tag c
    read -r tag c < <(awk '$1=="tools"{print $2, $3}' RELEASE)
    [ "$(git -C "$REPO" rev-parse "$tag^{commit}" 2>/dev/null | cut -c1-${#c})" = "$c" ] || { echo "$tag is not $c"; return 1; }
    [ "$(git -C "$REPO" cat-file -t "$tag" 2>/dev/null)" = tag ] || { echo "$tag is not an annotated tag"; return 1; }
    local line; line=$(git -C "$REPO" tag -l --format='%(contents)' "$tag" | grep -E ': ok: test_ground: ([0-9]+) of \1 ')
    [ -n "$line" ] || { echo "$tag's message has no passing test_ground line"; return 1; }
    echo "$tag: $line"; }
lists() {
    [ -n "$REPO" ] || { echo "no --repo: the rule lists were not compared with $LISTS_BASE's"; return 2; }
    python3 -I site/gate/lists.py "$REPO" "$LISTS_BASE" "$LAB" "$LAB/lab/held/lists-reviewed.tsv"; }
mcp_tests() { local t; for t in mcp-server/tests/test_parity*.py mcp-server/tests/test_server*.py; do
    echo "== $t"; python3 -I "$t" || { echo "FAILED: $t"; return 1; }; done; }
site_tests() { local t; for t in site/test_*.py; do echo "== $t"; python3 -I "$t" || { echo "FAILED: $t"; return 1; }; done; }
echo "release gate of $TREE ($(date -u +%FT%TZ))"
step release-file release_file
step lists lists
step repeat repeat_case
step ground python3 -I site/gate/ground_sample.py "$TREE"
if [ $LEDGERS = 1 ]; then step ledgers ledgers; else note ledgers "not run: --no-ledgers (a tree without the libraries' ledgers)"; fi
if [ -n "$REPO" ] && [ -n "$COMMIT" ] && [ -n "$HELD" ]; then step parents parents
else note parents "not run: no --repo/--commit/--held-branches (no release commit)"; fi
# the committed files as the release made them, before the generators write into the tree (step generated-same)
python3 -I site/gate/generated_same.py snapshot . "$OUT/logs/committed-files.tsv" > "$OUT/logs/committed-files.log" 2>&1
step join-pages python3 -I site/gate/join_pages.py
step contract contract
step generators generators
step generated-same python3 -I site/gate/generated_same.py compare . "$OUT/logs/committed-files.tsv"
step prose-counts prose
step public-tree public_tree
step repo-links python3 -I site/gate/repo_links.py "$TREE"
step page-build python3 -I site/build.py "$OUT/site"
step site-links python3 -I site/check_links.py "$OUT/site" "$TREE"
step licence licence
step session-names python3 -I site/gate/session_names.py "$LAB/site/session-names.txt" "$TREE" "$OUT/site"
step history branch_history
step mcp-tests mcp_tests
step site-tests site_tests
step output-lock python3 -I "$LAB/lab/tools/output-lock.py" "$TREE" "$OUT/site"
step word-grep bash site/gate/word_grep.sh "$LAB" "$TREE" "$OUT/site"
printf '%d step(s) failed; %.1f s in all\n' "$fails" "$(echo "$(date +%s.%N) - $t0" | bc)"
[ $fails = 0 ]
