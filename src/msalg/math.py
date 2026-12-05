from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Protocol, cast, runtime_checkable


class Field(Protocol):
    def __add__(self, other: Any, /) -> Any: ...
    def __sub__(self, other: Any, /) -> Any: ...
    def __mul__(self, other: Any, /) -> Any: ...
    def __truediv__(self, other: Any, /) -> Any: ...
    def __neg__(self, /) -> Any: ...


class Ordered(Protocol):
    def __lt__(self, other: Any, /) -> bool: ...
    def __le__(self, other: Any, /) -> bool: ...
    def __gt__(self, other: Any, /) -> bool: ...
    def __ge__(self, other: Any, /) -> bool: ...


@runtime_checkable
class OrderedField(Field, Ordered, Protocol):
    pass


class Conversions:
    """
    Methods for converting values between ordered fields, e.g:
        float <-> Fraction
    Can also add own conversion logic.
    """

    _conversions: dict[tuple[type, type], Callable[[object], object]]
    _cache: dict[tuple[type, type], list[Callable[[object], object]]]

    @classmethod
    def init(cls):
        cls._conversions = {}
        cls._cache = {}

    @classmethod
    def find_convert(cls, source: type, target: type) -> list:
        queue = deque([(source, [])])
        visited = {source}

        while queue:
            current, path = queue.popleft()

            if current is target:
                return path

            for (src, dst), converter in cls._conversions.items():
                if src == current and dst not in visited:
                    visited.add(dst)
                    queue.append((dst, path + [converter]))

        raise TypeError(f"No conversion from {source} to {target}.")

    @classmethod
    def mapping(cls, source: type, target: type):
        def decorator(logic: Callable[[object], object]):
            cls._conversions[source, target] = logic
            cls._cache.clear()
            return logic

        return decorator

    @classmethod
    def register(cls, source: type, target: type, logic: Callable):
        cls._conversions[source, target] = logic
        cls._cache.clear()

    @classmethod
    def convert[T](cls, value: object, target: type[T]) -> T:
        source = type(value)
        if source is target:
            return cast(T, value)

        key = (source, target)
        if key not in cls._cache:
            cls._cache[key] = cls.find_convert(source, target)

        for logic in cls._cache[key]:
            value = logic(value)

        return cast(T, value)


Conversions.init()

# Fraction <-> float
Conversions.register(Fraction, float, logic=float)
@Conversions.mapping(float, Fraction)
def estimate(value):
    return Fraction(value).limit_denominator()

# int -> float & int -> Fraction
Conversions.register(int, float, logic=float)
Conversions.register(int, Fraction, logic=Fraction)


@dataclass(frozen=True)
class Ray:
    name: str
    prefix: str = ""

    def __repr__(self) -> str:
        return f"Ray('{self.name}', '{self.prefix}')"


