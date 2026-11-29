"""Regenerate every exercise stub, solution and test:  python tools/make_exercises.py"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for f in ["ex_w01_04.py", "ex_w05_08.py", "ex_w09_12.py", "ex_fill.py"]:
    runpy.run_path(str(HERE / f), run_name="__main__")
