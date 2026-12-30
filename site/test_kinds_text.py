#!/usr/bin/env python3
"""The cases of what the pages say about the kinds (site/kinds_page.py: its blocks and problems(), which site/build.py
refuses to build on), on a copy of the pages in a throwaway root: the tree as it is gives no problem; a sixth kind
leaves every block behind until --write; a kind without its text is refused; a count by hand on a page or in
site/build.py, and a front-page paragraph that names two kinds outside the blocks, are found.

Usage: python3 -I site/test_kinds_text.py      exit 0: as expected
"""
import glob
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kinds_page as kp   # noqa: E402

fails = 0


def check(ok, what):
    global fails
    print(("ok   " if ok else "FAIL ") + what)
    fails += not ok


def fresh(tmp):
    """the throwaway root: the files problems() reads"""
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(os.path.join(tmp, "site/content"))
    for f in glob.glob(os.path.join(real_root, "site/content/*")):
        shutil.copy(f, os.path.join(tmp, "site/content"))
    for f in kp.SCANNED:
        shutil.copy(os.path.join(real_root, f), os.path.join(tmp, f))
    kp.ROOT = tmp


def add(path, text):
    with open(os.path.join(kp.ROOT, path), "a") as f:
        f.write(text)


real_root, kinds, text = kp.ROOT, list(kp.KINDS), dict(kp.TEXT)
with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
    tmp = os.path.join(t, "r")
    fresh(tmp)
    check(kp.problems() == [], "the tree as it is: no problem")

    # a sixth kind with its text: every block is behind until --write, then none is
    kp.KINDS.append(("Sixth kind", "sixth", "compare-sixth.html", "results-sixth.html", "method-protobuf.html"))
    kp.TEXT["sixth"] = {f: "sixth " + f for f in text["crc"]}
    p = kp.problems()
    check(any(x.startswith("site/content/index.md: its kinds blocks") for x in p)
          and any(x.startswith("README.md: its kinds blocks") for x in p)
          and any(x.startswith("site/content/method.md: its kinds blocks") for x in p),
          "a sixth kind: the front page, README.md and the method pages are not up to date")
    for path, (now, want) in kp.written().items():
        open(os.path.join(kp.ROOT, path), "w").write(want)
    front = open(os.path.join(kp.ROOT, "site/content/index.md")).read()
    n = kp.WORDS[len(kinds) + 1]   # one kind more than the registry has (a copy with the skeleton kind has one more)
    check(kp.problems() == [] and f"{n.capitalize()} kinds of library so far" in front and "sixth front" in front,
          f"a sixth kind after --write: the front page counts {n} and lists it")
    kp.KINDS[:], kp.TEXT = kinds, dict(text)

    # a kind without its text
    fresh(tmp)
    kp.KINDS.append(("Sixth kind", "sixth", "compare-sixth.html", "results-sixth.html", "method-sixth.html"))
    try:
        kp.problems()
        check(False, "a kind without its text is refused")
    except KeyError:
        check(True, "a kind without its text is refused")
    kp.KINDS[:] = kinds

    # counts by hand
    for path, line in [("site/content/reproduce.md", "\nFour kinds of library so far.\n"),
                       ("site/content/results-crc.md", "\nThe results of one of the three kinds of library.\n"),
                       ("README.md", "\nTwo kinds so far.\n"),
                       ("site/build.py", '\nX = "Six kinds are tested so far"\n')]:
        fresh(tmp)
        add(path, line)
        p = kp.problems()
        check(len(p) == 1 and p[0].startswith(path + ": line") and "counts the kinds by hand" in p[0],
              f"a count by hand in {path}")
    fresh(tmp)
    add("site/content/method.md", "\nearlier campaigns ran all libraries in one start, and the two kinds are not added\n")
    check(kp.problems() == [], "\"the two kinds are not added\" (not the kinds of library) is not a count")

    # a front-page paragraph outside the blocks that names kinds by hand
    fresh(tmp)
    add("site/content/index.md", "\nResults for embedded ring buffers and software timers.\n")
    p = kp.problems()
    check(len(p) == 1 and "names the kinds ['ring-buffers', 'timers'] by hand" in p[0],
          "a front-page paragraph naming two kinds outside the blocks")
    fresh(tmp)
    add("site/content/index.md", "\nThe software timers page.\n")
    check(kp.problems() == [], "a front-page paragraph naming one kind")
kp.ROOT = real_root
print(f"{fails} cases not as expected")
sys.exit(1 if fails else 0)
