"""Table A1 row for (|GHZ> + |W>) / sqrt(2)."""

from math import sqrt

from adaptive_four_copy import run_state

STATE = (1 / 2, 1 / sqrt(6), 1 / sqrt(6), 0, 1 / sqrt(6), 0, 0, 1 / 2)

if __name__ == "__main__":
    tau = 1 / 4 + 4 / (3 * sqrt(6))
    k = (29 / 36 - tau) / 2
    run_state("Omega", STATE, (29 / 144,) * 3, tau, (k,) * 3)
