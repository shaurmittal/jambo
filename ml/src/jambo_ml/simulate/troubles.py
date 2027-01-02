"""What goes wrong in a generated store, drawn from the seed.

Four things: some returned items cannot be sold again, some units vanish from the shelf
without anyone writing it down, some deliveries are typed into the stock system wrong, and on
some days the last sales reach the records the next morning.

simulate/world/ says which shoppers plan to return what they buy, and when. It leaves the rest
to the runtime, so every number here is the runtime's own and marked INTERIM: chosen to give
the stock something to go wrong with, and not measured in any real store. The numbers below are
the same in every store, or one of a few. With habits (record_habits.py) a store has its own.

Every draw has its own named stream (see core/streams.py). A return follows from the store and
the sale, a loss from the store and the day, a typing mistake from the store and the delivery,
a late spell from the store and the day.
So nothing here changes with the batch, with other stores or with the length of the run.
"""

from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, replace
from datetime import timedelta
from random import Random
from typing import Final

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Delivery,
    LateEntry,
    LateSpell,
    Loss,
    ReturnVisit,
)
from jambo_ml.simulate.core.streams import stream
from jambo_ml.simulate.record_habits import RecordHabits

# INTERIM: 9 in 10 returned items can be sold again.
SELLABLE_SHARE: Final = 0.9
SELLABLE_REASON: Final = "unworn"
# INTERIM: why the others cannot, each as likely as the other.
UNSELLABLE_REASONS: Final = ("worn", "damaged")

# INTERIM: the chance that one unit on the shelf vanishes on one day. Each store gets one of
# these for good. They were set by running generated stores for a year, so that the middle store
# loses about 1% as many units as it sells. A store with a lot of stock and few sales loses a
# larger share: what is on the shelf is what can be stolen, sold or not.
LOSS_CHANCES: Final = (0.00005, 0.0001, 0.0002)
# INTERIM: the cause of a loss, with the share of losses it is behind.
LOSS_CAUSES: Final[Mapping[str, float]] = {"theft": 0.7, "damage": 0.3}

# INTERIM: the chance that a delivery is typed in wrong, and by how many units, each as likely.
RECEIPT_ERROR_CHANCE: Final = 0.03
TYPED_WRONG_BY: Final = (-2, -1, 1, 2)

# INTERIM: the chance that sales reach the records late on one day. Each store gets one of these
# for good, so a third of the stores never has such a day and the worst have about 11 a year.
LATE_DAY_CHANCES: Final = (0, 0.01, 0.03)
# INTERIM: why, each as likely as the other.
LATE_CAUSES: Final = ("connection down", "written on paper")
# INTERIM: the sales are keyed in at the next opening or up to this many minutes after it, each
# whole minute as likely. It has to be shorter than any store is open.
MOST_MINUTES_AFTER_OPENING: Final = 120


def daily_loss_chance(seed: int, store_id: str) -> float:
    """INTERIM: the store's chance that a unit on the shelf vanishes on any one day.

    It is drawn once per store: some stores lose more than others, and they go on doing so.
    """
    return stream(seed, "loss-chance", store_id).choice(LOSS_CHANCES)


def late_day_chance(seed: int, store_id: str) -> float:
    """INTERIM: the store's chance that some sales of a day reach the records the next day."""
    return stream(seed, "late-day-chance", store_id).choice(LATE_DAY_CHANCES)


