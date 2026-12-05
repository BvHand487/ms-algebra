from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from typing import Protocol, Self, cast


class Field(Protocol):
    def __add__(self, other: Self, /) -> Self: ...
    def __sub__(self, other: Self, /) -> Self: ...
    def __mul__(self, other: Self, /) -> Self: ...
    def __neg__(self, /) -> Self: ...


class Divisible(Protocol):
    def __truediv__(self, other: Self, /) -> Self: ...


class Ordered(Protocol):
    def __lt__(self, other: Self, /) -> bool: ...
    def __le__(self, other: Self, /) -> bool: ...
    def __gt__(self, other: Self, /) -> bool: ...
    def __ge__(self, other: Self, /) -> bool: ...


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
    def register(cls, source: type, target: type):
        def decorator(logic: Callable[[object], object]):
            cls._conversions[source, target] = logic
            cls._cache.clear()
            return logic

        return decorator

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


@Conversions.register(float, Fraction)
def float_to_fraction(value):
    return Fraction(str(value))


@Conversions.register(Fraction, float)
def fraction_to_float(value):
    return float(value)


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


class Algebra[T: OrderedField = float]:
    """
    Multisign algebra class that holds the rays and the type of the underlying ordered field.
    """
    def __init__(self, field: type[T] = float, *rays: Ray):
        assert len(rays) >= 2
        self.field = field
        self._rays = rays

    @property
    def rays(self) -> int:
        return len(self._rays)

    def ray_name(self, index: int) -> str:
        return self._rays[index - 1].name

    def ray_prefix(self, index: int) -> str:
        return self._rays[index - 1].prefix

    @classmethod
    def from_count(cls, field: type[T] = float, count: int = 2) -> Algebra[T]:
        return cls(field, *(Ray(f"r{i}") for i in range(count)))

    def coerce(self, value: object) -> Number[T]:
        if isinstance(value, Number):
            return value

        magnitude = Conversions.convert(value, self.field)
        if magnitude > 0:
            return Number(self, 1, magnitude)
        else:
            return Number(self, 2, -magnitude)

    def num(self, sign: int, magnitude: T) -> Number[T]:
        return Number(self, sign, magnitude)

    def zero(self) -> Number[T]:
        return Number(self, 0, cast(T, 0))

    def one(self) -> Number[T]:
        return Number(self, 1, cast(T, 1))

    def _add(self, n1: Number[T], n2: Number[T]) -> Number[T]:
        if self.rejects(n1, n2):
            raise AlgebraError("Incompatible algebras.")

        if n1.sign == n2.sign:
            return Number(self, n1.sign, n1.mag + n2.mag)
        if n1.mag > n2.mag:
            return Number(self, n1.sign, n1.mag - n2.mag)
        if n1.mag < n2.mag:
            return Number(self, n2.sign, n2.mag - n1.mag)

        return self.zero()

    def add(self, n1: object, n2: object) -> Number[T]:
        return self._add(self.coerce(n1), self.coerce(n2))

    def _mul(self, n1: Number[T], n2: Number[T]) -> Number[T]:
        if self.rejects(n1, n2):
            raise AlgebraError("Incompatible algebras.")

        return Number(
            n1.algebra, 1 + ((n1.sign + n2.sign - 2) % n1.algebra.rays), n1.mag * n2.mag
        )

    def mul(self, n1: object, n2: object) -> Number[T]:
        return self._mul(self.coerce(n1), self.coerce(n2))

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


class Number[T: OrderedField = float]:
    __slots__ = ("algebra", "mag", "sign")

    def __init__(self, algebra: Algebra[T], sign: int = 0, magnitude: T = 0):
        assert sign <= algebra.rays

        (self.sign, self.mag) = (
            (0, cast(T, 0))
            if (sign == 0 or magnitude == 0)
            else (sign, cast(T, magnitude))
        )

        self.algebra = algebra

    def inverses(self) -> Iterator[Number[T]]:
        if self.sign == 0:
            yield self.algebra.zero()
            return

        for i in range(1, self.algebra.rays + 1):
            if i != self.sign:
                yield self.algebra.num(i, self.mag)

    # def reciprocal(self) -> Number[T]:
    #     return self.algebra.num(i, self.mag)

    def __add__(self, other: object, /) -> Number[T]:
        return self.algebra._add(self, self.algebra.coerce(other))

    def __radd__(self, other: object, /) -> Number[T]:
        return self.algebra._add(self.algebra.coerce(other), self)

    def __mul__(self, other: object, /) -> Number[T]:
        return self.algebra._mul(self, self.algebra.coerce(other))

    def __rmul__(self, other: object, /) -> Number[T]:
        return self.algebra._mul(self.algebra.coerce(other), self)

    def __eq__(self, other: object, /) -> bool:
        return self.algebra.equal(self, self.algebra.coerce(other))

    def __repr__(self) -> str:
        return f"Number({self.sign}, {self.mag})"

    def __str__(self) -> str:
        prefix = self.algebra.ray_prefix(self.sign) if self.sign != 0 else ""
        return f"{prefix}{self.mag:g}"

    def __format__(self, spec: str) -> str:
        return format(str(self), spec)
