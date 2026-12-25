#!/usr/bin/env python3
"""Upstream version check of every pinned library (lab/plans/2026-11-29-upstream-version-check.md): is there a newer
upstream version than our pin? Reading only: `git ls-remote` of the URLs in the lock files, and with --crates the
crates.io versions of the Rust crates our Cargo.lock files pin. Nothing is built or run, no lock file is touched, no
one is contacted. Only URLs already in the lock files, and crate names already in our Cargo.lock files (not our own
crates, not a held directory's), go into a request.

Usage: python3 -I lab/tools/upstream-check.py [--crates] [--paths] [--findings] [--json FILE] [--only NAME...]
  --crates   for each package of a Cargo.lock under firmware/, kinds/*/rust/ and verify/ (a held directory's and our
             workspace members left out): the newest version on crates.io that semver allows, and whether our version is
             yanked (one request a second, a generic user agent);
  --paths    for a pin whose upstream head has moved and that has paths in its lock line: a blob-less, shallow
             fetch since the pin's commit into ~/vl-scratch/upstream-check/<repo>.git and `git diff --stat` of the
             pin against the head on those paths ("no change on our paths", or the files). The only step that
             downloads trees; off by default.
  --findings for each line of the held list lab/held/finding-anchors.tsv (when it is there): the named file at each
             named ref, fetched as a raw file from GitHub (only paths of that list; never a search), checked for the
             anchor that is there while a reported defect is (see that file). Results go to their own JSON in
             ~/vl-scratch/upstream-check/findings-<UTC date>.json, never into the main one. A hit (ANCHOR GONE or
             file gone) is a message to the reviewer: it never changes a hold. Off by default;
  --json     the results as JSON (default ~/vl-scratch/upstream-check/<UTC date>.json);
  --only     only these lock names.
Lock files: firmware/*/libs.lock, kinds/*/libs.lock and kinds/*/held/libs.lock (a held directory is read when it is
there; its lines are marked "held" and its crates are not asked for).
Status of a pin:
  pin-is-head            the pin is the default branch's head;
  newest-release         the pin is the newest release of its tag family, the branch has moved since;
  newer-release <tag>    a newer release of the pinned tag's family that semver allows (the same major, or the same
                         minor of a 0.x), "(also <tag>)" when a breaking one is newer still;
  newer-major <tag>      only a breaking newer release (a new major, or a new minor of a 0.x);
  untagged, head moved   the pin is no tag and the head has moved (the newest release of the repository is shown:
                         whether it is after the pin needs the history, --paths);
  kept                   on the allow list below (kept old on purpose), with its reason.
Exit code: 0 nothing newer, 1 something newer (or yanked), 2 a network error.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRATCH = os.path.expanduser("~/vl-scratch/upstream-check")
UA = "upstream-check/1.0 (generic client)"
# a changed file that is code a build can read (not docs, CI, pictures): its name says so; tests are named apart
CODE = re.compile(r"\.(c|h|cc|cpp|hpp|hh|cxx|rs|s|S|inc|ld)$|(^|/)(Cargo\.toml|CMakeLists\.txt|Kconfig|Makefile)$")
PRE = re.compile(r"(rc|alpha|beta|pre|preview|dev|devel|snapshot|smp)", re.I)   # FreeRTOS's old V2021xx-SMP tags too
# pins kept old on purpose: lock name -> reason
KEPT = {"diffstorm-cb-547d0812": "the finding's reproduction (before the fix)",
        "memorypool": "v0.1.0 kept for the host check (DECISIONS 2026-11-26)"}
# the tag family where the pinned commit carries tags of several (a multi-package repository): lock name, or
# "lock file:lock name", -> the tag prefix of the package we build
FAMILY = {"firmware/nrf5340-rb-bench/libs.lock:embassy": "embassy-sync-v",
          "kinds/timers/libs.lock:embassy": "embassy-time-queue-utils-v",
          "rs-embedded-io": "embedded-io-v", "rs-embedded-hal": "embedded-hal-v",
          "nanopb": "nanopb-"}   # nanopb also tags "0.4.9.3" and an alias "0.4.93" (the "" family's numbers mislead)


def locks():
    out = []
    for pat in ("firmware/*/libs.lock", "kinds/*/libs.lock", "kinds/*/held/libs.lock"):
        for path in sorted(glob.glob(os.path.join(ROOT, pat))):
            rel = os.path.relpath(path, ROOT)
            for ln in open(path):
                f = ln.split("#")[0].split()
                if len(f) >= 3 and re.fullmatch(r"[0-9a-f]{40}", f[2]):
                    out.append({"lock": rel, "name": f[0], "url": f[1], "pin": f[2], "paths": f[3:],
                                "held": "/held/" in rel})
    return out


def ls_remote(url):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="/bin/true", GIT_CONFIG_NOSYSTEM="1")
    r = subprocess.run(["git", "-c", "credential.helper=", "ls-remote", "--symref", url, "HEAD", "refs/tags/*"],
                       capture_output=True, text=True, timeout=60, env=env)
    if r.returncode:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else f"rc {r.returncode}")
    head, tags = None, {}
    for ln in r.stdout.splitlines():
        if ln.startswith("ref:"):
            continue
        sha, ref = ln.split("\t")
        if ref == "HEAD":
            head = sha
        elif ref.startswith("refs/tags/"):
            t = ref[len("refs/tags/"):]
            if t.endswith("^{}"):
                tags[t[:-3]] = sha          # the peeled commit wins over the tag object
            else:
                tags.setdefault(t, sha)
    return head, tags


def family(tag):
    """(prefix, version tuple, pre-release) of a tag: the prefix is what precedes the first digit."""
    m = re.search(r"\d", tag)
    if not m:
        return tag, (), True
    prefix, rest = tag[:m.start()], tag[m.start():]
    nums = re.match(r"[\d._]+", rest).group(0)
    ver = tuple(int(x) for x in re.split(r"[._]", nums) if x)
    return prefix, ver, bool(PRE.search(rest[len(nums):]) or PRE.search(prefix))


def classify(e, head, tags):
    by_commit = {}
    for t, c in tags.items():
        by_commit.setdefault(c, []).append(t)
    pinned = [t for t in by_commit.get(e["pin"], []) if not family(t)[2]] or by_commit.get(e["pin"], [])
    releases = [(family(t), t) for t in tags if not family(t)[2] and family(t)[1]]
    if e["name"] in KEPT:
        return "kept", KEPT[e["name"]], None
    if pinned:
        fam = FAMILY.get(f"{e['lock']}:{e['name']}") or FAMILY.get(e["name"])
        cand = [t for t in pinned if family(t)[0] == fam] if fam else pinned
        if not cand:
            return "error", f"no tag of the family {fam} at the pin", None
        prefixes = {family(t)[0] for t in pinned}
        if not fam and len(prefixes) > 1:
            e["note"] = "tags of several families at the pin: " + ", ".join(sorted(pinned))
        pt = max(cand, key=lambda t: (len(family(t)[1]), family(t)[1]))
        pf, pv, _ = family(pt)
        # a newer release is a newer version of the family at another commit (an alias tag of the pinned commit,
        # as nanopb's "0.4.93" beside "0.4.9.3", is the same release)
        same = [(f, t) for f, t in releases if f[0] == pf and tags[t] != e["pin"]]
        newer_ones = [(f, t) for f, t in same if f[1] > pv]
        compat = [(f, t) for f, t in newer_ones if breaking(pv, f[1]) is False]
        newest = max(newer_ones, key=lambda x: x[0][1])[1] if newer_ones else pt
        if compat:
            nc = max(compat, key=lambda x: x[0][1])[1]
            return f"newer-release {nc}" + (f" (also {newest})" if newest != nc else ""), pt, nc
        if newer_ones:
            return f"newer-major {newest}", pt, newest
        return ("pin-is-head" if head == e["pin"] else "newest-release"), pt, newest
    if head == e["pin"]:
        return "pin-is-head", None, None
    # the newest release of the repository's most used tag prefix (whether it is after the pin needs the history)
    counts = {}
    for f, t in releases:
        counts[f[0]] = counts.get(f[0], 0) + 1
    main_prefix = max(counts, key=counts.get) if counts else None
    rel = [(f, t) for f, t in releases if f[0] == main_prefix]
    newest = max(rel, key=lambda x: x[0][1])[1] if rel else None
    return "untagged, head moved", None, newest


def breaking(old, new):
    """True if version tuple new is a breaking step from old (semver: the major, or the minor of a 0.x)."""
    o, n = list(old) + [0, 0], list(new) + [0, 0]
    if o[0] != n[0]:
        return True
    if o[0] == 0 and o[1] != n[1]:
        return True
    return False


def paths_diff(e, head):
    """--paths: the files on the lock line's paths that differ between the pin and the head."""
    os.makedirs(SCRATCH, exist_ok=True)
    d = os.path.join(SCRATCH, re.sub(r"[^A-Za-z0-9_.-]", "_", e["url"].split("://", 1)[-1]) + ".git")
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if not os.path.isdir(d):
        subprocess.run(["git", "init", "-q", "--bare", d], check=True, timeout=30)
    for sha in (e["pin"], head):
        subprocess.run(["git", "-C", d, "fetch", "-q", "--filter=blob:none", "--depth=1", e["url"], sha],
                       capture_output=True, timeout=600, env=env, check=True)
    # the trees alone tell which files differ (no blobs fetched for a stat): diff --name-status on the trees
    spec = [p.lstrip("/").rstrip("*") or "." for p in e["paths"]] if e["paths"] else ["."]
    r = subprocess.run(["git", "-C", d, "-c", "core.quotepath=off", "diff", "--no-renames", "--name-status",
                        e["pin"], head, "--", *spec], capture_output=True, text=True, timeout=600, env=env)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-200:])
    files = [ln for ln in r.stdout.splitlines() if ln.strip()]
    return files


