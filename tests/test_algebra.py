from fractions import Fraction

import pytest

import msalg
from msalg.math import AlgebraError


@pytest.fixture
def algebra():
    return msalg.Algebra(
        float,
        msalg.Ray("pos"),
        msalg.Ray("neg", "-"),
        msalg.Ray("plec", "|"),
    )


def test_algebra_creation():
    P = msalg.Algebra(
        float,
        msalg.Ray("pos", ""),
        msalg.Ray("neg", "-"),
    )

    assert P.rays == 2
    assert P.field is float


def test_algebra_with_multiple_rays():
    for count in range(2, 10):
        P = msalg.Algebra.from_count(float, count)
        assert P.rays == count


def test_algebra_requires_at_least_two_rays():
    with pytest.raises(AlgebraError):
        msalg.Algebra(float, msalg.Ray("single"))


def test_algebra_zero():
    P = msalg.Algebra.from_count(float)
    zero = P.zero()
    assert zero.sign == 0
    assert zero.mag == 0


def test_algebra_one():
    P = msalg.Algebra.from_count(float)
    one = P.one()
    assert one.sign == 1
    assert one.mag == 1


def test_algebra_num(algebra):
    number = algebra.num(2, 5.0)
    assert number.sign == 2
    assert number.mag == 5.0
    assert number.algebra == algebra


def test_algebra_equality():
    P = msalg.Algebra.from_count(float, 3)
    Q = msalg.Algebra.from_count(float, 3)
    R = msalg.Algebra.from_count(float, 4)
    S = msalg.Algebra.from_count(Fraction, 3)
    assert P == Q
    assert P != R
    assert P != S


def test_algebra_equality_ignores_ray_names():
    P = msalg.Algebra(
        float,
        msalg.Ray("pos"),
        msalg.Ray("neg", "-"),
    )
    Q = msalg.Algebra(
        float,
        msalg.Ray("first", "+"),
        msalg.Ray("second", "|"),
    )
    assert P == Q


def test_algebras_with_different_ray_counts_cannot_add():
    P = msalg.Algebra.from_count(float, 2)
    Q = msalg.Algebra.from_count(float, 3)
    with pytest.raises(AlgebraError):
        P.add(P.one(), Q.one())


def test_algebras_with_different_fields_cannot_add():
    P = msalg.Algebra.from_count(float, 2)
    Q = msalg.Algebra.from_count(Fraction, 2)
    with pytest.raises(AlgebraError):
        P.add(P.one(), Q.one())


def test_algebras_with_different_ray_counts_cannot_multiply():
    P = msalg.Algebra.from_count(float, 2)
    Q = msalg.Algebra.from_count(float, 3)
    with pytest.raises(AlgebraError):
        P.mul(P.one(), Q.one())


def test_algebras_with_different_fields_cannot_multiply():
    P = msalg.Algebra.from_count(float, 2)
    Q = msalg.Algebra.from_count(Fraction, 2)
    with pytest.raises(AlgebraError):
        P.mul(P.one(), Q.one())


def test_compatible_algebras_can_add():
    P = msalg.Algebra.from_count(float, 3)
    Q = msalg.Algebra.from_count(float, 3)
    a = P.num(1, 5)
    b = Q.num(2, 3)
    result = P.add(a, b)
    assert result.sign == 1
    assert result.mag == 2


def test_compatible_algebras_can_multiply():
    P = msalg.Algebra.from_count(float, 3)
    Q = msalg.Algebra.from_count(float, 3)
    a = P.num(1, 5)
    b = Q.num(2, 3)
    result = P.mul(a, b)
    assert result.sign == 2
    assert result.mag == 15


def test_coerce_positive_number(algebra):
    number = algebra.coerce(5.0)
    assert number.sign == 1
    assert number.mag == 5.0


def test_coerce_negative_number(algebra):
    number = algebra.coerce(-5.0)
    assert number.sign == 2
    assert number.mag == 5.0


def test_coerce_zero(algebra):
    number = algebra.coerce(0.0)
    assert number.sign == 0
    assert number.mag == 0
