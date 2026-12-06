#!/usr/bin/env python3
"""The two tracks of a candidate (the owner's decision of 2026-12-05; the reviewer's design ruling (B1), 2026-12-06):
the cost of the checks before a publication follows the change, not the size of the site.

Usage (in a worktree of the candidate):
  python3 -I lab/tools/track.py decide [--main REF]    first line "content" or "tools", then the reason
  python3 -I lab/tools/track.py records [--main REF]   the records new or changed against REF (ledger names), one a line
  python3 -I lab/tools/track.py lists [--main REF]     the guarded changes of the rule lists against REF
REF: default $VL_GATE_MAIN or origin/main.

decide: the tool track when a tool path (lab/tools/tool-paths.txt) differs between HEAD and its base, the newest
commit with a passing full test that is an ancestor of HEAD (lab/tools/fulltest.sh writes "<head> <fast|slow> <UTC>"
to ~/lab-runs/fulltest/passed.tsv, $VL_FULLTEST_PASSED, on rc 0). No such commit: the tool track. Otherwise the
content track. It fails closed: any error (an unreadable passed.tsv, a line that is not a commit, a diff that cannot
be made, an unreadable tool-paths.txt) gives "tools" with the error as the reason; a caller takes anything but a first
line "content" as the tool track. A candidate whose own full test passed has itself as base: the content track.
The tool track: the pre-flight runs its quick test (check 7) and a full test is needed (fast, or slow for a candidate
with new numbers). The content track: neither; the rest of the pre-flight runs as always.

records: what the content track rebuilds before a publication (image-ledger.py --changed): every file under
records/ that is new or changed against REF (git diff REF...HEAD), but for the ledger's own files. A record removed
needs no rebuild (nothing is shown of it any more), nor one moved unchanged, byte for byte, to another path (unit.py
hold: a held path, which the export leaves out; release: back; its ledger entry moves with it, pre-flight 3/3b).

lists: the rule lists are content (the export check and the output lock read them on every run), but they are the
embargo's own guard: a line REMOVED from site/embargo.txt, site/session-names.txt, site/held-names.txt,
site/embargo-paths.txt or site/internal-paths.txt, or a row ADDED to lab/held/output-lock-allow.tsv, against REF, is
printed ("<path>: -<line>" or "<path>: +<row>"); exit 1 when there is one, 2 when the difference cannot be made (the
gate and the pre-flight then refuse unless given --lists-reviewed "REASON", logged). unit.py unhold and release make
such changes legitimately; the reviewer still looks at them. (session-names.txt is guarded as well: a name taken off
it weakens the guard the same way.)
"""
import fnmatch
import os
import subprocess
import sys

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
PASSED = os.path.expanduser(os.environ.get("VL_FULLTEST_PASSED", "~/lab-runs/fulltest/passed.tsv"))
TOOL_PATHS = "lab/tools/tool-paths.txt"
GUARDED_LINES = ["site/embargo.txt", "site/session-names.txt", "site/held-names.txt", "site/embargo-paths.txt",
                 "site/internal-paths.txt"]          # a line removed is shown
GUARDED_ROWS = ["lab/held/output-lock-allow.tsv"]    # a row added is shown
LEDGER_FILES = ("records/ledger/",)


class Error(Exception):
    pass


def git(*a):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    if r.returncode != 0:
        raise Error(f"git {' '.join(a[:3])}: rc {r.returncode}: {r.stderr.strip()[:200]}")
    return r.stdout


def is_ledger(path):
    return path.startswith(LEDGER_FILES) or "/held/ledger/" in path or os.path.basename(path) == "rebuilt.json"


def tool_patterns():
    """the patterns of tool-paths.txt at HEAD (a path ending in "/": everything under it; else fnmatch, "*" across "/")"""
    pats = [l.strip() for l in git("show", f"HEAD:{TOOL_PATHS}").splitlines() if l.strip() and not l.startswith("#")]
    if not pats:
        raise Error(f"{TOOL_PATHS}: no pattern")
    return pats


def is_tool(path, pats):
    return any(path.startswith(p) if p.endswith("/") else fnmatch.fnmatchcase(path, p) for p in pats)


