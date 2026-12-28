#!/bin/bash
# proof (tools-v1.21.31, c): update.sh's update path unchanged by add for a ring buffer. lwrb 3.4.0's saved update (~/vl-scratch/update/lwrb,
# 2026-12-16, same pin b8534fd1) replayed by v1.21.30's update.sh and by the new one (the tools tip with the new rb-plan.py and update.sh), each in its own mirror clone that
# cannot push, from lib/lwrb before that update's records commit (684817791c^): the read stage, the compare stage, then
# place and writers (--from place --to writers) over the saved host and boards output. Host only, under the host lock.
set -u
B=$HOME/vl-scratch/proof31/lwrb; TW=$HOME/vl-scratch/update/toolswt-a; SRC=$HOME/vl-dev/newmodel; S=$HOME/vl-scratch/update/lwrb
source <(git -C "$SRC" show refs/heads/lab:lab/model/host-env.sh)
exec 9>"$VL_HOST_LOCK"; flock -w 7200 9 || { echo "no lock"; exit 2; }
[ -e "$B" ] && { echo "$B exists"; exit 2; }
mkdir -p "$B"
BASE=$(git -C "$SRC" rev-parse 684817791c^)
for V in old new; do
    D=$B/$V; R=$D/repo.git; mkdir -p "$D/tools"
    if [ $V = old ]; then git -C "$SRC" archive tools-v1.21.30 | tar -x -C "$D/tools"; else git -C "$SRC" archive refs/heads/tools | tar -x -C "$D/tools"; cp "$TW/lab/tools/model/rb-plan.py" "$TW/lab/tools/model/update.sh" "$D/tools/lab/tools/model/"; fi
    git clone -q --mirror --local "$SRC" "$R"
    git -C "$R" remote set-url --push origin /dev/null/no-push; git -C "$R" config remote.origin.mirror false
    git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
    git -C "$R" config user.name verified-libs; git -C "$R" config user.email contact@verified-libs.org
    git -C "$R" update-ref refs/heads/lib/lwrb "$BASE"; git -C "$R" update-ref refs/work/update/lwrb "$BASE"
    W=$D/u/lwrb; mkdir -p "$W"
    rsync -a --exclude host/one --exclude 'host/wb-*' --exclude wt --exclude roll --exclude wout --exclude wtree \
        --exclude place.done --exclude writers.done --exclude roll.done "$S/" "$W/"
    git -C "$R" worktree add -q --detach "$W/wt" "$BASE"
    U=(env VL_REPO="$R" VL_UPDATE_DIR="$D/u" VL_HOST_LOCK=$D/lock bash "$D/tools/lab/tools/model/update.sh" update lwrb b8534fd15925a0947e1819dc39ac2e8796e02a7b)
    "${U[@]}" --from read --to read > "$D/read.out" 2>&1; echo "$V read: exit $?"
    touch "$W/host.done" "$W/compare.done" "$W/boards.done"
    "${U[@]}" --from compare --to compare > "$D/compare.out" 2>&1; echo "$V compare: exit $?"
    touch "$W/boards.done"
    "${U[@]}" --from place --to writers > "$D/place.out" 2>&1; echo "$V place..writers: exit $?"
done
echo "== old against new"
for f in read.txt compare.txt same-image.txt writers-taken.txt writers-dropped.txt; do cmp -s "$B/old/u/lwrb/$f" "$B/new/u/lwrb/$f" && echo "same $f" || echo "DIFF $f"; done
for V in old new; do sed -E 's/^[0-9T:-]+Z //' "$B/$V/u/lwrb/update.log" | tail -n +$(($(wc -l < "$S/update.log") + 1)) > "$B/$V.log"; done
cmp -s "$B/old.log" "$B/new.log" && echo "same update.log (this run's lines, the times cut)" || echo "DIFF update.log"
for V in old new; do git -C "$B/$V/u/lwrb/wt" log --format='%T %s' "$BASE..HEAD" > "$B/$V.commits"; done
cmp -s "$B/old.commits" "$B/new.commits" && echo "same commits' trees: $(wc -l < "$B/new.commits")" || echo "DIFF commits' trees"
echo "== against the saved update"
for f in read.txt compare.txt; do cmp -s "$S/$f" "$B/new/u/lwrb/$f" && echo "same as saved: $f" || echo "DIFF from saved: $f"; done
P=$(git -C "$B/new/u/lwrb/wt" log --format=%H --grep='records at b8534fd1' "$BASE..HEAD" | tail -n 1)
git -C "$SRC" diff --stat 684817791c "$P" -- libs/lwrb 2>/dev/null | tail -n 3 || git -C "$B/new/repo.git" diff --stat 684817791c "$P" -- libs/lwrb | tail -n 3
