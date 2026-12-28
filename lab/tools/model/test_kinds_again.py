#!/usr/bin/env python3
"""test_kinds_again.py: kinds.py others with a tree without the library's change, and kinds.py again (tools of 2026-12-24), and
kind-first.sh take --again, and take_written.py, on small made-up trees: two libraries a and b, a kind "k", the images named by their checksums. No
build, no board, no repository. Prints ok/FAIL lines; exit 1 when one fails."""
import json, os, shutil, subprocess, sys, tempfile
W = tempfile.mkdtemp(prefix="kinds-again.")
H = f"{W}/its-tools/lab/tools/model"   # a copy of the scripts: they read a kind's descriptor from their own tree, which has no kind "k"
shutil.copytree(os.path.dirname(os.path.abspath(__file__)), H, ignore=shutil.ignore_patterns("proofs", "__pycache__"))
FB = ["nrf5340", "rp2350", "samd20", "stm32g0b1", "stm32g474", "stm32h723"]
LAB = {"nrf5340": "nrf5340dk", "stm32h723": "nucleo-h723zg", "rp2350": "pico2", "stm32g474": "nucleo-g474re", "stm32g0b1": "nucleo-g0b1re", "samd20": "sam-d20-xpro"}
fails = 0


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(t if isinstance(t, str) else json.dumps(t))


def record(day, fb, ad, img):
    return {"adapter": ad, "result_date": day, "images": [{"place": p, "image_sha256": f"{img}-{fb}-{p}"} for p in (0, 4)]}


def rec_path(lib, day, fb):
    return f"libs/{lib}/k/{lib}/configs/{lib}/records/k-{day}/{fb}.json"


def tree(name, images, records):
    """images: {adapter: image name or {board: name}}; records: [(library, day, board, image name)]"""
    t = os.path.join(W, name); shutil.rmtree(t, ignore_errors=True)
    put(f"{W}/its-tools/kinds/k/update.tsv", "adapters\t^adapter\nbuild\ttrue\nseries\tk\tbuild/v2/{FB}\tlibs/*/k/*/configs/*/records/k-2*/{FB}.json | records/k/{FB}/{A}.json\tdated:k\trun.sh\trec.sh\nsizes_record\trecords/k-host/{FB}/{A}.json\tdated:k-host\town\n")
    for l in "ab":
        put(f"{t}/libs/{l}/k/{l}/unit.tsv", f"k/{l}\tk\t{l}\tadapter_{l}\n")
    for fb in FB:
        im = [{"adapter": ad, "place": p, "image_sha256": f"{v if isinstance(v, str) else v[fb]}-{fb}-{p}"} for ad, v in images.items() for p in (0, 4)]
        put(f"{t}/kinds/k/build/v2/{fb}/bundle1.json", {"bundle": 1, "images": im})
    for l, day, fb, img in records:
        put(f"{t}/{rec_path(l, day, fb)}", record(day, fb, f"adapter_{l}", img))
    return t


