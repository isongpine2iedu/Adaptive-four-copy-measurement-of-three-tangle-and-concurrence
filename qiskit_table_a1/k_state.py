"""Table A1 row for (|000> + |011> + |101> + |110>) / 2."""

from adaptive_four_copy import run_state

STATE = (1 / 2, 0, 0, 1 / 2, 0, 1 / 2, 1 / 2, 0)

if __name__ == "__main__":
    run_state("K", STATE, (1 / 4,) * 3, 1, (0,) * 3)
