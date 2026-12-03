import math


def round_half_up(value):
    """Round to the nearest whole number, with .5 going UP (0.5 -> 1, 2.5 -> 3).
    Python's built-in round() rounds .5 to the nearest EVEN number
    (0.5 -> 0, 2.5 -> 2), which would be a nasty surprise for game maths."""
    return math.floor(value + 0.5)
