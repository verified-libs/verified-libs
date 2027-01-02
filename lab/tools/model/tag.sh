#!/bin/bash
# tag.sh TAG [--note FILE]: tag a tools version (LAYOUT.md, the owner, 2026-12-07 evening; one command from tools-v1.20.0,
# the reviewer, 2026-12-15): on its static checks and tests, without rebuilding the records. A library tests the tools
# when it takes them (its roll: check-lib.sh with readinv on its own builds); a full or partial rebuild of every record
# (prove.sh) is an option run on demand, not a condition of a tag. Run from a checkout of the tools branch's tip; the
# repository is that checkout's. TOOLS_REF is refs/heads/tools, PREV_TAG the newest tools-v* tag, the pushable list
# lab/model/pushable.txt of the lab branch.
#   host: the lab branch's lab/model/host-env.sh (if present) is sourced (TMPDIR, NRF5_SDK, the kinds' VL_*_LIBS_FROM,
#     VL_LIB_MIRROR, VL_HOST_LOCK and a hostjob function): with VL_HOST_LOCK the whole run holds that lock, and under
#     hostjob it runs capped (lab/notes/host-jobs.md); no host path is in the tools;
#   history: site/gate/history.py of the site branch on the commits PREV_TAG..TOOLS_REF (--no-branches --tip --public):
#     a message the release gate would refuse (a private hash, a held name) refuses the tag before anything else;
#   static checks, on the parts of TOOLS_REF and every library, held and helper branch's last commit in REPO:
#     linescan.py (no line of one owner names another's file, pin or generated code), refscan.py (no tools script names
#     a file of the lab or of a library, every library branch, in the release or not, but the reviewed list), hostside.py (every host-side file changed since PREV_TAG
#     has a reviewed row in proofs/TAG-host-side.tsv; VL_HOSTSIDE_BASE_TREE: since a whole tree instead, once),
#     carried.py (each proof proofs/TAG-carried.tsv carries: no build input of its series changed since, but reviewed
#     host-side files; tools-v1.4.2);
#   the model tools' own tests (no builds): test_split_join, test_ledger, test_stays, test_linescan, test_readinv, test_refscan,
#     test_hostside, test_verifyline, test_carried;
#   the tests of tag-tests.tsv (one per line: a script of this directory and its arguments; test_ground.sh must be one
#     of them, from tools-v1.3.3), run from the checkout, with their trees made here: {RELEASE} the newest release-*
#     tag's tree, {TIPS} a release-style tree of TOOLS_REF with every pushable library branch at its tip, {HELD} the
#     same with every library and held helper branch (release.sh TREE_ONLY=1; a library that has not rolled to TAG's
#     owner moves gets them laid over, moves/TAG.carry.tsv), {FIX:<name>} a frozen test tree (refs/fixtures/<name>:
#     the trees the tests were written against, kept in the repository), {REPO} the repository; the library mirror's environment
#     from the joined tree (lib-mirror.py env);
#   short path: when every path TOOLS_REF changes since PREV_TAG matches data-paths.txt (results, proofs, text), the
#     tests of tag-tests.tsv are not run, and the message says so.
# Every one must pass; then the annotated tag TAG is set on TOOLS_REF with the results as its message. Exit 0 tagged,
# 1 a check or test failed (no tag), 2 could not run. --note FILE: its text goes into the tag message before the
# results (a change of what a check decides). Environment: WORK (default a new directory under ${TMPDIR:-/tmp}).
set -u
# the tag is made as the project whatever git's own identity is (the reviewer, 2026-12-08: the tags up to tools-v1.3.1
# carried git's default, a personal address), and its tagger is checked
PROJ_NAME=verified-libs PROJ_EMAIL=contact@verified-libs.org
export LC_ALL=C   # sort and comm in one byte order (the lists of paths below)
[ $# -ge 1 ] && [[ $1 == tools-v* ]] || { sed -n '2,32p' "$0" >&2; exit 2; }
tag=$1; shift; note=
[ "${1:-}" = --note ] && { note=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); shift 2; }
[ $# = 0 ] || { echo "tag: unknown arguments: $*" >&2; exit 2; }
M0=$(cd "$(dirname "$0")" && pwd)
repo=$(git rev-parse --path-format=absolute --git-common-dir) || exit 2
ref=${TOOLS_REF:-refs/heads/tools}   # TOOLS_REF: a local ref for a trial (with TAG_DRY=1: every check and test, no tag)
if [ -z "${VL_TAG_INNER:-}" ]; then
    # the host's environment, lock and cap (lab), then this script again inside them
    if env_text=$(git -C "$repo" show refs/heads/lab:lab/model/host-env.sh 2>/dev/null); then
        envf=$(mktemp "${TMPDIR:-/tmp}/tag-env.XXXXXX"); printf '%s\n' "$env_text" > "$envf"; . "$envf"; export VL_HOST_ENV_FILE=$envf
    fi
    inner=(env VL_TAG_INNER=1 bash "$0" "$tag"); [ -z "$note" ] || inner+=(--note "$note")
    log=$(mktemp "${TMPDIR:-/tmp}/tag-$tag.XXXXXX.log")
    if declare -F hostjob >/dev/null; then run_inner() { hostjob 5400 "$log" "${inner[@]}"; }; else run_inner() { "${inner[@]}" > "$log" 2>&1; }; fi
    if [ -n "${VL_HOST_LOCK:-}" ]; then
        exec 9>"$VL_HOST_LOCK"; echo "tag: waiting for $VL_HOST_LOCK" >&2; flock 9
    fi
    run_inner; rc=$?; cat "$log"; echo "tag: log $log"; exit $rc
fi
[ -z "${VL_HOST_ENV_FILE:-}" ] || . "$VL_HOST_ENV_FILE"
prevtag=$(git -C "$repo" tag -l 'tools-v*' --sort=-v:refname | head -n 1)
[ -n "$prevtag" ] || { echo "tag: no tools-v* tag before $tag" >&2; exit 2; }
here=$PWD
[ "$(git -C "$here" rev-parse HEAD)" = "$(git -C "$repo" rev-parse "$ref")" ] || { echo "tag: the current directory is not a checkout of $ref" >&2; exit 2; }
git -C "$repo" rev-parse -q --verify "refs/tags/$tag" >/dev/null && { echo "tag: $tag exists" >&2; exit 2; }
W=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/tag.XXXXXX")} || exit 2
own_w=; [ -n "${WORK:-}" ] || own_w=1   # a work directory of its own goes when the tag is made (its results are in the log)
mkdir -p "$W/parts/tools"; t0=$SECONDS; worst=0; res=()
pushable=$W/pushable.txt
git -C "$repo" show refs/heads/lab:lab/model/pushable.txt > "$pushable" || { echo "tag: no lab/model/pushable.txt on the lab branch" >&2; exit 2; }
# the history check first: a commit message the release gate would refuse refuses the tag (it was tagwrap's)
mkdir -p "$W/hist/lab"; git -C "$repo" archive refs/heads/lab | tar -x -C "$W/hist/lab" || exit 2
git -C "$repo" show refs/heads/site:site/gate/history.py > "$W/hist/history.py" || { echo "tag: no site/gate/history.py on the site branch" >&2; exit 2; }
git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lab refs/heads/lib 'refs/heads/held+*' | grep -vxF -f "$pushable" > "$W/hist/held.txt"
python3 -I "$W/hist/history.py" "$repo" "$W/hist/lab" "$W/hist/held.txt" --no-branches --tip "$ref" --public "$prevtag" > "$W/history.txt" 2>&1 \
    || { tail -n 5 "$W/history.txt"; echo "tag: the history check failed on $prevtag..$ref: no tag"; exit 1; }
res+=("history: ok: $(tail -n 1 "$W/history.txt")")
git -C "$repo" archive "$ref" | tar -x -C "$W/parts/tools" || exit 2
dirs=("$W/parts/tools"); owners=("tools=$W/parts/tools"); : > "$W/library-files.txt"
for b in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lib refs/heads/held+*); do
    d="$W/parts/${b//\//_}"; mkdir -p "$d"; git -C "$repo" archive "$b" libs | tar -x -C "$d"; dirs+=("$d"); owners+=("$b=$d")
    (cd "$d" && find libs -path '*/files/*' -type f | sed -E 's#^libs/[^/]+/(common|-|[^/]+/[^/]+)/files/##') >> "$W/library-files.txt"
