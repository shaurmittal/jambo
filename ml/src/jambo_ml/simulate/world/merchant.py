"""Decisions use recorded snapshots only. These are synthetic owner behaviours."""

from dataclasses import dataclass, replace
from datetime import date
from math import isqrt
from random import Random

from .habits import USUAL, OwnerHabits, percent_off
from .season_view import SeasonView


@dataclass(frozen=True)
class Terms:
    unit_cents: int
    pack: int = 1
    minimum: int = 1
    lead_days: int = 7

    def __post_init__(self) -> None:
        if any(
            type(v) is not int or v < 1
            for v in (self.unit_cents, self.pack, self.minimum, self.lead_days)
        ):
            raise ValueError("terms require positive integers")

    def valid(self, units: int) -> bool:
        return type(units) is int and units >= self.minimum and units % self.pack == 0


@dataclass(frozen=True)
class Snapshot:
    variant_id: str
    as_of: date
    recorded: int
    on_order: int
    # Units sold in the last look_back_days, tonight included. The name is from when every owner
    # looked back over 28 days. in_stock_days_28d counts evenings of the same days.
    sold_28d: int
    days_since_sale: int
    budget_cents: int
    in_stock_days_28d: int | None = None
    observed_lead_days: int | None = None
    # At least a week, because exposure_days never divides by less.
    look_back_days: int = 28
    # With owner_hears (world/hearing.py): how many times in those days the shop kept that somebody
    # asked for this and did not get it. heard is all that the owner has in mind tonight, and noted
    # the part of it that is in the shop's book. Never all who asked.
    heard_28d: int = 0
    noted_28d: int = 0
    # A DIAGNOSTIC that no shop has: how many people truly came for this in those days. None in
    # every run but one with the buying rule assist_truth.
    wanted_28d: int | None = None

    def __post_init__(self) -> None:
        if (
            not self.variant_id
            or type(self.look_back_days) is not int
            or self.look_back_days < 7
            or (
                self.in_stock_days_28d is not None
                and (
                    type(self.in_stock_days_28d) is not int
                    or not 0 <= self.in_stock_days_28d <= self.look_back_days
                )
            )
            or (
                self.observed_lead_days is not None
                and (type(self.observed_lead_days) is not int or self.observed_lead_days < 1)
            )
            or type(self.recorded) is not int
            or any(
                type(x) is not int or x < 0
                for x in (
                    self.on_order,
                    self.sold_28d,
                    self.days_since_sale,
                    self.budget_cents,
                    self.heard_28d,
                    self.noted_28d,
                    self.wanted_28d or 0,
                )
            )
        ):
            raise ValueError("invalid visible snapshot")

    @property
    def exposure_days(self) -> int:
        """Days the sales are spread over. At least a week, also when the item sold out sooner.

        Over 28 days that bounds the sales pace uplift at 4x.
        """
        if self.in_stock_days_28d is None:
            return self.look_back_days
        return max(7, self.in_stock_days_28d)

    def with_what_was_heard(self, acts_from: int = 1) -> "Snapshot":
        """The same evening to an owner who counts those who asked in vain as sales that were lost.

        An owner acts on what comes up again and not on one person: fewer than acts_from requests
        in mind change nothing. And only where they say more than the sales do. The pace over the
        days in stock already makes up for an empty shelf, and adding the requests to it would
        count the same people twice. So the owner takes the higher of the two: sales over the days
        in stock, or sales and requests over all the days.
        """
        asked = self.sold_28d + self.heard_28d
        if (
            self.heard_28d < acts_from
            or asked * self.exposure_days <= self.sold_28d * self.look_back_days
        ):
            return self
        every_day = None if self.in_stock_days_28d is None else self.look_back_days
        return replace(self, sold_28d=asked, in_stock_days_28d=every_day)


@dataclass(frozen=True)
class Decision:
    order_units: int
    markdown_bps: int
    recount: bool
    over_budget: bool = False


def _needs_count(s: Snapshot, habits: OwnerHabits) -> bool:
    """Look for unexpected silence using only what the owner can see."""
    if s.recorded <= 0:
        return s.recorded < 0
    if s.days_since_sale >= habits.quiet_days:
        return True
    # Usually two missed average unit intervals, allowing at least three quiet days.
    # Units are a proxy because the snapshot does not count distinct sale days.
    return (
        s.sold_28d >= 3
        and s.days_since_sale >= habits.quiet_least_days
        and 100 * s.days_since_sale * s.sold_28d >= habits.quiet_gaps_pct * s.exposure_days
    )


def markdown_of(key: str, habits: OwnerHabits) -> int:
    """How much this owner takes off this item, once it is time. 0: it keeps its price."""
    if habits.markdown_bps is None:
        return Random(key + "/markdown").choice((0, 1500, 2500, 4000))
    rng = Random(key + "/own-markdown")
    if rng.random() < habits.full_price_share:
        return 0
    return percent_off(rng, habits.markdown_bps)


def _doubts(seed: int, s: Snapshot, habits: OwnerHabits) -> bool:
    """Whether the owner does not believe in this item for now, and leaves it off the order.

    Only an item that hardly sells, by the same three units that _target asks for.
    """
    if not habits.doubt_share or s.sold_28d >= 3:
        return False
    key = f"owner-doubt-v1/{seed}/{s.variant_id}"
    # Items come up for doubt on days of their own, so a store has no common beat.
    phase = Random(key).randrange(habits.doubt_days)
    spell = (s.as_of.toordinal() + phase) // habits.doubt_days
    return Random(f"{key}/{spell}").random() < habits.doubt_share


