#!/usr/bin/env python3
"""The cases of site/gate/publish.sh, on a small repository made here: a public base, tools and site branches, a release
commit with its tag, a gate's log, tree and site. Everything is pushed into local bare repositories only.
Usage: site/gate/test_publish.py   exit 1 if a case is not as expected"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = sorted(set(re.findall(r"(?:^|then |else )step ([a-z][a-z-]*) ", open(os.path.join(HERE, "release-gate.sh")).read(), re.M)))
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
bad = 0


def write(root, files):
    for p, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(root, p)) or root, exist_ok=True)
        open(os.path.join(root, p), "w").write(text)


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True, env=ENV).stdout.strip()


def commit(repo, files, msg):
    write(repo, files)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


def setup(w, extra_release=""):
    repo = os.path.join(w, "repo")
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "base")
    base = commit(repo, {"README.md": "public\n"}, "public main")
    git(repo, "checkout", "-q", "--orphan", "private")
    git(repo, "rm", "-q", "-rf", ".")
    private = commit(repo, {"lab/p.md": "private\n"}, "private")
    git(repo, "checkout", "-q", "-b", "tools", base)
    tools = commit(repo, {"tools/a.py": "a\n"}, "tools: a")
    git(repo, "checkout", "-q", "-b", "site", base)
    site = commit(repo, {"site/b.md": "b\n"}, "site: b")
    git(repo, "checkout", "-q", "tools")
    release_text = f"tools t1 {tools[:12]}\nsite {site[:12]}\n" + extra_release.format(tools=tools[:12], site=site[:12])
    write(repo, {"RELEASE": release_text})
    git(repo, "add", "RELEASE")
    tree = git(repo, "write-tree")
    rel = git(repo, "commit-tree", tree, "-p", tools, "-p", site, "-m", "release 1")
    git(repo, "checkout", "-q", "--", ".")
    git(repo, "reset", "-q", "--hard", tools)
    git(repo, "branch", "release", rel)
    git(repo, "tag", "release-1", rel)
    lab = os.path.join(w, "lab")
    write(lab, {"units/status.tsv": "# u\tk\tx\tc\ts\tx\tx\tn\tw\nrb/q\tring buffers\t-\tQlib ring\theld\t-\t-\tqlib\tsecretword\n",
                "site/embargo.txt": "embargoed-thing\n", "site/held-names.txt": "q[l]ib-x\n", "site/session-names.txt": "Alpha\n",
                "lab/model/pushable.txt": "tools\nsite\nrelease\nlib/one\n"})
    held = os.path.join(w, "held.txt")
    open(held, "w").write("private\n")
    gtree = os.path.join(w, "gate", "tree")
    write(gtree, {"RELEASE": release_text})
    gout = os.path.join(w, "gate", "out")
    write(gout, {"site/index.html": "<p>site</p>\n"})
    glog = os.path.join(w, "gate", "gate.txt")
    open(glog, "w").write("release gate of x\n" + "".join(f"ok   {s:26} 0.0 s\n" for s in STEPS) + "0 step(s) failed; 1.0 s in all\n")
    return dict(repo=repo, base=base, private=private, rel=rel, tools=tools, site=site, lab=lab, held=held, gtree=gtree, gout=gout, glog=glog)


def run(label, want, w, s, mode, extra=(), env=None, grep=None):
    global bad
    args = ["bash", os.path.join(HERE, "publish.sh"), *mode, "--repo", s["repo"], "--release", "release-1",
            "--gate-log", s["glog"], "--gate-tree", s["gtree"], "--gate-out", s["gout"], "--lab", s["lab"],
            "--held", s["held"], "--work", os.path.join(w, "work-" + str(abs(hash(label)))), *extra]
    r = subprocess.run(args, capture_output=True, text=True, env={**ENV, "TMPDIR": w, "PUBLIC_BASE": s["base"], "PRIVATE_HISTORY": s["private"],
                                                   "MODEL_BASE": s["base"], **(env or {})})
    out = r.stdout + r.stderr
    ok = r.returncode == want and (grep is None or re.search(grep, out))
    print(f"{'ok  ' if ok else 'FAIL'} {label} (exit {r.returncode})")
    if not ok:
        print("     " + out.strip().replace("\n", "\n     "))
        bad += 1
    return out


def case(label, want, mode, change=None, extra=(), env=None, grep=None, check=None):
    with tempfile.TemporaryDirectory() as w:
        s = setup(w)
        if change:
            change(w, s)
        out = run(label, want, w, s, mode, extra, env, grep)
        if check:
            check(w, s, out)


def public(w, s):
    p = os.path.join(w, "public.git")
    git(w, "init", "-q", "--bare", p)
    git(s["repo"], "push", "-q", p, f"{s['base']}:refs/heads/main")
    return p


def standin_has_release(w, s, out):
    global bad
    if "nothing left this host" not in out:
        return
    d = re.search(r"work: (\S+)", out).group(1)
    st = os.path.join(d, "public-standin.git")
    main = git(st, "rev-parse", "refs/heads/main")
    pages = git(st, "ls-tree", "--name-only", "refs/heads/gh-pages")
    good = main == s["rel"] and "CNAME" in pages and ".nojekyll" in pages and \
        subprocess.run(["git", "-C", st, "rev-parse", "-q", "--verify", "refs/heads/private"], capture_output=True).returncode
    print(f"{'ok  ' if good else 'FAIL'}   the stand-in: main at the release, gh-pages with CNAME and .nojekyll, no private branch")
    if not good:
        bad += 1


case("a dry run", 0, ["--dry-run"], grep=r"nothing left this host", check=standin_has_release)
case("--go without the release's tag name", 2, ["--go"])
case("--go with another release's tag", 2, ["--go", "release-9"], extra=["--public", "/nowhere"])
case("--go without --public", 2, ["--go", "release-1"])
case("a dry run with --public", 2, ["--dry-run"], extra=["--public", "/nowhere"])


def gate_fail(w, s):
    t = open(s["glog"]).read().replace("ok   " + STEPS[0], "FAIL " + STEPS[0], 1).replace("0 step(s)", "1 step(s)")
    open(s["glog"], "w").write(t)


def gate_partial(w, s):
    t = open(s["glog"]).read().split("\n")
    open(s["glog"], "w").write("\n".join(l for l in t if not l.startswith("ok   " + STEPS[-1])))


def other_release(w, s):
    open(os.path.join(s["gtree"], "RELEASE"), "a").write("lib x 1234567 t1\n")


def held_word_later(w, s):
    git(s["repo"], "checkout", "-q", "site")
    commit(s["repo"], {"site/c.md": "about the embargoed-thing\n"}, "site: c")


case("the gate's log with a failed step", 1, ["--dry-run"], change=gate_fail)
case("the gate's log of a partial run", 1, ["--dry-run"], change=gate_partial, grep=r"not a full run")
case("the gate's tree of another release", 1, ["--dry-run"], change=other_release, grep=r"RELEASE differs")
def at_release_not_tip(w, s, out):
    global bad
    if "nothing left this host" not in out:
        return
    st = os.path.join(re.search(r"work: (\S+)", out).group(1), "public-standin.git")
    later = git(s["repo"], "rev-parse", "refs/heads/site")
    good = git(st, "rev-parse", "refs/heads/site") == s["site"] and \
        subprocess.run(["git", "-C", st, "cat-file", "-e", later], capture_output=True).returncode != 0
    print(f"{'ok  ' if good else 'FAIL'}   site pushed at RELEASE's commit; the later commit not in the stand-in")
    bad += not good


case("a branch moved after the gate (an embargoed word in the later commit)", 0, ["--dry-run"], change=held_word_later,
     grep=r"nothing left this host", check=at_release_not_tip)


def case_rel(label, want, extra_release, grep):
    global bad
    with tempfile.TemporaryDirectory() as w:
        s = setup(w, extra_release)
        run(label, want, w, s, ["--dry-run"], grep=grep)


case_rel("RELEASE names a branch that is not pushable", 1, "lib held-one {tools}\n", r"not a pushable branch: refused")
case_rel("RELEASE names a commit that is not on its branch", 1, "lib one {tools} t1\n", r"is not on the branch: refused")


def go_case():
    global bad
    with tempfile.TemporaryDirectory() as w:
        s = setup(w)
        p = public(w, s)
        out = run("--go into a public repository (a local path)", 0, w, s, ["--go", "release-1"], ["--public", p],
                  grep=r"published release-1")
        main = git(p, "rev-parse", "refs/heads/main")
        good = main == s["rel"]
        print(f"{'ok  ' if good else 'FAIL'}   its main is the release")
        bad += not good
        pages1 = git(p, "rev-parse", "refs/heads/gh-pages")
        run("--go again: nothing moves", 0, w, s, ["--go", "release-1"], ["--public", p], grep=r"nothing to push")
        good = git(p, "rev-parse", "refs/heads/gh-pages") == pages1
        print(f"{'ok  ' if good else 'FAIL'}   gh-pages unchanged, no new commit")
        bad += not good
        # the public main moved elsewhere: refused, nothing pushed
        git(s["repo"], "push", "-q", p, f"+{s['private']}:refs/heads/main")   # the test's own setup of a diverged public main
        out = run("--go when the public main is not an ancestor", 1, w, s, ["--go", "release-1"], ["--public", p],
                  grep=r"not an ancestor.*refused")
        good = git(p, "rev-parse", "refs/heads/main") == s["private"]
        print(f"{'ok  ' if good else 'FAIL'}   nothing pushed")
        bad += not good


go_case()
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
