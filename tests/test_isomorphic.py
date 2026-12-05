"""
An algebra with 2 rays over the real numbers is isomorphic to the
real numbers under the usual operations.

The underlying field can also be Fraction, giving an algebra
isomorphic to the rational numbers.
"""

from fractions import Fraction

import pytest

import msalg
from msalg.math import Number


# Creates an algebra with 2 signs over an ordered field (tests for float & Fraction)
@pytest.fixture(params=[float, Fraction])
def algebra(request):
    field = request.param

    return msalg.Algebra(
        field,
        msalg.Ray("pos"),
        msalg.Ray("neg", "-"),
    )


def extract(number: Number):
    if number.sign == 0:
        return 0

    return number.mag if number.sign == 1 else -number.mag


def test_addition_isomorphism(algebra):
    values = [0, 1, -1, 2, -3, 5, -7]

    for a in values:
        for b in values:
            x = algebra.coerce(a)
            y = algebra.coerce(b)
            assert extract(x + y) == a + b


def test_multiplication_isomorphism(algebra):
    values = [0, 1, -1, 2, -3, 5, -7]

    for a in values:
        for b in values:
            x = algebra.coerce(a)
            y = algebra.coerce(b)
            assert extract(x * y) == a * b


def test_addition_identity(algebra):
    values = [0, 1, -1, 5, -10]

    for value in values:
        x = algebra.coerce(value)
        assert extract(x + algebra.zero()) == value


def test_multiplication_identity(algebra):
    values = [0, 1, -1, 5, -10]

    for value in values:
        x = algebra.coerce(value)
        assert extract(x * algebra.one()) == value


def test_additive_inverse(algebra):
    values = [1, -1, 5, -10]

    for value in values:
        x = algebra.coerce(value)
        inverse = algebra.coerce(-value)
        assert extract(x + inverse) == 0


def test_multiplicative_inverse(algebra):
    values = [1, -1, 2, -4, 5]

    for value in values:
        x = algebra.coerce(value)
        inverse = algebra.coerce(1 / value)
        assert extract(x * inverse) == 1


def test_distributivity(algebra):
    values = [0, 1, -1, 2, -3]

    for a in values:
        for b in values:
            for c in values:
                x = algebra.coerce(a)
                y = algebra.coerce(b)
                z = algebra.coerce(c)
                assert extract(x * (y + z)) == a * (b + c)
