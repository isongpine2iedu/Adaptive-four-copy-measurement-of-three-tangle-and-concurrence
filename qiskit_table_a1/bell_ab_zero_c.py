"""Table A1 row for |Phi+> on AB tensored with |0> on C."""

from math import sqrt

from adaptive_four_copy import run_state

STATE = (1 / sqrt(2), 0, 0, 0, 0, 0, 1 / sqrt(2), 0)

if __name__ == "__main__":
    run_state("Phi+_AB x |0>_C", STATE, (1 / 4, 1 / 4, 0), 0, (1, 0, 0))
