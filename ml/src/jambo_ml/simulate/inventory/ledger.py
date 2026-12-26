"""One store's stock, kept as two separate counts for every variant.

physical is what is really on the shelf. recorded is what the store's stock system says.
They start equal. A delivery raises both and a sale lowers both. An adjustment (a recount, or a
typing mistake) changes only the record, because writing a number down never creates or removes
a pair of shoes.
"""

from collections.abc import Mapping
from types import MappingProxyType


class Inventory:
    def __init__(self, opening_units: Mapping[str, int]) -> None:
        negative = sorted(variant for variant, units in opening_units.items() if units < 0)
        if negative:
            raise ValueError(f"Opening units cannot be negative: {negative}")
        self._physical = dict(opening_units)
        self._recorded = dict(opening_units)
        self._applied: set[str] = set()

    @property
    def variants(self) -> tuple[str, ...]:
        """Every variant the store offers, in a steady order."""
        return tuple(sorted(self._physical))

    def physical(self, variant_id: str) -> int:
        return self._physical[self._known(variant_id)]

    def recorded(self, variant_id: str) -> int:
        return self._recorded[self._known(variant_id)]

    @property
    def record(self) -> Mapping[str, int]:
        """The recorded units by themselves, to look at only. It always shows the latest numbers.

        This is what the owner's side is given: there is no way from here to the shelf.
        """
        return MappingProxyType(self._recorded)

    def receive(self, event_id: str, variant_id: str, units: int) -> None:
        """Put delivered units on the shelf and on the record."""
        self._known(variant_id)
        if units < 0:
            raise ValueError(f"The delivery {event_id!r} cannot bring {units} units")
        self._apply_once(event_id)
        self._physical[variant_id] += units
        self._recorded[variant_id] += units

    def sell(self, event_id: str, variant_id: str) -> None:
        """Take one unit off the shelf and off the record."""
        if self.physical(variant_id) < 1:
            raise ValueError(f"Cannot sell {variant_id}: there are none on the shelf")
        self._apply_once(event_id)
        self._physical[variant_id] -= 1
        self._recorded[variant_id] -= 1

    def adjust_record(self, event_id: str, variant_id: str, delta_units: int) -> None:
        """Change the recorded units only. The record may go below zero, as in a real system."""
        self._known(variant_id)
        self._apply_once(event_id)
        self._recorded[variant_id] += delta_units

    def _known(self, variant_id: str) -> str:
        if variant_id not in self._physical:
            raise KeyError(f"The store does not carry {variant_id}")
        return variant_id

    def _apply_once(self, event_id: str) -> None:
        if event_id in self._applied:
            raise ValueError(f"The event {event_id!r} was already applied to the stock")
        self._applied.add(event_id)
