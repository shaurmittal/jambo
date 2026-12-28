"""Rent and wages: what a store owes whether it sells or not.

Off by default. Without it cash only pays for stock, as in every store before this file, and every
decision about money is easier than it is in a shop.

The amounts follow what the owner expected to earn when they planned the shop, and not what the
shop really earns. An owner who expected too much has a rent that is too high.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/FIXED-COSTS.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date
from random import Random
from typing import Final

from .business import Store
from .catalog import Variant
from .catalog_habits import USUAL, CatalogHabits
from .finance import Posting
from .shopper import Preferences

# Shares of the gross margin the owner expects: sales less what the goods cost.
RENT_SHARE: Final = (0.05, 0.35)
WAGES_SHARE: Final = (0.05, 0.4)
NO_RENT: Final = 0.1  # of owners own the building
NO_WAGES: Final = 0.25  # of shops are run by the family, who draw no wages here
# Rent is due on the first in most shops, and in the others on a day that every month has.
FIRST_OF_MONTH: Final = 0.7
LAST_RENT_DAY: Final = 28
PAY_EVERY: Final = (7, 14)
# The hours worked are never the same twice. Each payday is this far from the usual one at most.
HOURS_SWING: Final = 0.1
# How much of the next rent and the next payday an owner keeps out of the money for stock.
SET_ASIDE: Final = (0.0, 1.0)
# Months of rent and wages that are in the bank on the first day, on top of the money for stock.
MONTHS_IN_BANK: Final = (1.0, 6.0)


@dataclass(frozen=True, slots=True)
class FixedCosts:
    """One store's rent and wages. The owner knows all of it."""

    rent_cents: int  # a month
    rent_day: int  # of the month
    wages_cents: int  # a usual payday
    pay_every: int  # days
    payday_phase: int
    set_aside: float
    months_in_bank: float

    def __post_init__(self) -> None:
        whole = (
            self.rent_cents,
            self.rent_day,
            self.wages_cents,
            self.pay_every,
            self.payday_phase,
        )
        if (
            any(type(value) is not int for value in whole)
            or min(self.rent_cents, self.wages_cents) < 0
            or not 1 <= self.rent_day <= LAST_RENT_DAY
            or self.pay_every < 1
            or not 0 <= self.payday_phase < self.pay_every
            or type(self.set_aside) not in (int, float)
            or not 0 <= self.set_aside <= 1
            or type(self.months_in_bank) not in (int, float)
            or not 0 <= self.months_in_bank <= 24
        ):
            raise ValueError(f"impossible fixed costs: {self!r}")

    @property
    def set_aside_cents(self) -> int:
        """What this owner does not spend on stock, for the next rent and the next payday."""
        return int((self.rent_cents + self.wages_cents) * self.set_aside)

    @property
    def opening_reserve_cents(self) -> int:
        """What this store has in the bank for its costs when the run begins."""
        a_month = self.rent_cents + self.wages_cents * 365 / 12 / self.pay_every
        return round(a_month * self.months_in_bank)


def expected_margin(
    store: Store,
    rows: Sequence[Variant],
    shoppers: Preferences,
    *,
    habits: CatalogHabits = USUAL,
) -> float:
    """Cents a week that the owner expects to keep of the sales once the goods are paid for.

    The requests the owner reckons with, less what they know will come back, times what a unit
    leaves on average in the opening stock. Markdowns and shoppers who leave with nothing are not
    in it: owners hope.
    """
    if not rows or any(row.store_id != store.store_id for row in rows):
        raise ValueError("rows of one store are needed")
    weekly = store.weekly_visits * shoppers.conversion * habits.traffic_guess
    weekly *= 1 - shoppers.return_probability
    units = sum(row.opening_units for row in rows)
    if units:
        margin = sum(row.opening_units * (row.price_cents - row.cost_cents) for row in rows)
        return weekly * margin / units
    return weekly * sum(row.price_cents - row.cost_cents for row in rows) / len(rows)


def fixed_costs(
    seed: int,
    store: Store,
    rows: Sequence[Variant],
    shoppers: Preferences,
    *,
    habits: CatalogHabits = USUAL,
) -> FixedCosts:
    """One store's draw, the same for the whole run. Each part has a stream of its own.

    rows is the range the store opens with. What collections bring later must stay out of it, so
    that a longer run has the same rent. shoppers are the store's as the run uses them, and habits
    the catalog habits the rows were made with.
    """

    def draw(name: str) -> Random:
        return Random(f"fixed-costs-v1/{seed}/{store.store_id}/{name}")

    weekly = expected_margin(store, rows, shoppers, habits=habits)
    rent, wages = draw("rent"), draw("wages")
    rent_share = 0.0 if rent.random() < NO_RENT else rent.uniform(*RENT_SHARE)
    wages_share = 0.0 if wages.random() < NO_WAGES else wages.uniform(*WAGES_SHARE)
    pay_every = draw("pay-every").choice(PAY_EVERY)
    day = draw("rent-day")
    return FixedCosts(
        # Rents are agreed in whole tens.
        rent_cents=round(weekly * 52 / 12 * rent_share / 1000) * 1000,
        rent_day=1 if day.random() < FIRST_OF_MONTH else day.randint(2, LAST_RENT_DAY),
        wages_cents=round(weekly * pay_every / 7 * wages_share),
        pay_every=pay_every,
        payday_phase=draw("payday").randrange(pay_every),
        set_aside=draw("set-aside").uniform(*SET_ASIDE),
        months_in_bank=draw("months-in-bank").uniform(*MONTHS_IN_BANK),
    )


def bills(seed: int, store: Store, costs: FixedCosts, day: date) -> tuple[Posting, ...]:
    """What falls due today, as bills to post in the store's books. Usually nothing.

    It depends on the day alone, so a short run is the beginning of a longer one.
    """
    due = []
    if costs.rent_cents and day.day == costs.rent_day:
        due.append(("landlord/rent", costs.rent_cents))
    if costs.wages_cents and (day.toordinal() + costs.payday_phase) % costs.pay_every == 0:
        hours = Random(f"fixed-costs-hours-v1/{seed}/{store.store_id}/{day}")
        cents = round(costs.wages_cents * hours.uniform(1 - HOURS_SWING, 1 + HOURS_SWING))
        due.append(("staff/wages", max(1, cents)))
    return tuple(
        Posting(
            f"{name}/{day}",
            store.store_id,
            store.currency,
            day,
            "invoice",
            f"{name}/{day}",
            cents,
            day,
        )
        for name, cents in due
    )


def out_of_pocket(bill: Posting) -> Posting:
    """The owner pays this rent or these wages with money of their own.

    For a bill that is more than the cash on the evening it falls due. In the books it is a
    credit: nothing is owed any more, and the store's cash stays as it was. Without this, a store
    in trouble owes its rent for ever, never has free money again and stays empty.
    """
    if bill.kind != "invoice" or not bill.reference.startswith(("landlord/", "staff/")):
        raise ValueError("an owner only helps out with rent and wages")
    return replace(bill, event_id=f"owner/{bill.reference}", kind="credit", due=None)