class AlgebraError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class Algebra[T: OrderedField]:
    """
    Multisign algebra class that holds the rays and the type of the underlying ordered field.
    """
    def __init__(self, field: type[T] = float, *rays: Ray):
        if not isinstance(field, OrderedField):
            raise AlgebraError("Cannot use integers.")

        if len(rays) < 2:
            raise AlgebraError("Cannot have an algebra with <2 rays.")

        self.field: type[T] = field
        self._rays: tuple[Ray, ...] = rays

    @classmethod
    def from_count[K: OrderedField](cls: type[Algebra[Any]], field: type[K] = float, count: int = 2) -> Algebra[K]:
        return Algebra[K](field, *(Ray(f"r{i}") for i in range(count)))

    @property
    def rays(self) -> int:
        return len(self._rays)

    def ray_name(self, index: int) -> str:
        return self._rays[index - 1].name

    def ray_prefix(self, index: int) -> str:
        return self._rays[index - 1].prefix

    def num(self, sign: int, value: object) -> Number[T]:
        magnitude = Conversions.convert(value, self.field)
        if magnitude < 0:
            raise AlgebraError("Cannot create a number with <0 magnitude.")

        return Number(self, sign, magnitude)

    def coerce(self, value: object) -> Number[T]:
        if isinstance(value, Number):
            if self != value.algebra:
                raise AlgebraError("Incompatible numbers.")
            return value

        magnitude = Conversions.convert(value, self.field)
        if magnitude > 0:
            return Number(self, 1, magnitude)
        else:
            return Number(self, 2, -magnitude)

    def zero(self) -> Number[T]:
        return Number(self, 0, Conversions.convert(0, self.field))

    def one(self) -> Number[T]:
        return Number(self, 1, Conversions.convert(1, self.field))

    def add_unchecked(self, n1: Number[T], n2: Number[T]) -> Number[T]:
        if n1.sign == n2.sign:
            return Number(self, n1.sign, n1.mag + n2.mag)
        if n1.mag > n2.mag:
            return Number(self, n1.sign, n1.mag - n2.mag)
        if n1.mag < n2.mag:
            return Number(self, n2.sign, n2.mag - n1.mag)

        return self.zero()

    def add(self, o1: object, o2: object) -> Number[T]:
        n1, n2 = self.coerce(o1), self.coerce(o2)
        if self.rejects(n1, n2):
            raise AlgebraError("Incompatible numbers.")
        return self.add_unchecked(n1, n2)

    # Assume compatible
    def mul_unchecked(self, n1: Number[T], n2: Number[T]) -> Number[T]:
        sign = 1 + ((n1.sign + n2.sign - 2) % self.rays)
        return Number(self, sign, n1.mag * n2.mag)

    def mul(self, o1: object, o2: object) -> Number[T]:
        n1, n2 = self.coerce(o1), self.coerce(o2)
        if self.rejects(n1, n2):
            raise AlgebraError("Incompatible numbers.")
        return self.mul_unchecked(n1, n2)

    def __eq__(self, other: object, /) -> bool:
        if not isinstance(other, Algebra):
            return NotImplemented
        return self.rays == other.rays and self.field == other.field

    @staticmethod
    def equal(n1: Number[T], n2: Number[T]) -> bool:
        return n1.algebra == n2.algebra and n1.mag == n2.mag and n1.sign == n2.sign

    def accepts(self, *nums: Number[T]) -> bool:
        return all(self == n.algebra for n in nums)

    def rejects(self, *nums: Number[T]) -> bool:
        return any(self != n.algebra for n in nums)

    def __repr__(self) -> str:
        return f"Algebra({', '.join(repr(r) for r in self._rays)})"


class Number[T: OrderedField]:
    __slots__ = ("algebra", "mag", "sign")

    def __init__(self, algebra: Algebra[T], sign: int = 0, magnitude: T = 0):
        if sign < 0 or sign > algebra.rays:
            raise AlgebraError("Sign doesn't exist in the algebra.")

        should_zero = sign == 0 or magnitude == 0

        self.sign: int = 0          if should_zero else sign
        self.mag: T    = cast(T, 0) if should_zero else magnitude
        self.algebra: Algebra[T] = algebra

    def inverses(self) -> Iterator[Number[T]]:
        if self.sign == 0:
            yield self.algebra.zero()
            return

        for i in range(1, self.algebra.rays + 1):
            if i != self.sign:
                yield Number(self.algebra, i, self.mag)

    def reciprocal(self) -> Number[T]:
        if self.sign == 0:
            raise ZeroDivisionError

        sign = 1 + ((1 - self.sign) % self.algebra.rays)
        return Number(self.algebra, sign, Conversions.convert(1, self.algebra.field) / self.mag)

    def __add__(self, other: object, /) -> Number[T]:
        return self.algebra.add_unchecked(self, self.algebra.coerce(other))

    def __radd__(self, other: object, /) -> Number[T]:
        return self.algebra.add_unchecked(self.algebra.coerce(other), self)

    def __mul__(self, other: object, /) -> Number[T]:
        return self.algebra.mul_unchecked(self, self.algebra.coerce(other))

    def __rmul__(self, other: object, /) -> Number[T]:
        return self.algebra.mul_unchecked(self.algebra.coerce(other), self)

    def __eq__(self, other: object, /) -> bool:
        try:
            return self.algebra.equal(self, self.algebra.coerce(other))
        except (TypeError, ValueError):
            return NotImplemented


    def __repr__(self) -> str:
        return f"Number({self.sign}, {self.mag})"

    def __str__(self) -> str:
        prefix = self.algebra.ray_prefix(self.sign) if self.sign != 0 else ""
        return f"{prefix}{self.mag:g}"

    def __format__(self, spec: str) -> str:
        return format(str(self), spec)
