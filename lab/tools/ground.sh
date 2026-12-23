# ground.sh: sourced by the verify scripts (oneverify.sh, crcverify.sh, poolverify.sh, isrverify.sh, timersverify.sh,
# costverify.sh, protoverify.sh) after REPO is set; ground.py does the reading (LAYOUT.md, repeat by the ledger).
#   ground_enter SCRIPT ARGS...   a library branch's checkout is joined into a temporary tree (removed after) and the
#                                 script runs there on the same records; a tree of no known form is refused
#   ground_here                   in the loop over commits: when the tree names its tools (RELEASE, or TOOLS of a
#                                 joined checkout), each record of $recs gets its ground, or stops with
#                                 a line; $recs keeps the grounded ones. Returns 1 when the tree names no tools.
#   ground_note REC               REC's ground as a note, printed under its verdict (MATCH or DIFFERS stands first and alone)
#   ground_copy DIR               this tree's sources into DIR (what is committed at HEAD in a git clone), without
#                                 a release's libs/ (the libraries' own files; the scripts fetch the sources there)

ground_enter() {
    local script=$1 f t x rc; shift
    f=$(python3 -I "$REPO/lab/tools/ground.py" form "$REPO") || exit 2
    case $f in
        library)
            t=$(mktemp -d "${TMPDIR:-/tmp}/vl-ground.XXXXXX") || exit 2
            python3 -I "$REPO/lab/tools/ground.py" join "$REPO" "$t/tree" || { rm -rf "${t:?}"; exit 2; }
            echo "a library branch's checkout: joined into $t/tree ($(cat "$t/tree/TOOLS")), removed after" >&2
            local a=()
            for x in "$@"; do
                x=$(realpath -m "$x")
                case $x in
                    "$REPO"/libs/*/files/*) x=$t/tree/${x#"$REPO"/libs/*/files/} ;;
                    "$REPO"/*) x=$t/tree/${x#"$REPO"/} ;;
                esac
                a+=("$x")
            done
            VL_REPO=$t/tree bash "$t/tree/$script" "${a[@]}"; rc=$?
            rm -rf "${t:?}"; exit $rc ;;
        refuse:*) echo "${f#refuse:} ($REPO)" >&2; exit 2 ;;
    esac
}

declare -A GROUND_OF=()
ground_note() { [ -z "${GROUND_OF[$1]:-}" ] || echo "  note: ground: ${GROUND_OF[$1]}"; }

ground_here() {
    [ -f "$REPO/RELEASE" ] || [ -f "$REPO/TOOLS" ] || return 1
    local k r g kept=""
    while IFS=$'\t' read -r k r g; do
        [ -n "$k" ] || continue
        if [ "$k" = ground ]; then
            GROUND_OF[$r]=$g; kept="$kept$r"$'\n'
        else
            echo "$(basename "$(dirname "$r")")/$(basename "$r" .json): $g"; note 2
        fi
    done < <(python3 -I "$REPO/lab/tools/ground.py" check "$REPO" $(printf '%s' "$recs"))
    recs=$kept
    return 0
}

ground_copy() {
    if [ "$(git -C "$REPO" rev-parse --show-toplevel 2>/dev/null)" = "$REPO" ]; then
        git -C "$REPO" archive HEAD | tar -x -C "$1"
    else
        cp -a "$REPO/." "$1/"
    fi
    # a release's libs/ holds the libraries' own files (unit.tsv, page/, ledger.tsv), never a build input; the verify
    # scripts put the library sources at the tree's libs/
    rm -rf "${1:?}/libs"
}
