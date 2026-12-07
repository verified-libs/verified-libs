#!/usr/bin/env python3
"""Rebuild the published records of other commits from this tree and write
down which images the tree still builds: the ledger files, records/ledger/<kind>/<unit>.json (lab/tools/ledgerfiles.py).

Usage: lab/tools/image-ledger.py [--all] [--out FILE] [--plan] [--test-cache] [--changed REF] [--no-build-keys]

A record under records/ may be shown although its commit has other test
sources than the tree, if the tree builds the image it was measured from
(method.html#log-2026-11-22-same-image). This tool makes that check for every record under
records/bench and records/stress (as committed at HEAD) that has an image
checksum and names a commit with other test sources than HEAD (recorded
host fixes and archived series aside, as in the export): it runs
lab/tools/verify-build.sh with VL_TREE=1 on it (a build in the record's
toolchain image; no board is touched) and writes the results, with a
checksum of the test sources they were built from. public-export.py reads
the file and takes it only for the tree it was made from.
Records that verify-build.sh would build alike (the same build key,
fw_served(): the fields it reads, and the mode only where it decides the
build) are built once: each gets its own entry from that build, its own
fw_sha256 compared with the image built, and the record built named
(built_with).

The records of benchmark version 2 (records/bench-v2) are rebuilt board by
board with firmware/nrf5340-rb-bench/oneverify.sh (VL_TREE=1): all eight
images of a record, their addresses, the fixed part and the boot stub must
be the record's. Their entries are named by path (bench-v2/<board>/<file>)
and hold one checksum over all of that (images_sha256).

The records of the CRC kind (records/crc) are rebuilt with
kinds/crc/bench/crcverify.sh (VL_TREE=1), board by board, if their commit
has other CRC test sources than HEAD (recorded host fixes aside) and their
host side stands (public-export.py, crc_host_stands; DECISIONS
2026-11-24): the same comparisons as for version 2, and the toolchain image
and the layout. Their entries are named crc/<board>/<file> and hold
crc_images_digest; the ledger holds the checksum of the CRC test sources it
was made from (sources_crc) beside that of the ring buffers' (sources). The
libraries are copied from VL_CRC_LIBS_FROM (default ~/vl-next/kind-crc, if
there) before they are fetched.
The records of the pools kind (records/pools) are held the same way, with
kinds/pools/bench/poolverify.sh, entries pools/<board>/<file> and the
checksum of the pools test sources (sources_pools); libraries from
VL_POOLS_LIBS_FROM (default ~/vl-next/kind-pools).
The records of the pools concurrency series (records/pools-isr) too, with
kinds/pools-isr/bench/isrverify.sh, entries pools-isr/<board>/<file> held
by isr_images_digest and the checksum of that kind's test sources
(sources_pools-isr); libraries as the pools kind's.
A kind of public-export.py's KINDS is rebuilt only if it has a check of a
record (its "verify" there, with its libraries' place in KIND_LIBS here);
the records of a kind without one are not rebuilt (a line says how many),
and the export stops them: the ledger never holds one. Each kind's records
are held by the kind's own checksum (KINDS "digest"; the pools concurrency
series: public-export.py isr_images_digest); a record without the fields
for it is not rebuilt either.

--all   rebuild every record with an image checksum, also those the
        export takes without one, but for archived series, which
        the tree is not meant to build (a check of the whole tree; about
        20 seconds per record, half a minute per board for version 2)
--out   write every entry into that one file instead of the ledger files per unit
--no-build-keys  every record of version 1 built on its own, none served by another's build (the night run,
        lab/tools/night-check.sh: every record gets a build of its own in turn; the reviewer, 2026-12-06)
--test-cache  for lab/tools/test-public-export.sh only: take rebuild results
        from the cache VL_LEDGER_CACHE=DIR and keep new ones there (class
        Cache: the key covers everything a rebuild reads). Without the flag a
        set VL_LEDGER_CACHE is refused; a ledger made with it says so
        ("cache_used"), and the export and our publishing script refuse it.
--changed REF  the content track's rebuild (lab/tools/track.py; the reviewer, 2026-12-06): only the records new or
        changed against REF (track.py records: a record removed or moved unchanged, unit.py hold, needs none), of
        those the ones the export needs a rebuild of; their entries go into the ledger files beside the ones there.
        Only the files the new entries go into are written; the others stay as they are. A file made at an earlier
        commit that the export carries forward (public-export.py carried(): every test source since then the same,
        new, or with lines appended; (B2), 2026-12-06) stays as it is, or, if new entries go into it, is made again
        whole from HEAD's sources (an entry is never stamped with sources it was not checked against). Refused when
        a file is neither at HEAD's sources nor carried forward: then the whole ledger is made again, without
        --changed.
--plan  only say what would be rebuilt, each record with the checksum
        its ledger entry would hold; nothing is built or written (seconds:
        the quick export test runs it)

VL_LIB_MIRROR=DIR: fetch the libraries from that local mirror only
(lab/tools/lib-mirror.py; it must hold every pin, or nothing is rebuilt), not
from the network. A rebuild whose library fetch failed is "not checked" with
a note that begins "could not fetch the libraries", never "differs": a
network fault is not a record that this tree builds another image of.

With nothing to rebuild, no file is written. Commit the file with the
records: the export reads it from HEAD.
Exit: 0 written (or nothing to do), 1 a record could not be checked.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("public_export", os.path.join(HERE, "public-export.py"))
pe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pe)
sys.path.insert(0, HERE)
import ledgerfiles   # noqa: E402  (the ledger's files per unit)
spec = importlib.util.spec_from_file_location("lib_mirror", os.path.join(HERE, "lib-mirror.py"))
lm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lm)

# per kind of pe.KINDS with a check of a record (its "verify", run with VL_TREE=1): where its libraries are copied
# from. A kind of KINDS without "verify" is not rebuilt; one with a "verify" but no entry here is an error.
KIND_LIBS = {"crc": ("VL_CRC_LIBS_FROM", "~/vl-next/kind-crc"), "pools": ("VL_POOLS_LIBS_FROM", "~/vl-next/kind-pools"),
             "pools-isr": ("VL_POOLS_LIBS_FROM", "~/vl-next/kind-pools"),
             "timers-isr": ("VL_TIMERS_LIBS_FROM", "~/vl-scratch/kind-timers-libs"),
             "timers": ("VL_TIMERS_LIBS_FROM", "~/vl-scratch/kind-timers-libs"),
             "protobuf": ("VL_PROTOBUF_LIBS_FROM", "~/vl-scratch/kind-protobuf-libs")}
KIND_VERIFY = {k: (v["verify"], *KIND_LIBS[k]) for k, v in pe.KINDS.items() if v.get("verify")}
# a fetch of the libraries that failed, in the note of a record "not checked" (git's own words, and the verify scripts')
FETCH_FAULT = re.compile(r"could not be fetched|could not fetch|fatal: early EOF|fetch-pack|could not read from remote|"
                         r"Could not resolve host|unable to access|transport '\w+' not allowed|remote end hung up|"
                         r"RPC failed|not our ref|couldn't find remote ref|Connection (?:timed out|reset|refused)", re.I)
LINE = re.compile(r"^(\S+): (MATCH|DIFFERS)\s+(?:record [0-9a-f]{64}, rebuilt )?([0-9a-f]{64})\s+\((.*)\)(.*)$")


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, check=True, text=True).stdout


# at most this many verify scripts at once (each builds in containers of its own; the memory cap of a test holds two)
LEDGER_JOBS = 2


def parse_images(prefix, field):
    """the parser of a kind's verify script (crcverify.sh, poolverify.sh, isrverify.sh) or of version 2's
    oneverify.sh: their lines "<board>/<file>: MATCH|DIFFERS  ...", the indented lines that say why, and
    "<board>/<file>: <why not checked>"; record names are PREFIX<board>/<file>.json. A script may name a record of
    a deeper directory by its last three parts (timersverify.sh: 400/<board>/<file>); such a name is taken under
    the kind's directory, the first part of PREFIX"""
    def parse(lines, mine):
        def named(part):
            # a held configuration's record (records/bench-v2/held/<board>/<file>, 2026-12-02) is named by its last two
            # parts like the others; it is taken under held/ when no record of that name is in the board's directory
            # (and a deeper one, by its last three parts, under the kind's held/: timers-isr/held/400/<board>/<file>,
            # 2026-12-04)
            return next((n for n in (prefix + part + ".json", prefix.split("/")[0] + "/" + part + ".json",
                                     prefix + "held/" + part + ".json", prefix.split("/")[0] + "/held/" + part + ".json")
                         if n in mine), None)
        got, last = {}, None
        for line in lines:
            m = re.match(r"^(\S+): (MATCH|DIFFERS)  (.*)$", line)
            name = named(m.group(1)) if m else None
            if name in mine:
                last = name
                got[last] = {field: mine[last], "result": "match" if m.group(2) == "MATCH" else "differs"}
                if "ELF file differs" in m.group(3):
                    got[last]["note"] = m.group(3).rsplit("; ", 1)[-1]
            elif line.startswith("  ") and last in mine and not line.startswith("  kept:"):
                got[last]["note"] = "; ".join(filter(None, [got[last].get("note"), line.strip()]))
            else:
                m = re.match(r"^(\S+): (.*)$", line)
                if m and named(m.group(1)):
                    last = named(m.group(1))
                    got[last] = {field: mine[last], "result": "not checked", "note": m.group(2)}
        return got
    return parse


