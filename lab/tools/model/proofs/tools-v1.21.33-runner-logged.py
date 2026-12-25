"""the stand-in runner with every call logged (VL_CALLS): "no board call" is counted, not assumed"""
import os, sys
with open(os.environ["VL_CALLS"], "a") as fh:
    fh.write(" ".join(sys.argv[1:]) + "\n")
os.execv(sys.executable, [sys.executable, "-I", os.path.join(os.getcwd(), "run-standin.py")] + sys.argv[1:])
