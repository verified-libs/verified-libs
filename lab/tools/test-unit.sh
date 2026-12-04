#!/bin/bash
# lab/tools/unit.py on the three real cases, each a round trip in a throwaway clone of this tree (step 3.3, the
# reviewer 2026-12-04): unhold then hold the ece-mohammad RingBuffer (ring buffers, its contract data) and Zephyr
# k_timer (timers and timers-isr, a deeper held path), hold then unhold roo_pb (Protocol Buffers, its host record;
# its published finding taken out by hand first, as a hold needs); each must give the tree it started from back,
# byte for byte. Usage: bash lab/tools/test-unit.sh    exit 0: all three as expected
set -u
ROOT=$(git rev-parse --show-toplevel)
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-unit.XXXXXX"); trap 'rm -rf "$T"' EXIT
fails=0
trip() {   # NAME UNIT FIRST [PREP]: FIRST (hold|unhold), then the other; the unit's own until and pointer for a hold
    local name=$1 unit=$2 first=$3 prep=${4:-} rev st until pointer
    cd "$ROOT" || exit 2; rm -rf "${T:?}/r"; git clone -q --shared "$ROOT" "$T/r" && cd "$T/r" || exit 2
    git checkout -q --detach "$(git -C "$ROOT" rev-parse HEAD)"; git config user.name test; git config user.email test@invalid
    [ -z "$prep" ] || { eval "$prep" && git add -A && git commit -q -m "test: by hand"; } || { echo "FAIL $name: its hand step"; fails=$((fails + 1)); return; }
    st=$(grep -P "^$unit\t" units/status.tsv); until=$(cut -f6 <<<"$st"); pointer=$(cut -f7 <<<"$st")
    [ "$until" = - ] && until=2099-01-01; [ "$pointer" = - ] && pointer="a test"
    if [ "$first" = hold ]; then rev=unhold; set -- --until "$until" --pointer "$pointer"; else rev=hold; set --; fi
    python3 -I lab/tools/unit.py "$first" "$unit" "$@" > "$T/first.log" 2>&1 || { echo "FAIL $name: $first: $(tail -n 2 "$T/first.log")"; fails=$((fails + 1)); return; }
    git add -A; local moved; moved=$(git diff --cached --name-status HEAD | grep -c '^R'); git commit -q -m "test: $first"
    if [ "$rev" = hold ]; then set -- --until "$until" --pointer "$pointer"; else set --; fi
    python3 -I lab/tools/unit.py "$rev" "$unit" "$@" > "$T/rev.log" 2>&1 || { echo "FAIL $name: $rev: $(tail -n 2 "$T/rev.log")"; fails=$((fails + 1)); return; }
    git add -A
    if [ -z "$(git diff --cached --name-only HEAD~1)" ]; then
        echo "ok   $name: $first then $rev, $moved files moved and back, the tree as it was"
    else
        echo "FAIL $name: after $first and $rev the tree differs:"; git diff --cached --stat HEAD~1 | sed 's/^/     /'; fails=$((fails + 1))
    fi
    cd "$ROOT"
}
export TMPDIR=${TMPDIR:-/tmp}
# ece's capability entry, made up in lwrb's form, both readings 'not stated' as its libs-meta (written by hand before an unhold: site/data/capabilities-held.json), as if a hold
# had moved it there from the end of site/data/capabilities.json
caps_prep() { python3 -I - <<'PY'
import json
pub, held = json.load(open("site/data/capabilities.json")), json.load(open("site/data/capabilities-held.json"))
pc = pub["configurations"]
e = dict(pc["lwrb (C)"], library="ece-mohammad RingBuffer", two_cores={"value": "not stated"}, several={"value": "not stated"})
e.pop("also_offers", None)
held["configurations"]["ece-mohammad RingBuffer (C)"] = dict(e, _after=list(pc)[-1])   # its libs-meta states neither
open("site/data/capabilities-held.json", "w").write(json.dumps(held, indent=1, ensure_ascii=False))
PY
}
trip "ece-mohammad RingBuffer" rb/ece-ringbuffer unhold caps_prep
trip "Zephyr k_timer" timers/zephyr-k_timer unhold
trip "roo_pb" protobuf/roo_pb hold "sed -i 's/,roo-pb-float-zero//' site/site.conf && python3 -I site/gen_libdata.py > /dev/null"
# an unhold with no capability entry stops before it changes anything
cd "$ROOT" || exit 2; rm -rf "${T:?}/r"; git clone -q --shared "$ROOT" "$T/r" && cd "$T/r" || exit 2
git checkout -q --detach "$(git -C "$ROOT" rev-parse HEAD)"
if ! python3 -I lab/tools/unit.py unhold rb/ece-ringbuffer > "$T/nocap.log" 2>&1 && grep -q "no capability entry" "$T/nocap.log" \
   && [ -z "$(git status --porcelain)" ]; then
    echo "ok   an unhold with no capability entry: stopped, nothing changed"
else
    echo "FAIL an unhold with no capability entry: $(tail -n 1 "$T/nocap.log")"; git status --short | head -n 5; fails=$((fails + 1))
fi
cd "$ROOT"
echo "$fails cases not as expected"
[ "$fails" = 0 ]
