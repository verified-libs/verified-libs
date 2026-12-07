#!/usr/bin/env python3
"""The cases of the old chain's checks kept in the release gate: site/gate/licence.py, session_names.py, history.py.
Usage: site/gate/test_kept_checks.py   exit 1 if a case is not as expected"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
bad = 0
NOTES = "kinds/protobuf/LICENSE-NOTES.md"


def write(root, files):
    for p, text in files.items():
        if text is None:
            continue
        os.makedirs(os.path.dirname(os.path.join(root, p)) or root, exist_ok=True)
        open(os.path.join(root, p), "wb" if isinstance(text, bytes) else "w").write(text)


def expect(label, want, cmd):
    global bad
    r = subprocess.run([sys.executable, "-I"] + cmd, capture_output=True, text=True)
    ok = r.returncode == want
    print(f"{'ok  ' if ok else 'FAIL'} {label} (exit {r.returncode})")
    if not ok:
        print("     " + (r.stdout + r.stderr).strip().replace("\n", "\n     "))
        bad += 1


def licence(label, want, files, headers="* gplhead.h\nkinds/x/ other.h\n"):
    with tempfile.TemporaryDirectory() as w:
        t = os.path.join(w, "tree")
        write(t, files)
        h = os.path.join(w, "h.txt")
        if headers is not None:
            open(h, "w").write(headers)
        expect("licence: " + label, want, [os.path.join(HERE, "licence.py"), t, h])


def notes(*names):
    return ("# notes\n\n**Under GPL-3.0-only**\n\n" + "".join(f"- `{n}`\n" for n in names) + "\n**Under MIT**\n\n- rest\n")


GPL = "// SPDX-License-Identifier: GPL-3.0-only\n"
licence("no file includes a header", 0, {NOTES: notes(), "a.c": '#include "free.h"\n'})
licence("a file that includes one, marked and named", 0,
        {NOTES: notes("adapter_x.cpp"), "kinds/protobuf/adapter_x.cpp": GPL + '#include "gplhead.h"\n'})
licence("a file that includes one without the line", 1, {NOTES: notes(), "a.cpp": '#include <lib/gplhead.h>\n'})
licence("a marked file not named", 1, {NOTES: notes(), "kinds/protobuf/b.c": GPL})
licence("a named file not in the tree", 1, {NOTES: notes("gone.c")})
licence("a named file without the line", 1, {NOTES: notes("c.c"), "kinds/protobuf/c.c": "int c;\n"})
licence("a header of a prefix, outside it", 0, {NOTES: notes(), "kinds/y/d.c": '#include "other.h"\n'})
licence("a header of a prefix, under it", 1, {NOTES: notes(), "kinds/x/d.c": '#include "other.h"\n'})
licence("the line after the fifth line does not count", 1,
        {NOTES: notes("e.c"), "kinds/protobuf/e.c": "\n" * 5 + GPL})
licence("the list missing", 2, {NOTES: notes()}, headers=None)
licence("the list empty", 2, {NOTES: notes()}, headers="# nothing\n")


def session(label, want, files, names="Alpha\nbeta-two\n"):
    with tempfile.TemporaryDirectory() as w:
        t = os.path.join(w, "tree")
        write(t, files)
        l = os.path.join(w, "names.txt")
        open(l, "w").write(names)
        expect("session names: " + label, want, [os.path.join(HERE, "session_names.py"), l, t])


session("none", 0, {"a.md": "nothing here\n"})
session("a name in a text, any case", 1, {"a.md": "written by ALPHA today\n"})
session("a name in a path", 1, {"notes/alpha/a.md": "x\n"})
session("a name inside a word is not one", 0, {"a.md": "alphabet betatwo\n"})
session("a name in a binary file", 1, {"a.bin": b"\x00\x01 beta-two \xff"})
session("the list empty", 2, {"a.md": "x\n"}, names="# none\n")


def words(label, want, files, emb="Hidden-Word\n", names="q[l]ib\n"):
    global bad
    with tempfile.TemporaryDirectory() as w:
        t, lab = os.path.join(w, "tree"), os.path.join(w, "lab")
        write(t, files)
        write(lab, {"site/embargo.txt": emb, "site/held-names.txt": names})
        r = subprocess.run(["bash", os.path.join(HERE, "word_grep.sh"), lab, t], capture_output=True, text=True)
        ok = r.returncode == want
        print(f"{'ok  ' if ok else 'FAIL'} word grep: {label} (exit {r.returncode})")
        if not ok:
            print("     " + (r.stdout + r.stderr).strip().replace("\n", "\n     "))
            bad += 1


words("none", 0, {"a.md": "plain\n"})
words("an embargoed word, any case", 1, {"a.md": "the HIDDEN-word here\n"})
words("a held name", 1, {"x/b.c": "QLIB\n"})
words("the embargo list empty", 2, {"a.md": "plain\n"}, emb="# none\n")
words("the held names missing", 2, {"a.md": "plain\n"}, names="")
words("a directory missing", 2, {})


def git(repo, *a, env=None):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True,
                          env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                               "GIT_COMMITTER_EMAIL": "t@t", **(env or {})}).stdout.strip()


def commit(repo, files, msg):
    write(repo, files)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


def history(label, want, build, base_is_private=False):
    """build(repo) makes the branches on top of a public base and a private history; returns (public, private)."""
    with tempfile.TemporaryDirectory() as w:
        repo, lab = os.path.join(w, "repo"), os.path.join(w, "lab")
        os.makedirs(repo)
        git(repo, "init", "-q", "-b", "base")
        write(lab, {"units/status.tsv": "# unit\tkind\tx\tconfigs\tstatus\tx\tx\tnames\twords\n"
                                        "rb/q\tring buffers\t-\tQlib ring\theld\t-\t-\tqlib\tsecretword\n",
                    "site/embargo.txt": "embargoed-thing\n", "site/held-names.txt": "q[l]ib-extra\n",
                    "site/session-names.txt": "Alpha\n", "lab/model/pushable.txt": "tools\nsite\n"})
        held = os.path.join(w, "held.txt")
        open(held, "w").write("lib/qlib\n")
        public, private = build(repo)
        extra = ["--model-base", private] if base_is_private else ["--model-base", public]
        if base_is_private and build is message_private_hash:
            extra = ["--model-base", git(repo, "rev-parse", "private^")]   # the base: another private commit
        expect("history: " + label, want, [os.path.join(HERE, "history.py"), repo, lab, held,
                                          "--public", public, "--private", private, "--base", public] + extra)


def base_and_private(repo):
    public = commit(repo, {"README.md": "public text; qlib was named here once\n"}, "public main")
    git(repo, "checkout", "-q", "--orphan", "private")
    git(repo, "rm", "-q", "-rf", ".")
    commit(repo, {"lab/old.md": "older\n"}, "older private history")
    private = commit(repo, {"lab/plan.md": "private\n"}, "private history")
    git(repo, "checkout", "-q", "-b", "tools", public)
    return public, private


def clean(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.py": "print(1)\n"}, "tools: a script")
    git(repo, "checkout", "-q", "-b", "site", public)
    commit(repo, {"site/b.md": "a page\n"}, "site: a page")
    return public, private


def line_in_base(repo):
    public, private = base_and_private(repo)
    commit(repo, {"README.md": "public text; qlib was named here once\nmore\n"}, "tools: a line more")
    return public, private


def new_held_line(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "about QLIB ring\n"}, "tools: a text")
    return public, private


def later_removed(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "SecretWord here\n"}, "tools: a text")
    commit(repo, {"tools/a.md": "gone\n"}, "tools: fixed")
    return public, private


def held_path(repo):
    public, private = base_and_private(repo)
    commit(repo, {"libs/qlib/x.txt": "x\n"}, "tools: a file")
    return public, private


def marker(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "<!" + "-- embargo -->\n"}, "tools: a text")   # split: no marker in this file
    return public, private


def message_word(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "x\n"}, "tools: about the embargoed-thing")
    return public, private


def message_session(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "x\n"}, "tools: as alpha said")
    return public, private


def message_private_hash(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "x\n"}, f"tools: as in {private[:7]}")
    return public, private


def message_base(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "x\n"}, f"tools: as the model's base {private[:7]} had it")
    return public, private


def private_merged(repo):
    public, private = base_and_private(repo)
    commit(repo, {"tools/a.md": "x\n"}, "tools: a text")
    git(repo, "merge", "-q", "--allow-unrelated-histories", "-m", "tools: merge", "private")
    return public, private


def held_tip_merged(repo):
    public, private = base_and_private(repo)
    git(repo, "checkout", "-q", "-b", "lib/qlib")
    commit(repo, {"tools/q.c": "int q;\n"}, "unit")
    git(repo, "checkout", "-q", "tools")
    git(repo, "merge", "-q", "-m", "tools: merge", "lib/qlib")
    return public, private


def lists(label, want, change, reviewed):
    with tempfile.TemporaryDirectory() as w:
        repo, lab = os.path.join(w, "repo"), os.path.join(w, "lab")
        os.makedirs(repo)
        git(repo, "init", "-q", "-b", "lab")
        files = {"site/embargo.txt": "word-a\nword-b\n", "site/held-names.txt": "name-a\n",
                 "site/session-names.txt": "Alpha\n", "lab/held/output-lock-allow.tsv": "# glob\tentry\treason\nt/x\tword-a\tr\n"}
        base = commit(repo, files, "lists")
        write(lab, {**files, **change, "lab/held/lists-reviewed.tsv": "# list\tline\treason\n" + reviewed})
        expect("lists: " + label, want, [os.path.join(HERE, "lists.py"), repo, base, lab,
                                        os.path.join(lab, "lab/held/lists-reviewed.tsv")])


lists("unchanged", 0, {}, "")
lists("a word added to the embargo list", 0, {"site/embargo.txt": "word-a\nword-b\nword-c\n"}, "")
lists("a word taken off, not reviewed", 1, {"site/embargo.txt": "word-a\n"}, "")
lists("a word taken off, reviewed", 0, {"site/embargo.txt": "word-a\n"}, "site/embargo.txt\tthe hold ended\tword-b\n")
lists("a session name taken off", 1, {"site/session-names.txt": ""}, "")
lists("an allow row added, not reviewed", 1,
      {"lab/held/output-lock-allow.tsv": "t/x\tword-a\tr\nt/y\tword-b\tr\n"}, "")
lists("an allow row added, reviewed", 0, {"lab/held/output-lock-allow.tsv": "t/x\tword-a\tr\nt/y\tword-b\tr\n"},
      "lab/held/output-lock-allow.tsv\tthe reviewer's word\tt/y\tword-b\tr\n")
lists("an allow row taken off", 0, {"lab/held/output-lock-allow.tsv": "# none\n"}, "")
lists("a reviewed row with no change", 1, {}, "site/embargo.txt\tr\tword-b\n")
lists("a list missing on lab", 2, {"site/held-names.txt": None}, "")


history("clean branches", 0, clean)
history("a held name in a line the base has", 0, line_in_base)
history("a held configuration in a new line", 1, new_held_line)
history("an embargoed word in a commit, removed later", 1, later_removed)
history("a held name in a new path", 1, held_path)
history("an embargo marker", 1, marker)
history("an embargoed word in a message", 1, message_word)
history("a session name in a message", 1, message_session)
history("a message names a private commit", 1, message_private_hash)
history("the private history merged into a branch", 1, private_merged)
history("a message names the model's base, the one exception", 0, message_base, base_is_private=True)
history("a message names another private commit, the base named", 1, message_private_hash, base_is_private=True)
history("a held branch merged into a branch", 1, held_tip_merged)
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
