"""A second place to buy the same shoe, for some shoes, and owners who look there or never do.

Off by default. Without it every shoe comes from one seller, its brand. When the brand has none of
a size, the shop goes without until the brand has it again, and nobody ever finds it cheaper.

With it some brands also sell through a wholesaler, and the wholesaler has some of their shoes. Its
price is its own: now and then below the brand's and more often above. It sends what it has within
days, gives no credit and takes nothing back.

Two things bring an owner there, and both are a founder's answer (Shaurya, 2 January 2027): the same
shoe is cheaper, or the brand has said that it has none while the shoe sells. How often there is a
second seller, for which brands and at what price was not answered. Every number is OUR ASSUMPTION.
None was measured in a store or taken from a dataset. docs/world/TWO-SELLERS.md says why each is
what it is.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final

from .spells import spell

SELLS_THROUGH_OTHERS: Final = 0.35  # of the brands
OF_ITS_SHOES: Final = (0.2, 0.8)  # a wholesaler has this part, by brand
PRICE: Final = (0.85, 1.3, 1.08)  # of the brand's: least, most, likeliest. By shoe
LEAD_DAYS: Final = (2, 10)
# A wholesaler buys a lot and sells it until it is gone. For each size: how far apart two lots are,
# and for how much of the time in between there is none.
LOT_DAYS: Final = (30, 120)
WITHOUT: Final = (0.1, 0.7)

LOOKS_AT_PRICES: Final = 0.4  # of the owners, before they order
WORTH_IT: Final = (0.03, 0.12)  # how much cheaper it has to be for them
ASKS_WHEN_OUT: Final = 0.75  # of the owners, once the brand has said that it has none
PAYS_MORE: Final = (1.05, 1.35)  # of the brand's price at the most, when the brand has none


@dataclass(frozen=True, slots=True)
class SecondSeller:
    """Where else one shoe is to be had. Whoever asks there is told all of it."""

    supplier_id: str
    price: float  # of what the brand asks
    lead_days: int

    def __post_init__(self) -> None:
        if (
            not self.supplier_id.strip()
            or not isfinite(self.price)
            or self.price <= 0
            or type(self.lead_days) is not int
            or self.lead_days < 1
        ):
            raise ValueError(f"impossible second seller: {self!r}")

    def cents(self, brand_cents: int) -> int:
        """Its price for a pair, in whole cents."""
        return max(1, round(brand_cents * self.price))


@dataclass(frozen=True, slots=True)
class LooksAround:
    """What brings one owner to a second seller. Hidden. What they bought there is not."""

    worth_it: float | None  # so much cheaper it has to be. None: they never compare
    pays: float | None  # of the brand's price, when the brand has none. None: they wait

    def __post_init__(self) -> None:
        if (self.worth_it is not None and not 0 <= self.worth_it < 1) or (
            self.pays is not None and not 0 < self.pays < 10
        ):
            raise ValueError(f"impossible owner: {self!r}")

    def goes_there(self, seller: SecondSeller, *, brand_is_out: bool) -> bool:
        """Whether this owner orders there tonight and not from the brand.

        brand_is_out is what the brand has said, and never what the owner cannot know.
        """
        if brand_is_out:
            return self.pays is not None and seller.price <= self.pays
        return self.worth_it is not None and seller.price <= 1 - self.worth_it


def looks_around(seed: int, store_id: str) -> LooksAround:
    """One owner's draw, the same for the whole run."""
    draw = _streams("owner", seed, store_id)
    compares = draw("compares").random() < LOOKS_AT_PRICES
    asks = draw("asks").random() < ASKS_WHEN_OUT
    return LooksAround(
        worth_it=draw("worth-it").uniform(*WORTH_IT) if compares else None,
        pays=draw("pays").uniform(*PAYS_MORE) if asks else None,
    )


def wholesaler_of(seed: int, brand_id: str) -> str | None:
    """Who else sells this brand, the same for every shop. None: the brand sells it itself only."""
    draw = _streams("brand", seed, brand_id)
    return f"wholesaler-of-{brand_id}" if draw("sells").random() < SELLS_THROUGH_OTHERS else None


def second_seller(
    seed: int, store_id: str, brand_id: str, shoe: Sequence[str]
) -> SecondSeller | None:
    """Where else this shop can have a shoe, which is a style in a colour. None: nowhere."""
    who = wholesaler_of(seed, brand_id)
    if who is None:
        return None
    its_part = _streams("brand", seed, brand_id)("part").uniform(*OF_ITS_SHOES)
    draw = _streams("shoe", seed, "/".join((store_id, brand_id, *shoe)))
    if draw("has").random() >= its_part:
        return None
    least, most, likeliest = PRICE
    return SecondSeller(
        supplier_id=who,
        price=draw("price").triangular(least, most, likeliest),
        lead_days=_streams("brand", seed, brand_id)("lead").randint(*LEAD_DAYS),
    )


def has_it(seed: int, seller: SecondSeller, variant_id: str, day: date) -> bool:
    """Whether the wholesaler has this size on this day.

    It goes by the wholesaler, the size and the day alone, and never by what a shop sells or orders,
    nor by what the brand has.
    """
    who = f"{seller.supplier_id}/{variant_id}"
    start, end = spell("two-sellers-lot", seed, who, LOT_DAYS, day.toordinal())
    without = Random(f"two-sellers-v1/{seed}/lot/{who}/{start}").uniform(*WITHOUT)
    return day.toordinal() < end - round((end - start) * without)


def _streams(kind: str, seed: int, name: str) -> Callable[[str], Random]:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("missing identity")
    return lambda part: Random(f"two-sellers-v1/{seed}/{kind}/{name}/{part}")
