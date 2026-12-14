import os

# Stała ścieżka do interpretera w środowisku Numby.
NUMBA_PYTHON = "/home/yasha/eng/code/.venv-numba/bin/python"

# Pozostałe programy można wskazać przez zmienne środowiskowe.
CPYTHON = os.getenv("CPYTHON", "python3.15")
PYPY = os.getenv("PYPY", "pypy3")
CC = os.getenv("CC", "gcc")
RSCRIPT = os.getenv("RSCRIPT", "Rscript")

REPEATS = 5
