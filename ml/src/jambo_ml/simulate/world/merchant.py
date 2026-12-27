"""Decisions use recorded snapshots only. These are synthetic owner behaviours."""

from dataclasses import dataclass
from datetime import date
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

    def __post_init__(self) -> None:
        if (
            not self.variant_id
            or (
                self.in_stock_days_28d is not None
                and (
                    type(self.in_stock_days_28d) is not int or not 0 <= self.in_stock_days_28d <= 28
                )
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


def decide(
    seed: int,
    s: Snapshot,
    terms: Terms,
    *,
    review_days: int = 7,
    skip_probability: float = 0.1,
    keep_stocked: bool = True,
) -> Decision:
    """Single line. Caller reserves budget and increments on_order on acceptance."""
    if (
        type(keep_stocked) is not bool
        or type(review_days) is not int
        or review_days < 1
        or not 0 <= skip_probability <= 1
    ):
        raise ValueError("invalid policy")
    key = f"merchant-v1/{seed}/{s.variant_id}"
    review = (s.as_of.toordinal() + Random(key).randrange(review_days)) % review_days == 0
    recount = _needs_count(s)
    if not review or Random(f"{key}/{s.as_of}").random() < skip_probability:
        return Decision(0, 0, recount)
    markdown = 0
    if s.recorded > 0 and s.days_since_sale >= 60:
        markdown = Random(key + "/markdown").choice((0, 1500, 2500, 4000))
    # Closing records can miss sell-through during the day. Bound the uplift at 4x.
    exposure = s.exposure_days
    target = (s.sold_28d * (terms.lead_days + review_days) + exposure - 1) // exposure
    # Zero recorded sales may reflect an empty shelf throughout the window.
    if keep_stocked:
        target = max(1, target)
    gap = target - max(0, s.recorded) - s.on_order
    if gap <= 0 or s.recorded < 0 or markdown:
        return Decision(0, markdown, recount)
    units = ((max(gap, terms.minimum) + terms.pack - 1) // terms.pack) * terms.pack
    return Decision(units if units * terms.unit_cents <= s.budget_cents else 0, 0, recount)