# One build per build key (the ring buffers' records of version 1; the reviewer's ruling, 2026-12-06): records that
# verify-build.sh would build alike are built once, and each of them gets its own entry from that build. What
# verify_one() reads of a record, by its lines in verify-build.sh (as of VB_SHA256):
#   the file name (68-75, 135-136, 181-183): the kind (bench, stress, mp), the board, the mode: fw_key_name();
#   the fields: fw_sha256 (76), source_commit or bench_commit (77-84: in a rebuild from the tree only whether it is
#   missing, "unknown" or "+dirty", and the note's text when VL_COMMIT stands in for it: fw_key_commit()),
#   toolchain_image (80, 85), opt, lto, compiler_libs, code_location, build_flags (124-128), set, memcpy, shift
#   (131-134), images (151-155, 166, 213-215: .kind, .libs), params_at_runtime (155), per_lib (162-167, 187:
#   bundle_of_libs, xcore, not_run, part, images), with_extra (179), only_lib (182), toolchain (204), schema (226).
# VB_FIELDS holds them whole. If verify-build.sh's bytes are not those of VB_SHA256, every record is built on its own
# (a line says so) and lab/tools/test-public-export.sh fails until the list is confirmed again and the hash set anew.
# The mode of a stress record with params_at_runtime: firmware/nrf5340-rb-stress/run.sh (lines 111-122, 159-181) and
# its two-core copy run_xcore.sh (125-142, 186-208) build every valid mode alike then: the mode goes to the firmware
# at run time ("go"), EXTRA is set anew from STRESS_PARAMS alone, and the build key (MAKEARGS, 212-231) holds no mode;
# the mode only decides whether run.sh stops before the build (an unknown mode; a two-core mode off the RP2350). So
# such a mode counts in the key as "runtime" or "runtime-smp", while those two files are as RUN_SHA256 holds them
# (at HEAD); otherwise the mode counts as it is.
VB_SHA256 = "ec0cb7222f877db0502a88c42bced2f192afe2bb72193a16d7cd8d54bc8ad6ba"
VB_FIELDS = ("fw_sha256", "toolchain_image", "opt", "lto", "compiler_libs", "code_location", "build_flags", "set",
             "memcpy", "shift", "images", "params_at_runtime", "per_lib", "with_extra", "only_lib", "toolchain", "schema")
