#!/usr/bin/env python3
"""use_modes.py TEST TREE ID[,ID...]: what a stress campaign of these configurations runs, from their use files only
(libs/<lib>/<kind>/<unit>/configs/<id>/use.json in TREE; tools-v1.6, the reviewer's ruling of 2026-12-09). Prints shell
assignments for the campaign script to eval, or refuses (exit 2) with the reason.

TEST isr (../nrf5340-rb-stress, overnight.sh): every configuration must declare interrupt use and SPSC; prints
  LIBS (their slots), BUNDLE_LIBS (those and the control), LIBS_BUNDLE=1, PER_LIB=1, OWN=1 / NORDIC=1 / BIP=1 (tools-v1.9) / DQ=1 / MI=1
  where a slot needs that firmware (never typed), ISR_ZERO_COPY (1 when every one declares zero-copy, 0 when none; a mix is refused), ISR_ONE_CORE and
  ISR_TWO_CORES (the cores they declare; a mix is refused), and CONFIG_DIRS (their directories, for the records).
TEST mp (../rb-mp-stress, campaign.sh): every configuration must declare interrupt use; prints LIBS and BUNDLE_LIBS (each
  with the control), OWN=1 / XLOCK=1 / MPMC=1 where a slot or a mode needs that firmware (never typed: tools-v1.9),
  MP_MODES (mpsc/spmc/mpmc:
  the modes they declare; a configuration that would run in a mode it does not declare is refused),
  MP_LAYOUT (from the slot, tools-v1.9: oc, the OneCoreLock layout, for slot 11; smp, roles on both cores, for the
  cross-core-lock slots 12-17; one for the others; a mix is refused), and CONFIG_DIRS.
  CONFIGS_BUNDLE (environment, mp only): more configurations in the bundle, for campaigns of one library's configurations
  at a time from one flash write; the slot rule covers them too.
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# the tests' slot tables (their decode.py) name a configuration by its record name; these few by their own
ISR_NAME = {"pxq Topology::CrossCore (C++)": "pxq RingBuffer_PackedState, CrossCore (C++)"}
ISR_CONTROL = 35
MP_CONTROL = 7


def die(m):
    print(f"use_modes: {m}", file=sys.stderr)
    sys.exit(2)


def use_of(tree, i):
    fs = glob.glob(os.path.join(tree, "libs", "*", "*", "*", "configs", i, "use.json"))
    if len(fs) != 1:
        die(f"{i}: {len(fs)} use files in {tree}")
    return json.load(open(fs[0])), os.path.dirname(fs[0])


def isr(tree, ids):
    sys.path.insert(0, os.path.join(HERE, "..", "nrf5340-rb-stress"))
    import decode
    slots, dirs, zc, cores = [], [], set(), set()
    for i in ids:
        u, d = use_of(tree, i)
        if not u.get("interrupts") or "SPSC" not in (u.get("modes") or {}):
            die(f"{i}: no interrupt use with SPSC declared: the ISR test does not apply")
        n = ISR_NAME.get(u["config"], u["config"])
        if n not in decode.LIBS:
            die(f"{i}: {n!r} is not in the ISR test's table")
        s = decode.LIBS.index(n)
        if s == 41:
            die(f"{i}: the two-core copy's configuration (slot 41) runs with overnight.sh XCORE=1")
        slots.append(s); dirs.append(d)
        zc.add(bool(u.get("zero_copy"))); cores.add(tuple(sorted((u.get("cores") or {}).keys())))
    if len(zc) > 1:
        die("some of these configurations declare zero-copy and some do not: one campaign each")
    if len(cores) > 1:
        die("these configurations declare different cores: one campaign each")
    c = next(iter(cores))
    out = {"LIBS": ",".join(map(str, sorted(slots))), "BUNDLE_LIBS": ",".join(map(str, sorted(set(slots) | {ISR_CONTROL}))),
           "LIBS_BUNDLE": 1, "PER_LIB": 1, "OWN": int(any(42 <= s <= 44 for s in slots)), "NORDIC": int(40 in slots),
           "BIP": int(any(45 <= s <= 46 for s in slots)), "DQ": int(47 in slots),
           "MI": int(any(48 <= s <= 50 for s in slots)),
           "ISR_ZERO_COPY": int(zc.pop()), "ISR_ONE_CORE": int("1" in c), "ISR_TWO_CORES": int("2" in c),
           "CONFIG_DIRS": " ".join(dirs)}
    if not out["ISR_ONE_CORE"]:
        die("a configuration declared for two cores only: the ISR test's one-core modes do not apply")
    return out


def mp_tables(pos=False, own=True, xlock=True, embch=True):
    """the two-interrupt test's slot tables: name -> {mode: slot}, and (mode, slot) -> name (mode 1 MPSC, 2 SPMC,
    3 MPMC; ../rb-mp-stress/decode.py and main.c); with pos=True also (mode, slot) -> the position in that mode's
    firmware table (what a coverage file calls "slot"), a table that holds the OWN, XLOCK and EMBCH slots only when
    the firmware was built with them (own, xlock, embch: a record's per_lib flags; all by default)"""
    sys.path.insert(0, os.path.join(HERE, "..", "rb-mp-stress"))
    import decode
    # the slot of each mode's table entry (main.c MP_IDX_MPSC / MP_IDX_SPMC): table position -> index
    names, at, where = {}, {}, {}   # name -> {mode: slot}; (mode, slot) -> name; (mode, slot) -> table position
    xl_idx = {1: [12, 13, 14, 15, 16, 17], 2: [16, 17], 3: [16, 17]}   # main.c MP_XLOCK_*_IDX
    # mode 3 (MPMC, tools-v1.9): its own table of the MPMC slots (main.c MP_IDX_MPMC)
    base = {1: list(range(len(decode.LIBS[1]) - 1)), 2: list(range(len(decode.LIBS[2]) - 1)), 3: [1, 4, 5]}
    for m in (1, 2, 3):
        tab = list(decode.LIBS[m])
        tab[-1:-1] = (decode.OWN[m] if own else []) + (decode.XLOCK[m] if xlock else []) + (decode.EMBCH[m] if embch else [])
        idx = (base[m] + ([9, 10, 11][:len(decode.OWN[m])] if own else []) + (xl_idx[m] if xlock else [])
               + ([18] if embch else []) + [MP_CONTROL])   # 18: EMBCH (tools-v1.10.6)
        for i, (n, s) in enumerate(zip(tab, idx)):
            names.setdefault(n, {})[m] = s
            at[(m, s)] = n
            where[(m, s)] = i
    return (names, at, where) if pos else (names, at)


MP_ALIAS = {"RIOT tsrb (C)": "RIOT tsrb", "wizard97 + PRIMASK macros (C++)": "wizard97 + PRIMASK macros",
            "DNedic lockfree mpmc::Queue (C++)": "DNedic lockfree mpmc::Queue",
            "pxq Topology::MPSC (C++)": "pxq RingBuffer_PackedState, Topology::MPSC",
            "pxq Topology::SPMC (C++)": "pxq RingBuffer_PackedState, Topology::SPMC",
            "pxq Topology::MPMC (C++)": "pxq RingBuffer_PackedState, Topology::MPMC",
            "pxq Topology::MPSC, reserve/commit (C++)": "pxq RingBuffer_PackedState, Topology::MPSC, reserve/commit"}


def mp(tree, ids, bundle_ids=None):
    names, at = mp_tables()
    alias = MP_ALIAS
    slots, dirs, modes, layout, entries = set(), [], set(), set(), []
    for i in ids:
        u, d = use_of(tree, i)
        if not u.get("interrupts"):
            die(f"{i}: no interrupt use declared: the two-interrupt test does not apply")
        n = alias.get(u["config"], u["config"])
        if n not in names:
            die(f"{i}: {n!r} is not in the two-interrupt test's table")
        decl = {m.lower() for m in (u.get("modes") or {}) if m in ("MPSC", "SPMC", "MPMC")}
        has = {{1: "mpsc", 2: "spmc", 3: "mpmc"}[m] for m in names[n]}   # the modes whose table has this configuration
        modes |= decl & has
        entries.append((i, has, decl))
        slots |= set(names[n].values()); dirs.append(d)
        ss = set(names[n].values())   # the layout is the slot's (tools-v1.9): the firmware made for it
        layout.add("smp" if ss & set(range(12, 18)) else "oc" if 11 in ss else "one")
    if not modes:
        die("no two-interrupt mode (MPSC, SPMC) that these configurations declare")
    # CONFIGS_BUNDLE (tools-v1.6.1): the bundle may hold more configurations than the campaign runs (several campaigns
    # from one flash write, one library's configurations at a time): each must be declared for the modes run, by the
    # same rule; the campaign runs and records only its own (LIBS)
    bslots = set(slots)
    bmpmc = "mpmc" in modes
    for i in bundle_ids or []:
        u = use_of(tree, i)[0]
        n = alias.get(u["config"], u["config"])
        if n not in names:
            die(f"{i}: {n!r} is not in the two-interrupt test's table")
        bslots |= set(names[n].values())
        bmpmc = bmpmc or (3 in names[n] and "MPMC" in (u.get("modes") or {}))
    named = {alias.get(use_of(tree, i)[0]["config"], use_of(tree, i)[0]["config"]) for i in ids + list(bundle_ids or [])}
    for m in modes:   # a run of a mode runs every slot of the bundle: each slot's configuration in that mode must be named
        k = {"mpsc": 1, "spmc": 2, "mpmc": 3}[m]
        for sl in bslots:
            n = at.get((k, sl))
            if n and n not in named:
                die(f"slot {sl} holds {n!r} in {m.upper()}, which is not named for the campaign: one campaign each")
    for i, has, decl in entries:   # a run of a mode runs every configuration its table has: each must declare it
        if (has & modes) - decl:
            die(f"{i}: would run in {', '.join(sorted((has & modes) - decl)).upper()}, which it does not declare: one campaign each")
    if len(layout) > 1:
        die("configurations of different layouts (one core, OneCoreLock, roles on both cores): one campaign each")
    # the control runs in every run (a run counts only when it is caught), so it is in LIBS as well as the bundle
    return {"LIBS": ",".join(map(str, sorted(slots | {MP_CONTROL}))), "BUNDLE_LIBS": ",".join(map(str, sorted(bslots | {MP_CONTROL}))),
            # the firmware's flags from the bundle's slots (tools-v1.10.3): every campaign of a bundle builds the same
            # bundle, so the board is written once; without CONFIGS_BUNDLE the bundle is the campaign's, as before.
            # The modes run stay the campaign's own (MP_MODES; campaign.sh keeps only those of its rotation)
            "OWN": int(any(9 <= s <= 11 for s in bslots)), "XLOCK": int(any(12 <= s <= 17 for s in bslots)),
            "EMBCH": int(18 in bslots),
            "MPMC": int(bmpmc), "MP_MODES": " ".join(sorted(modes)), "MP_LAYOUT": layout.pop(),
            "CONFIG_DIRS": " ".join(dirs)}


def main(a):
    if len(a) != 4 or a[1] not in ("isr", "mp"):
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        sys.exit(2)
    ids = [x for x in a[3].split(",") if x]
    bundle = [x for x in os.environ.get("CONFIGS_BUNDLE", "").split(",") if x and x not in ids]
    if bundle and a[1] != "mp":
        die("CONFIGS_BUNDLE: the two-interrupt test only")
    out = isr(os.path.abspath(a[2]), ids) if a[1] == "isr" else mp(os.path.abspath(a[2]), ids, bundle)
    for k, v in out.items():
        print(f"{k}='{v}'")


if __name__ == "__main__":
    main(sys.argv)
