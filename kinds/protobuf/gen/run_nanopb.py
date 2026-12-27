"""Run nanopb's generator (nanopb_generator.py at its pin) under python3 -I: -I leaves the script's own directory off
sys.path, and the generator imports its proto package from there, so exactly that directory is added and nothing else.
Usage: python3 -I gen/run_nanopb.py NANOPB_DIR ARGS... (the generator's own arguments)."""
import runpy
import sys

gen = sys.argv[1] + "/generator"
sys.path.insert(0, gen)
sys.argv = [gen + "/nanopb_generator.py"] + sys.argv[2:]
runpy.run_path(gen + "/nanopb_generator.py", run_name="__main__")
