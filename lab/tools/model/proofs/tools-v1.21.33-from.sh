#!/bin/bash
# the argument and marker lines of update.sh (before and after), run over scratch work directories with chosen markers
set -u
M=$HOME/vl-scratch/crypto/toolswt/lab/tools/model; X=$(mktemp -d "$HOME/vl-scratch/crypto/fromproof.XXXX"); echo "work $X"
for v in before after; do
    f=$M/update.sh; [ $v = before ] && f=$HOME/vl-scratch/crypto/update.before.sh
    { echo 'set -u; die() { echo "update: $*" >&2; exit 2; }; W=$1; cmd=$2; FROM=$3'
      awk '/^STAGES=\(/ {p = 1} /^WT=/ {p = 0} p' "$f"
      echo 'for s in "${STAGES[@]}"; do [ -f "$W/$s.done" ] || { echo "goes on at: $s"; exit 0; }; done; echo "all done"'; } > "$X/$v.sh"
done
n=0
for miss in none boards compare read; do for from in host place boards writers; do for v in before after; do
    n=$((n + 1)); W=$X/w$n; mkdir "$W"
    for s in pin read host compare boards place writers roll; do [ "$s" = "$miss" ] || touch "$W/$s.done"; done
    a=$(ls "$W" | wc -l); r=$(bash "$X/$v.sh" "$W" update "$from" 2>&1 | sed 's/(no .*//' | cut -c1-90)
    printf '%-6s missing %-8s --from %-8s %-75s markers %s -> %s\n' "$v" "$miss" "$from" "$r" "$a" "$(ls "$W" | wc -l)"
done; done; done