def base():
    """the newest commit of passed.tsv that is an ancestor of HEAD, or None; Error if the file cannot be read"""
    if not os.path.exists(PASSED):
        return None
    try:
        lines = open(PASSED).read().splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise Error(f"{PASSED}: {e}")
    best, best_n = None, -1
    for l in lines:
        if not l.strip():
            continue
        c = l.split("\t")[0].strip()
        if len(c) != 40 or any(ch not in "0123456789abcdef" for ch in c):
            raise Error(f"{PASSED}: not a commit: {l[:80]!r}")
        if subprocess.run(["git", "-C", ROOT, "cat-file", "-e", c + "^{commit}"], capture_output=True).returncode != 0:
            continue                                   # a commit of another clone or a branch gone: not an ancestor
        r = subprocess.run(["git", "-C", ROOT, "merge-base", "--is-ancestor", c, "HEAD"], capture_output=True)
        if r.returncode == 1:
            continue
        if r.returncode != 0:
            raise Error(f"merge-base {c[:12]} HEAD: rc {r.returncode}")
        n = int(git("rev-list", "--count", c).strip())
        if n > best_n:
            best, best_n = c, n
    return best


def decide():
    """(track, reason)"""
    try:
        pats = tool_patterns()
        b = base()
        if b is None:
            return "tools", f"no commit with a passing full test is an ancestor of HEAD ({PASSED})"
        changed = [p for p in git("diff", "--no-renames", "--name-only", "-z", b, "HEAD").split("\0") if p]
        tools = [p for p in changed if is_tool(p, pats)]
        if tools:
            return "tools", (f"{len(tools)} tool paths changed since {b[:12]} (its full test passed): "
                             + ", ".join(tools[:8]) + (" ..." if len(tools) > 8 else ""))
        return "content", f"no tool path changed since {b[:12]} (its full test passed; {len(changed)} paths changed since)"
    except Exception as e:                             # fail closed: any error is the tool track
        return "tools", f"error: {e}"


def ref_of(argv):
    if argv[:1] == ["--main"] and len(argv) == 2:
        return argv[1]
    if argv:
        sys.exit(__doc__)
    return os.environ.get("VL_GATE_MAIN", "origin/main")


def records(ref):
    """the ledger names of the records new or changed against ref (removed ones and exact moves left out)"""
    out = []
    z = git("diff", "--name-status", "--find-renames=100%", "-z", f"{ref}...HEAD", "--", "records").split("\0")
    i = 0
    while i < len(z) and z[i]:
        st = z[i]
        if st.startswith(("R", "C")):
            src, dst = z[i + 1], z[i + 2]
            i += 3
            # an exact rename (R100) is a move: no rebuild; a copy is a new record at dst
            path = None if st.startswith("R") else dst
        else:
            path = z[i + 1]
            i += 2
            if st.startswith("D"):
                path = None                            # removed: nothing of it is shown any more
        if path and path.endswith(".json") and not is_ledger(path):
            rel = path[len("records/"):]
            # the ring buffers' records of version 1 (records/bench, records/stress) are named by file in the ledger
            out.append(os.path.basename(path) if rel.startswith(("bench/", "stress/")) else rel)
    return sorted(set(out))


def lists(ref):
    """[(path, "-line" or "+row")]"""
    out = []
    for path in GUARDED_LINES + GUARDED_ROWS:
        d = git("diff", "--no-renames", "-U0", f"{ref}...HEAD", "--", path)
        want = "-" if path in GUARDED_LINES else "+"
        for l in d.splitlines():
            if l.startswith(want) and not l.startswith(want * 3):
                out.append((path, l))
    return out


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd, rest = a[0], a[1:]
    os.chdir(ROOT)
    if cmd == "decide":
        ref_of(rest)
        t, why = decide()
        print(t)
        print(why)
        return 0
    if cmd == "records":
        try:
            print("\n".join(records(ref_of(rest))))
        except Error as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        return 0
    if cmd == "lists":
        try:
            got = lists(ref_of(rest))
        except Error as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        for p, l in got:
            print(f"{p}: {l}")
        return 1 if got else 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
