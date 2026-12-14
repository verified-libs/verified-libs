#!/bin/bash
# Test of split.py and join.py on a small tree: split then join of every part gives the tree back byte for byte;
# without one library, its files and lines are gone and the rest is in order; an added line's key sorts after the
# line it follows; two owners of a line, a line without an owner, and a key twice are refused.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/sj.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
mkdir -p $W/src/a/b && cd $W/src
printf 'head\nLIB_X += x.o\nLIB_Y += y.o\n\tcmd y\ntail\n' > a/Makefile
printf 'x code\n' > a/x.c; printf 'tools only\n' > README; ln -s README link
printf '#!/bin/sh\necho y\n' > a/b/y.sh; chmod +x a/b/y.sh
cat > $W/own.tsv <<'O'
# test
F	tools	-	README	-
F	tools	-	link	-
F	lib/x	k/x	a/x.c	-
F	lib/y	common	a/b/y.sh	-
L	tools	-	a/Makefile	1,5
L	lib/x	k/x	a/Makefile	2
L	lib/y	common	a/Makefile	3-4
O
python3 -I -B $H/split.py $W/src $W/own.tsv $W/out >/dev/null || bad "split"
python3 -I -B $H/join.py $W/all $W/out/tools $W/out/lib/x $W/out/lib/y >/dev/null && diff -r --no-dereference $W/src $W/all >/dev/null \
  && [ -x $W/all/a/b/y.sh ] && [ -L $W/all/link ] && ok "split + join of all = the tree (modes, links)" || bad "split + join of all"
python3 -I -B $H/join.py $W/nox $W/out/tools $W/out/lib/y >/dev/null && [ ! -e $W/nox/a/x.c ] \
  && [ "$(cat $W/nox/a/Makefile)" = "$(printf 'head\nLIB_Y += y.o\n\tcmd y\ntail')" ] && ok "without lib/x" || bad "without lib/x"
printf '000020-x-01\tLIB_X += x2.o\n' >> $W/out/lib/x/libs/x/k/x/frag/a/Makefile
python3 -I -B $H/join.py $W/add $W/out/tools $W/out/lib/x $W/out/lib/y >/dev/null \
  && [ "$(sed -n 3p $W/add/a/Makefile)" = "LIB_X += x2.o" ] && ok "an added line sorts after the one it follows" || bad "added line"
printf '000020\tagain\n' >> $W/out/lib/y/libs/y/common/frag/a/Makefile
python3 -I -B $H/join.py $W/dup $W/out/tools $W/out/lib/x $W/out/lib/y >/dev/null 2>&1 && bad "key twice taken" || ok "key twice refused"
sed 's/^L\tlib\/y\tcommon\ta\/Makefile\t3-4$/L\tlib\/y\tcommon\ta\/Makefile\t3/' $W/own.tsv > $W/own2.tsv
python3 -I -B $H/split.py $W/src $W/own2.tsv $W/out2 >/dev/null 2>&1 && bad "line without owner taken" || ok "line without owner refused"
sed 's/^L\tlib\/y\tcommon\ta\/Makefile\t3-4$/L\tlib\/y\tcommon\ta\/Makefile\t2-4/' $W/own.tsv > $W/own3.tsv
python3 -I -B $H/split.py $W/src $W/own3.tsv $W/out3 >/dev/null 2>&1 && bad "line owned twice taken" || ok "line owned twice refused"
mkdir -p $W/arch/a && printf 'frozen\n' > $W/arch/a/old.txt && printf 'x\n' > $W/arch/README && printf 'a/old.txt\n' > $W/arch/ARCHIVE-OWNS
python3 -I -B $H/join.py $W/arj $W/out/tools $W/arch >/dev/null && [ -e $W/arj/a/old.txt ] && [ "$(cat $W/arj/README)" = "tools only" ] \
  && ok "an archive gives only the paths it owns" || bad "archive"
# the tools take an archive's path over (lab/tools/model/from-archive.txt): the tools' copy, the archive's not taken;
# without the list the same path given twice is refused
printf 'frozen v2\n' > $W/arch/a/old2.txt && printf 'a/old2.txt\n' >> $W/arch/ARCHIVE-OWNS
rm -rf $W/tk && cp -a $W/out/tools $W/tk && mkdir -p $W/tk/a $W/tk/lab/tools/model && printf 'taken\n' > $W/tk/a/old2.txt
python3 -I -B $H/join.py $W/tk0 $W/tk $W/arch >/dev/null 2>&1 && bad "a path of the tools and an archive taken without the list" || ok "a path of the tools and an archive refused without the list"
printf '# x\na/old2.txt\n' > $W/tk/lab/tools/model/from-archive.txt
python3 -I -B $H/join.py $W/tk1 $W/tk $W/arch > $W/tk1.log && [ "$(cat $W/tk1/a/old2.txt)" = taken ] && [ "$(cat $W/tk1/a/old.txt)" = frozen ] \
  && grep -q '1 archive files not taken' $W/tk1.log && ok "a path the tools took over: the tools' copy, the archive's other paths as before" || bad "take-over"
mkdir -p $W/out/lib/x/libs/x/k/x/page && printf 'u\n' > $W/out/lib/x/libs/x/k/x/unit.tsv && printf '{}\n' > $W/out/lib/x/libs/x/k/x/page/meta.json
python3 -I -B $H/join.py $W/own $W/out/tools $W/out/lib/x >/dev/null && [ ! -e $W/own/libs ] \
  && ok "a library's own files (unit.tsv, page/) are not tree files: no libs/ in the joined tree" || bad "libs/ in the joined tree"
mkdir -p $W/out/lib/x/libs/x/k/x/files/libs/z && printf 'bad\n' > $W/out/lib/x/libs/x/k/x/files/libs/z/f
python3 -I -B $H/join.py $W/own2 $W/out/tools $W/out/lib/x >/dev/null 2>&1 && bad "a tree path under libs/ taken" || ok "a tree path under libs/ refused"
# an owner move under way: an identical line once in tools and once in one library is taken once and printed; the same
# identical line in two libraries, or a different line, stays an error
rm -rf $W/mv && mkdir -p $W/mv && cp -a $W/out/tools $W/out/lib $W/mv/ && rm -rf $W/mv/lib/x/libs/x/k/x/files/libs
grep -P '^000020\t' $W/mv/lib/x/libs/x/k/x/frag/a/Makefile >> $W/mv/tools/a/Makefile.tools
sort -o $W/mv/tools/a/Makefile.tools $W/mv/tools/a/Makefile.tools
python3 -I -B $H/join.py $W/mv1 $W/mv/tools $W/mv/lib/x > $W/mv1.log && grep -q 'duplicate, identical' $W/mv1.log \
  && [ "$(grep -c 'LIB_X += x.o' $W/mv1/a/Makefile)" = 1 ] && ok "an identical line in tools and one library: once, printed" || bad "identical duplicate"
grep -P '^000020\t' $W/mv/lib/x/libs/x/k/x/frag/a/Makefile > $W/mv/lib/y/libs/y/common/frag/a/Makefile
python3 -I -B $H/join.py $W/mv2 $W/out/tools $W/mv/lib/x $W/mv/lib/y >/dev/null 2>&1 && bad "identical line in two libraries taken" || ok "an identical line in two libraries refused"
exit $fail
