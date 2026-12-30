#!/bin/bash
# publish.sh's last two refusals, as it ran them after the output lock (lab/tools/publish.sh at bbfebf3): a plain grep
# of the embargoed words (fixed strings) and the held names (extended expressions) over what would be published,
# case-insensitive, no allow rows: a scan by other code than the output lock's. Usage: word_grep.sh LAB DIR [DIR ...]
# exit 0: no hit; 1: a hit (the files are named); 2: a list missing or empty, a DIR missing or empty, grep failed.
set -u
LAB=${1:?LAB}; shift
[ $# -ge 1 ] || { echo "no DIR"; exit 2; }
for d in "$@"; do [ -d "$d" ] && [ -n "$(ls -A "$d")" ] || { echo "$d is missing or empty"; exit 2; }; done
words=$(grep -v '^#' "$LAB/site/embargo.txt" 2>/dev/null | sed '/^[[:space:]]*$/d')
[ -n "$words" ] || { echo "site/embargo.txt is missing or empty"; exit 2; }
names=$(grep -v '^#' "$LAB/site/held-names.txt" 2>/dev/null | sed '/^[[:space:]]*$/d')
[ -n "$names" ] || { echo "site/held-names.txt is missing or empty"; exit 2; }
hits=$(grep -rilF -e "$words" "$@"); rc=$?
[ $rc -le 1 ] || { echo "grep failed ($rc)"; exit 2; }
[ $rc = 1 ] || { echo "embargoed words in what would be published:"; echo "$hits"; exit 1; }
hits=$(grep -rliE -f <(printf '%s\n' "$names") "$@"); rc=$?
[ $rc -le 1 ] || { echo "grep failed ($rc)"; exit 2; }
[ $rc = 1 ] || { echo "held names in what would be published:"; echo "$hits"; exit 1; }
echo "no embargoed word, no held name in $*"
