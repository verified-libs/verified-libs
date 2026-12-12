"""Run roo_pb's standalone compiler (python3 -m roo_pbc, at its pin) under python3 -I: -I ignores PYTHONPATH, which its
own instructions use, so exactly its compiler directory is added to sys.path and nothing else.
Usage: python3 -I gen/run_roo_pbc.py ROO_PB_DIR ARGS... (the compiler's own arguments)."""
import runpy
import sys

sys.path.insert(0, sys.argv[1] + "/compiler")
sys.argv = ["roo_pbc"] + sys.argv[2:]
runpy.run_module("roo_pbc", run_name="__main__")
