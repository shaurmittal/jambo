"""Published synthetic offers for V2 menus and checkout. Dates are store-local."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from types import MappingProxyType

from .catalog import Variant
from .habits import USUAL, OwnerHabits, percent_off


@dataclass(frozen=True, slots=True)
class Campaign:
    store_id: str
    published: date
    start: date
    stop: date
    bps: int
    style: str | None = None
    color: str | None = None

    def __post_init__(self) -> None:
        if not self.store_id or self.start >= self.stop or self.published >= self.stop:
            raise ValueError("campaign needs a store and a nonempty effective period")
        if type(self.bps) is not int or not 0 < self.bps < 10000:
            raise ValueError("campaign requires a positive discount below 100%")
        if self.style == "" or self.color == "" or (self.style is None and self.color is not None):
            raise ValueError("colour requires a style")

    def matches(self, v: Variant) -> bool:
        return (
            self.store_id == v.store_id
            and (self.style is None or self.style == v.style_id)
            and (self.color is None or self.color == v.color)
        )


@dataclass(frozen=True, slots=True)
class Prices:
    store_id: str
    day: date
    discounts: Mapping[str, int]
    cents: Mapping[str, int]


def prices(
    store_id: str,
    day: date,
    rows: Sequence[Variant],
    campaigns: Iterable[Campaign] = (),
    *,
    accepted: Mapping[str, int] | None = None,
) -> Prices:
    """Best published discount wins. Pass only merchant markdowns already in effect."""
    if not store_id:
        raise ValueError("missing store")
    active = [
        c
        for c in campaigns
        if c.store_id == store_id and c.published <= day and c.start <= day < c.stop
    ]
    markdowns = {} if accepted is None else accepted
    cuts: dict[str, int] = {}
    amounts: dict[str, int] = {}
    seen: set[str] = set()
    for v in rows:
        key = v.variant_id
        if (
            v.store_id != store_id
            or key in seen
            or type(v.price_cents) is not int
            or v.price_cents <= 0
        ):
            raise ValueError("invalid catalog row")
        seen.add(key)
        cut = markdowns.get(key, 0)
        if type(cut) is not int or not 0 <= cut < 10000:
            raise ValueError("invalid accepted markdown")
        if v.launch > day:
            continue
        for c in active:
            if c.matches(v):
                cut = max(cut, c.bps)
        if cut:
            cuts[key] = cut
        # Round the final amount half up and keep cash sale lines positive.
        amounts[key] = max(1, (v.price_cents * (10000 - cut) + 5000) // 10000)
    if set(markdowns) - seen:
        raise ValueError("unknown markdown variant")
    return Prices(store_id, day, MappingProxyType(cuts), MappingProxyType(amounts))


def campaign(
    seed: int,
    store_id: str,
    start: date,
    rows: Sequence[Variant],
    *,
    habits: OwnerHabits = USUAL,
) -> Campaign | None:
    """Sample one proposal at the start of a scenario window, without future launches.

    An owner with a range of discounts of their own gives one from it. What the campaign is for
    and how long it lasts are the same as without.
    """
    if not store_id or any(v.store_id != store_id for v in rows):
        raise ValueError("wrong store")
    eligible = sorted({(v.style_id, v.color) for v in rows if v.launch <= start})
    if not eligible:
        return None
    rng = Random(f"promotion-v2/{seed}/{store_id}/{start}")
    scope = rng.choice(("none", "store", "style", "color"))
    if scope == "none":
        return None
    style, color = rng.choice(eligible)
    stop = start + timedelta(days=rng.choice((1, 3, 7, 14)))
    bps = rng.choice((1500, 2500, 4000))
    if habits.campaign_bps is not None:
        own = Random(f"own-campaign-v1/{seed}/{store_id}/{start}")
        bps = percent_off(own, habits.campaign_bps)
    return Campaign(
        store_id,
        start,
        start,
        stop,
        bps,
        style if scope != "store" else None,
        color if scope == "color" else None,
    )
