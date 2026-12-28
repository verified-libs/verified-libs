#!/usr/bin/env python3
"""write_configs.py TREE OUT [--kind rb] [--contract RUN_FILE LABEL DATE TOOLS]... [--genmc LOG LABEL DATE TOOLS]
   write_configs.py TREE OUT --kind KIND: another kind's configurations, by its reader write_configs_<KIND>.py beside
   this file, in the same form (tools-v1.11: pools).
The ring-buffer configurations' directories
(the reviewer's design of 2026-12-09: one configuration = one row = one directory on its library's branch), written from
the records and summaries that exist, nothing measured again and no record changed. Re-running it gives the same bytes.

TREE: a joined release tree. OUT: where libs/<lib>/rb/<unit>/configs/<id>/ are written (copied onto the branches after).
For each configuration of each ring-buffer unit (unit.tsv), in configs/<id>/:
  use.json   the declared use: for the base configurations from page/capabilities.json and the unit's hand-read file
             use-read.tsv (configuration, field, quoted words, file:line; read by the reviewer; fields
             concurrent_contexts, modes-MPSC/SPMC/MPMC); a configuration with no use-read.tsv rows whose
             use.json is already in TREE (the forms, written once by hand) is read, never written; one with rows is
             always written from them (tools-v1.10.1).
             tools-v1.8 (a configuration declared before it is measured, from use-read.tsv alone): fields cores-1 and
             cores-2 (when either is read, the cores are those read, in place of the defaults), zero-copy, and
             boards (the quoted-words column holds the board ids where it can run, comma-separated, the file:line
             column why not on the others); a configuration with its boards read and no page fragment entry of its own
             takes its library and "own" from the unit's other configurations; base (the quoted-words column names
             another configuration of the unit): a define or type variant takes that configuration's declaring
             statements (concurrent use, interrupts, modes, cores, zero-copy, mutex), and each of those the variant
             reads itself replaces the base's (the reviewer's ruling, 2026-12-10)
  results/<test>-<board|host>-<mode|none>-<cores>c-<date>.json   one per measured result inside the declared use:
             speed    records/bench-v2/<board>/ (the page's numbers: placement 0, first pass; range over all)
             size     records/size/<board>-rb-size-*.json (the newest per board; a file of every library),
                      records/rb-size/<board>/<adapter>.json (tools-v1.17: one per configuration and board), or
                      libs/<lib>/rb/<unit>/configs/<id>/records/rb-size/<board>.json (tools-v1.17.1), or
                      .../configs/<id>/records/rb-size-<date>/<board>.json (tools-v1.18.2: a newer one beside it)
             isr      the ISR stress test's campaign summaries (records/campaign/<board>.json, 2026-12-02/,
                      2026-12-03-two-core/, 2026-12-09/<unit>/): one core = every mode but smp*, two cores = smp*
             two-irq  records/campaign/mp-*/<unit>/<board>.json (oc-*: two cores)
             and the records a campaign of the configuration placed under it (configs/<id>/records/<campaign>/,
             tools-v1.6): counted by the tests' own rules
             contract the stored runs given with --contract (verify/contract's runs; the file and its label)
             genmc    the log of verify/genmc/run.sh given with --genmc
A test whose use the configuration does not declare gets no file (the page: "not applicable"); not-migrated.tsv in OUT
lists every existing result left out so, with why.
"""
import collections, glob, json, os, re, sys

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
# the tests' own names of a configuration -> its record name (the bench record's): the ISR test's library 41 and the
# two-interrupt test name some configurations their own way; the contract runs drop the language
ALIAS = {
    "pxq RingBuffer_PackedState, CrossCore (C++)": "pxq Topology::CrossCore (C++)",
    "pxq RingBuffer_PackedState, Topology::MPSC": "pxq Topology::MPSC (C++)",
    "pxq RingBuffer_PackedState, Topology::SPMC": "pxq Topology::SPMC (C++)",
    "pxq RingBuffer_PackedState, Topology::MPMC": "pxq Topology::MPMC (C++)",
    "pxq RingBuffer_PackedState, Topology::MPSC, reserve/commit": "pxq Topology::MPSC, reserve/commit (C++)",
    "RIOT tsrb": "RIOT tsrb (C)", "wizard97 + PRIMASK macros": "wizard97 + PRIMASK macros (C++)",
    "DNedic lockfree mpmc::Queue": "DNedic lockfree mpmc::Queue (C++)",
    "pxq SPSC": "pxq RingBuffer_PackedState (C++)", "pxq MPSC": "pxq Topology::MPSC (C++)",
    "pxq SPMC": "pxq Topology::SPMC (C++)", "pxq MPMC": "pxq Topology::MPMC (C++)",
    "pxq MPSC reserve/commit": "pxq Topology::MPSC, reserve/commit (C++)",
    "pxq Topology::CrossCore": "pxq Topology::CrossCore (C++)",
    "pxq CrossCore<MPSC<OneCoreLock>>": "pxq Topology::CrossCore MPSC, OneCoreLock (C++)",
    "pxq CrossCore<SPMC<OneCoreLock>>": "pxq Topology::CrossCore SPMC, OneCoreLock (C++)",
}


