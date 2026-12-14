from numba import njit
from .smith_waterman import sw as python_sw

# Compile the same logic to avoid drift between implementations.
sw = njit(cache=False)(python_sw)