done
M=$W/parts/tools/lab/tools/model
python3 -I -B "$M/join.py" "$W/tree" "${dirs[@]}" > "$W/join.log" || { echo "tag: join failed: $(tail -n 1 "$W/join.log")"; exit 2; }
run() {   # NAME CMD...: one check or test, its last line kept
    local name=$1; shift; local t=$SECONDS
    "$@" > "$W/$name.txt" 2>&1; local rc=$?
    [ $rc = 0 ] || worst=1
    res+=("$name: $([ $rc = 0 ] && echo ok || echo "FAILED (rc $rc)"): $(tail -n 1 "$W/$name.txt") ($((SECONDS - t)) s)")
    echo "${res[-1]}"
}
run linescan python3 -I -B "$M/linescan.py" "${owners[@]}"
git -C "$repo" rev-parse -q --verify refs/heads/lab >/dev/null || { echo "tag: no lab branch in $repo (refscan)"; exit 2; }
(cd "$W/tree" && find . -type f | sed 's#^\./##' | sort) > "$W/tree-paths.txt"
sort -u "$W/library-files.txt" | comm -23 "$W/tree-paths.txt" - > "$W/tools-paths.txt"
{ git -C "$repo" ls-tree -r --name-only refs/heads/lab; cat "$W/library-files.txt"; } | sort -u > "$W/other-files.txt"
run refscan python3 -I -B "$M/refscan.py" "$W/parts/tools" "$W/tools-paths.txt" "$W/other-files.txt" "$M/refscan-allow.tsv"
if [ -n "${VL_HOSTSIDE_BASE_TREE:-}" ]; then
    run hostside python3 -I -B "$M/hostside.py" "$M/host-side.txt" "$M/proofs/$tag-host-side.tsv" --trees "$VL_HOSTSIDE_BASE_TREE" "$W/tree"
