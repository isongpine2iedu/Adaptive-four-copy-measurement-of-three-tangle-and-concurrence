"""Table A1 row for (|001> + |010> + |100>) / sqrt(3)."""

from math import sqrt

from adaptive_four_copy import run_state

STATE = (0, 1 / sqrt(3), 1 / sqrt(3), 0, 1 / sqrt(3), 0, 0, 0)

if __name__ == "__main__":
    run_state("W", STATE, (2 / 9,) * 3, 0, (4 / 9,) * 3)
