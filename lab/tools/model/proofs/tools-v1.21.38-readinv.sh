#!/bin/bash
# tools-v1.21.38-readinv.sh TREE REPO REFS LIB...: the ownership check (readinv.py) with the crypto kind's build directory as it was in kinds/crypto/update.tsv
# ("-", the tree's root) and as it is (kinds/crypto, where onebuild.sh runs the builds). TREE: a tree with the kind's images built (onebuild.sh table, every
# board), left as it is; each LIB's branch is REFS/LIB in REPO. Per library, its images alone, as its roll has them: both answers. Then a cross read by a bare
# name: an image of the first library that reads another library's file must be reported with the new word. No build, no board. Run from a tools checkout.
# Exit 0: every library but those that read a file by its bare name gets the same answer from both, none has a cross read or an unplaced one with the new word,
# and the planted one is caught.
set -u
[ $# -ge 4 ] || { sed -n '2,8p' "$0" >&2; exit 2; }
T=$(cd "$(dirname "$0")/../../../.." && pwd); J=$1 R=$2 P=$3; shift 3; W=$(mktemp -d "${TMPDIR:-/tmp}/readinv38.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT; bad=0
for w in old new; do mkdir "$W/$w"; (cd "$T" && tar -cf - --exclude=.git .) | tar -x -C "$W/$w"; done
sed -i 's#^\(readinv\tkinds/crypto/build/one/\*/one/\*/fw.map\)\tkinds/crypto\t#\1\t-\t#' "$W/old/kinds/crypto/update.tsv"
[ "$(diff "$W/old/kinds/crypto/update.tsv" "$W/new/kinds/crypto/update.tsv" | grep -c '^[<>]')" = 2 ] || { echo "the two tables do not differ in that one line"; exit 2; }
ask() { local w=$1; shift; python3 -I -B "$W/$w/lab/tools/model/readinv.py" "$W/tree" -- "tools=$W/$w" "$@" 2>&1 | grep -v '^no read inventory'; }
take() {   # LIB: its images and objects alone, out of TREE, into W/tree
    local l=$1 a; rm -rf "$W/tree"; mkdir -p "$W/tree" "$W/lib-$l"; git -C "$R" archive "$P/$l" "libs/$l" | tar -x -C "$W/lib-$l"
    a=$(grep -h -v '^#' "$W/lib-$l"/libs/*/*/*/frag/kinds/crypto/build.txt | cut -f2 | sort -u); : > "$W/list"
    (cd "$J" && for x in $a; do ls -d kinds/crypto/build/one/*/one/"$x"-p* kinds/crypto/build/one/*/o/"$x" 2>/dev/null; done; ls kinds/crypto/build/one/*/*.d kinds/crypto/*.txt kinds/crypto/libs.lock) > "$W/list"
    tar -C "$J" -T "$W/list" -cf - | tar -x -C "$W/tree"; }
for l in "$@"; do take "$l"; o=$(ask old "lib/$l=$W/lib-$l"); n=$(ask new "lib/$l=$W/lib-$l"); lo=$(tail -n 1 <<<"$o") ln=$(tail -n 1 <<<"$n")
    if [ "$o" = "$n" ]; then echo "same      $l: $ln"; else echo "changed   $l: ${lo#readinv: } -> ${ln#readinv: } ($(grep '^unplaced' <<<"$o" | paste -sd';'))"; grep -q '^unplaced read: [^/]* (' <<<"$o" || bad=1; fi
    grep -q ' 0 cross reads, 0 unplaced' <<<"$ln" || { echo "BAD       $l: $n"; bad=1; }
done
# the planted cross read: one object of the first library's images says that it read the second library's file (the first one it adds to kinds/crypto) by its bare name
a=$1 b=$2; take "$a"; f=$(cd "$W/lib-$b"/libs/*/*/*/files/kinds/crypto && ls *.h *.c 2>/dev/null | head -n 1); d=$(ls "$W"/tree/kinds/crypto/build/one/*/o/*/lib_0.d | head -n 1); printf '\n%s: %s\n' "$(head -c 400 "$d" | cut -d: -f1 | head -n 1)" "$f" >> "$d"
for w in old new; do ask $w "lib/$a=$W/lib-$a" "lib/$b=$W/lib-$b" > "$W/x-$w"; done
echo "planted, an image of $a reads $f of $b by its bare name:"; echo "  old: $(grep -E '^(cross|unplaced)' "$W/x-old" | head -n 1)"; echo "  new: $(grep -E '^(cross|unplaced)' "$W/x-new" | head -n 1)"
grep -q "^cross read: an image of lib/$a reads $f (lib/$b)" "$W/x-new" || { echo "BAD       the planted cross read is not reported"; bad=1; }
echo "exit $bad"; exit $bad