else
    run hostside python3 -I -B "$M/hostside.py" "$M/host-side.txt" "$M/proofs/$tag-host-side.tsv" --git "$repo" "$prevtag" "$ref"
fi
run carried python3 -I -B "$M/carried.py" "$repo" "$tag" "$ref" "$M/proofs/$tag-carried.tsv" "$M/proofs/$tag-host-side.tsv" \
    "$M/build-inputs.tsv"
for t in test_split_join test_ledger test_stays test_linescan test_readinv test_refscan test_hostside test_verifyline test_carried; do run "$t" bash "$M/$t.sh"; done
# the tests of tag-tests.tsv, unless every changed path is data or text (the short path)
changed=$(git -C "$repo" diff --name-only "$prevtag" "$ref")
short=1
while read -r f; do
    [ -n "$f" ] || continue
    m=0; while read -r pat; do case $pat in \#*|"") continue ;; esac; [[ $f == $pat ]] && { m=1; break; }; done < "$M/data-paths.txt"
    [ $m = 1 ] || { short=0; break; }
done <<< "$changed"
if [ $short = 1 ]; then
    res+=("tests: short path: every path changed since $prevtag is data or text (data-paths.txt); tag-tests.tsv not run")
    echo "${res[-1]}"
else
    grep -q '^test_ground\.sh' "$M/tag-tests.tsv" || { echo "tag: tag-tests.tsv has no test_ground.sh (the gate's repeat step reads its line from the tag)" >&2; exit 2; }
    me=$(python3 -I "$W/tree/lab/tools/lib-mirror.py" env "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}") || { echo "tag: lib-mirror env failed"; exit 2; }
    eval "$me"   # an eval of a failed $(...) would pass
    mk() {   # NAME: one of the test trees, made once
        case $1 in
            RELEASE) [ -d "$W/t/RELEASE/tree" ] || { rt=$(git -C "$repo" tag -l 'release-*' --sort=-v:refname | head -n 1); mkdir -p "$W/t/RELEASE/tree"
                     git -C "$repo" archive "refs/tags/$rt" | tar -x -C "$W/t/RELEASE/tree" || exit 2; echo "tag: {RELEASE} is $rt"; } ;;
            TIPS) [ -d "$W/t/TIPS/tree" ] || TREE_ONLY=1 TOOLS_REF=$ref TIPS=1 MOVES_TAG=$tag bash "$M/release.sh" "$repo" "$W/t/TIPS" "$pushable" refs/scratch/unused > "$W/t-TIPS.log" 2>&1 \
                     || { tail -n 3 "$W/t-TIPS.log"; echo "tag: the {TIPS} tree failed"; exit 2; } ;;
            HELD) if [ ! -d "$W/t/HELD/tree" ]; then
                     { cat "$pushable"; git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lib refs/heads/held+*; } | sort -u > "$W/t/held-list.txt"
                     TREE_ONLY=1 TOOLS_REF=$ref TIPS=1 MOVES_TAG=$tag bash "$M/release.sh" "$repo" "$W/t/HELD" "$W/t/held-list.txt" refs/scratch/unused \
                         $(grep '^lib/' "$W/t/held-list.txt") > "$W/t-HELD.log" 2>&1 || { tail -n 3 "$W/t-HELD.log"; echo "tag: the {HELD} tree failed"; exit 2; }
                  fi ;;
        esac; }
    i=0
    while IFS= read -r line; do
        case $line in \#*|"") continue ;; esac
        for n in RELEASE TIPS HELD; do [[ $line == *"{$n}"* ]] && mk $n; done
        for fx in $(grep -o '{FIX:[A-Za-z0-9_.-]*}' <<< "$line" | sort -u); do   # a frozen test tree, refs/fixtures/<name>
            n=${fx#\{FIX:}; n=${n%\}}
            if [ ! -d "$W/fix/$n" ]; then mkdir -p "$W/fix/$n"; git -C "$repo" archive "refs/fixtures/$n" | tar -x -C "$W/fix/$n" || { echo "tag: no fixture refs/fixtures/$n"; exit 2; }; fi
            line=${line//"$fx"/$W/fix/$n}
        done
        line=${line//\{RELEASE\}/$W/t/RELEASE/tree}; line=${line//\{TIPS\}/$W/t/TIPS/tree}; line=${line//\{HELD\}/$W/t/HELD/tree}; line=${line//\{REPO\}/$repo}
        read -r -a cmd <<< "$line"
        i=$((i + 1)); run "test$i-$(basename "${cmd[0]}" .sh)" bash "$here/lab/tools/model/${cmd[0]}" "${cmd[@]:1}"   # from the checkout (a test diffs its git history)
    done < "$M/tag-tests.tsv"
fi
summary="$tag: $([ $worst = 0 ] && echo "tagged" || echo "NOT tagged"), $(git -C "$repo" rev-parse --short=12 "$ref"), wall $((SECONDS - t0)) s (work $W)"
printf '%s\n' "${res[@]}" "$summary"
if [ $worst = 0 ] && [ -n "${TAG_DRY:-}" ]; then echo "tag: TAG_DRY: every check and test passed; no tag made"
elif [ $worst = 0 ]; then
    msg=$(printf '%s: tagged on its static checks and tests (lab/tools/model/tag.sh; no rebuild of the records: a library\ntests these tools when it takes them)\n\n' "$tag"
          # TAG_NOTE (a file): what this version changes in what a check decides, in plain words, before the results
          [ -z "$note" ] || { cat "$note"; printf '\n'; }
          printf '%s\n' "${res[@]}" | sed -E "s# \(work [^)]*\)##; s#$W/##g; s#${VL_HOSTSIDE_BASE_TREE:-/nonexistent}#${VL_HOSTSIDE_BASE_NAME:-a whole tree}#g; s#$HOME/#~/#g")
    GIT_COMMITTER_NAME=$PROJ_NAME GIT_COMMITTER_EMAIL=$PROJ_EMAIL git -C "$repo" -c user.name=$PROJ_NAME -c user.email=$PROJ_EMAIL \
        tag -a "$tag" "$ref" -m "$msg" || exit 2
    [ "$(git -C "$repo" cat-file tag "refs/tags/$tag" | sed -n 's/^tagger \(.*>\) .*/\1/p')" = "$PROJ_NAME <$PROJ_EMAIL>" ] \
        || { git -C "$repo" tag -d "$tag" >/dev/null; echo "tag: $tag's tagger is not the project; tag removed" >&2; exit 2; }
fi
[ $worst = 0 ] && [ -n "$own_w" ] && [ -z "${TAG_DRY:-}" ] && rm -rf "${W:?}"
exit $worst