def members(lockfile):
    """Our own crates of a Cargo.lock's workspace: the [package] names of its Cargo.toml and its members'."""
    d = os.path.dirname(lockfile)
    names = set()
    for toml in [os.path.join(d, "Cargo.toml")] + glob.glob(os.path.join(d, "*", "Cargo.toml")) + \
            glob.glob(os.path.join(d, "*", "*", "Cargo.toml")):
        txt = open(toml).read()
        m = re.search(r'^\[package\][^\[]*?^name\s*=\s*"([^"]+)"', txt, re.M | re.S)
        if m:
            names.add(m.group(1))
    return names


def semver_key(v):
    m = re.match(r"(\d+)\.(\d+)\.(\d+)(.*)", v)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)) if m else (0, 0, 0, v)


def compatible(a, b):
    """True if version b is semver-compatible with a (cargo's caret rule)."""
    ka, kb = semver_key(a), semver_key(b)
    if ka[0] > 0:
        return kb[0] == ka[0]
    if ka[1] > 0:
        return kb[0] == 0 and kb[1] == ka[1]
    return kb[:3] == ka[:3]


def crates():
    pkgs = {}
    for lf in sorted(f for pat in ("firmware/**/Cargo.lock", "kinds/*/rust/**/Cargo.lock", "verify/**/Cargo.lock")
                     for f in glob.glob(os.path.join(ROOT, pat), recursive=True)
                     if "held" not in os.path.relpath(f, ROOT).split(os.sep)):
        own = members(lf)
        txt = open(lf).read()
        for name, ver in re.findall(r'^\[\[package\]\]\nname = "([^"]+)"\nversion = "([^"]+)"', txt, re.M):
            if name not in own and not name.startswith("vl-"):   # vl-: ours, a path part of another workspace
                pkgs.setdefault((name, ver), []).append(os.path.relpath(lf, ROOT))
    out = []
    for (name, ver), where in sorted(pkgs.items()):
        req = urllib.request.Request(f"https://crates.io/api/v1/crates/{name}/versions", headers={"User-Agent": UA})
        try:
            data = json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as ex:
            out.append({"crate": name, "version": ver, "where": where,
                        "error": "not on crates.io (built from its git pin)" if ex.code == 404 else f"HTTP {ex.code}"})
            time.sleep(1)
            continue
        vs = [(v["num"], v["yanked"]) for v in data.get("versions", [])]
        yanked = any(n == ver and y for n, y in vs)
        ok = [n for n, y in vs if not y and not re.search(r"-", n)]
        # only a version after ours counts as newer (ours may be newer than crates.io's, a git pin past the release)
        comp = max((n for n in ok if compatible(ver, n) and semver_key(n) > semver_key(ver)), key=semver_key,
                   default=ver)
        newest = max(ok, key=semver_key, default=ver)
        out.append({"crate": name, "version": ver, "where": where, "yanked": yanked,
                    "published": any(n == ver for n, _ in vs), "newest_compatible": comp, "newest": newest})
        time.sleep(1)
    return out


