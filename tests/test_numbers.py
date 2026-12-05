import pytest

import msalg
from msalg.math import AlgebraError


@pytest.fixture
def algebra():
    return msalg.Algebra(
        float,
        msalg.Ray("pos", ""),
        msalg.Ray("neg", "-"),
        msalg.Ray("plec", "|"),
    )


def test_number_creation(algebra):
    number = algebra.num(1, 5)
    assert number.sign == 1
    assert number.mag == 5
    assert number.algebra == algebra


def test_number_zero_canonicalization(algebra):
    a = algebra.num(1, 0)
    b = algebra.num(2, 0)
    c = algebra.num(0, 10)
    for number in (a, b, c):
        assert number.sign == 0
        assert number.mag == 0


def test_number_invalid_sign(algebra):
    with pytest.raises(AlgebraError):
        algebra.num(-1, 5)
    with pytest.raises(AlgebraError):
        algebra.num(algebra.rays + 1, 5)


def test_number_addition_same_ray(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(1, 3)
    result = a + b
    assert result.sign == 1
    assert result.mag == 8


def test_number_addition_different_rays(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(2, 3)
    result = a + b
    assert result.sign == 1
    assert result.mag == 2


def test_number_addition_equal_magnitudes(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(2, 5)
    result = a + b
    assert result.sign == 0
    assert result.mag == 0


def test_number_addition_commutativity(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(3, 3)
    assert a + b == b + a


def test_number_addition_identity(algebra):
    a = algebra.num(2, 5)
    assert a + algebra.zero() == a
    assert algebra.zero() + a == a


def test_number_addition_non_associativity(algebra):
    a = algebra.num(1, 1)
    b = algebra.num(2, 1)
    c = algebra.num(3, 1)
    left = (a + b) + c
    right = a + (b + c)
    assert left != right


def test_number_addition_associativity_two_rays(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(2, 3)
    c = algebra.num(1, 2)
    assert (a + b) + c == a + (b + c)


def test_number_inverses(algebra):
    a = algebra.num(1, 5)
    inverses = list(a.inverses())
    assert len(inverses) == algebra.rays - 1
    for inverse in inverses:
        assert inverse.sign != a.sign
        assert inverse.mag == a.mag
        assert a + inverse == algebra.zero()


def test_zero_inverses(algebra):
    inverses = list(algebra.zero().inverses())
    assert len(inverses) == 1
    assert inverses[0] == algebra.zero()


def test_number_multiplication(algebra):
    a = algebra.num(2, 5)
    b = algebra.num(3, 3)
    result = a * b
    assert result.sign == 1
    assert result.mag == 15


def test_number_multiplication_commutativity(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(3, 3)
    assert a * b == b * a


def test_number_multiplication_associativity(algebra):
    a = algebra.num(1, 2)
    b = algebra.num(2, 3)
    c = algebra.num(3, 4)
    assert (a * b) * c == a * (b * c)


def test_number_multiplication_identity(algebra):
    a = algebra.num(3, 5)
    assert a * algebra.one() == a
    assert algebra.one() * a == a


def test_number_multiplication_zero(algebra):
    a = algebra.num(2, 5)
    assert a * algebra.zero() == algebra.zero()
    assert algebra.zero() * a == algebra.zero()


def test_number_multiplicative_inverse(algebra):
    a = algebra.num(2, 4)
    inverse = a.reciprocal()
    assert a * inverse == algebra.one()


def test_number_distributivity(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(2, 3)
    c = algebra.num(3, 2)
    assert a * (b + c) == (a * b) + (a * c)


def test_number_reverse_addition(algebra):
    a = algebra.num(1, 5)
    assert 3.0 + a == a + 3.0


def test_number_reverse_multiplication(algebra):
    a = algebra.num(2, 5)
    assert 3.0 * a == a * 3.0


def test_number_string_representation(algebra):
    assert str(algebra.num(1, 5)) == "5"
    assert str(algebra.num(2, 5)) == "-5"
    assert str(algebra.num(3, 5)) == "|5"
    assert str(algebra.zero()) == "0"


def test_number_equality(algebra):
    a = algebra.num(1, 5)
    b = algebra.num(1, 5)
    c = algebra.num(2, 5)
    assert a == b
    assert a != c


def test_number_equality_with_scalar(algebra):
    a = algebra.num(1, 5)
    assert a == 5.0
    assert algebra.num(2, 5) == -5.0


def test_number_incompatible_addition(algebra):
    Q = msalg.Algebra.from_count(float, 2)
    a = algebra.num(1, 5)
    b = Q.num(1, 3)
    with pytest.raises(AlgebraError):
        _ = a + b


def test_number_incompatible_multiplication(algebra):
    Q = msalg.Algebra.from_count(float, 2)
    a = algebra.num(1, 5)
    b = Q.num(1, 3)
    with pytest.raises(AlgebraError):
        _ = a * b
