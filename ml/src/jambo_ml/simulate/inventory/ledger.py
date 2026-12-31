"""One store's stock, kept as two separate counts for every variant.

physical is what is really on the shelf. recorded is what the store's stock system says.
They start equal, but for a store that was wrong before its first day (opening_record). A delivery
raises both, a sale lowers both, and an item that comes back and can be sold again raises both.
Leftovers that are cleared out leave both at 0. Seven things set them apart:

- An adjustment (a recount, or a typing mistake) changes only the record, because writing a
  number down never creates or removes a pair of shoes.
- A loss (theft, or damage nobody wrote down) changes only the shelf.
- A delivery booked in wrong raises the shelf by what came and the record by what was typed.
- A sale that is keyed in late lowers the shelf at once and the record only then. If someone
  counts in between, the record goes down twice, and the next count puts that right.
- A sale that is rung up as another size or colour lowers the shelf of the one and the record of
  the other. If the item comes back, each goes up again where it went down.
- A pair that is put back into the box of another size lowers the shelf of the one and raises that
  of the other. The record of neither moves.
- A delivery that is booked in at the door and unpacked later raises the record first and the shelf
  then.
"""

from collections.abc import Mapping
from types import MappingProxyType


class Inventory:
    def __init__(
        self, opening_units: Mapping[str, int], opening_record: Mapping[str, int] | None = None
    ) -> None:
        """opening_record is what the stock system says at first, when that is not what is there."""
        negative = sorted(variant for variant, units in opening_units.items() if units < 0)
        if negative:
            raise ValueError(f"Opening units cannot be negative: {negative}")
        self._physical = dict(opening_units)
        self._recorded = dict(opening_units if opening_record is None else opening_record)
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

    @property
    def shelf(self) -> Mapping[str, int]:
        """The units really there, to look at only. Never hand this to the owner's side."""
        return MappingProxyType(self._physical)

    def receive(
        self, event_id: str, variant_id: str, units: int, recorded_units: int | None = None
    ) -> None:
        """Put delivered units on the shelf and on the record.

        recorded_units is what was typed into the stock system, when that is not what came.
        """
        typed = units if recorded_units is None else recorded_units
        self._known(variant_id)
        for count in (units, typed):
            if count < 0:
                raise ValueError(f"The delivery {event_id!r} cannot bring {count} units")
        self._apply_once(event_id)
        self._physical[variant_id] += units
        self._recorded[variant_id] += typed

    def book_in(self, event_id: str, variant_id: str, units: int) -> None:
        """Put units on the record that are in the building and not on the shelf yet."""
        self._known(variant_id)
        if units < 0:
            raise ValueError(f"The delivery {event_id!r} cannot bring {units} units")
        self._apply_once(event_id)
        self._recorded[variant_id] += units

    def sell(self, event_id: str, variant_id: str, *, on_record: bool = True) -> None:
        """Take one unit off the shelf and off the record.

        With on_record=False the record stays as it is until enter_sale.
        """
        if self.physical(variant_id) < 1:
            raise ValueError(f"Cannot sell {variant_id}: there are none on the shelf")
        self._apply_once(event_id)
        self._physical[variant_id] -= 1
        if on_record:
            self._recorded[variant_id] -= 1

    def enter_sale(self, event_id: str, variant_id: str) -> None:
        """Take a unit that was sold earlier off the record. It left the shelf back then."""
        self._known(variant_id)
        self._apply_once(event_id)
        self._recorded[variant_id] -= 1

    def take_back(self, event_id: str, variant_id: str, *, recorded_as: str | None = None) -> None:
        """Put one returned unit back on the shelf and on the record, to be sold again.

        recorded_as is the variant that its sale was rung up as, when that was another one.
        """
        on_record = self._known(variant_id if recorded_as is None else recorded_as)
        self._known(variant_id)
        self._apply_once(event_id)
        self._physical[variant_id] += 1
        self._recorded[on_record] += 1

    def lose(self, event_id: str, variant_id: str, units: int) -> None:
        """Take units off the shelf that nobody knows are gone. The record does not move."""
        there = self.physical(variant_id)
        if units < 1:
            raise ValueError(f"The loss {event_id!r} cannot be of {units} units")
        if units > there:
            raise ValueError(f"Cannot lose {units} of {variant_id}: there are only {there}")
        self._apply_once(event_id)
        self._physical[variant_id] -= units

    def mix_up(self, event_id: str, variant_id: str, box: str) -> None:
        """Put one unit into the box of another variant. By the boxes that is what it is now."""
        if self.physical(variant_id) < 1:
            raise ValueError(f"Cannot mix up {variant_id}: there are none on the shelf")
        self._known(box)
        self._apply_once(event_id)
        self._physical[variant_id] -= 1
        self._physical[box] += 1

    def clear_out(self, event_id: str, variant_id: str) -> tuple[int, int]:
        """Take away all there is, and set the record to 0. Returns what left, and what it said."""
        units, said = self.physical(variant_id), self.recorded(variant_id)
        self._apply_once(event_id)
        self._physical[variant_id] = self._recorded[variant_id] = 0
        return units, said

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