ANCHORS = os.path.join(ROOT, "lab/held/finding-anchors.tsv")


def raw_file(repo, ref, path):
    url = f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as ex:
        if ex.code == 404:
            return None
        raise


def anchor_value(kind, anchor, text):
    """re: the number of lines matching; fn: sha256 of the block from the first line matching the anchor to the first
    later line that is '}' at that line's indentation; file: sha256 of the whole file."""
    import hashlib
    if kind == "re":
        rx = re.compile(anchor)
        return str(sum(1 for ln in text.splitlines() if rx.search(ln)))
    if kind == "file":
        return hashlib.sha256(text.encode()).hexdigest()
    if kind == "fn":
        lines = text.splitlines()
        rx = re.compile(anchor)
        for i, ln in enumerate(lines):
            if rx.search(ln):
                ind = ln[:len(ln) - len(ln.lstrip())]
                for j in range(i + 1, len(lines)):
                    if lines[j] == ind + "}":
                        return hashlib.sha256("\n".join(lines[i:j + 1]).encode()).hexdigest()
                return "no end"
        return "absent"
    raise ValueError(f"unknown anchor kind {kind}")


def findings(only):
    """--findings: lab/held/finding-anchors.tsv, one line per anchor: name, GitHub repo (owner/name), refs (comma-
    separated; HEAD = the default branch's head, resolved with git ls-remote), path, kind (re|fn|file), anchor, expected
    value (re: the count; fn, file: the sha256) at the pin while the defect is there."""
    out = []
    if not os.path.isfile(ANCHORS):
        return out
    heads = {}
    names = {ln.split("\t")[0] for ln in open(ANCHORS) if ln.strip() and not ln.startswith("#")}
    only = only & names if only else None   # --only filters the findings when it names some of them
    for ln in open(ANCHORS):
        if not ln.strip() or ln.startswith("#"):
            continue
        name, repo, refs, path, kind, anchor, expect = ln.rstrip("\n").split("\t")
        if only and name not in only:
            continue
        for ref in refs.split(","):
            e = {"finding": name, "repo": repo, "ref": ref, "path": path, "kind": kind}
            try:
                if ref == "HEAD":
                    if repo not in heads:
                        heads[repo] = ls_remote(f"https://github.com/{repo}.git")[0]
                    e["commit"] = heads[repo]
                    ref = heads[repo]
                text = raw_file(repo, ref, path)
                if text is None:
                    e["result"] = "file gone"
                else:
                    v = anchor_value(kind, anchor, text)
                    e["value"] = v
                    e["result"] = "anchor there" if v == expect else "ANCHOR GONE"
            except Exception as ex:   # noqa: BLE001 (a network error is reported, not raised)
                e["result"] = f"error: {str(ex)[:100]}"
            out.append(e)
            time.sleep(0.5)
    return out


