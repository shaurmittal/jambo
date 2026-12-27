"""Decisions use recorded snapshots only. These are synthetic owner behaviours."""

from dataclasses import dataclass
from datetime import date
from math import isqrt
from random import Random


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
    sold_28d: int
    days_since_sale: int
    budget_cents: int
    in_stock_days_28d: int | None = None
    observed_lead_days: int | None = None

    def __post_init__(self) -> None:
        if (
            not self.variant_id
            or (
                self.in_stock_days_28d is not None
                and (
                    type(self.in_stock_days_28d) is not int or not 0 <= self.in_stock_days_28d <= 28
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
                )
            )
        ):
            raise ValueError("invalid visible snapshot")

    @property
    def exposure_days(self) -> int:
        """Bound the sales pace uplift at 4x, including on sell-out days."""
        return 28 if self.in_stock_days_28d is None else max(7, self.in_stock_days_28d)


@dataclass(frozen=True)
class Decision:
    order_units: int
    markdown_bps: int
    recount: bool
    over_budget: bool = False


def _needs_count(s: Snapshot) -> bool:
    """Look for unexpected silence using only what the owner can see."""
    if s.recorded <= 0:
        return s.recorded < 0
    if s.days_since_sale >= 28:
        return True
    # Two missed average unit intervals, allowing at least three quiet days.
    # Units are a proxy because the snapshot does not count distinct sale days.
    return (
        s.sold_28d >= 3
        and s.days_since_sale >= 3
        and s.days_since_sale * s.sold_28d >= 2 * s.exposure_days
    )


def _target(
    s: Snapshot, terms: Terms, review_days: int, adaptive: bool, allowance_floor: bool
) -> int:
    """Base demand over the wait and review period, plus optional safety stock."""
    # Keep isolated sales from triggering both a longer wait and a safety margin.
    buffered = adaptive and s.sold_28d >= 3
    wait = terms.lead_days
    if buffered:
        # The first boxes to arrive can understate the wait on outstanding orders.
        allowance = (13 * wait + 9) // 10
        observed = s.observed_lead_days
        if observed is None:
            wait = allowance
        else:
            wait = max(allowance if allowance_floor else wait, observed)
    exposure = s.exposure_days
    target = (s.sold_28d * (wait + review_days) + exposure - 1) // exposure
    if buffered:
        # ceil(1.3 * sqrt(target)) using integer arithmetic.
        target += isqrt((169 * target - 1) // 100) + 1
    return target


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
) -> Decision:
    """Single line. Caller reserves budget and increments on_order on acceptance."""
    if (
        type(adaptive) is not bool
        or type(allowance_floor) is not bool
        or type(keep_stocked) is not bool
        or type(review_days) is not int
        or review_days < 1
        or not 0 <= skip_probability <= 1
    ):
        raise ValueError("invalid policy")
    key = f"merchant-v1/{seed}/{s.variant_id}"
    # Anchor extra reviews to the original schedule so none of its days move.
    phase = Random(key).randrange(review_days)
    since_review = (s.as_of.toordinal() + phase) % review_days
    if adaptive and s.sold_28d >= 7 and 2 * s.sold_28d >= s.exposure_days:
        review_days = min(review_days, 7)
        if skip_probability < 1:
            skip_probability = min(skip_probability, 0.1)
    review = since_review % review_days == 0
    recount = _needs_count(s)
    if not review or Random(f"{key}/{s.as_of}").random() < skip_probability:
        return Decision(0, 0, recount)
    markdown = 0
    if s.recorded > 0 and s.days_since_sale >= 60:
        markdown = Random(key + "/markdown").choice((0, 1500, 2500, 4000))
    target = _target(s, terms, review_days, adaptive, allowance_floor)
    # Zero recorded sales may reflect an empty shelf throughout the window.
    if keep_stocked:
        target = max(1, target)
    gap = target - max(0, s.recorded) - s.on_order
    if gap <= 0 or s.recorded < 0 or markdown:
        return Decision(0, markdown, recount)
    units = ((max(gap, terms.minimum) + terms.pack - 1) // terms.pack) * terms.pack
    if units * terms.unit_cents > s.budget_cents:
        return Decision(0, 0, recount, over_budget=True)
    return Decision(units, 0, recount)
