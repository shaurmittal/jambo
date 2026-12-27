"""Owners who may take a supplier's mixed-size carton (ml/docs/world/SUPPLIERS.md).

A carton holds every size of one style and colour in a fixed ratio. With cartons on, an owner who
is about to order two or more of those sizes looks at the supplier's quotes too, and takes the
cheapest one only when it costs no more than the ordinary orders it stands in for.
"""

from datetime import date

from jambo_ml.simulate.assembly_buying_rules import cartons_instead
from jambo_ml.simulate.world.buying import Plan
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supply import Order

MONDAY = date(2026, 1, 5)


# --- The rule, one evening at a time ---

SMALL, MIDDLE, LARGE = (f"store-1/style-0/black/{size}" for size in ("S", "M", "L"))
OTHER = "store-1/style-1/black/S"
CARTON = CartonOffer(
    store_id="store-1",
    supplier_id="supplier-0",
    contents=((SMALL, 1), (MIDDLE, 2), (LARGE, 1)),
    unit_cents=1000,
    lead_days=7,
    net_days=15,
    minimum_cartons=1,
    tiers=((4, 500), (8, 1000)),
)


# The only size of its style and colour.
LONE = CartonOffer("store-1", "supplier-0", ((OTHER, 1),), 1000, 7, 0, 1)


def evening(units: dict[str, int], *, left: int = 0, deferred: tuple[str, ...] = ()) -> Plan:
    """What the owner would order by the usual way, with this much money left after it."""
    orders = tuple(
        Order(f"{MONDAY}/{variant}", variant, MONDAY, n, Terms(1000))
        for variant, n in units.items()
    )
    spent = sum(units.values()) * 1000
    return Plan(spent + left, left, orders, deferred, (), ())


def offers(offer: CartonOffer = CARTON) -> dict[str, CartonOffer]:
    return {variant: offer for variant, _ in offer.contents}


def test_a_quote_that_costs_no_more_takes_the_place_of_the_orders() -> None:
    # Three cartons hold just what is wanted, for the same money.
    usual = evening({SMALL: 3, OTHER: 2, MIDDLE: 6, LARGE: 3}, left=700)
    chosen = cartons_instead(usual, offers() | offers(LONE))
    assert chosen.quotes == (CartonQuote(CARTON, 3),)
    assert [order.variant_id for order in chosen.orders] == [OTHER]
    # The money for the quote is what the twelve orders would have cost, and what was left.
    assert chosen.free_cents == 12_700


def test_a_quote_that_costs_a_cent_more_is_left_alone() -> None:
    # The third carton brings one large size nobody asked for.
    usual = evening({SMALL: 3, MIDDLE: 6, LARGE: 2}, left=1_000_000)
    chosen = cartons_instead(usual, offers())
    assert chosen.quotes == ()
    assert chosen.orders == usual.orders
    assert chosen.free_cents == 1_000_000


def test_a_price_break_can_pay_for_units_nobody_asked_for() -> None:
    # Eight cartons at 10% off are 32 units for 28,800 cents. The orders are 30 for 30,000.
    usual = evening({SMALL: 7, MIDDLE: 16, LARGE: 7})
    (quote,) = cartons_instead(usual, offers()).quotes
    assert (quote.cartons, quote.total_cents) == (8, 28_800)


def test_one_size_alone_is_never_bought_in_cartons() -> None:
    assert cartons_instead(evening({OTHER: 5}), offers(LONE)).quotes == ()


def test_a_carton_takes_its_sizes_off_the_list_of_what_was_put_off() -> None:
    # The money did not reach the large size. At half price eight cartons bring it as well.
    usual = evening({SMALL: 8, MIDDLE: 16}, deferred=(LARGE, OTHER))
    assert cartons_instead(usual, offers()).deferred == (LARGE, OTHER)
    half = CartonOffer("store-1", "supplier-0", CARTON.contents, 1000, 7, 15, 1, ((8, 5000),))
    chosen = cartons_instead(usual, offers(half))
    assert [quote.cartons for quote in chosen.quotes] == [8]
    assert chosen.deferred == (OTHER,)


def test_an_evening_without_orders_has_no_cartons() -> None:
    chosen = cartons_instead(evening({}, left=5), {})
    assert (chosen.quotes, chosen.orders, chosen.free_cents) == ((), (), 5)


def test_the_quotes_of_an_evening_fit_in_the_money_they_free() -> None:
    second = CartonOffer("store-1", "supplier-1", ((OTHER, 1), (OTHER + "2", 1)), 1000, 7, 0, 1)
    usual = evening({SMALL: 3, OTHER: 4, MIDDLE: 6, OTHER + "2": 4, LARGE: 3})
    chosen = cartons_instead(usual, offers() | offers(second))
    assert [quote.offer for quote in chosen.quotes] == [CARTON, second]
    assert sum(quote.total_cents for quote in chosen.quotes) == chosen.free_cents == 20_000