@dataclass(frozen=True)
class DrawnTroubles:
    """One generated store's troubles. It fits the Troubles interface.

    It remembers nothing, so one object can serve any number of runs. Each of the four can be
    switched off, and leaves the draws of the others as they were.
    """

    seed: int
    store_id: str
    returns: bool = True
    shrinkage: bool = True  # stock lost without a record
    receipt_errors: bool = True
    late_entries: bool = True  # sales keyed in the next morning
    sellable_share: float = SELLABLE_SHARE  # of what is brought back
    # The store's own way of keeping its records. None: the numbers at the top of this file. They
    # say how often and how much, and never whether: that is what the four switches are for.
    habits: RecordHabits | None = None
    # A return is at a whole second. With exchanges a sale can be made at that very moment, and
    # no till makes its sales on the whole second. So the return then gets a part of a second,
    # from dice of its own: every other draw stays as it was.
    to_the_moment: bool = False
    # Whether somebody writes off the loss of this id and cause when it happens. None: nobody does.
    writes_off: Callable[[str, str], bool] | None = None
    # Whether worn goods get their money back. Otherwise the buyer keeps them.
    takes_worn: bool = True

    def return_visit(self, request_id: str, day: BusinessDay) -> ReturnVisit | None:
        """When this buyer walks in with the item, and whether it can be sold again.

        The stream goes by the request, which has at most one sale. The sale's own number
        would change with every other row the store writes, and the return with it.
        """
        if not self.returns:
            return None
        rng = stream(self.seed, "return", self.store_id, request_id)
        after_opening = _during(rng, day)
        if self.to_the_moment:
            part = stream(self.seed, "return-moment", self.store_id, request_id)
            after_opening += timedelta(microseconds=part.randrange(1_000_000))
        sellable = rng.random() < self.sellable_share
        reason = SELLABLE_REASON if sellable else rng.choice(UNSELLABLE_REASONS)
        if reason == "worn" and not self.takes_worn:
            return None
        return ReturnVisit(after_opening, sellable, reason)

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        """What vanishes today. At most one unit of a variant, which is close enough: even with
        60 on the shelf, the chance of two on one day is below one in ten thousand, and below
        three in ten thousand with the most careless habits."""
        if not self.shrinkage:
            return ()
        chance = self._loss_chance()
        rng = stream(self.seed, "losses", self.store_id, day.day.isoformat())
        losses = []
        for variant_id in sorted(shelf):
            # One number for every variant, wanted or not. So the stock of one variant never
            # moves the draws of the next.
            draw = rng.random()
            if draw < 1 - (1 - chance) ** shelf[variant_id]:
                losses.append(self._loss(day, variant_id))
        return tuple(losses)

    def _loss(self, day: BusinessDay, variant_id: str) -> Loss:
        rng = stream(self.seed, "loss", self.store_id, day.day.isoformat(), variant_id)
        causes, loss_id = self._loss_causes(), f"loss/{day.day}/{variant_id}"
        loss = Loss(
            loss_id=loss_id,
            at=day.opens_at + _during(rng, day),
            variant_id=variant_id,
            units=1,
            cause=rng.choices(list(causes), weights=list(causes.values()))[0],
        )
        if self.writes_off is None:
            return loss
        return replace(loss, written_off=self.writes_off(loss_id, loss.cause))

    def typed_units(self, delivery: Delivery, likelier: float = 1.0) -> int:
        """What someone types in for this delivery."""
        came = delivery.received
        if not self.receipt_errors or came == 0:  # nothing came, so there is nothing to type
            return came
        rng = stream(self.seed, "receipt-error", self.store_id, delivery.event_id)
        own = self.habits
        chance = RECEIPT_ERROR_CHANCE if own is None else own.receipt_error_chance
        if rng.random() >= chance * likelier:
            return came
        if own is None:
            return max(0, came + rng.choice(TYPED_WRONG_BY))
        wrong_by = rng.randint(1, own.most_units_wrong)
        too_many = rng.random() < own.typed_too_many_share
        return came + wrong_by if too_many else max(0, came - wrong_by)

    def late_spell(self, day: BusinessDay, likelier: float = 1.0) -> LateSpell | None:
        """From when on this day's sales are late, if they are.

        One pile of slips is keyed in at one go, so the whole spell has one time of entry.
        """
        if not self.late_entries:
            return None
        rng = stream(self.seed, "late-spell", self.store_id, day.day.isoformat())
        own = self.habits
        if rng.random() >= self._late_day_chance() * likelier:
            return None
        begins_at = day.opens_at + _during(rng, day)
        most = MOST_MINUTES_AFTER_OPENING if own is None else own.most_minutes_after_opening
        wait = timedelta(minutes=rng.randint(0, most))
        if own is None:
            return LateSpell(begins_at, LateEntry(wait, rng.choice(LATE_CAUSES)))
        shares = _late_causes(own)
        cause = rng.choices(list(shares), weights=list(shares.values()))[0]
        return LateSpell(begins_at, LateEntry(wait, cause))

    def _loss_chance(self) -> float:
        if self.habits is not None:
            return self.habits.daily_loss_chance
        return daily_loss_chance(self.seed, self.store_id)

    def _loss_causes(self) -> Mapping[str, float]:
        if self.habits is None:
            return LOSS_CAUSES
        theft = self.habits.theft_share
        return {"theft": theft, "damage": round(1 - theft, 3)}

    def _late_day_chance(self) -> float:
        if self.habits is not None:
            return self.habits.late_day_chance
        return late_day_chance(self.seed, self.store_id)

    def habits_at_work(self) -> dict[str, float | None] | None:
        """The store's own habits, for the manifest. None for one that can do nothing here."""
        if self.habits is None:
            return None
        idle: set[str] = set()
        if not self.receipt_errors:
            idle |= {"receipt_error_chance", "most_units_wrong", "typed_too_many_share"}
        if not self.shrinkage:
            idle |= {"daily_loss_chance", "theft_share"}
        if not self.late_entries:
            idle.add("late_day_chance")
        if not (self.late_entries and self.habits.late_day_chance):
            idle |= {"most_minutes_after_opening", "connection_down_share"}
        return asdict(self.habits) | dict.fromkeys(idle)

    def settings(self) -> dict[str, object]:
        """Every INTERIM value and rule behind the troubles that are on, for the manifest."""
        settings: dict[str, object] = {}
        numbers = self._numbers()
        if self.returns:
            settings["returns"] = {
                "sellable_share": self.sellable_share,
                "sellable_reason": SELLABLE_REASON,
                "unsellable_reasons": list(UNSELLABLE_REASONS),
                "rule": "on the day the shopper planned, or the next open day if the store is "
                "closed, at any moment of the opening hours, for the price that was paid. "
                "Nothing if the run is over by then",
            }
        if self.shrinkage:
            settings["shrinkage"] = {
                **numbers["shrinkage"],
                "rule": "at most one unit of a variant a day, of what was on the shelf before "
                "opening, at any moment of the opening hours. Nothing on a closed day",
            }
        if self.receipt_errors:
            settings["receipt_errors"] = {
                **numbers["receipt_errors"],
                "rule": "never typed in below 0. The supplier's bill is for what came",
            }
        if self.late_entries:
            settings["late_entries"] = {
                **numbers["late_entries"],
                "rule": "from any moment of the opening hours until the close, every sale is "
                "keyed in on the next open day, all at one time. One that is brought back "
                "before that time is keyed in when it comes back. The stock record goes down "
                "at that moment and not before, so a count made earlier that day takes the unit "
                "off a first time",
            }
        return settings

    def _numbers(self) -> dict[str, dict[str, object]]:
        """What the settings say of three of the troubles, before the rule of each."""
        own = self.habits
        if own is None:
            return {
                "shrinkage": {
                    "daily_loss_chance_per_unit": self._loss_chance(),
                    "chances_drawn_from": list(LOSS_CHANCES),
                    "causes": dict(LOSS_CAUSES),
                },
                "receipt_errors": {
                    "chance_per_delivery": RECEIPT_ERROR_CHANCE,
                    "typed_wrong_by": list(TYPED_WRONG_BY),
                },
                "late_entries": {
                    "late_day_chance": self._late_day_chance(),
                    "chances_drawn_from": list(LATE_DAY_CHANCES),
                    "causes": list(LATE_CAUSES),
                    "most_minutes_after_opening": MOST_MINUTES_AFTER_OPENING,
                },
            }
        ever_late = own.late_day_chance > 0
        return {
            "shrinkage": {
                "daily_loss_chance_per_unit": own.daily_loss_chance,
                "causes": self._loss_causes(),
            },
            "receipt_errors": {
                "chance_per_delivery": own.receipt_error_chance,
                "most_units_wrong": own.most_units_wrong,
                "typed_too_many_share": own.typed_too_many_share,
            },
            "late_entries": {
                "late_day_chance": own.late_day_chance,
                "causes": _late_causes(own) if ever_late else None,
                "most_minutes_after_opening": own.most_minutes_after_opening if ever_late else None,
            },
        }


def _late_causes(habits: RecordHabits) -> dict[str, float]:
    """Why sales are late in a store with habits, with the share of late days behind each."""
    down, paper = LATE_CAUSES
    share = habits.connection_down_share
    return {down: share, paper: round(1 - share, 3)}


def _during(rng: Random, day: BusinessDay) -> timedelta:
    """A moment of the opening hours, to the second, as the time since the store opened."""
    return timedelta(seconds=rng.randrange(int((day.closes_at - day.opens_at).total_seconds())))
