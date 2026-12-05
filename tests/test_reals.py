from itertools import product
from math import isclose

import pytest

from src.msalg import *

P = Algebra[float](
    float,
    Ray("pos", ""),
    Ray("neg", "-"),
)

VALUES = [-10.0, -3.5, -1.0, 0.0, 0.25, 2.0, 7.5, 10.0]


def encode(value: float) -> Number[float]:
    return P.coerce(value)


def decode(number: Number[float]) -> float:
    if number.sign == 0:
        return 0.0

    if number.sign == 1:
        return number.mag

    if number.sign == 2:
        return -number.mag

    raise ValueError("Invalid ray")


def equivalent(a: float, b: float) -> bool:
    return isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
