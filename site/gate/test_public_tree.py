#!/usr/bin/env python3
"""The cases of site/gate/public_tree.py and site/gate/repo_links.py (the release gate's public-tree and repo-links
steps). Usage: site/gate/test_public_tree.py   exit 1 if a case is not as expected"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
bad = 0


def write(root, files):
    for p, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(root, p)) or root, exist_ok=True)
        open(os.path.join(root, p), "w").write(text)


def case(label, want, prev, rel, rows, script="public_tree.py", rows2=None):
    global bad
    with tempfile.TemporaryDirectory() as w:
        a, b, l = os.path.join(w, "prev"), os.path.join(w, "tree"), os.path.join(w, "list.tsv")
        os.makedirs(a), os.makedirs(b)
        write(a, prev), write(b, rel)
        open(l, "w").write("# path\tkind\treason\n" + "".join("\t".join(r) + "\n" for r in rows))
        args = [a, b, l] if script == "public_tree.py" else [b]
        if rows2 is not None:
            l2 = os.path.join(w, "held.tsv")
            open(l2, "w").write("".join("\t".join(r) + "\n" for r in rows2))
            args.append(l2)
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, script)] + args, capture_output=True, text=True)
        got = 1 if r.returncode else 0
        print(f"{'ok  ' if got == want else 'FAIL'} {label} (exit {r.returncode})")
        if got != want:
            print("     " + (r.stdout + r.stderr).strip().replace("\n", "\n     "))
            bad += 1


base = {"README.md": "x\n", "reports/r.md": "[a](../tools/a.py)\n", "tools/a.py": "a\n"}
case("the same tree, an empty list", 0, base, base, [])
case("a path dropped and not listed", 1, base, {k: v for k, v in base.items() if k != "tools/a.py"}, [])
case("a path dropped and listed", 0, base, {k: v for k, v in base.items() if k != "tools/a.py"},
     [("tools/a.py", "dropped", "a reason")])
case("a path changed and listed", 0, base, {**base, "README.md": "y\n"}, [("README.md", "changed", "a reason")])
case("a path changed but listed dropped", 1, base, {**base, "README.md": "y\n"}, [("README.md", "dropped", "a reason")])
case("a row for a path that is the same", 1, base, base, [("README.md", "changed", "a reason")])
case("a row for a path not in the previous tree", 1, base, base, [("nothing.md", "dropped", "a reason")])
case("a row twice", 1, base, {**base, "README.md": "y\n"},
     [("README.md", "changed", "a reason"), ("README.md", "changed", "again")])
case("a row without a reason", 1, base, {**base, "README.md": "y\n"}, [("README.md", "changed", " ")])
two = {k: v for k, v in base.items() if k != "tools/a.py"}
case("two lists: a row in each", 0, base, {**two, "README.md": "y\n"}, [("README.md", "changed", "a reason")],
     rows2=[("tools/a.py", "dropped", "a held library's path")])
case("two lists: the same path in both", 1, base, two, [("tools/a.py", "dropped", "a reason")],
     rows2=[("tools/a.py", "dropped", "again")])
case("two lists: a path in neither", 1, base, {**two, "README.md": "y\n"}, [("README.md", "changed", "a reason")], rows2=[])
case("a new path only in the release", 0, base, {**base, "RELEASE": "site 1234567\n"}, [])
case("bytecode caches are not paths", 0, base, {**base, "site/__pycache__/x.pyc": "c"}, [])
L = "repo_links.py"
MAIN = "https://github.com/verified-libs/" + "verified-libs/blob/main/"   # split, so this file names no path
case("links: every target there", 0, {}, base, [], L)
case("links: a report's link to a missing file", 1, {}, {k: v for k, v in base.items() if k != "tools/a.py"}, [], L)
case("links: a README's link to a missing file", 1, {}, {**base, "kinds/README.md": "[b](b.py)\n"}, [], L)
case("links: a page's link to the public main's missing file", 1, {},
     {**base, "site/content/compare.html": '<a href="' + MAIN + 'tools/b.py">b</a>'},
     [], L)
case("links: a page's link to the public main's file", 0, {},
     {**base, "site/content/compare.html": '<a href="' + MAIN + 'tools/a.py">a</a>'},
     [], L)
case("links: a pinned commit's file is not the release's", 0, {},
     {**base, "reports/p.md": "[p](https://github.com/verified-libs/" + "verified-libs/tree/fc7e8ad/gone.py)\n"}, [], L)
case("links: a site page and a served file by their names", 0, {},
     {**base, "site/content/index.md": "[c](compare.html) [d](data/libs.json) [f](findings.html)\n",
      "site/content/compare.html": "<p>c</p>"}, [], L)
case("links: a record a page's data names, missing", 1, {},
     {**base, "site/data/crc.json": '{"rows": [{"record": "records/crc/x.txt"}]}'}, [], L)
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