def kinds(*a):
    r = subprocess.run([sys.executable, "-I", f"{H}/kinds.py", *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def check(what, good, out=""):
    global fails
    fails += not good
    print(("ok   " if good else "FAIL ") + what + ("" if good else f"\n{out}"))


both = [(l, "2026-01-01", fb, l + "1") for l in "ab" for fb in FB]
t = tree("same", {"adapter_a": "a2", "adapter_b": "b1"}, both)
rc, o = kinds("others", t, "k", "adapter_a")
check("b's images are its records': passes as before", rc == 0 and "6 records compared, 0 moved" in o, o)
t = tree("tools", {"adapter_a": "a2", "adapter_b": "b2"}, both)          # the tools moved b's images
base = tree("tools-base", {"adapter_a": "a1", "adapter_b": "b2"}, both)  # and they are the same without a's change
rc, o = kinds("others", t, "k", "adapter_a")
check("b's images are not its records', no tree to compare with: stops", rc == 3 and "MOVED: b" in o, o)
rc, o = kinds("others", t, "k", "adapter_a", base)
check("the same without a's change: passes, and says how many", rc == 0 and "0 as their records, 6 not as their records but the same without this library's change" in o, o)
t = tree("moved", {"adapter_a": "a2", "adapter_b": {fb: "b3" if fb == "samd20" else "b2" for fb in FB}}, both)   # a's change moves b's image on one board
rc, o = kinds("others", t, "k", "adapter_a", base)
check("a's change moves b's image on one board: stops, and names that board alone", rc == 3 and o.count("adapter_b k") == 1 and "adapter_b k samd20" in o and "1 moved" in o, o)
t = tree("mixed", {"adapter_a": "a2", "adapter_b": {fb: "b1" if fb in FB[:2] else "b2" for fb in FB}}, both)
base2 = tree("mixed-base", {"adapter_a": "a1", "adapter_b": {fb: "b1" if fb in FB[:2] else "b2" for fb in FB}}, both)
rc, o = kinds("others", t, "k", "adapter_a", base2)
check("some as their records, some as without the change: both counted", rc == 0 and "(2 as their records, 4 not" in o, o)
gone = tree("gone-base", {"adapter_a": "a1"}, both)
rc, o = kinds("others", tree("tools", {"adapter_a": "a2", "adapter_b": "b2"}, both), "k", "adapter_a", gone)
check("b's image is not in the tree without the change: stops", rc == 3, o)

four, rest = ["nrf5340", "stm32h723", "rp2350", "stm32g474"], ["samd20", "stm32g0b1"]
recs = [("a", "2026-01-01", fb, "a1") for fb in FB] + [("b", "2026-01-01", fb, "b1") for fb in rest]   # b: two boards only
t = tree("again", {"adapter_a": {fb: "a1" if fb == "rp2350" else "a2" for fb in FB}, "adapter_b": "b2"}, recs)
rc, o = kinds("again", t, "k", "adapter_a,adapter_b", ",".join(four))
check("again: the named boards alone; the same image carried, another or none DIFFERS",
      rc == 0 and len(o.strip().split("\n")) == 8 and o.count("DIFFERS") == 7 and "adapter_a k rp2350: 2 recorded" in o and o.count("no stored record") == 4, o)
rc, o = kinds("again", t, "k", "adapter_a,adapter_b", "nrf5340")
check("again: a board not named without a record: refused, named", rc == 1 and "adapter_b k stm32g474" in o, o)

# take --again: LIB b, measured on four boards; its two other boards hold stored records
rep = os.path.join(W, "repo")
subprocess.run(["git", "init", "-q", rep], check=True)


def take(name, done=four, ledger=rest, made="b2", own="b2", again=True):
    u = os.path.join(W, name); shutil.rmtree(u, ignore_errors=True)
    t = tree("own-" + name, {"adapter_b": own}, recs); j, b = f"{u}/{'again' if again else 'first'}-k", f"{u}/b"
    put(f"{b}/vars.sh", f"T={t}\nUMODE=update\n"); put(f"{b}/host/commits.txt", "tools abc\n"); put(f"{b}/host/kinds-differ.txt", "k adapter_b\n")
    for x in ("host.done", "compare.done"): put(f"{b}/{x}", "")
    put(f"{b}/wt/libs/b/k/b/ledger.tsv", "".join(f"{rec_path('b', '2026-01-01', fb)}\tx\tx\tx\ttools-v0.1\tMATCH\n" for fb in ledger))
    put(f"{j}/vars.sh", "MC=feed\nT=x\n"); put(f"{j}/host/commits.txt", "tools abc\n"); put(f"{j}/host.done", "")
    if again: put(f"{j}/again.boards", ",".join(four) + "\n")
    put(f"{j}/host/k-carry.txt", "".join(f"adapter_b k {fb}: no stored record, 2 built: DIFFERS\n" for fb in four))
    for fb in four:
        put(f"{j}/boards/{LAB[fb]}/records-k/records/k/{fb}/adapter_b.json", record("2026-02-02", fb, "adapter_b", made))
        if fb in done: put(f"{j}/boards/{LAB[fb]}/kinds.done", "feed\n")
    put(f"{j}/kind-k-shared/records/k-host/host/adapter_b.json", {"adapter": "adapter_b"})
    r = subprocess.run(["bash", f"{H}/kind-first.sh", "take", "k", *(["--again"] if again else []), "b"], capture_output=True, text=True, env=dict(os.environ, VL_REPO=rep, VL_UPDATE_DIR=u))
    got = sorted(f for f in LAB.values() if os.path.isdir(f"{b}/boards/{f}/records-k")) if r.returncode == 0 else []
    return r.returncode, r.stdout + r.stderr, got, os.path.exists(f"{b}/boards.done"), os.path.exists(f"{b}/kind-k-shared")


rc, o, got, done, shared = take("good")
check("take --again: four new records, two stored ones stay; no host answers taken", rc == 0 and got == sorted(LAB[f] for f in four) and done and not shared and o.count("its stored record stays") == 2, o)
rc, o, got, done, _ = take("undone", done=four[:3])
check("a named board did not finish: nothing taken", rc == 2 and not done and "adapter_b k stm32g474: the joint run's board is not done" in o, o)
rc, o, got, done, _ = take("noline", ledger=rest[:1])
check("a stored record without a MATCH line: nothing taken", rc == 2 and not done and "stm32g0b1: its stored record has no MATCH line" in o, o)
rc, o, got, done, _ = take("other", made="b9")
check("the new records are of other images: nothing taken", rc == 2 and not done and "are not the 2 built" in o, o)
# take after a first series: what the joint run did not measure stays when the ledger has it
rc, o, got, done, shared = take("first", again=False)
check("take: four new records and the host's answers, two stored ones of other images stay", rc == 0 and got == sorted(LAB[f] for f in four) and done and shared and o.count("its stored record stays") == 2, o)
rc, o, got, done, _ = take("firstnoline", ledger=rest[:1], again=False)
check("take: a stored record without a MATCH line: nothing taken", rc == 2 and not done and "stm32g0b1: its stored record has no MATCH line" in o, o)
rc, o, got, done, _ = take("firstother", made="b9", again=False)
check("take: the new records are of other images: nothing taken", rc == 2 and not done and "are not the 2 built" in o, o)
# take_written.py: the writers' files into the work tree
def written(name, have, made):
    """have: the work tree's files, made: the writer's, both {path under libs/b/k/b/configs: text}"""
    d = f"{W}/written-{name}"; cf = "libs/b/k/b/configs"
    for root, files in (("wt", have), ("out", made)):
        os.makedirs(f"{d}/{root}")
        for p, t in files.items(): put(f"{d}/{root}/{cf}/{p}", t)
    put(f"{d}/out/libs/a/k/a/configs/a/use.json", "another library's")
    r = subprocess.run([sys.executable, "-I", f"{H}/take_written.py", f"{d}/wt", "b", f"{d}/taken", f"{d}/out"], capture_output=True, text=True)
    read = lambda p: open(f"{d}/wt/{cf}/{p}").read() if os.path.isfile(f"{d}/wt/{cf}/{p}") else None
    return r.returncode, r.stdout + r.stderr, read, [x.replace(cf + "/", "") for x in open(f"{d}/taken").read().split("\n") if x], os.path.exists(f"{d}/wt/libs/a")


rc, o, read, log, other = written("good", {"b/use.json": "old", "b/results/r1.json": "stored"}, {"b/use.json": "new", "b/results/r1.json": "again", "b/results/r2.json": "2", "b/x.txt": "x", "b-named/use.json": "named"})
check("take_written: a configuration that has only its use.json is taken; a use.json that differs too; a stored result stays",
      rc == 0 and read("b-named/use.json") == "named" and read("b/use.json") == "new" and read("b/results/r1.json") == "stored" and read("b/results/r2.json") == "2"
      and read("b/x.txt") is None and not other and log == ["changed b/use.json", "new b/results/r2.json", "new b-named/use.json"], o + str(log))
rc, o, read, log, _ = written("bad", {"b-named": "a file where the directory belongs"}, {"b-named/use.json": "named"})
check("take_written: a copy that cannot be made ends it", rc == 1 and "b-named/use.json" in o and not log, o + str(log))
shutil.rmtree(W)
print(f"test_kinds_again: {fails} cases not as expected")
sys.exit(1 if fails else 0)
