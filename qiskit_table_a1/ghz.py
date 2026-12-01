"""Table A1 row for (|000> + |111>) / sqrt(2)."""

from math import sqrt

from adaptive_four_copy import run_state

STATE = (1 / sqrt(2), 0, 0, 0, 0, 0, 0, 1 / sqrt(2))

if __name__ == "__main__":
    run_state("GHZ", STATE, (1 / 4,) * 3, 1, (0,) * 3)
