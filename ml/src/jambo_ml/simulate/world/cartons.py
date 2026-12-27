"""Supplier quotes for fixed-size runs. No demand, inventory or delivery draws."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from random import Random

from .catalog import Variant
from .merchant import Terms
from .network import Disruption, deliveries
from .suppliers import supplier_terms
from .supply import Fulfillment, Order


def _positive(n: int) -> bool:
    return type(n) is int and n > 0


@dataclass(frozen=True, slots=True)
class CartonOffer:
    """One style-colour run. Each size always ships in a fixed ratio."""

    store_id: str
    supplier_id: str
    contents: tuple[tuple[str, int], ...]
    unit_cents: int
    lead_days: int
    net_days: int
    minimum_cartons: int
    # All-unit price breaks as (cartons, discount basis points).
    tiers: tuple[tuple[int, int], ...] = ()

    def __post_init__(self) -> None:
        if (
            not self.store_id
            or not self.supplier_id
            or not isinstance(self.contents, tuple)
            or not self.contents
            or not isinstance(self.tiers, tuple)
            or not all(
                _positive(n) for n in (self.unit_cents, self.lead_days, self.minimum_cartons)
            )
            or type(self.net_days) is not int
            or self.net_days < 0
        ):
            raise ValueError("invalid carton contract")
        seen = set()
        for vid, n in self.contents:
            if not vid.startswith(self.store_id + "/") or vid in seen or not _positive(n):
                raise ValueError("invalid carton contents")
            seen.add(vid)
        previous = self.minimum_cartons - 1
        discount = 0
        for minimum, bps in self.tiers:
            if not (
                _positive(minimum)
                and minimum > previous
                and _positive(bps)
                and discount < bps < 10000
            ):
                raise ValueError("invalid price breaks")
            previous, discount = minimum, bps

    def quote(self, cartons: int) -> "CartonQuote":
        return CartonQuote(self, cartons)

    def cover(self, needs: Mapping[str, int]) -> "CartonQuote | None":
        """Smallest legal carton count covering all of the buyer's stated needs."""
        if set(needs) - dict(self.contents).keys() or any(
            type(n) is not int or n < 0 for n in needs.values()
        ):
            raise ValueError("invalid size needs")
        count = max((needs.get(vid, 0) + qty - 1) // qty for vid, qty in self.contents)
        return self.quote(max(count, self.minimum_cartons)) if count else None


@dataclass(frozen=True, slots=True)
class CartonQuote:
    offer: CartonOffer
    cartons: int

    def __post_init__(self) -> None:
        if not _positive(self.cartons) or self.cartons < self.offer.minimum_cartons:
            raise ValueError("order below carton minimum")

    @property
    def discount_bps(self) -> int:
        return max((bps for n, bps in self.offer.tiers if n <= self.cartons), default=0)

    @property
    def unit_cents(self) -> int:
        # Round once per unit so invoices from split deliveries sum exactly.
        return max(1, (self.offer.unit_cents * (10000 - self.discount_bps) + 5000) // 10000)

    @property
    def quantities(self) -> dict[str, int]:
        return {vid: n * self.cartons for vid, n in self.offer.contents}

    @property
    def total_cents(self) -> int:
        return self.unit_cents * sum(self.quantities.values())

    def orders(self, placed: date) -> tuple[Order, ...]:
        """Use the runtime's stable one-line-per-variant-per-day identities."""
        return tuple(
            Order(
                f"{placed}/{vid}",
                vid,
                placed,
                n * self.cartons,
                Terms(self.unit_cents, n, n * self.offer.minimum_cartons, self.offer.lead_days),
            )
            for vid, n in self.offer.contents
        )


def carton_offer(seed: int, rows: Sequence[Variant]) -> CartonOffer:
    """Use all sizes of one style-colour, including out-of-stock sizes."""
    if not rows:
        raise ValueError("empty run")
    first = rows[0]
    if any(
        (v.store_id, v.supplier_id, v.style_id, v.color, v.cost_cents)
        != (first.store_id, first.supplier_id, first.style_id, first.color, first.cost_cents)
        for v in rows
    ):
        raise ValueError("mixed catalog runs")
    supplier = first.supplier_id
    key = f"carton-v1/{seed}/{first.store_id}/{supplier}"
    minimum = Random(key + "/minimum").choice((1, 2, 3))
    breaks = Random(key + "/tiers").choice(((), ((4, 500), (8, 1000)), ((6, 1000), (12, 1500))))
    sizes = tuple(
        (v.variant_id, Random(f"{key}/ratio/{v.variant_id}").choice((1, 1, 2, 3)))
        for v in sorted(rows, key=lambda v: v.variant_id)
    )
    return CartonOffer(
        first.store_id,
        supplier,
        sizes,
        first.cost_cents,
        supplier_terms(seed, supplier).lead_days,
        Random(key + "/net").choice((0, 15, 30, 60)),
        minimum,
        breaks,
    )


@dataclass(frozen=True, slots=True)
class TierComparison:
    """Cash and inventory consequences relative to the smallest covering purchase."""

    quote: CartonQuote
    excess: tuple[tuple[str, int], ...]
    extra_cents: int
    affordable: bool

    @property
    def excess_cents(self) -> int:
        return sum(qty for _, qty in self.excess) * self.quote.unit_cents


def compare_tiers(
    offer: CartonOffer, needs: Mapping[str, int], *, free_cents: int
) -> tuple[TierComparison, ...]:
    """Quote the minimum and each later break. No forecast or automatic approval."""
    if type(free_cents) is not int or free_cents < 0:
        raise ValueError("invalid buying budget")
    base = offer.cover(needs)
    if base is None:
        return ()
    quotes = [base, *(offer.quote(n) for n, _ in offer.tiers if n > base.cartons)]
    return tuple(
        TierComparison(
            quote=q,
            excess=tuple(
                (vid, n - needs.get(vid, 0))
                for vid, n in q.quantities.items()
                if n > needs.get(vid, 0)
            ),
            extra_cents=q.total_cents - base.total_cents,
            affordable=q.total_cents <= free_cents,
        )
        for q in quotes
    )


def carton_deliveries(
    seed: int,
    quote: CartonQuote,
    placed: date,
    *,
    override: Disruption | None = None,
    delay_probability: float = 0.25,
    split_probability: float = 0.2,
    cancel_probability: float = 0.05,
) -> tuple[tuple[str, Fulfillment], ...]:
    """Draw in whole cartons, then expand each event into the ledger's variant lines."""
    offer = quote.offer
    # The same style run on this day faces the same supplier under every price tier.
    key = f"carton/{placed}/{offer.supplier_id}/{offer.contents[0][0]}"
    carton = Order(
        key,
        offer.contents[0][0],
        placed,
        quote.cartons,
        Terms(quote.total_cents // quote.cartons, 1, offer.minimum_cartons, offer.lead_days),
    )
    events = deliveries(
        seed,
        offer.supplier_id,
        carton,
        override=override,
        delay_probability=delay_probability,
        split_probability=split_probability,
        cancel_probability=cancel_probability,
    )
    lines = quote.orders(placed)
    return tuple(
        (
            line.order_id,
            Fulfillment(
                line.order_id + event.event_id.removeprefix(key),
                event.due,
                event.received * line.terms.pack,
                event.cancelled * line.terms.pack,
            ),
        )
        for event in events
        for line in lines
    )