def main():
    args = sys.argv[1:]
    if "-h" in args or "--help" in args:
        print(__doc__)
        return 0
    want_crates, want_paths = "--crates" in args, "--paths" in args
    jpath = args[args.index("--json") + 1] if "--json" in args else \
        os.path.join(SCRATCH, time.strftime("%Y-%m-%d", time.gmtime()) + ".json")
    only = set(args[args.index("--only") + 1:]) if "--only" in args else None
    entries = [e for e in locks() if not only or e["name"] in only]
    remote, err = {}, 0
    for url in sorted({e["url"] for e in entries}):
        try:
            remote[url] = ls_remote(url)
        except Exception as ex:   # noqa: BLE001 (a network error is reported, not raised)
            remote[url] = ex
            err += 1
    rows, newer = [], 0
    for e in entries:
        r = remote[e["url"]]
        if isinstance(r, Exception):
            e.update(status="error", detail=str(r)[:120])
        else:
            head, tags = r
            st, pt, newest = classify(e, head, tags)
            e.update(status=st, pinned_tag=pt, newest=newest, head=head)
            if want_paths and st.startswith(("untagged", "newest-release", "newer-release")) and head != e["pin"]:
                try:
                    files = paths_diff(e, head)
                    e["paths_changed"] = files
                except Exception as ex:   # noqa: BLE001
                    e["paths_changed"] = f"error: {str(ex)[:100]}"
            if st.startswith("newer-release"):
                newer += 1
        rows.append(e)
    print(f"{'lock':34} {'name':24} {'pinned':28} {'status':34} newest / head")
    for e in rows:
        pin = (e.get("pinned_tag") or "") + " " + e["pin"][:7]
        tail = (e.get("newest") or "") if e["status"] != "error" else e.get("detail", "")
        if e["status"] == "kept":
            pin, tail = e["pin"][:7], e.get("pinned_tag") or ""
        if e["status"] == "untagged, head moved" or e["status"] == "newest-release":
            tail = f"{e.get('newest') or '-'} / head {e['head'][:7]}"
        pc = e.get("paths_changed")
        if pc is not None:
            if isinstance(pc, str) or pc == []:
                tail += "; our paths: " + ("no change" if pc == [] else pc)
            else:
                code = [f.split("\t", 1)[1] for f in pc if CODE.search(f.split("\t", 1)[1])]
                tail += f"; our paths: {len(pc)} files, code: " + (", ".join(code[:4]) + (" ..." if len(code) > 4
                                                                                          else "") if code else "none")
        if e.get("note"):
            tail += f" [{e['note']}]"
        held = " (held)" if e["held"] else ""
        print(f"{e['lock']:34} {e['name'] + held:24} {pin.strip():28} {e['status']:34} {tail}")
    cr = []
    if want_crates:
        cr = crates()
        print(f"\n{'crate':24} {'ours':10} {'newest compatible':18} {'newest':10} note")
        for c in cr:
            if "error" in c:
                print(f"{c['crate']:24} {c['version']:10} {'-':18} {'-':10} {c['error']}")
                continue
            note = ("YANKED; " if c["yanked"] else "") + ("newer compatible; " if c["newest_compatible"] != c["version"]
                                                          else "") + \
                ("" if c["published"] else "ours is not a crates.io version (a git pin); ") + \
                ("a breaking newer one" if semver_key(c["newest"]) > semver_key(c["newest_compatible"]) else "")
            print(f"{c['crate']:24} {c['version']:10} {c['newest_compatible']:18} {c['newest']:10} {note}")
            if c["yanked"] or c["newest_compatible"] != c["version"]:
                newer += 1
    hits = 0
    if "--findings" in args:
        fr = findings(only)
        if fr:
            print(f"\n{'finding (held)':22} {'ref':14} {'path':48} result")
            for f in fr:
                print(f"{f['finding']:22} {(f.get('commit') or f['ref'])[:12]:14} {f['path'][-48:]:48} {f['result']}")
            hits = sum(1 for f in fr if f["result"] in ("ANCHOR GONE", "file gone"))
            fpath = os.path.join(SCRATCH, "findings-" + time.strftime("%Y-%m-%d", time.gmtime()) + ".json")
            os.makedirs(SCRATCH, exist_ok=True)
            with open(fpath, "w") as fh:
                json.dump({"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "findings": fr}, fh, indent=1)
            print(f"{len(fr)} anchors: {hits} gone (tell the reviewer; no hold changes by itself); {fpath}")
    os.makedirs(os.path.dirname(jpath), exist_ok=True)
    with open(jpath, "w") as fh:
        json.dump({"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pins": rows, "crates": cr}, fh,
                  indent=1)
    print(f"\n{len(rows)} pins of {len({e['url'] for e in rows})} repositories: {newer} newer or yanked, "
          f"{err} repositories not reached; {jpath}")
    return 2 if err else (1 if newer or hits else 0)


if __name__ == "__main__":
    sys.exit(main())
