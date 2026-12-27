#!/usr/bin/env python3
"""The cryptographic primitives' test: site/data/crypto.json says what the result and use files say, read here from
the files themselves (the newest date of each configuration, test and board), not with site/crypto_data.py's code:
every board a use file declares has a row, one without a result there lists every test as not tested; the numbers
and the known answers are the results'; the results page shows each measured row with its record's link and each
unmeasured one as "supported, not tested"; the data and the page are up to date.
Usage: python3 -I site/test_crypto_data.py   exit 1 if a check fails"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crypto_data   # noqa: E402
import crypto_tables   # noqa: E402

fails = []


def check(cond, what):
    if not cond:
        fails.append(what)
        print("FAIL " + what)


newest, uses = {}, {}
for f in glob.glob(os.path.join(ROOT, "libs", "*", "crypto", "*", "configs", "*", "results", "*.json")):
    r = json.load(open(f))
    k = (r["config"], r["test"], r["board"])
    if k not in newest or r["date"] > newest[k]["date"]:
        newest[k] = r
for f in glob.glob(os.path.join(ROOT, "libs", "*", "crypto", "*", "configs", "*", "use.json")):
    u = json.load(open(f))
    uses[u["id"]] = u
data = json.load(open(crypto_data.OUT))
check(open(crypto_data.OUT).read() == crypto_data.text(), "site/data/crypto.json is up to date")
now, want = crypto_tables.page_text()
check(now == want, f"{crypto_tables.PAGE} is up to date")
mnow, mwant = crypto_tables.page_text(crypto_tables.METHOD)
check(mnow == mwant, f"{crypto_tables.METHOD} is up to date")
for u in uses.values():
    t = u.get("documented_timing")
    check(f"| {u['library']} | " in mnow and (not t or f'"{t["quote"]}"' in mnow and t["where"] in mnow),
          f"{u['id']}: the method page quotes the library's own words on timing as its use file has them")
check(len(data["rows"]) > 0, "the data has rows (the writers' results are in the tree)")
measured = {b for (c, t, b) in newest if b != "host"}
said_not = {(u["config"], b) for u in uses.values() for b in ((u.get("aead") or {}).get("not_measured") or {}).get("text", "").split()}
left_out = {(u["config"], b) for u in uses.values() for b in ((u.get("aead") or {}).get("not_tested") or {}).get("text", "").split()}
want_rows = {(u["config"], b["id"]) for u in uses.values() for b in u.get("boards") or [] if b["id"] in measured} | {x for x in said_not | left_out if x[1] in measured}
check({(r["config"], r["board"]) for r in data["rows"] if r.get("not_measured")} == {x for x in said_not if x[1] in measured},
      "the rows that say \"not measured\" are those the use files name")
check({(r["config"], r["board"]) for r in data["rows"]} == want_rows,
      "every declared board with any result there has a row, one named as not measured too, and no other")
by_config = {u["config"]: u for u in uses.values()}
for r in data["rows"]:
    u = by_config[r["config"]]
    cy, sz, ka = (newest.get((u["id"], t, r["board"])) for t in ("cycles", "size", "kat"))
    check(r.get("not_tested", []) == [t for t, x in (("kat", ka), ("cycles", cy), ("size", sz)) if not x],
          f"{r['config']} {r['board']}: not_tested names the tests without a result")
    if cy:
        tabs = crypto_data.TABLES.get(u["primitive"])   # a job with a table per direction: the operations the result has
        check(r["cycles"] == {c: {k: v for k, v in cy["values"][c].items() if not k.startswith("cpb")} if tabs else
                              {op: (cy["values"].get(c) or {}).get(op) for op in crypto_data.OPS}
                              for c in ("on", "off")}, f"{r['config']} {r['board']}: the cycles are the result's")
        for t in tabs or []:
            tcpb = {c: cy["values"][c][t["cpb"]] for c in ("on", "off") if t["cpb"] in cy["values"][c] or c not in (cy["values"].get("not_timed") or [])}
            check(r.get(t["cpb"]) == tcpb, f"{r['config']} {r['board']}: {t['cpb']} is the result's")
        check(not tabs or r["timed_buffers"] == cy["values"]["timed_buffers"], f"{r['config']} {r['board']}: the form timed is the result's")
        check(r.get("not_timed") == cy["values"].get("not_timed"), f"{r['config']} {r['board']}: what was not timed is the result's")
        check(r["record"] == cy["source"][0], f"{r['config']} {r['board']}: the record is the cycles result's")
        want_cpb = {c: cy["values"][c]["cpb"] for c in ("on", "off") if (cy["values"].get(c) or {}).get("cpb")}
        check(r.get("cpb") == (want_cpb or None) if crypto_data.CPB_SHOWN else "cpb" not in r,
              f"{r['config']} {r['board']}: cycles per byte is the cycles result's")
    if sz:
        for k in ("flash_bytes", "ram_bytes", "ctx_bytes", "stream_bytes", "stack_bytes"):
            check(r.get(k) == sz["values"].get(k), f"{r['config']} {r['board']}: {k} is the size result's")
        if any("stack_bytes" in x for x in data["rows"] if x["board"] == r["board"]) and "stack_bytes" not in r:
            check(any(ln.startswith(f"| [{u['full_name']}]({os.path.relpath(os.path.join(ROOT, r['record']), os.path.join(ROOT, 'site/content'))}) |")
                      and ln.endswith("| not measured |") for ln in now.splitlines()),
                  f"{r['config']} {r['board']}: a stack that was not measured says so")
    if ka:
        check(r["kat"]["sets"] == ka["values"]["sets"] and ka["values"]["pass"] is True,
              f"{r['config']} {r['board']}: the known answers are the result's, and passed")
    if r["record"]:
        link = os.path.relpath(os.path.join(ROOT, r["record"]), os.path.join(ROOT, "site/content"))
        check(f"]({link}) |" in now, f"{r['config']} {r['board']}: the results page links its record")
    else:
        check(any(ln.startswith(f"| {u['full_name']} |") and f"| {crypto_tables.NOT_MEASURED if r.get('not_measured') else crypto_tables.NOT_TESTED} |" in ln
                  for ln in now.splitlines()),
              f"{r['config']} {r['board']}: the results page says supported, not tested, or not measured")
for c in data["configs"]:
    hk = newest.get((uses_id := next(i for i, u in uses.items() if u["config"] == c["id"]), "kat", "host"))
    check(c["host_kat"] == ({"sets": hk["values"]["sets"], "pass": True, **{k: hk["values"][k] for k in
                             ("not_taken", "refused_output", "not_defined_by_c") if hk["values"].get(k)}} if hk else None),
          f"{c['id']}: the host's known answers are the result's")
    check(c["boards"] == [b["id"] for b in uses[uses_id].get("boards") or []], f"{c['id']}: the declared boards")
    why = uses[uses_id].get("host_known_answers")
    check(c["host_known_answers"] == why and (not why or f"| {c['name']} | {why} | – |" in now),
          f"{c['id']}: the results page says why it has no known answers on the host")
    f, own = c["filters"], set(uses[uses_id].get("options") or [])
    same = [set(u.get("options") or []) for u in uses.values() if u["library"] == uses[uses_id]["library"] and u["primitive"] == c["primitive"]]
    said = uses[uses_id].get("build")
    if said:
        check(f["build"] == [{"default": "the library's default", "own": "with options of its own", "one-of": "one of the library's implementations"}[said["is"]]]
              and c.get("build_note") == said.get("note"), f"{c['id']}: its build is what its use file says")
    else:
        check(f["build"] == [crypto_data.OWN if own - set.intersection(*same) else crypto_data.DEFAULT],
              f"{c['id']}: with options of its own only where another configuration of the library is without them")
    check((f["lang"] == [crypto_data.ASM]) == (", asm)" in c["name"]) and f["licence"] and
          all(x in c["licence_short"] for x in f["licence"]), f"{c['id']}: its language and licence")
    check(("Unlicense" in f["licence"]) == ("Unlicense (public domain)" in c["licence_short"]), f"{c['id']}: the Unlicense says what it is")
    if c["primitive"] in crypto_data.AES:
        a, ks = uses[uses_id]["aead"], uses[uses_id].get("key_lens")
        check(f["tables"] == [a["tables"]["text"]] == [c["aead"]["tables"]["text"]] and a["tables"]["where"], f"{c['id']}: its AES tables are its use file's word")
        check([int(x) for x in c.get("keys", "").replace(" and ", " ").replace(",", "").split()[:-1]] == [8 * k for k in ks or []], f"{c['id']}: its key lengths")
        check((c.get("after_refusal") == "undefined") == (bool(ks) and "output data is undefined" in a["after_refusal"]["text"]), f"{c['id']}: documented as undefined")
        for k in ("limits", "limits_tag"):
            check(k not in a or (f'"{a[k]["text"]}" ({a[k]["where"]})' in mnow), f"{c['id']}: the method page quotes its {k}")
    else:
        check("tables" not in f and "keys" not in c, f"{c['id']}: no AES tables")
# every note of a use file stands on the results page once under its own configuration, or once for all of its library's
for p in data["primitives"]:
    part = now.split(f"## {p['name']}\n")[1].split("\n## ")[0]
    part = part.split("### What was built and timed\n")[1] if "### What was built and timed\n" in part else ""
    said = {}
    head = None
    for ln in part.splitlines():
        if ln.startswith("- "):
            head = ln[2:-1]
        elif ln.startswith("    - "):
            said.setdefault(head, []).append(ln[6:])
    for c in [c for c in data["configs"] if c["primitive"] == p["id"]]:
        u = by_config[c["id"]]
        want = [n for n in [(u.get("build") or {}).get("note")] + (u.get("notes") or []) if n]
        got = said.get(f"{c['library_name']}, every configuration", []) + said.get(c["name"], [])
        check(sorted(x.split(" (")[0] for x in got) == sorted(n["text"].split(" (")[0] for n in want) and
              all(any(x.startswith(n["text"] + " (") and n["where"].removeprefix("https://") in x for x in got) for n in want),
              f"{c['id']}: the results page has its use file's notes, each once with its place")
        check(c["notes"] == (u.get("notes") or []), f"{c['id']}: its notes are its use file's")
# a set the host's test does not take has a line in its job's part with its count and its reason, the configurations
# after it (two jobs may have the same set, count and reason)
for c in data["configs"]:
    part = now.split(f"## {next(p['name'] for p in data['primitives'] if p['id'] == c['primitive'])}\n")[1].split("\n## ")[0]
    for x in (c["host_kat"] or {}).get("not_taken") or []:
        got = [ln for ln in part.splitlines() if ln.startswith(f"- {x['name']}, {x['vectors']} vector") and f": {x['why']}. " in ln]
        check(len(got) == 1 and c["name"] in got[0].split(f": {x['why']}. ")[1].rstrip(".").split("; "), f"{c['id']}: {x['name']} not taken, and why")
# a known-answer result that failed, does not say it passed, or names no vectors stops the build
one = {"name": "s", "source": "x", "vectors": 2, "passed": 2}
for what, v in (("pass false", {"pass": False, "sets": [one]}), ("no pass", {"sets": [one]}),
                ("a vector failed", {"pass": True, "sets": [dict(one, passed=1)]}), ("no sets", {"pass": True, "sets": []}),
                ("no vectors", {"pass": True, "sets": [dict(one, vectors=0, passed=0)]})):
    try:
        crypto_data.kat_of({"values": v}, "test")
        check(False, f"kat_of refuses a result with {what}")
    except SystemExit:
        pass
check(crypto_data.kat_of({"values": {"pass": True, "sets": [one]}}, "test")["pass"], "kat_of takes a passed result")
# the front page counts the boards of every kind by name (site/build.py boards_of_data): this kind's have the same names
known = {b["name"] for b in json.load(open(os.path.join(HERE, "data/libs.json")))["boards"]}
for b in data["boards"]:
    check(data["facts"][b]["name"] in known, f"{b}: its name is one of the ring buffers' boards")
print(f"{len(data['rows'])} rows checked; {len(fails)} failed")
sys.exit(1 if fails else 0)
