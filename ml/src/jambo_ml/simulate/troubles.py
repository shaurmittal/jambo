"""What goes wrong in a generated store, drawn from the seed.

Three things: some returned items cannot be sold again, some units vanish from the shelf
without anyone writing it down, and some deliveries are typed into the stock system wrong.

simulate/world/ says which shoppers plan to return what they buy, and when. It leaves the rest
to the runtime, so every number here is the runtime's own and marked INTERIM: chosen to give
the stock something to go wrong with, and not measured in any real store.

Every draw has its own named stream (see core/streams.py). A return follows from the store and
the sale, a loss from the store and the day, a typing mistake from the store and the delivery.
So nothing here changes with the batch, with other stores or with the length of the run.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import timedelta
from random import Random
from typing import Final

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import Delivery, Loss, ReturnVisit
from jambo_ml.simulate.core.streams import stream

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


def daily_loss_chance(seed: int, store_id: str) -> float:
    """INTERIM: the store's chance that a unit on the shelf vanishes on any one day.

    It is drawn once per store: some stores lose more than others, and they go on doing so.
    """
    return stream(seed, "loss-chance", store_id).choice(LOSS_CHANCES)


@dataclass(frozen=True)
class DrawnTroubles:
    """One generated store's troubles. It fits the Troubles interface.

    It remembers nothing, so one object can serve any number of runs. Each of the three can be
    switched off, and leaves the other two as they were.
    """

    seed: int
    store_id: str
    returns: bool = True
    shrinkage: bool = True  # stock lost without a record
    receipt_errors: bool = True

    def return_visit(self, request_id: str, day: BusinessDay) -> ReturnVisit | None:
        """When this buyer walks in with the item, and whether it can be sold again.

        The stream goes by the request, which has at most one sale. The sale's own number
        would change with every other row the store writes, and the return with it.
        """
        if not self.returns:
            return None
        rng = stream(self.seed, "return", self.store_id, request_id)
        after_opening = _during(rng, day)
        sellable = rng.random() < SELLABLE_SHARE
        reason = SELLABLE_REASON if sellable else rng.choice(UNSELLABLE_REASONS)
        return ReturnVisit(after_opening, sellable, reason)

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        """What vanishes today. At most one unit of a variant, which is close enough: even with
        60 on the shelf, the chance of two on one day is below one in ten thousand."""
        if not self.shrinkage:
            return ()
        chance = daily_loss_chance(self.seed, self.store_id)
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
        return Loss(
            loss_id=f"loss/{day.day}/{variant_id}",
            at=day.opens_at + _during(rng, day),
            variant_id=variant_id,
            units=1,
            cause=rng.choices(list(LOSS_CAUSES), weights=list(LOSS_CAUSES.values()))[0],
        )

    def typed_units(self, delivery: Delivery) -> int:
        """What someone types in for this delivery."""
        came = delivery.received
        if not self.receipt_errors or came == 0:  # nothing came, so there is nothing to type
            return came
        rng = stream(self.seed, "receipt-error", self.store_id, delivery.event_id)
        if rng.random() >= RECEIPT_ERROR_CHANCE:
            return came
        return max(0, came + rng.choice(TYPED_WRONG_BY))

    def settings(self) -> dict[str, object]:
        """Every INTERIM value and rule behind the troubles that are on, for the manifest."""
        settings: dict[str, object] = {}
        if self.returns:
            settings["returns"] = {
                "sellable_share": SELLABLE_SHARE,
                "sellable_reason": SELLABLE_REASON,
                "unsellable_reasons": list(UNSELLABLE_REASONS),
                "rule": "on the day the shopper planned, at any moment of the opening hours, "
                "for the price that was paid. Nothing if the run is over by then",
            }
        if self.shrinkage:
            settings["shrinkage"] = {
                "daily_loss_chance_per_unit": daily_loss_chance(self.seed, self.store_id),
                "chances_drawn_from": list(LOSS_CHANCES),
                "causes": dict(LOSS_CAUSES),
                "rule": "at most one unit of a variant a day, of what was on the shelf before "
                "opening, at any moment of the opening hours",
            }
        if self.receipt_errors:
            settings["receipt_errors"] = {
                "chance_per_delivery": RECEIPT_ERROR_CHANCE,
                "typed_wrong_by": list(TYPED_WRONG_BY),
                "rule": "never typed in below 0. The supplier's bill is for what came",
            }
        return settings


def _during(rng: Random, day: BusinessDay) -> timedelta:
    """A moment of the opening hours, to the second, as the time since the store opened."""
    return timedelta(seconds=rng.randrange(int((day.closes_at - day.opens_at).total_seconds())))
