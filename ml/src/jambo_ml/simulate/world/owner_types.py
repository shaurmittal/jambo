"""A careful or careless owner as a type, so that an owner's habits come in bundles.

Off by default. Every habit of an owner is drawn with dice of its own (habits.py, late_orders.py
and the others), and so far no habit knew of another: an owner who counts often was no more
careful with orders. Here each owner draws one hidden number, how careful they are, and the draws
that are their own lean with it. A habit keeps its range and its spread over the stores. Only
which habits go together changes. See ml/docs/world/OWNER-TYPES.md.

The number is hidden truth. It is never written to an observed table and never a feature.

STRENGTH is OUR ASSUMPTION. It was not measured in a store or taken from a dataset.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite, nextafter, sqrt
from random import Random
from statistics import NormalDist
from typing import Final

# How much of a leaning draw comes from the owner's type. The rest is the habit's own dice. Two
# habits that lean go together with a correlation of about STRENGTH squared.
STRENGTH: Final = 0.5

_NORMAL: Final = NormalDist()
_OWN: Final = sqrt(1 - STRENGTH**2)
_BELOW_ONE: Final = nextafter(1.0, 0.0)
_ABOVE_NOTHING: Final = nextafter(0.0, 1.0)


@dataclass(frozen=True, slots=True)
class OwnerType:
    """What kind of owner this is. Hidden, like every habit."""

    # 0 is the average owner. Two in three owners are between -1 and 1.
    careful: float

    def __post_init__(self) -> None:
        if type(self.careful) is not float or not isfinite(self.careful):
            raise ValueError(f"impossible owner type: {self!r}")


def owner_type(seed: int, store_id: str) -> OwnerType:
    """One owner's draw, the same for the whole run, with dice that no habit uses."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return OwnerType(Random(f"owner-types-v1/{seed}/{store_id}/careful").gauss(0.0, 1.0))


class _Leaning(Random):
    """A habit's own stream, with every draw pulled towards one end by the owner's type.

    A number between 0 and 1 is as likely anywhere as before: it is the habit's own number and
    the owner's type added up as two bell curves and turned back. So whatever is drawn from it
    keeps its spread over the stores. A whole number or a pick starts from the one the habit's own
    stream gives, so that a store stays close to what it drew before, and a higher number is a
    higher value or a later item. Only the draws the habit files use are made to lean.
    """

    pull: float = 0.0

    def __init__(self, key: str) -> None:
        super().__init__(key)
        self._own = Random(key)

    def _pulled(self, own: float) -> float:
        own = min(max(own, _ABOVE_NOTHING), _BELOW_ONE)
        return min(_NORMAL.cdf(self.pull + _OWN * _NORMAL.inv_cdf(own)), _BELOW_ONE)

    def random(self) -> float:
        return self._pulled(self._own.random())

    def _index(self, values: int) -> int:
        # The habit's own pick, spread evenly over its step of the way from 0 to 1, then pulled.
        own = (self._own.randrange(values) + self._own.random()) / values
        return min(int(self._pulled(own) * values), values - 1)

    def randrange(self, start: int, stop: int | None = None, step: int = 1) -> int:
        numbers = range(start) if stop is None else range(start, stop, step)
        if not numbers:
            raise ValueError("empty range")
        return numbers[self._index(len(numbers))]

    def randint(self, a: int, b: int) -> int:
        return self.randrange(a, b + 1)

    def choice[T](self, seq: Sequence[T]) -> T:
        if not len(seq):
            raise IndexError("cannot choose from an empty sequence")
        return seq[self._index(len(seq))]


def stream(key: str, owner: OwnerType | None, lean: int) -> Random:
    """The random stream of one habit of one store.

    lean says where a careful owner's draw goes: 1 towards the high end of whatever is drawn, -1
    towards the low end, 0 nowhere. Without an owner, or without a lean, it is Random(key) and
    nothing else, which is every stream there was before this file.
    """
    if type(lean) is not int or lean not in (-1, 0, 1):
        raise ValueError(f"a lean is 1, -1 or 0, not {lean!r}")
    if owner is None or lean == 0:
        return Random(key)
    leaning = _Leaning(key)
    leaning.pull = lean * STRENGTH * owner.careful
    return leaning
