#!/usr/bin/env python3
"""Our reference row made at page build (site/ref_rows.py) on small made-up trees: its range is over the records of
the configurations present; a library not present is not in it, and a library at an end of the range moves that end
when it leaves; the stored result's numbers and sources are not used; a board with no configuration's record has no
reference row; only the first pass counts. Usage: site/test_ref_rows.py   exit 1 if a case is not as expected"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_rows   # noqa: E402

bad = 0
B = "nucleo-g474re"
K = f"cycles|{B}||1"
LAYOUT = {"on": {"init": None, "pair/alloc": None}, "off": {"init": None, "pair/alloc": None}}


def check(name, got, want):
    global bad
    if got != want:
        bad += 1
        print(f"FAIL {name}: {got!r}, expected {want!r}")
    else:
        print(f"ok   {name}")


def record(root, path, places):
    """places: [(first pass's init mean with the cache on, its pair/alloc mean)]; a second pass far off, never counted"""
    def base(i, a):
        return {"init/cache_on": {"mean": i}, "pair/alloc/cache_on": {"mean": a},
                "init/cache_off": {"mean": i + 100}, "pair/alloc/cache_off": {"mean": a + 100}}
    rec = {"images": [{"place": p, "runs": [{"pass": 2, "baseline": base(9999, 9999)}, {"pass": 1, "baseline": base(i, a)}]}
                      for p, (i, a) in enumerate(places)]}
    os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
    json.dump(rec, open(os.path.join(root, path), "w"))


def lib(name, date="2026-12-01"):
    res = {K: {"test": "cycles", "board": B, "date": date, "source": [f"libs/{name}/r/{B}.json"], "values": LAYOUT,
               "records_in_release": True}}
    return (name, {"id": name}, res, False)


def ref(stored_board=B):
    k = f"cycles|{stored_board}||1"
    res = {k: {"test": "cycles", "board": stored_board, "date": "2026-11-01", "run": {"board": "x"},
               "source": ["records/pools/gone/adapter_gone.json"], "values": {"on": {"init": [1, 1]}}, "records_in_release": True}}
    return ("ref", {"id": "ref", "role": "baseline"}, res, True)


with tempfile.TemporaryDirectory() as w:
    record(w, f"libs/a/r/{B}.json", [(10.0, 5.0), (11.0, 6.0)])
    record(w, f"libs/b/r/{B}.json", [(10.5, 4.0), (12.0, 5.5)])   # b: the lowest pair/alloc, the highest init
    record(w, f"libs/c/r/{B}.json", [(10.2, 5.2)])                 # c: inside the range
    full = [lib("a"), lib("b"), lib("c", "2026-12-05"), ref()]

    r = ref_rows.remake(copy.deepcopy(full), "pools", w)[-1][2][K]
    check("all three present: the range over every first-pass placement",
          r["values"],
          {"on": {"init": [10.0, 12.0], "pair/alloc": [4.0, 6.0]}, "off": {"init": [110.0, 112.0], "pair/alloc": [104.0, 106.0]}})
    check("the sources are the records present, the stored one gone",
          r["source"], [f"libs/a/r/{B}.json", f"libs/b/r/{B}.json", f"libs/c/r/{B}.json"])
    check("the date is the earliest of the records used", r["date"], "2026-12-01")
    check("the board's facts stay the stored result's", r["run"], {"board": "x"})

    r = ref_rows.remake(copy.deepcopy([lib("a"), lib("b"), ref()]), "pools", w)[-1][2][K]
    check("c absent (inside the range): the range does not move", r["values"]["on"],
          {"init": [10.0, 12.0], "pair/alloc": [4.0, 6.0]})
    check("c absent: not among the sources", r["source"], [f"libs/a/r/{B}.json", f"libs/b/r/{B}.json"])

    r = ref_rows.remake(copy.deepcopy([lib("a"), lib("c"), ref()]), "pools", w)[-1][2][K]
    check("b absent (at both ends): both ends move to what is left", r["values"]["on"],
          {"init": [10.0, 11.0], "pair/alloc": [5.0, 6.0]})

    cs = ref_rows.remake(copy.deepcopy([lib("a"), ref("pico2")]), "pools", w)
    check("a board where no configuration has a record: no reference row", cs[-1][2], {})

    cs = ref_rows.remake(copy.deepcopy([ref()]), "pools", w)
    check("no library at all: no reference row", cs[-1][2], {})

    gone = lib("d")
    gone[2][K]["records_in_release"] = False
    r = ref_rows.remake(copy.deepcopy([lib("a"), gone, ref()]), "pools", w)[-1][2][K]
    check("a result whose record is not in the release is not in the range", r["source"], [f"libs/a/r/{B}.json"])

print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
