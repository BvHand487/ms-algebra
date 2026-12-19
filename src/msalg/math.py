from collections.abc import Callable, Iterator
from typing import Any, Protocol, SupportsAbs, runtime_checkable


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


# ---------- General purpose functions ----------


def sequence[T](value: T, next: Callable[[T], T], count: int) -> Iterator[T]:
    """Generate a sequence up to `count` members."""
    i = 0
    while i < count:
        yield value
        i += 1
        value = next(value)


def until_fp[T](value: T, next: Callable[[T], T]) -> Iterator[T]:
    """Generate a sequence until a fixed point."""
    while True:
        yield value
        temp = next(value)
        if value == temp:
            return
        value = temp


def until_near[T](
    value: T,
    next: Callable[[T], T],
    distance: Callable[[T, T], OrderedField],
    eps: OrderedField = 0.001,
) -> Iterator[T]:
    """Generate a sequence until consecutive members are approximately equal. (Cauchy)"""
    while True:
        yield value
        temp = next(value)
        if distance(value, temp) <= eps:
            return
        value = temp


def until_limit[T: SupportsAbs](
    value: T,
    next: Callable[[T], T],
    limit: T,
    distance: Callable[[T, T], OrderedField],
    eps: OrderedField = 0.001,
) -> Iterator[T]:
    """Generate a sequence until members are approximately equal to a value. (Limit)"""
    while distance(value, limit) > eps:
        yield value
        value = next(value)


def until_diverge[T: SupportsAbs](
    value: T,
    next: Callable[[T], T],
    distance: Callable[[T, T], OrderedField],
    threshold: OrderedField,
) -> Iterator[T]:
    """Generate a sequence until its distance from the origin exceeds a threshold."""
    while abs(value) <= threshold:
        yield value
        value = next(value)
