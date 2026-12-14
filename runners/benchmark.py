import sys
from time import perf_counter_ns

variant, file1, file2, match, mismatch, gap = sys.argv[1:]

if variant == "Numba":
    from algorithms.smith_waterman_nb import sw
else:
    from algorithms.smith_waterman import sw

# Sprawdź, czy CPython działa w wybranym trybie.
if variant == "CPython" and sys._jit.is_enabled():
    sys.exit("JIT powinien być wyłączony.")
if variant == "CPython-JIT" and not sys._jit.is_enabled():
    sys.exit("JIT powinien być włączony.")

# Każdy plik zawiera jedną sekwencję.
with open(file1, "rb") as f:
    a = f.read().strip()

with open(file2, "rb") as f:
    b = f.read().strip()

match = int(match)
mismatch = int(mismatch)
gap = int(gap)

# Mierz tylko pierwsze wywołanie sw.
start = perf_counter_ns()
score, x, y = sw(a, b, match, mismatch, gap)
elapsed = perf_counter_ns() - start

print(elapsed, score, bytes(x).decode(), bytes(y).decode(), sep=",")
