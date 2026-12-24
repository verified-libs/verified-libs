#!/usr/bin/env python3
"""The cases of site/gate/generated_same.py (the gate's step generated-same and the release's copy-back), on small
trees made here. Usage: site/gate/test_generated_same.py   exit 1 if a case is not as expected"""
import os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "generated_same.py")
bad = 0


def write(root, files):
    for p, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(root, p)) or root, exist_ok=True)
        open(os.path.join(root, p), "w").write(text)


def run(*a):
    r = subprocess.run([sys.executable, "-I", G, *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def check(label, ok, out=""):
    global bad
    print(f"{'ok  ' if ok else 'FAIL'} {label}")
    if not ok:
        print("     " + out.strip().replace("\n", "\n     "))
        bad += 1


BASE = {"RESULTS.md": "| a | tools v1.2 |\n", "site/content/results-crc.md": "crc\n", "site/page.md": "text\n",
        "site/__pycache__/x.pyc": "old\n", ".git/HEAD": "ref\n"}


def case(label, want, change, grep=None):
    with tempfile.TemporaryDirectory() as w:
        t = os.path.join(w, "tree")
        write(t, BASE)
        snap = os.path.join(w, "snap.tsv")
        run("snapshot", t, snap)
        time.sleep(0.01)
        change(t)
        rc, out = run("compare", t, snap)
        check(f"{label} (exit {rc})", rc == want and (grep is None or grep in out), out)


case("nothing written", 0, lambda t: None, "0 committed file(s) written by the generators, 0 not as committed")
case("a committed file written again, the same bytes: named as generated", 0,
     lambda t: write(t, {"RESULTS.md": BASE["RESULTS.md"]}), "generated: RESULTS.md")
case("a committed file written with other bytes (a stale tools cell)", 1,
     lambda t: write(t, {"RESULTS.md": "| a | tools v1.0 |\n"}), "differs from what the generators make: RESULTS.md")
case("a committed file gone", 1, lambda t: os.remove(os.path.join(t, "site/page.md")), "gone: site/page.md")
case("a file the tree did not have (build output): not compared", 0,
     lambda t: write(t, {"site/data/libs.json": "{}\n"}), "0 not as committed")
case("__pycache__ and .git: not compared", 0,
     lambda t: write(t, {"site/__pycache__/x.pyc": "new\n", ".git/HEAD": "other\n"}), "0 not as committed")

with tempfile.TemporaryDirectory() as w:
    rc, out = run("compare", w, os.path.join(w, "none.tsv"))
    check(f"no snapshot: the step fails (exit {rc})", rc == 2, out)

with tempfile.TemporaryDirectory() as w:
    t, n = os.path.join(w, "tree"), os.path.join(w, "new")
    write(t, BASE)
    write(n, {**BASE, "RESULTS.md": "| a | tools v1.3 |\n", "site/data/libs.json": "{}\n", "site/__pycache__/x.pyc": "new\n"})
    rc, out = run("copy-back", t, n)
    got = open(os.path.join(t, "RESULTS.md")).read()
    check(f"copy-back: the differing committed file copied and named, nothing else (exit {rc})",
          rc == 0 and got == "| a | tools v1.3 |\n" and "regenerated: RESULTS.md" in out and "1 committed file(s) regenerated" in out
          and not os.path.exists(os.path.join(t, "site/data/libs.json"))
          and open(os.path.join(t, "site/__pycache__/x.pyc")).read() == "old\n", out)

r = subprocess.run(["bash", os.path.join(HERE, "regenerate.sh"), "/nonexistent"], capture_output=True, text=True)
check(f"regenerate.sh without --lab: usage, exit 2 (exit {r.returncode})", r.returncode == 2)
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