RUN_SHA256 = {"firmware/nrf5340-rb-stress/run.sh": "05735afe96d914ad77e5f5cf2177f1428968dfe4120b0219c670b00994311af3",
              "firmware/nrf5340-rb-stress/run_xcore.sh": "306dd7a72bc20761236d9070eda678ec887c2b7db85ab7b1056b7da2cfab5714"}
STRESS_MODES = ("single", "block", "dma", "smp", "smp-block", "sweep", "sweep-block", "sweep-dma", "sweep-smp",
                "sweep-smp-block", "sweep2", "sweep2-block", "sweep2-dma")   # run.sh's case at line 112


def run_scripts_known():
    """run.sh and run_xcore.sh at HEAD are the files the runtime modes were read from (RUN_SHA256)"""
    return all(hashlib.sha256(subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{p}"], capture_output=True).stdout)
               .hexdigest() == h for p, h in RUN_SHA256.items())


def fw_key_name(base):
    """the kind, board and mode verify_one() takes from a record's name (without .json), as its shell lines do"""
    if "-rb-mp-stress-" in base:
        mode = base.split("-rb-mp-stress-", 1)[1].rsplit("-", 1)[0]
        kind, mode = "mp", re.sub(r"^((smp-)?(mpsc|spmc)).*$", r"\1", mode)
    elif "-rb-stress-" in base:
        kind, mode = "stress", base.split("-rb-stress-", 1)[1].rsplit("-", 1)[0]
    elif "-rb-bench-" in base:
        kind, mode = "bench", ""
    else:
        return ["none", base]   # not a record verify-build.sh builds: a key of its own
    return [kind, base.split("-rb-", 1)[0], mode]


def fw_key_commit(rec):
    """what a rebuild from the tree reads of the record's commit (jq's .source_commit // .bench_commit): none,
    unknown or uncommitted changes, or a commit"""
    c = next((v for v in (rec.get("source_commit"), rec.get("bench_commit")) if v is not None and v is not False), None)
    c = "" if c is None else str(c)
    return "none" if c == "" else "bad" if c == "unknown" or c.endswith("+dirty") else "commit"


def fw_key(path, runtime_modes):
    """the build key of a record file: equal keys, the same build by verify-build.sh (runtime_modes: run.sh and
    run_xcore.sh are those of RUN_SHA256)"""
    with open(path) as fh:
        rec = json.load(fh)
    name = fw_key_name(os.path.basename(path)[:-len(".json")])
    if runtime_modes and name[0] == "stress" and rec.get("params_at_runtime") is True and name[2] in STRESS_MODES:
        name[2] = "runtime-smp" if "smp" in name[2] else "runtime"
    return json.dumps([name, fw_key_commit(rec), {f: rec.get(f) for f in VB_FIELDS}], sort_keys=True)


def fw_served(mine, work, vb_path):
    """record name -> the record whose build serves it (the first name of its key; that one itself); every record
    its own if verify-build.sh is not the file VB_FIELDS was read from"""
    with open(vb_path, "rb") as fh:
        if hashlib.sha256(fh.read()).hexdigest() != VB_SHA256:
            print("verify-build.sh is not the one VB_FIELDS was read from (VB_SHA256): every record built on its own",
                  flush=True)
            return {n: n for n in mine}
    rt = run_scripts_known()
    if not rt:
        print("run.sh or run_xcore.sh is not the one RUN_SHA256 holds: the stress records' modes count as they are",
              flush=True)
    first, served = {}, {}
    for n in sorted(mine):
        served[n] = first.setdefault(fw_key(os.path.join(work, n), rt), n)
    return served


def ledger_served(mine, work, script, keys):
    """the builds of a job: by build key (keys: the ring buffers' records of version 1, without --no-build-keys), or
    each record its own"""
    return fw_served(mine, work, script) if keys else {n: n for n in mine}


def fw_spread(got, served, mine):
    """each record served by another's build gets its entry from that build: its OWN fw_sha256 compared with the
    rebuilt image's (a wrong key can give "differs", never a false "match"), and the record built (built_with)"""
    for n, b in served.items():
        if n == b or b not in got:
            continue
        r = got[b]
        e = {"fw_sha256": mine[n]}
        if r["result"] == "not checked":
            e.update(result="not checked", note=r.get("note", ""))
        else:
            e.update(result=r["result"] if r.get("rebuilt_sha256") == mine[n] else "differs",
                     rebuilt_sha256=r.get("rebuilt_sha256"), toolchain_image=r.get("toolchain_image"))
            for k in ("note", "libs_differ"):
                if k in r:
                    e[k] = r[k]
        e["built_with"] = b
        got[n] = e


def parse_fw(lines, mine):
    """the parser of verify-build.sh (the ring buffers' records of version 1)"""
    got, last = {}, None
    for line in lines:
        m = LINE.match(line)
        if m:
            last = m.group(1) + ".json"
            got[last] = {"fw_sha256": mine[last], "result": "match" if m.group(2) == "MATCH" else "differs",
                         "rebuilt_sha256": m.group(3), "toolchain_image": m.group(4).rsplit(", ", 1)[-1]}
            if m.group(5).strip():
                got[last]["note"] = m.group(5).strip()
            continue
        m = re.match(r"^  library (\S+): image differs$", line)
        if m and last:
            got[last].setdefault("libs_differ", []).append(m.group(1))
            continue
        m = re.match(r"^(\S+): (.*)$", line)
        if m and m.group(1) + ".json" in mine:
            last = m.group(1) + ".json"
            got[last] = {"fw_sha256": mine[last], "result": "not checked", "note": m.group(2) + build_log_line(m.group(2))}
    return got


def build_log_line(note):
    """verify-build.sh (frozen) says of a failed build only "build failed (SCRIPT exit N), log: PATH"; the cause is
    in that log alone, and the log goes with the ledger's work directory. Read while it is there (parse_fw runs
    before), one line of it for the note: the first a library fetch's fault (FETCH_FAULT, so the note reads "could
    not fetch the libraries" as the verify scripts' do), else the last one not empty; control characters removed,
    the temp and home directories as <tmp> and ~, at most 200 characters. "" when there is no such note or log."""
    m = re.match(r"^build failed \(.* exit \d+\), log: (\S+)$", note)
    if not m:
        return ""
    try:
        with open(m.group(1), errors="replace") as f:
            lines = [l.strip() for l in f]
    except OSError:
        return ""
    lines = [l for l in lines if l]
    hit = next((l for l in lines if FETCH_FAULT.search(l)), lines[-1] if lines else "")
    hit = re.sub(r"[\x00-\x1f\x7f]", "", re.sub(r"\x1b\[[0-9;?]*[ -/]*[@-~]", "", hit))
    for d, name in ((os.path.realpath(tempfile.gettempdir()), "<tmp>"), (tempfile.gettempdir(), "<tmp>"),
                    (os.path.expanduser("~"), "~")):
        hit = hit.replace(d, name)
    return ": " + hit[:200] if hit else ""


class Cache:
    """A cache of rebuild results for the export test's clones (--test-cache, VL_LEDGER_CACHE=DIR), never for
    the project's ledger: a record's result ("match" or "differs" only; never "not checked") is kept under a
    key of everything its rebuild reads:
      - the group (a kind of public-export.py's KINDS, bench-v2, the ring buffers) and its verify script;
      - the record file's bytes;
      - the files at HEAD under the group's test sources, all of them (every side, the files public-export.py
        leaves out of the checksum too), and under firmware/ (the board layer, the boot stub, version 2's
        programs the kinds import), toolchain/, and the lab files of TEST_SOURCES;
      - every pin of the lock files (lab/tools/lib-mirror.py pins());
      - the toolchain images on the host (podman: each verified-libs/toolchain tag and its image ID);
      - this file's own bytes.
    An entry holds its key; one that does not (a file put under another key) is not used, and is counted."""

    def __init__(self, d):
        self.dir = os.path.abspath(d)
        os.makedirs(self.dir, exist_ok=True)
        self.refused, self._trees = 0, {}
        r = subprocess.run(["podman", "images", "--no-trunc", "--format", "{{.Repository}}:{{.Tag}} {{.ID}}"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("--test-cache: podman could not list the toolchain images: no cache")
        images = sorted(l for l in r.stdout.splitlines() if "verified-libs/toolchain" in l)
        self.base = hashlib.sha256(json.dumps(
            [open(os.path.abspath(__file__), "rb").read().hex(), [list(p) for p in lm.pins()], images]).encode()).hexdigest()

    def tree(self, group):
        if group not in self._trees:
            paths = (pe.KINDS[group]["sources"] if group in pe.KINDS else pe.TEST_SOURCES) + ["firmware", "toolchain"] + pe.TEST_SOURCES[1:]
            self._trees[group] = hashlib.sha256(git("ls-tree", "-r", "HEAD", "--", *sorted(set(paths))).encode()).hexdigest()
        return self._trees[group]

    def key(self, group, script, rec_bytes):
        return hashlib.sha256(json.dumps([self.base, group, os.path.relpath(script, ROOT), self.tree(group),
                                          hashlib.sha256(rec_bytes).hexdigest()]).encode()).hexdigest()

    def get(self, key):
        f = os.path.join(self.dir, key[:2], key + ".json")
        if not os.path.exists(f):
            return None
        try:
            e = json.load(open(f))
        except (OSError, ValueError):
            e = None
        if not isinstance(e, dict) or e.get("key") != key or e.get("entry", {}).get("result") not in ("match", "differs"):
            self.refused += 1
            return None
        return e["entry"]

    def put(self, key, entry):
        if entry.get("result") not in ("match", "differs"):
            return
        d = os.path.join(self.dir, key[:2])
        os.makedirs(d, exist_ok=True)
        tmp = os.path.join(d, f".{key}.{os.getpid()}")
        with open(tmp, "w") as fh:
            json.dump({"key": key, "entry": entry}, fh)
        os.replace(tmp, os.path.join(d, key + ".json"))


def main():
    args = sys.argv[1:]
    every, plan, test_cache = "--all" in args, "--plan" in args, "--test-cache" in args
    build_keys = "--no-build-keys" not in args
    args = [a for a in args if a not in ("--all", "--plan", "--test-cache", "--no-build-keys")]
    changed = None   # --changed REF: the ledger names of the records new or changed against REF (track.py records)
    if "--changed" in args:
        i = args.index("--changed")
        if i + 1 >= len(args) or every:
            sys.exit("--changed REF (not with --all)")
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "track.py"), "records", "--main", args[i + 1]],
                           cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"--changed: track.py records rc {r.returncode}: {r.stderr.strip()}")
        changed = set(l for l in r.stdout.splitlines() if l)
        del args[i:i + 2]
    # the cache is for the export test's clones only: never without the test's own flag, never the flag alone
    if os.environ.get("VL_LEDGER_CACHE") and not test_cache:
        sys.exit("VL_LEDGER_CACHE is set: refused (the cache is for lab/tools/test-public-export.sh's clones only, "
                 "with --test-cache; the project's ledger is made without it)")
    if test_cache and not os.environ.get("VL_LEDGER_CACHE"):
        sys.exit("--test-cache without VL_LEDGER_CACHE=DIR")
    cache = Cache(os.environ["VL_LEDGER_CACHE"]) if test_cache else None
    out = None   # the ledger files per unit (lab/tools/ledgerfiles.py); --out FILE: one file with every entry
    if args[:1] == ["--out"] and len(args) == 2:
        out = os.path.abspath(args[1])
    elif args:
        sys.exit(__doc__)
    head = git("rev-parse", "HEAD").strip()
    work = tempfile.mkdtemp(prefix="vl-ledger.")
    try:
        arch = pe.archived()

        def archived_rec(c, name):
            """the record (its path under records/) belongs to an archived series of commit c: an entry
            of the commit that covers its path (an entry with "paths" covers only those, as in the export)"""
            return any(pe.under(name, e) for e in arch.get(c[:12], []))

        def passes(c, name):
            """the export takes a record of commit c without a rebuild: the tree's sources,
            those but for recorded host fixes, or an archived series that covers it"""
            return (pe.same_sources(c) or (pe.source_ids(c)[0] is not None and pe.carry_ok(c)) or pe.host_fixed(c)
                    or archived_rec(c, name))
        todo = {}   # file name -> fw_sha256
        for f in git("ls-tree", "-r", "--name-only", "HEAD", "--", "records/bench", "records/stress").split("\n"):
            if not f.endswith(".json"):
                continue
            text = git("show", f"HEAD:{f}")
            sha = re.search(r'"fw_sha256":\s*"([0-9a-f]{64})"', text)
            if not sha:
                continue
            commits = set()
            for one, many in pe.RECORD_COMMIT.findall(text):
                commits.update([one] if one else re.findall(r"[0-9a-f]{12,40}", many))
            rel = f[len("records/"):]
            if not all(passes(c, rel) for c in commits) or (every and not all(archived_rec(c, rel) for c in commits)):
                name = os.path.basename(f)
                if name in todo:
                    sys.exit(f"{name}: two records of that name")
                todo[name] = sha.group(1)
                with open(os.path.join(work, name), "w") as fh:
                    fh.write(text)
        todo2 = {}   # bench-v2/<board>/<file> -> checksum over the record's images
        for f in git("ls-tree", "-r", "--name-only", "HEAD", "--", pe.V2_RECORDS.rstrip("/")).split("\n"):
            if not f.endswith(".json") or os.path.basename(f) == "rebuilt.json" or "/ledger/" in f:   # a ledger, not a record
                continue
            text = git("show", f"HEAD:{f}")
            rec = json.loads(text)
            rel = f[len("records/"):]
            if not passes(rec["bench_commit"], rel) or (every and not archived_rec(rec["bench_commit"], rel)):
                name = f[len("records/"):]
                todo2[name] = pe.v2_images_digest(rec)
                os.makedirs(os.path.dirname(os.path.join(work, name)), exist_ok=True)
                with open(os.path.join(work, name), "w") as fh:
                    fh.write(text)
        todo3 = {}   # <kind>/<board>/<file> -> checksum over the record's images, for every kind of pe.KINDS
        for kind, kv in pe.KINDS.items():
            no_check, no_digest = [], []
            for f in git("ls-tree", "-r", "--name-only", "HEAD", "--", kv["records"].rstrip("/")).split("\n"):
                if not f.endswith(".json") or f.startswith(kv.get("not_records", ())) or os.path.basename(f) == "rebuilt.json" or "/ledger/" in f:
                    continue
                text = git("show", f"HEAD:{f}")
                rec = json.loads(text)
                c = rec.get("bench_commit") or "unknown"
                if archived_rec(c, f[len("records/"):]):
                    continue                         # an archived series: the tree is not meant to build it
                # the same sources, or the same but for safe additions (pe.carry_ok(), (B2)), as the export takes them
                same = pe.source_ids(c, kind)[0] is not None and (pe.source_ids(c, kind)[0] == pe.source_ids("HEAD", kind)[0]
                                                                  or pe.carry_ok(c, kind))
                if every or (not same and not pe.crc_host_fixed(c, kind) and pe.crc_host_stands(c, kind)):
                    name = f[len("records/"):]
                    digest = pe.kind_digest(rec, kind)
                    if kind not in KIND_VERIFY:
                        no_check.append(name)
                        continue
                    if digest is None:
                        no_digest.append(name)
                        continue
                    todo3[name] = digest
                    os.makedirs(os.path.dirname(os.path.join(work, name)), exist_ok=True)
                    with open(os.path.join(work, name), "w") as fh:
                        fh.write(text)
            if no_check:
                print(f"{len(no_check)} {kv['name']} records not rebuilt: the kind has no check of a record "
                      f"(the export stops them)", flush=True)
            if no_digest:
                print(f"{len(no_digest)} {kv['name']} records not rebuilt: without the fields of the kind's image "
                      f"checksum (the export stops them): {', '.join(no_digest[:8])}", flush=True)
        touched = None   # --changed: the ledger files it writes (the others stay as they are, byte for byte)
        if changed is not None:
            if out:
                sys.exit("--changed writes the ledger files, not --out")
            sel = {n for t in (todo, todo2, todo3) for n in t if n in changed}
            print(f"--changed: {len(changed)} records new or changed; of the records the export needs a rebuild of, "
                  f"{len(sel)} are among them", flush=True)
            # each ledger file at HEAD (the working tree): made from HEAD's test sources, carried forward (the export
            # takes it, public-export.py carried(), (B2)), or neither
            m = ledgerfiles.maps(ROOT)
            files = dict(ledgerfiles.read(None, root=ROOT, held=True))

            def state(led):
                ks = {k if k in pe.KINDS else None for k in (ledgerfiles.kind_of(n) for n in led.get("records", {}))}
                if all(led.get("sources_" + k if k else "sources") == pe.source_ids("HEAD", k)[0] for k in ks):
                    return "head"
                return "carried" if all(pe.carried(led, k) for k in ks) else "void"
            st = {f: state(led) for f, led in files.items()}
            touched = {ledgerfiles.file_of(n, m) for n in sel}
            if None in touched:
                sys.exit("records/ledger/units.tsv names no unit for: " + ", ".join(sorted(n for n in sel if ledgerfiles.file_of(n, m) is None)[:12]))
            # a file the new entries go into is written with HEAD's head: if it was carried, every entry of it is
            # rebuilt from HEAD's sources (an entry is never stamped with sources it was not checked against)
            for f in sorted(touched):
                if st.get(f, "head") != "head":
                    every_one = set(files[f].get("records", {}))
                    sel |= {n for t in (todo, todo2, todo3) for n in t if n in every_one}
                    gone = sorted(n for n in every_one if not any(n in t for t in (todo, todo2, todo3)))
                    if gone:
                        print(f"--changed: {f} is made again; {len(gone)} of its entries need no rebuild any more "
                              f"and leave it: {', '.join(gone[:8])}", flush=True)
            void = sorted(f for f in files if f not in touched and st[f] == "void")
            if void:
                sys.exit(f"--changed refused: {', '.join(void[:8])} made from other test sources than HEAD's and not "
                         f"carried forward (public-export.py carried()): make the whole ledger again, without --changed")
            print(f"--changed: {len(touched)} ledger files written ({sum(1 for f in touched if st.get(f, 'head') != 'head')} "
                  f"of them made again whole), {sum(1 for f in files if f not in touched and st[f] == 'carried')} others "
                  f"carried forward as they are", flush=True)
            for t in (todo, todo2, todo3):
                for n in [n for n in t if n not in sel]:
                    del t[n]
        if plan:
            for n, d in sorted({**todo, **todo2, **todo3}.items()):
                print(f"would rebuild {n} {d}")
            print(f"would rebuild {len(todo) + len(todo2) + len(todo3)} records from the sources of {head[:12]} "
                  f"(--plan: nothing built or written)")
            return 0
        if not todo and not todo2 and not todo3:
            print("nothing to rebuild: every record with an image checksum is one the export takes as it is (the sources of HEAD, a recorded host fix, or an archived series)")
            if out and os.path.exists(out):
                print(f"({out} exists; the export takes it only if it was made from these sources)")
            return 0
        env = dict(os.environ, VL_TREE="1", VL_REPO=ROOT, TMPDIR=work)
        env.pop("VL_LEDGER_CACHE", None)   # the verify scripts never see the cache
        if os.environ.get("VL_LIB_MIRROR"):
            mirror = os.path.abspath(os.path.expanduser(os.environ["VL_LIB_MIRROR"]))
            bad = lm.check(mirror, lm.pins())
            if bad:
                print("\n".join(bad), file=sys.stderr)
                sys.exit(f"could not fetch the libraries: the mirror {mirror} lacks {len(bad)} pins; nothing rebuilt")
            env.update(lm.env(mirror, lm.pins()))
        libs = os.path.join(ROOT, "firmware/nrf5340-rb-bench/build/libs")
        if "VL_LIBS_FROM" not in env and os.path.isdir(libs):
            env["VL_LIBS_FROM"] = libs
        print(f"rebuilding {len(todo) + len(todo2) + len(todo3)} records from the sources of {head[:12]}", flush=True)
        records = {}
        # the jobs: (group, its records name -> checksum, the script, its environment, the parser of its output)
        jobs = []
        for kind, (script, libs_var, libs_default) in KIND_VERIFY.items():
            mine_k = {n: d for n, d in todo3.items() if n.startswith(kind + "/")}
            if not mine_k:
                continue
            env3 = dict(env)
            env3.pop("VL_LIBS_FROM", None)
            libs3 = os.environ.get(libs_var, os.path.expanduser(libs_default))
            if os.path.isdir(libs3):
                env3["VL_LIBS_FROM"] = libs3
                env3[libs_var] = libs3   # a kind's script may read its own name (timersverify.sh: VL_TIMERS_LIBS_FROM)
            # a verify script names a record by its last two parts (<board>/<file>): the records of a kind under
            # a deeper directory (records/pools-isr/b301/<board>/<file>.json, bundle 301) go in a job of their
            # own, so that no two records of one job have the same name (the controls of bundles 300 and 301)
            subs = {}
            for n, d in mine_k.items():
                subs.setdefault("/".join(n.split("/")[:-2]) + "/", {})[n] = d
            for prefix, mine in sorted(subs.items()):
                jobs.append((kind, mine, os.path.join(ROOT, script), env3, parse_images(prefix, "images_sha256")))
        if todo2:
            jobs.append(("bench-v2", todo2, os.path.join(ROOT, "firmware/nrf5340-rb-bench/oneverify.sh"), env,
                         parse_images("bench-v2/", "images_sha256")))
        if todo:
            jobs.append(("ring buffers", todo, os.path.join(HERE, "verify-build.sh"), env, parse_fw))
        stats = {}
        if cache:
            for i, (group, mine, script, env_j, parse) in enumerate(jobs):
                miss = {}
                for n, d in mine.items():
                    e = cache.get(cache.key(group, script, open(os.path.join(work, n), "rb").read()))
                    if e is not None:
                        records[n] = e
                    else:
                        miss[n] = d
                h0, m0 = stats.get(group, (0, 0))   # a kind may have several jobs (a deeper directory)
                stats[group] = (h0 + len(mine) - len(miss), m0 + len(miss))
                jobs[i] = (group, miss, script, env_j, parse)
            print("cache (" + cache.dir + "): " + "; ".join(f"{g} {h} from the cache, {m} to rebuild" for g, (h, m) in stats.items())
                  + (f"; {cache.refused} entries refused (not of their key)" if cache.refused else ""), flush=True)
            jobs = [j for j in jobs if j[1]]

        def run(job):
            group, mine, script, env_j, parse = job
            # the ring buffers' records of version 1: one build per build key (fw_served())
            served = ledger_served(mine, work, script, parse is parse_fw and build_keys)
            t0 = time.time()
            p = subprocess.run(["bash", script, *[os.path.join(work, n) for n in sorted(set(served.values()))]],
                               stdout=subprocess.PIPE, text=True, env=env_j)
            return p.stdout.splitlines(), time.time() - t0, served
        # at most LEDGER_JOBS verify scripts at once, each in its own trees; their output is read in a fixed order
        with ThreadPoolExecutor(max_workers=LEDGER_JOBS) as pool:
            done = [pool.submit(run, j) for j in jobs]
            for (group, mine, script, env_j, parse), fut in zip(jobs, done):
                out_lines, secs, served = fut.result()
                print("\n".join(out_lines), flush=True)
                n_b = len(set(served.values()))
                print(f"({group}: {len(mine)} records, " + (f"{n_b} builds (one per build key), " if n_b < len(mine) else "")
                      + f"{os.path.basename(script)}, {secs:.0f} s)", flush=True)
                got = parse(out_lines, mine)
                fw_spread(got, served, mine)
                for n in mine:
                    got.setdefault(n, {**({"fw_sha256": mine[n]} if parse is parse_fw else {"images_sha256": mine[n]}),
                                       "result": "not checked", "note": f"no result from {os.path.basename(script)}"})
                records.update(got)
                if cache:
                    for n in mine:
                        cache.put(cache.key(group, script, open(os.path.join(work, n), "rb").read()), got[n])
        for r in records.values():
            if r["result"] == "not checked" and FETCH_FAULT.search(r.get("note", "")) \
                    and not r["note"].startswith("could not fetch the libraries"):
                r["note"] = "could not fetch the libraries: " + r["note"]
        head_fields = {"about": "Rebuilds of the records of other commits from this tree's test sources "
                                "(lab/tools/image-ledger.py, DECISIONS 2026-11-22). match: the tree builds, byte for byte, "
                                "the image the record was measured from.",
                       "commit": head, "sources": pe.source_ids("HEAD")[0],
                       **{f"sources_{k}": pe.source_ids("HEAD", k)[0] for k in pe.KINDS}}
        if cache:
            head_fields["cache_used"] = {"dir": cache.dir, "hits_and_rebuilt": stats,
                                         "note": "made with --test-cache for a test; never to be committed to the project"}
        if touched is not None:
            # the files written: the entries there (a file at HEAD's sources) and the new ones; nothing else is written
            kept = {}
            for f in touched:
                if st.get(f, "head") == "head" and f in files:
                    kept.update(files[f].get("records", {}))
            records = {**kept, **records}
        if out:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w") as fh:
                json.dump(dict(head_fields, records={n: records[n] for n in sorted(records)}), fh, indent=1)
                fh.write("\n")
        else:
            # one file per unit (records/ledger/<kind>/<unit>.json; a held unit's under its kind's held path, which the
            # export leaves out, so a hold or a release moves the file; step 3.2, the reviewer 2026-12-04)
            written = ledgerfiles.write(records, head_fields, only=touched)
            out = f"{len(written)} ledger files (records/ledger, records/*/held/ledger)"
        count = {}
        for r in records.values():
            count[r["result"]] = count.get(r["result"], 0) + 1
        print(f"{out}: " + ", ".join(f"{v} {k}" for k, v in sorted(count.items())))
        return 1 if count.get("not checked") else 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