def by_hand(
    seed: int, variant_id: str, day: date, units: int, terms: Terms, habits: OwnerHabits
) -> int:
    """What the owner writes down where the rule says units. 0: no order this evening.

    Either a legal order near a number the owner likes, or one pack more or less. One pack less
    than the smallest legal order is no order.
    """
    if not habits.changes_share:
        return units
    rng = Random(f"owner-hand-v1/{seed}/{variant_id}/{day}")
    if rng.random() >= habits.changes_share:
        return units
    liked, pack = habits.round_to, terms.pack
    if 1 < liked <= units:
        near = (2 * units + liked) // (2 * liked) * liked
        rounded = (2 * near + pack) // (2 * pack) * pack
        if rounded != units and terms.valid(rounded):
            return rounded
    changed = units + rng.choice((-pack, pack))
    return changed if terms.valid(changed) else 0


def _target(
    s: Snapshot,
    terms: Terms,
    review_days: int,
    adaptive: bool,
    allowance_floor: bool,
    habits: OwnerHabits,
    seasons: SeasonView | None,
    one_back: bool = False,
) -> int:
    """Base demand over the wait and review period, plus optional safety stock.

    Demand goes on as in the days seen, or changes with the seasons the owner sees coming.
    """
    # Keep isolated sales from triggering both a longer wait and a safety margin.
    buffered = adaptive and s.sold_28d >= 3
    wait = terms.lead_days
    if buffered:
        # The first boxes to arrive can understate the wait on outstanding orders.
        allowance = (habits.cover_pct * wait + 99) // 100
        observed = s.observed_lead_days
        if observed is None:
            wait = allowance
        else:
            wait = max(allowance if allowance_floor else wait, observed)
    exposure = s.exposure_days
    percent = 100
    if seasons is not None and s.sold_28d:
        percent = seasons.percent(s.as_of, exposure, wait + review_days)
    shares = 100 * exposure
    target = (s.sold_28d * (wait + review_days) * percent + shares - 1) // shares
    if buffered and habits.margin_pct:
        # ceil(margin * sqrt(target)) using integer arithmetic. The margin is usually 1.3.
        target += isqrt((habits.margin_pct**2 * target - 1) // 10_000) + 1
    # One sale can be luck. This owner puts back what was sold and does not plan on more of it.
    return min(1, target) if one_back and s.sold_28d == 1 else target


def decide(
    seed: int,
    s: Snapshot,
    terms: Terms,
    *,
    review_days: int = 7,
    skip_probability: float = 0.1,
    keep_stocked: bool = True,
    adaptive: bool = False,
    allowance_floor: bool = False,
    habits: OwnerHabits = USUAL,
    seasons: SeasonView | None = None,
    marks_down: bool = True,
    one_back: bool = False,
    at_most: int | None = None,
    phase: int | None = None,
) -> Decision:
    """Single line. Caller reserves budget and increments on_order on acceptance.

    With marks_down=False somebody else decides about markdowns (style_markdowns.py). With
    one_back a single sale in the days looked at asks for one unit at most (level_shelves.py).
    at_most is the most a careful owner orders of this line tonight (careful_refills.py), before the
    supplier's packs and the owner's own hand. None: no limit. phase says on which of the
    review_days the owner looks at this line (order_days.py). None: on one of its own.
    """
    if s.look_back_days != habits.look_back_days:
        raise ValueError("snapshot does not look back over the days this owner looks at")
    if (
        type(adaptive) is not bool
        or type(marks_down) is not bool
        or type(one_back) is not bool
        or type(at_most) not in (int, type(None))
        or (at_most is not None and at_most < 0)
        or type(seasons) not in (SeasonView, type(None))
        or type(phase) not in (int, type(None))
        or type(allowance_floor) is not bool
        or type(keep_stocked) is not bool
        or type(review_days) is not int
        or review_days < 1
        or not 0 <= skip_probability <= 1
    ):
        raise ValueError("invalid policy")
    key = f"merchant-v1/{seed}/{s.variant_id}"
    # Anchor extra reviews to the original schedule so none of its days move.
    if phase is None:
        phase = Random(key).randrange(review_days)
    since_review = (s.as_of.toordinal() + phase) % review_days
    if adaptive and s.sold_28d >= 7 and 2 * s.sold_28d >= s.exposure_days:
        review_days = min(review_days, 7)
        if skip_probability < 1:
            skip_probability = min(skip_probability, 0.1)
    review = since_review % review_days == 0
    recount = _needs_count(s, habits)
    if not review or Random(f"{key}/{s.as_of}").random() < skip_probability:
        return Decision(0, 0, recount)
    markdown = 0
    if marks_down and s.recorded > 0 and s.days_since_sale >= habits.markdown_after_days:
        markdown = markdown_of(key, habits)
    target = _target(s, terms, review_days, adaptive, allowance_floor, habits, seasons, one_back)
    # Zero recorded sales may reflect an empty shelf throughout the window.
    if keep_stocked:
        target = max(1, target)
    gap = target - max(0, s.recorded) - s.on_order
    if at_most is not None:
        gap = min(gap, at_most)
    if gap <= 0 or s.recorded < 0 or markdown:
        return Decision(0, markdown, recount)
    if _doubts(seed, s, habits):
        return Decision(0, 0, recount)
    units = ((max(gap, terms.minimum) + terms.pack - 1) // terms.pack) * terms.pack
    wanted = by_hand(seed, s.variant_id, s.as_of, units, terms, habits)
    if wanted * terms.unit_cents <= s.budget_cents:
        units = wanted
    if units * terms.unit_cents > s.budget_cents:
        return Decision(0, 0, recount, over_budget=True)
    return Decision(units, 0, recount)
