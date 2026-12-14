import argparse
import csv
import subprocess
from datetime import datetime
from pathlib import Path
from time import perf_counter_ns

import config

# 1. Odczytaj argumenty polecenia ./benchmark.
parser = argparse.ArgumentParser()
parser.add_argument("algorithm", choices=["smith_waterman"])
parser.add_argument("file1")
parser.add_argument("file2")
parser.add_argument("match", type=int)
parser.add_argument("mismatch", type=int)
parser.add_argument("gap", type=int)
parser.add_argument("-r", "--repeats", type=int, default=config.REPEATS)
args = parser.parse_args()

if args.repeats < 1:
    parser.error("Podaj co najmniej jedno powtórzenie.")
if args.match <= 0 or args.mismatch > 0 or args.gap >= 0:
    parser.error("Punktacja wymaga match > 0, mismatch <= 0 i gap < 0.")
if not Path(config.NUMBA_PYTHON).is_file():
    raise SystemExit(f"Nie znaleziono {config.NUMBA_PYTHON}. Sprawdź NUMBA_PYTHON w config.py.")

# 2. Przygotuj dane i katalog wyników.
file1 = Path("datasets") / args.file1
file2 = Path("datasets") / args.file2
params = [file1, file2, str(args.match), str(args.mismatch), str(args.gap)]

out = Path("results") / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
out.mkdir(parents=True)
print("Wyniki:", out)

# 3. Skompiluj C raz, przed pomiarami.
binary = out / "smith_waterman"
compile_c = [config.CC, "-O3", "-std=c11", "algorithms/smith_waterman.c", "-o", binary]
subprocess.run(compile_c, check=True)

# 4. Każdy wariant otrzyma te same parametry.
commands = {
    "CPython": ["env", "PYTHON_JIT=0", config.CPYTHON, "-m", "runners.benchmark", "CPython"],
    "CPython-JIT": ["env", "PYTHON_JIT=1", config.CPYTHON, "-m", "runners.benchmark", "CPython-JIT"],
    "PyPy": [config.PYPY, "-m", "runners.benchmark", "PyPy"],
    "Numba": [config.NUMBA_PYTHON, "-m", "runners.benchmark", "Numba"],
    "C": [binary],
}

# 5. Zmierz czas procesów i porównaj wyrównania z pierwszym wynikiem.
reference = None
with open(out / "timings.csv", "w", newline="") as file, open(out / "run.log", "w") as log:
    writer = csv.writer(file)
    writer.writerow(["algorithm", "runtime", "trial", "process_ns", "first_call_ns", "score"])

    for trial in range(1, args.repeats + 1):
        for name, command in commands.items():
            print(trial, name, flush=True)
            cmd = command + params
            print(trial, *cmd, file=log, flush=True)

            start = perf_counter_ns()
            result = subprocess.check_output(cmd, text=True)
            process_ns = perf_counter_ns() - start

            print(result, file=log, end="")
            first_call_ns, score, x, y = result.strip().split(",")
            if reference is None:
                reference = (score, x, y)
            if (score, x, y) != reference:
                raise SystemExit(f"Niezgodny wynik dla {name}")

            writer.writerow([args.algorithm, name, trial, process_ns, first_call_ns, score])

# 6. Przygotuj raport.
subprocess.run([config.RSCRIPT, "--vanilla", "analysis/statistical_analysis.R", out], check=True)