# verify/genmc/run.sh's check labels -> (configuration, mode, cores, scenario): the run's own words, matched from the start;
# a label not here is listed in not-migrated.tsv (a control, a probe, a variant that is not a shown configuration)
# A new check needs no row here: its label in the library's own line of run.sh ends with what the row would say,
# "NAME {CONFIGURATION | MODE | CORES | SCENARIO}", e.g. 'x put_n/get_n {x (C) | SPSC | 1 | block}'; the stored check is NAME
GENMC_NAMED = re.compile(r"^(?P<name>.+?) \{(?P<c>[^|{}]+) \| (?P<mode>[A-Z]+) \| (?P<cores>[12]) \| (?P<sc>[^|{}]+)\}$")
GENMC = [
    (r"lwrb v3\.4\.0 \(C11 atomics\)$", "lwrb (C)", "SPSC", 1, "single"),
    (r"lwrb v3\.4\.0 lwrb_write_byte/lwrb_read_byte$", "lwrb (C)", "SPSC", 1, "lwrb_write_byte/lwrb_read_byte"),
    (r"lwrb write/read, multi-byte$", "lwrb (C)", "SPSC", 1, "block"),
    (r"lwrb zero-copy \(linear block\)$", "lwrb (C)", "SPSC", 1, "zero-copy"),
    (r"diffstorm \S+ \(fixed upstream\) as is$", "diffstorm cb (C)", "SPSC", 1, "single"),
    (r"rigtorp SPSCQueue \S+$", "rigtorp SPSCQueue (C++)", "SPSC", 1, "single"),
    (r"ETL queue_spsc_atomic \S+$", "ETL queue_spsc_atomic (C++)", "SPSC", 1, "single"),
    (r"ETL front\(value\) \+ pop\(\)$", "ETL queue_spsc_atomic (C++)", "SPSC", 1, "front(value) + pop()"),
    (r"ETL empty\(\) \+ front\(\) ref \+ pop\(\)$", "ETL queue_spsc_atomic (C++)", "SPSC", 1, "empty() + front() + pop()"),
    (r"polycratia spscring \S+$", "polycratia spscring (C++)", "SPSC", 1, "single"),
    (r"polycratia try_push_n/try_pop_n$", "polycratia spscring (C++)", "SPSC", 1, "block"),
    (r"rt-spsc \S+$", "rt-spsc (C++)", "SPSC", 1, "single"),
    (r"kostyk348 lf_spsc \S+$", "kostyk348 lf_spsc (C)", "SPSC", 1, "single"),
    # tools-v1.21.44: LFRB's block calls, before its row that takes any one word
    (r"QuantumLeaps LFRB put_block/get_block$", "QuantumLeaps LFRB (C)", "SPSC", 1, "block"),
    (r"QuantumLeaps LFRB put_block, single get$", "QuantumLeaps LFRB (C)", "SPSC", 1, "put_block, single get"),
    (r"QuantumLeaps LFRB single put, get_block$", "QuantumLeaps LFRB (C)", "SPSC", 1, "single put, get_block"),
    (r"QuantumLeaps LFRB \S+$", "QuantumLeaps LFRB (C)", "SPSC", 1, "single"),
    (r"micoring \S+ \(SPSC mode\)$", "micoring SPSC mode (C)", "SPSC", 1, "single"),
    (r"micoring push_many/pop_many$", "micoring SPSC mode (C)", "SPSC", 1, "block"),
    (r"micoring peek \+ pop\(NULL\)$", "micoring SPSC mode (C)", "SPSC", 1, "peek + pop"),
    (r"micoring zero-copy, SPSC mode$", "micoring SPSC mode (C)", "SPSC", 1, "zero-copy"),
    (r"micoring \S+ \(SPSC padded mode\)$", "micoring SPSC padded mode (C)", "SPSC", 1, "single"),
    (r"micoring push_many/pop_many, padded mode$", "micoring SPSC padded mode (C)", "SPSC", 1, "block"),
    (r"micoring peek \+ pop\(NULL\), padded mode$", "micoring SPSC padded mode (C)", "SPSC", 1, "peek + pop"),
    (r"micoring zero-copy, padded mode$", "micoring SPSC padded mode (C)", "SPSC", 1, "zero-copy"),
    (r"micoring \S+ \(SPSC shadow mode\)$", "micoring SPSC shadow mode (C)", "SPSC", 1, "single"),
    (r"micoring push_many/pop_many, shadow mode$", "micoring SPSC shadow mode (C)", "SPSC", 1, "block"),
    (r"micoring peek \+ pop\(NULL\), shadow mode$", "micoring SPSC shadow mode (C)", "SPSC", 1, "peek + pop"),
    (r"micoring zero-copy, shadow mode$", "micoring SPSC shadow mode (C)", "SPSC", 1, "zero-copy"),
    (r"micoring \S+ \(SPSC padded \+ shadow mode\)$", "micoring SPSC padded + shadow mode (C)", "SPSC", 1, "single"),
    (r"micoring push_many/pop_many, padded \+ shadow mode$", "micoring SPSC padded + shadow mode (C)", "SPSC", 1, "block"),
    (r"micoring peek \+ pop\(NULL\), padded \+ shadow mode$", "micoring SPSC padded + shadow mode (C)", "SPSC", 1, "peek + pop"),
    (r"micoring zero-copy, padded \+ shadow mode$", "micoring SPSC padded + shadow mode (C)", "SPSC", 1, "zero-copy"),
    (r"Zephyr ring_buf \S+ \(CONFIG_SMP\)$", "Zephyr ring_buf, CONFIG_SMP (C)", "SPSC", 1, "single"),
    (r"Zephyr put/get, multi-byte \(SMP\)$", "Zephyr ring_buf, CONFIG_SMP (C)", "SPSC", 1, "block"),
    (r"Zephyr zero-copy put_ptr/get_ptr \(SMP\)$", "Zephyr ring_buf, CONFIG_SMP (C)", "SPSC", 1, "zero-copy"),
    (r"DNedic lockfree \S+ spsc::RingBuf$", "DNedic lockfree spsc::RingBuf (C++)", "SPSC", 1, "single"),
    (r"lockfree RingBuf bulk Write/Read$", "DNedic lockfree spsc::RingBuf (C++)", "SPSC", 1, "block"),
    # tools-v1.10: the bipartite buffers, one element through their regions
    (r"DNedic lockfree \S+ spsc::BipartiteBuf$", "DNedic lockfree spsc::BipartiteBuf (C++)", "SPSC", 1, "single"),
    (r"ETL bip_buffer_spsc_atomic \S+$", "ETL bip_buffer_spsc_atomic (C++)", "SPSC", 1, "single"),
    (r"ETL queue_mpmc_mutex \S+, -DNP=2 -DNC=1", "ETL queue_mpmc_mutex (C++)", "MPSC", 1, "2 producers, 1 consumer"),
    (r"ETL queue_mpmc_mutex \S+, -DNP=1 -DNC=2", "ETL queue_mpmc_mutex (C++)", "SPMC", 1, "1 producer, 2 consumers"),
    (r"lockfree mpmc::Queue \S+, -DNP=2 -DNC=1", "DNedic lockfree mpmc::Queue (C++)", "MPSC", 1, "2 producers, 1 consumer"),
    (r"lockfree mpmc::Queue \S+, -DNP=1 -DNC=2", "DNedic lockfree mpmc::Queue (C++)", "SPMC", 1, "1 producer, 2 consumers"),
    (r"pxq CrossCore<SPSC> push/pop$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "single"),
    (r"pxq CrossCore<SPSC>, NOSF$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "single, without signal fences"),
    (r"pxq PXQ_N$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "block"),
    (r"pxq PXQ_N, NOSF$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "block, without signal fences"),
    (r"pxq PXQ_ZC$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "zero-copy"),
    (r"pxq PXQ_ZC, NOSF$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "zero-copy, without signal fences"),
    (r"pxq PXQ_PEEK$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "peek"),
    (r"pxq PXQ_PEEK, NOSF$", "pxq Topology::CrossCore (C++)", "SPSC", 2, "peek, without signal fences"),
]


def slug(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", re.sub(r" \((C|C\+\+|Rust)\)$", "", name).lower())).strip("-")


def board_id(text):
    t = text.lower()
    for k, v in (("nrf5340", "nrf5340dk"), ("g0b1", "nucleo-g0b1re"), ("g474", "nucleo-g474re"), ("h723", "nucleo-h723zg"),
                 ("sam d20", "sam-d20-xpro"), ("pico 2", "pico2"), ("rp2350", "pico2")):
        if k in t:
            return v
    raise ValueError(text)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


UNIT_NAME = {}   # unit dir -> the library's display name, unit.tsv's sixth column where it has one (tools-v1.10)


def units(tree):
    """record name -> (lib, unit dir relative to tree); UNIT_NAME from the sixth column"""
    out = {}
    for u in sorted(glob.glob(os.path.join(tree, "libs/*/rb/*/unit.tsv"))):
        for l in open(u):
            if l.startswith("#") or not l.strip():
                continue
            f = l.rstrip("\n").split("\t")
            for c in f[3].split(";"):
                out[c] = (u.split(os.sep)[-4], os.path.relpath(os.path.dirname(u), tree))
            if len(f) > 5 and f[5].strip():
                UNIT_NAME[os.path.relpath(os.path.dirname(u), tree)] = f[5].strip()
    return out


def canon(name, known):
    n = ALIAS.get(name, name)
    if n in known:
        return n
    for k in known:
        if re.sub(r" \((C|C\+\+|Rust)\)$", "", k) == n:
            return k
    return None


# --- the declared use ---------------------------------------------------------------------------------------------

def use_files(tree, U):
    """record name -> its use.json content (the forms' as written by hand; the base ones built here)"""
    caps, metas, reads = {}, {}, collections.defaultdict(dict)
    seen = set()   # a unit's files once (U holds each of its configurations)
    for _, (lib, ud) in U.items():
        if ud in seen:
            continue
        seen.add(ud)
        for kind, store in (("capabilities", caps), ("meta", metas)):
            p = os.path.join(tree, ud, "page", kind + ".json")
            if os.path.isfile(p):
                for e in json.load(open(p))["entries"]:
                    store[e[1]] = e[2]
        p = os.path.join(tree, ud, "use-read.tsv")
        if os.path.isfile(p):
            for l in open(p):
                if l.startswith("#") or not l.strip():
                    continue
                c, field, quote, where = l.rstrip("\n").split("\t")[:4]
                reads[c][field] = {"quote": quote, "where": where}
                if field == "note":   # tools-v1.10.6: several note rows of a configuration, each a note, in file order
                    reads[c].setdefault("notes-all", []).append({"quote": quote, "where": where})
    # tools-v1.8: per unit, the library and "own" of its configurations that have page fragment entries (the first, in
    # name order), for a configuration declared before it has entries of its own
    unit_lib, unit_own = {}, {}
    for c, (lib, ud) in sorted(U.items()):
        if c in caps and caps[c].get("library"):
            unit_lib.setdefault(ud, caps[c]["library"])
        if c in metas:
            unit_own.setdefault(ud, bool(metas[c].get("own")))
    out = {}
    for c, (lib, ud) in sorted(U.items()):
        hand = os.path.join(tree, ud, "configs", slug(c), "use.json")
        # tools-v1.10.1 (the reviewer's ruling, 2026-12-10): a configuration with use-read.tsv rows is always written from
        # them, base or variant, its file in TREE or not, so a release tree and an empty one go the same way; only one
        # with no rows keeps the use file TREE holds (written by hand)
        if os.path.isfile(hand) and c not in reads:
            out[c] = (json.load(open(hand)), True)
            continue
        cap, meta, rd = caps.get(c) or {}, metas.get(c) or {}, reads.get(c) or {}
        # declared before it is measured: no page fragment entry yet, and its boards read (tools-v1.8)
        fresh = c not in caps and c not in metas and "boards" in rd
        use = {"schema": "vl-use/1", "config": c, "name": re.sub(r" \((C|C\+\+|Rust)\)$", "", c),
               "lang": re.search(r"\((C|C\+\+|Rust)\)$", c).group(1),
               "library": cap.get("library") or (unit_lib.get(ud) if fresh else None) or lib,
               "own": bool(meta.get("own")) if not fresh else unit_own.get(ud, False),
               "modes": {}, "cores": {}, "concurrent_contexts": None, "interrupts": None, "zero_copy": None}
        # concurrent use and SPSC: only by the statement read at the pin (use-read.tsv); none read, not declared
        cc = rd.get("concurrent_contexts")
        if cc:
            use["concurrent_contexts"] = cc
            # interrupt use: its own statement where one is read (e.g. a mutex type parameter's), not declared where its
            # lock spins or blocks (with the line), else the same statement (the reviewer's ruling 5, 2026-12-09)
            if rd.get("interrupts-not"):
                use["interrupts"] = None
                use["interrupts_not"] = rd["interrupts-not"]
            else:
                use["interrupts"] = rd.get("interrupts") or cc
            if rd.get("mutex"):
                use["mutex"] = rd["mutex"]
            use["modes"]["SPSC"] = cc
            use["cores"]["1"] = cc
            for m in ("MPSC", "SPMC", "MPMC"):   # several producers or consumers: only by a statement read for it
                if rd.get("modes-" + m):
                    use["modes"][m] = rd["modes-" + m]
        tc, zc = cap.get("two_cores") or {}, cap.get("zero_copy") or {}
        if tc.get("value") == "this configuration" and cc:   # two cores: the capability reading's own place
            use["cores"]["2"] = {"where": tc.get("where")}
        if zc.get("value") == "this configuration":
            use["zero_copy"] = {"where": zc.get("where")}
        if cc and (rd.get("cores-1") or rd.get("cores-2")):   # tools-v1.8: the cores as read, in place of the defaults
            use["cores"] = {k: rd["cores-" + k] for k in ("1", "2") if rd.get("cores-" + k)}
        if rd.get("zero-copy"):
            use["zero_copy"] = rd["zero-copy"]
        b = meta.get("boards_only")
        why = meta.get("boards_only_why")
        if rd.get("boards"):   # tools-v1.8: the boards where it can run, and why not on the others
            b, why = [x.strip() for x in rd["boards"]["quote"].split(",")], rd["boards"]["where"]
            if not set(b) <= set(FW.values()):
                sys.exit(f"write_configs: {c}: boards {b}: not board ids")
        use["boards"] = [{"id": x} for x in sorted(FW.values())] if not b else \
            [{"id": x} if x in b else {"id": x, "why": why} for x in sorted(FW.values())]
        for k in ("notes", "findings"):
            if meta.get(k):
                use[k] = [n["id"] if isinstance(n, dict) else n for n in meta[k]]
        for n in rd.get("notes-all") or []:   # tools-v1.10: a note in plain words from use-read.tsv (text, where it
            use.setdefault("notes", []).append({"text": n["quote"], "where": n["where"]})   # comes from), not an id
        out[c] = (use, False)
    # tools-v1.8: a variant takes its base's declaring statements; what it reads itself replaces them, key by key
    own_keys = {"interrupts": ("interrupts", "interrupts_not"), "interrupts-not": ("interrupts", "interrupts_not"),
                "mutex": ("mutex",), "zero-copy": ("zero_copy",), "cores-1": ("cores",), "cores-2": ("cores",),
                "modes-MPSC": ("modes",), "modes-SPMC": ("modes",), "modes-MPMC": ("modes",)}
    for c, (lib, ud) in sorted(U.items()):
        rd = reads.get(c) or {}
        if "base" not in rd:
            continue
        b = rd["base"]["quote"]
        if out[c][1] or b not in out or U[b][1] != ud or "base" in (reads.get(b) or {}) or rd.get("concurrent_contexts"):
            sys.exit(f"write_configs: {c}: base {b!r} must be another configuration of its unit, not a variant itself, "
                     "and the variant reads no concurrent use of its own")
        use, base = out[c][0], out[b][0]
        mine = {k for f in rd for k in own_keys.get(f, ())}
        for k in ("concurrent_contexts", "interrupts", "interrupts_not", "mutex", "modes", "cores", "zero_copy"):
            if k not in mine and k in base:
                use[k] = json.loads(json.dumps(base[k]))
        if rd.get("interrupts-not"):
            use["interrupts"], use["interrupts_not"] = None, rd["interrupts-not"]
        elif rd.get("interrupts"):
            use["interrupts"] = rd["interrupts"]
            use.pop("interrupts_not", None)
        if rd.get("mutex"):
            use["mutex"] = rd["mutex"]
        if "cores" in mine:
            use["cores"] = {k: rd["cores-" + k] for k in ("1", "2") if rd.get("cores-" + k)}
        if "modes" in mine:
            use["modes"] = dict({"SPSC": use["concurrent_contexts"]} if use.get("concurrent_contexts") else {},
                                **{m: rd["modes-" + m] for m in ("MPSC", "SPMC", "MPMC") if rd.get("modes-" + m)})
    # tools-v1.10: one display name per unit. Where unit.tsv names the library (its sixth column), every configuration
    # of the unit takes that name; a use file written by hand must already carry it. A unit whose configurations would
    # name the library two ways stops the run (the reviewer's ruling, 2026-12-10).
    names = collections.defaultdict(set)
    for c, (lib, ud) in sorted(U.items()):
        use, hand = out[c]
        if ud in UNIT_NAME:
            if hand and use.get("library") != UNIT_NAME[ud]:
                sys.exit(f"write_configs: {c}: its use file (by hand) names the library {use.get('library')!r}, "
                         f"its unit.tsv {UNIT_NAME[ud]!r}")
            use["library"] = UNIT_NAME[ud]
        names[ud].add(use.get("library"))
    two = {ud: n for ud, n in names.items() if len(n) > 1}
    if two:
        sys.exit("write_configs: one display name per unit (unit.tsv, sixth column): "
                 + "; ".join(f"{ud}: {sorted(n)}" for ud, n in sorted(two.items())))
    return out


# --- the results --------------------------------------------------------------------------------------------------

def speed_v2(rec):
    """the page's numbers of a benchmark version 2 record (as site/gen_libdata.py: placement 0, first pass; the range
    over every placement and pass); None where the core cannot run it"""
    def mean(res, sc, side):
        v = (res.get(sc + "/cache_on") or {}).get(side)
        return v["mean"] if v else None

    def numbers(res):
        p64, q64 = mean(res, "block64", "push"), mean(res, "block64", "pop")
        return {"push": mean(res, "single", "push"), "pop": mean(res, "single", "pop"),
                "block": round((p64 + q64) / 128, 2) if p64 and q64 else None,
                "dma_w": mean(res, "dma64", "push"), "dma_r": mean(res, "dma64", "pop")}
    runs = [(im["place"], r["pass"], numbers(r["results"])) for im in rec["images"] for r in im["runs"]]
    out = dict(min(runs, key=lambda x: x[:2])[2])
    if out["push"] is None:
        return None
    out["range"] = {k: [min(v), max(v)] for k in ("push", "pop", "block", "dma_w", "dma_r")
                    for v in [[n[k] for _, _, n in runs if n[k] is not None]] if v and out[k] is not None}
    return out


def owner(rel):
    """the branch a shared file comes from (the release's archives: their ARCHIVE-OWNS)"""
    if rel.startswith("records/size/"):
        return "archive/size"
    if rel.startswith("libs/") and "/configs/" in rel and "/records/" in rel:   # a campaign's records placed under
        return "the configuration's library branch"                             # the configuration (tools-v1.10.5)
    if rel.startswith("records/campaign/2026-12-09/") or rel.startswith("records/campaign/mp-") or rel.startswith("records/bench-v2/"):
        return "the configuration's library branch"
    if rel.startswith("records/"):
        return "archive/v1"
    return "lab"


def not_counted(tree, campaigns):
    """(record name, cores) -> the valid runs in which it was starved in a direction or did not finish, with no errors,
    from the campaigns' own records where the release holds them (records/stress-campaigns/<campaign>/runs.tsv; as the
    page counted them, site/gen_libdata.py not_counted)"""
    sys.path.insert(0, os.path.join(tree, "firmware/nrf5340-rb-stress"))
    import summarize as S
    sys.path.pop(0)
    out = collections.Counter()
    for c in campaigns:
        rt = os.path.join(tree, "records/stress-campaigns", c, "runs.tsv")
        if not os.path.isfile(rt):
            continue
        import csv
        for r in csv.DictReader(open(rt), delimiter="\t"):
            p = os.path.join(tree, r["record"]) if r.get("record") not in ("", "-", None) else None
            if not p or not os.path.isfile(p):
                continue
            rec = json.load(open(p))
            if not S.control_caught(rec) or S.harness_fault(rec):
                continue
            starved = {x.rsplit(" / ", 1)[0] for x in rec.get("starved", [])}
            for lib in rec["libs"]:
                n = lib["name"]
                if lib.get("n/a") or lib.get("not_run") or n.startswith("broken") or n.startswith("mutant"):
                    continue
                if (n in starved or lib.get("did_not_finish")) and not any(lib[x]["errors"] for x in S.DIRS):
                    out[(n, 2 if rec.get("smp") else 1)] += 1
    return out


def placed_records(tree, kind, series):
    """(tools-v1.18) a newer run of a configuration placed under it: libs/<lib>/<kind>/<unit>/configs/<id>/records/
    <series>-<date>/<board>.json, as [(path, board)]"""
    return [(f, os.path.basename(f)[:-5]) for f in
            sorted(glob.glob(os.path.join(tree, f"libs/*/{kind}/*/configs/*/records/{series}-2*/*.json")))]


def placed_tools(f):
    """the tools a placed run's tree said it ran with (tools.txt beside it), or None for a record that is not placed"""
    t = os.path.join(os.path.dirname(f), "tools.txt")
    return open(t).read().strip() or None if os.path.isfile(t) else None


def ledger_tools(tree):
    """record path -> the tools tag of its last ledger line (measured or last rebuilt with)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "records/ledger/libs/*/*/*.tsv"))):
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 5 and not l.startswith("#"):
                out[w[0]] = w[4]
    return out


def campaign_results(tree, known, LT=None):
    """the records a campaign placed under a configuration (configs/<id>/records/<campaign>/: overnight-* the ISR test,
    mp-campaign-* the two-interrupt test; tools-v1.6, ../../firmware/common/place_records.sh): per board, mode and cores
    the configuration's counts over the valid runs, by the tests' own rules (their summarize.py)"""
    sys.path.insert(0, os.path.join(tree, "firmware/nrf5340-rb-stress"))
    import summarize as S
    sys.path.pop(0)
    out = []
    by_slug = {slug(c): c for c in known}
    for rt in sorted(glob.glob(os.path.join(tree, "libs/*/*/*/configs/*/records/*/runs.tsv"))):
        d = os.path.dirname(rt); camp = os.path.basename(d)
        c = by_slug.get(d.split(os.sep)[-3])
        if not c:
            continue
        m = re.search(r"(\d{4})(\d\d)(\d\d)T", camp)
        date = f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None
        tools = open(os.path.join(d, "tools.txt")).read().strip() if os.path.isfile(os.path.join(d, "tools.txt")) else None
        # tools-v1.17: the tools of the records' ledger lines when they have them (as a bench result's), else the
        # campaign's own tools.txt (what the measuring tree said it ran with)
        led = {(LT or {}).get(os.path.relpath(f, tree)) for f in glob.glob(os.path.join(d, "*.json"))} - {None}
        if len(led) > 1:
            sys.exit(f"write_configs: {os.path.relpath(d, tree)}: its records' ledger lines name several tools: {sorted(led)}")
        if led:
            tools = led.pop()
        import csv
        acc = collections.defaultdict(lambda: collections.Counter())
        modes = collections.defaultdict(collections.Counter)
        extra, seqf = {}, {}   # seqf: built with SEQ_CHECK=1 (the file name's -exact, tools-v1.10.2)
        for r in csv.DictReader(open(rt), delimiter="\t"):
            p = os.path.join(d, r.get("record") or "-")
            if not os.path.isfile(p):
                continue
            rec = json.load(open(p))
            mine = [l for l in rec["libs"] if canon(l["name"], known) == c and not l.get("n/a") and not l.get("not_run")]
            if not mine:
                continue
            l = mine[0]
            b = board_id(rec["board"])
            if camp.startswith("overnight-"):
                if not S.control_caught(rec) or S.harness_fault(rec):
                    continue
                k = (b, "SPSC", 2 if rec.get("smp") else 1)
                e = sum(l[x]["errors"] for x in S.DIRS)
                starved = any(x.startswith(l["name"] + " / ") for x in rec.get("starved") or [])
                a = acc[k]
                a["runs"] += 1; a["errors"] += e; a["runs_with_errors"] += e > 0
                a["did_not_finish"] += bool(l.get("did_not_finish")); a["starved"] += starved
                a["not_counted"] += (starved or bool(l.get("did_not_finish"))) and not e
                modes[k][r.get("mode") or "?"] += 1
                extra[k] = {}
            else:
                mode = rec["mode"].split(":")[0].split()[0].upper()
                # two cores: the OneCoreLock layout, or roles on both cores (smp; tools-v1.9, the cross-core-lock forms)
                k = (b, mode if mode in ("MPSC", "SPMC", "MPMC") else "?", 2 if rec.get("one_core_lock_layout") or rec.get("smp") else 1)
                a = acc[k]
                a["runs_total"] += 1
                ctrl = next((x for x in rec["libs"] if x["name"].startswith("control")), None)
                caught = ctrl is None or ctrl["errors"] > 0 or ctrl["mismatch"] > 0
                starved_any = any(x.get("starved") and not x.get("n/a") for x in rec["libs"])
                a["control_caught"] += caught
                a["starved"] += bool(l.get("starved"))
                if not caught or starved_any:
                    continue
                a["valid"] += 1; a["runs"] += 1
                a["errors"] += l["errors"]; a["lost_dup"] += l["mismatch"]
                a["runs_with_errors"] += (l["errors"] > 0 or l["mismatch"] > 0)
                if "seq_outside_window" in l:
                    a["seq_outside_window"] += l["seq_outside_window"]
                    a["seq_max_gap"] = max(a["seq_max_gap"], l.get("seq_max_gap", 0))
                # MPMC (tools-v1.9): the record's own words ("none: multiset only"), as the page states it
                sq = "-DSEQ_CHECK=1" in (rec.get("build_flags") or "").split()
                extra[k] = {"order_check": order_check(k[1], k[2], sq, rec.get("order_check"))}
                seqf[k] = sq
        rel = os.path.relpath(d, tree)
        for k, a in sorted(acc.items()):
            b, mode, cores = k
            vals = dict(a); vals.update(extra.get(k, {}))
            if modes.get(k):
                vals["modes"] = dict(modes[k])
            out.append((c, "isr" if camp.startswith("overnight-") else "two-irq", b, mode, cores, date,
                        {"values": vals, "source": [rel], "records_in_release": True, "tools": tools,
                         "campaign": camp, "_seq": seqf.get(k, False)}))
    return out


def results(tree, known, contract_runs, genmc_log):
    LT = ledger_tools(tree)
    R = campaign_results(tree, known, LT)   # (config, test, board, mode, cores, date, dict)
    # the bench's records: records/bench-v2/<board>/<adapter>.json, and (tools-v1.18, option B's riders) a newer run
    # placed under its configuration, configs/<id>/records/bench-v2-<date>/<board>.json with the tools.txt of the tree
    # it ran from; each gives its own result file (its date in the name), the newest per key is the one shown
    for f, fw in sorted([(f, f.split(os.sep)[-2]) for f in glob.glob(os.path.join(tree, "records/bench-v2/*/*.json"))] +
                        placed_records(tree, "rb", "bench-v2")):
        rec = json.load(open(f))
        sp = speed_v2(rec)
        if sp and rec["name"] in known:
            rel = os.path.relpath(f, tree)
            date = min(r["time"] for im in rec["images"] for r in im["runs"])[:10]
            R.append((rec["name"], "speed", FW[fw], None, 1, date,
                      {"values": sp, "source": [rel], "records_in_release": True,
                       "tools": LT.get(rel) or placed_tools(f)}))
    # the 2026-11-30 size extract: the configurations' copies (configs/<id>/records/size-extract-20261130/<board>.json, one
    # configuration each, lab/tools/model/shared_copies.py; the reviewer's ruling of 2026-12-14), or, in a tree without
    # them, the newest extract of each board (records/size/<board>-rb-size-*.json, every library)
    copies = sorted(glob.glob(os.path.join(tree, "libs/*/rb/*/configs/*/records/size-extract-20261130/*.json")))
    ext = [(f, FW.get(json.load(open(f))["board"])) for f in copies]
    if not copies:
        for fw, b in sorted(FW.items()):
            fs = sorted(glob.glob(os.path.join(tree, f"records/size/{fw}-rb-size-*.json")))
            if fs:
                ext.append((fs[-1], b))
    for f, b in ext:
        d = json.load(open(f))
        for x in d["libs"]:
            c = canon(x["name"], known)
            if c and x.get("available") and x.get("flash") is not None:
                t = d["time"]
                R.append((c, "size", b, None, 1, f"{t[:4]}-{t[4:6]}-{t[6:8]}" if t[4] != "-" else t[:10],
                          {"values": {"flash": x["flash"], "ram": x["ram"], "heap": bool(x.get("heap"))},
                           "source": [os.path.relpath(f, tree)], "records_in_release": True, "tools": "archive/size"}))
    # tools-v1.17 (next-tools item 24): the size step's records, records/rb-size/<board>/<adapter>.json, one per
    # configuration and board; the result names the tools the configuration is tested on (built_as); a configuration
    # that is not on the core (available: false) gets none
    # tools-v1.17.1: or placed under its configuration, libs/<lib>/rb/<unit>/configs/<id>/records/rb-size/<board>.json
    # (so that a library's size commit changes its configuration directories only, as a campaign's records do)
    # tools-v1.18.2: or a newer size record placed beside it, configs/<id>/records/rb-size-<date>/<board>.json (a rider
    # measured again on a newer tools version, the published record untouched); its own result file of its own date,
    # the newest per key is the one shown
    for f in sorted(glob.glob(os.path.join(tree, "records/rb-size/*/*.json")) +
                    glob.glob(os.path.join(tree, "libs/*/rb/*/configs/*/records/rb-size/*.json")) +
                    glob.glob(os.path.join(tree, "libs/*/rb/*/configs/*/records/rb-size-2*/*.json"))):
        d = json.load(open(f))
        c = canon(d["name"], known)
        placed = "/configs/" in os.path.relpath(f, tree)
        b = FW.get(os.path.basename(f)[:-5] if placed else f.split(os.sep)[-2])
        if c and b and d["values"].get("available"):
            v = d["values"]
            R.append((c, "size", b, None, 1, d["time"][:10],
                      {"values": {"flash": v["flash"], "ram": v["ram"], "heap": bool(v.get("heap"))},
                       "source": [os.path.relpath(f, tree)], "records_in_release": True, "tools": d["built_as"],
                       "measured_by": d["measured_by"]}))
    # the campaign indexes of 2026-11-22 and 2026-12-01: the configurations' copies (configs/<id>/records/campaign-<date>/
    # <board>.json, lab/tools/model/shared_copies.py, with their not_counted), or, in a tree without them, the shared ones
    cp22 = glob.glob(os.path.join(tree, "libs/*/rb/*/configs/*/records/campaign-20261122/*.json"))
    cp01 = glob.glob(os.path.join(tree, "libs/*/rb/*/configs/*/records/campaign-20261201/*.json"))
    sums = ([(f, "2026-11-22") for f in (cp22 or glob.glob(os.path.join(tree, "records/campaign/*.json")))] +
            [(f, "2026-12-02") for f in (cp01 or glob.glob(os.path.join(tree, "records/campaign/2026-12-02/*.json")))] +
            [(f, "2026-12-03") for f in glob.glob(os.path.join(tree, "records/campaign/2026-12-03-two-core/*.json"))] +
            [(f, "2026-12-09") for f in glob.glob(os.path.join(tree, "records/campaign/2026-12-09/*/*.json"))])
    for f, date in sorted(sums):
        d = json.load(open(f))
        b = board_id(d["board"])
        if "member_copy" in d:   # a copy: its own count (absent: none of its runs was left out)
            nc = collections.Counter({(k.rsplit("|", 1)[0], int(k.rsplit("|", 1)[1])): v for k, v in (d.get("not_counted") or {}).items()})
        else:
            nc = not_counted(tree, d.get("campaigns") or [])
        acc = collections.defaultdict(lambda: {"runs": 0, "errors": 0, "runs_with_errors": 0, "did_not_finish": 0,
                                               "starved": 0, "modes": {}})
        for m, v in sorted(d["modes"].items()):
            for n, x in sorted((v.get("libs") or v.get("libraries") or {}).items()):
                c = canon(n, known)
                if not c:
                    continue
                a = acc[(c, 2 if "smp" in m else 1)]
                for k in ("runs", "errors", "runs_with_errors", "did_not_finish", "starved"):
                    a[k] += x.get(k, 0) or 0
                a["modes"][m] = x["runs"]
        rel = os.path.relpath(f, tree)
        names = {}
        for m, v in d["modes"].items():
            for n in (v.get("libs") or v.get("libraries") or {}):
                names.setdefault(canon(n, known), set()).add(n)
        for (c, cores), a in sorted(acc.items()):
            k = sum(nc[(n, cores)] for n in names.get(c, ()))
            if k:
                a["not_counted"] = k   # among a["runs"]: valid runs in which it was starved or did not finish, no errors
            R.append((c, "isr", b, "SPSC", cores, date,
                      {"values": dict(a), "source": [rel], "records_in_release": "/2026-12-09/" not in rel,
                       "tools": d.get("tools") or owner(d["member_copy"]["of"] if "member_copy" in d else rel)}))
    for f in sorted(glob.glob(os.path.join(tree, "records/campaign/mp-*/*/*.json"))):
        d = json.load(open(f))
        b = board_id(d["board"])
        date = re.sub(r"^(\d{4}-\d\d)-(\d\d)/(\d\d)$", r"\1-\3", d["measured"]) if "/" in d["measured"] else d["measured"]
        exact = any("-DSEQ_CHECK=1" in f.split() for f in d.get("build_flags") or [])   # the exact order check (tools-v1.4.1)
        for m, v in sorted(d["modes"].items()):
            for n, x in sorted(v["libraries"].items()):
                c = canon(n, known)
                if not c:
                    continue
                vals = {k: x[k] for k in ("runs", "errors", "runs_with_errors", "lost_dup", "starved",
                                          "seq_outside_window", "seq_max_gap") if k in x}
                mm, cores = m.replace("oc-", "").replace("smp-", "").upper(), 2 if m.startswith(("oc-", "smp-")) else 1
                vals.update({"order_check": order_check(mm, cores, exact), "valid": v["valid"],
                             "runs_total": v["runs"], "control_caught": v["control_caught"]})
                if v.get("note"):
                    vals["note"] = v["note"]
                R.append((c, "two-irq", b, mm, cores, date,
                          {"values": vals, "source": [os.path.relpath(f, tree)], "records_in_release": False,
                           "tools": d.get("tools"), "_seq": exact}))
    LINE = re.compile(r"^(?P<name>\S.*?)\s+capacity\s+(?P<cap>\d+)\s+(?P<trials>\d+) trials\s+(?P<v>pass|FAIL)\b")
    for path, label, date, ctools in contract_runs:
        for l in open(path):
            m = LINE.match(l)
            c = m and canon(m["name"], known)
            if c:
                R.append((c, "contract", "host", None, 1, date,
                          {"values": {"verdict": m["v"].lower(), "trials": int(m["trials"])}, "source": [label],
                           "records_in_release": False, "tools": ctools}))
    if genmc_log:
        path, label, date, gtools = genmc_log
        GL = re.compile(r"^(?P<label>\S.*?)\s+expect (?P<e>pass|fail) got (?P<g>pass|fail) executions (?P<x>\S+)")
        seen = collections.Counter()
        for l in open(path):
            m = GL.match(l)
            if not m or m["e"] != "pass":
                continue
            lab = m["label"].strip()
            n = GENMC_NAMED.match(lab)
            if n and n["c"] not in known:
                sys.exit(f"write_configs: GenMC check {lab!r} names no configuration of the tree")
            if n:
                lab = n["name"]
            hit = (n["c"], n["mode"], int(n["cores"]), n["sc"]) if n else \
                next(((c, mode, cores, sc) for rx, c, mode, cores, sc in GENMC if re.match(rx, lab)), None)
            if not hit:
                R.append(("genmc-label:" + lab, "genmc", "host", None, 1, date, {"values": {}, "source": [label]}))
                continue
            c, mode, cores, sc = hit
            seen[(c, mode)] += 1
            R.append((c, "genmc", "host", mode, cores, date,
                      {"values": {"verdict": m["g"], "executions": None if m["x"] == "-" else int(m["x"]),
                                  "scenario": sc, "check": lab},
                       "source": [label], "records_in_release": False, "tools": gtools,
                       "_n": seen[(c, mode)]}))
    return R


def order_check(mode, cores, seq_check, recorded=None):
    """the order check a two-interrupt run made, in words true for the record (tools-v1.10.2, the reviewer's ruling of
    2026-12-10; rb-mp-stress/main.c): from the mode, the cores (layout) and SEQ_CHECK; MPMC: the record's own words"""
    if mode == "MPMC":
        return recorded or "none: multiset only"
    if mode == "MPSC":
        return "exact successor per producer (7-bit sequence)"      # consume_one(): every layout, SEQ_CHECK or not
    if mode == "SPMC":
        if cores == 2:
            return "none: counts per value only"                    # SMP_MODE 1 and 2: counts, no order check
        return "exact" if seq_check else "increasing per consumer (8-bit window)"
    return None


def declared(use, test, mode, cores):
    """is this result inside the configuration's declared use, and if not, why: the interrupt tests (isr, two-irq,
    contract) need "interrupts", GenMC (threads) needs "concurrent_contexts"; each the mode and cores it ran"""
    if test in ("speed", "size"):
        return True, ""
    if not use.get("concurrent_contexts"):
        return False, "no concurrent use declared"
    if test in ("isr", "two-irq", "contract") and not use.get("interrupts"):
        return False, "no interrupt use declared"
    if mode and mode not in use.get("modes", {}):
        return False, f"{mode}: mode not declared at the pin ({(use.get('concurrent_contexts') or {}).get('where')})"
    if cores == 2 and "2" not in use.get("cores", {}):
        return False, "two cores not declared"
    if cores == 1 and "1" not in use.get("cores", {}):
        return False, "one core not declared (a two-core configuration)"
    return True, ""


def main(a):
    tree, out = a[1], a[2]
    if a[3:4] == ["--kind"] and a[4:5] != ["rb"]:   # tools-v1.11: another kind, its own reader beside this file
        if len(a) != 5 or not re.fullmatch(r"[a-z]+", a[4]):
            sys.exit("write_configs: TREE OUT --kind KIND (and nothing else)")
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import importlib
        return importlib.import_module("write_configs_" + a[4]).main(tree, out)
    if a[3:4] == ["--kind"]:
        a = a[:3] + a[5:]
    contract, genmc = [], None
    i = 3
    while i < len(a):
        if a[i] == "--contract":
            contract.append((a[i + 1], a[i + 2], a[i + 3], a[i + 4])); i += 5
        elif a[i] == "--genmc":
            genmc = (a[i + 1], a[i + 2], a[i + 3], a[i + 4]); i += 5
        else:
            sys.exit(f"write_configs: {a[i]}?")
    U = units(tree)
    uses = use_files(tree, U)
    R = results(tree, set(U), contract, genmc)
    left = []
    counts = collections.Counter()
    for c, (use, hand) in sorted(uses.items()):
        lib, ud = U[c]
        d = os.path.join(out, ud, "configs", slug(c))
        if not hand:
            dump(os.path.join(d, "use.json"), use)
    for c, test, b, mode, cores, date, body in sorted(R, key=lambda r: tuple(str(x) for x in r[:6])):
        if c.startswith("genmc-label:"):
            left.append((c[12:], test, b, mode or "", cores, "a GenMC label not mapped to a configuration")); continue
        use = uses[c][0]
        ok, why = declared(use, test, mode, cores)
        if not ok:
            left.append((c, test, b, mode or "", cores, why + f" ({body['source'][0]})")); continue
        # one file per result: a campaign run again under the exact order check on the same day gets its own name
        # a campaign run again under the exact check (SEQ_CHECK=1) on the same day: "-exact" in its file name (the build,
        # not the order_check words, decides since tools-v1.10.2: MPSC under SEQ_CHECK=1 checks as without it)
        tag = "-exact" if body.get("_seq") else ""
        if test == "genmc":   # one file per scenario
            tag = "-" + slug(body["values"]["scenario"])
        if body.get("campaign"):   # a campaign's own records: one file per campaign
            tag += "-" + re.sub(r"^.*?(\d{8}T\d{6}Z).*$", r"\1", body["campaign"])
        body = {k: v for k, v in body.items() if k not in ("_n", "_seq")}
        name = f"{test}-{b}-{mode or 'none'}-{cores}c-{date}{tag}.json"
        lib, ud = U[c]   # this result's unit, before the test (until 2026-12-14 the test used the previous result's unit)
        if os.path.exists(os.path.join(out, ud, "configs", slug(c), "results", name)):
            sys.exit(f"write_configs: two results for {ud}/configs/{slug(c)}/results/{name}")
        body = dict(body, source_branch=sorted({owner(x) for x in body["source"]}))
        dump(os.path.join(out, ud, "configs", slug(c), "results", name),
             {"schema": "vl-result/1", "config": slug(c), "test": test, "board": None if b == "host" else b,
              "mode": mode, "cores": cores, "date": date, **body})
        counts[test] += 1
    with open(os.path.join(out, "not-migrated.tsv"), "w") as fh:
        fh.write("config\ttest\tboard\tmode\tcores\twhy (source)\n")
        for x in sorted(left):
            fh.write("\t".join(str(v) for v in x) + "\n")
    print(json.dumps({"configurations": len(uses), "use_written": sum(not h for _, h in uses.values()),
                      "use_by_hand": sum(h for _, h in uses.values()), "results": dict(counts),
                      "not_migrated": len(left)}, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv)
