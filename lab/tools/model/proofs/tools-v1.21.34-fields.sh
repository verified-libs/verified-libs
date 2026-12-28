#!/bin/bash
# the two fields in run files and records, with stand-in runs on the SAM D20: the tree with the change (new) and the same
# build with run-crypto.py and cryptorecords.py as before it (old)
set -u
C=$HOME/vl-scratch/crypto; X=$(mktemp -d "$C/fieldproof.XXXX"); echo "work $X"; N=$X/new; O=$X/old; mkdir "$N"
(cd "$(cat "$C/alignnew.dir")" && tar -c --exclude=./kinds/crypto/build .) | tar -x -C "$N"
cp "$C"/tools4/kinds/crypto/bench/{run-crypto.py,cryptorecords.py} "$N/kinds/crypto/bench/"
git -C "$N" init -q && git -C "$N" add -A -f . && git -C "$N" -c user.name=verified-libs -c user.email=contact@verified-libs.org commit -q -m "scratch tree of the field proof"
(cd "$N/kinds/crypto" && LIBS=$HOME/vl-scratch/kind-crypto-libs timeout 3600 bash bench/onebuild.sh table samd20) > "$X/build.log" 2>&1; echo "build: exit $?"
cp -a "$N" "$O"; for f in run-crypto.py cryptorecords.py; do git -C "$C/tools4" show "tools-v1.21.33:kinds/crypto/bench/$f" > "$O/kinds/crypto/bench/$f"; done
opt='{"schema": "board-options/1", "board": "samd20", "time": "2000-01-01T00:00:00Z", "regions": [{"name": "stand-in", "words": ["0x00000000"]}]}'
for t in new old; do for a in adapter_wolfssl_sha256 adapter_amosnier_sha256; do
    d=$X/run-$t-$a/r; mkdir -p "$d"; echo "$opt" > "$d/options.json"
    bs=$(cd "$X/$t/kinds/crypto/build/v2/samd20" && grep -l "\"$a\"" bundle*.json | tr -dc '0-9\n' | paste -sd,)
    (cd "$X/$t/kinds/crypto/bench" && VL_STANDIN_DATE=2000-01-01 python3 -I run-standin.py samd20 "$d" --flash --passes 2 --adapter $a --bundle "$bs") > "$X/run-$t-$a.log" 2>&1; r=$?
    (cd "$X/$t/kinds/crypto/bench" && python3 -I cryptorecords.py --out "$X/rec-$t" "$d") > "$X/rec-$t-$a.log" 2>&1; echo "$t $a: bundles $bs, run exit $r, records exit $? ($(tail -n 1 "$X/rec-$t-$a.log" | cut -c1-90))"
done; done
python3 -I - "$X" <<'PY'
import json, sys
x = sys.argv[1]; g = lambda t, a: json.load(open(f"{x}/rec-{t}/samd20/{a}.json"))
w = g("new", "adapter_wolfssl_sha256")
print("wolfCrypt default, new record:", {i["place"]: (i.get("data_slack"), i.get("data_align")) for i in w["images"]})
def plain(r, drop=()):
    r = json.loads(json.dumps(r))
    for i in r["images"]:
        for k in drop: i.pop(k, None)
        for u in i["runs"]:
            for k in ("time", "run_number", "seconds"): u.pop(k, None)
    return r
s = [plain(g(t, "adapter_amosnier_sha256")) for t in ("new", "old")]
print("sha-2: new and old record the same but for time, run number, seconds:", s[0] == s[1], "| fields in it:", any("data_slack" in i for i in s[0]["images"]))
print("wolfCrypt: the same without the two fields:", plain(w, ("data_slack", "data_align")) == plain(g("old", "adapter_wolfssl_sha256")))
PY
# controls: one run's field changed, and one run's field missing
for c in changed missing; do d=$X/ctl-$c; cp -a "$X/run-new-adapter_wolfssl_sha256/r" "$d"; python3 -I - "$d/adapter_wolfssl_sha256-p8-pass2.json" $c <<'PY'
import json, sys
p, c = sys.argv[1:]; d = json.load(open(p))
if c == "changed": d["data_slack"] = 20
else: d.pop("data_slack")
json.dump(d, open(p, "w"))
PY
(cd "$N/kinds/crypto/bench" && python3 -I cryptorecords.py --check "$d") | grep 'left out:'; done
VL_REPO=$N VL_LIBS_FROM=$HOME/vl-scratch/kind-crypto-libs timeout 1800 bash "$N/kinds/crypto/bench/cryptoverify.sh" "$X/rec-new/samd20/adapter_wolfssl_sha256.json" 2>&1 | tail -2
