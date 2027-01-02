"""The same shoe from a second seller: who has it, at what price, and who goes there."""

from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world import spells
from jambo_ml.simulate.world.two_sellers import (
    ASKS_WHEN_OUT,
    LEAD_DAYS,
    LOOKS_AT_PRICES,
    PAYS_MORE,
    PRICE,
    SELLS_THROUGH_OTHERS,
    WITHOUT,
    WORTH_IT,
    LooksAround,
    SecondSeller,
    has_it,
    looks_around,
    second_seller,
    wholesaler_of,
)

BRANDS = [f"supplier-{n}" for n in range(400)]
SHOES = [(f"style-{n}", color) for n in range(20) for color in ("black", "tan")]
DAY = date(2026, 1, 5)


@pytest.fixture(scope="module")
def found() -> dict[str, list[SecondSeller | None]]:
    return {b: [second_seller(42, "store-1", b, shoe) for shoe in SHOES] for b in BRANDS}


@pytest.fixture(scope="module")
def owners() -> list[LooksAround]:
    return [looks_around(42, f"store-{n}") for n in range(4000)]


def test_some_brands_are_only_sold_by_themselves(found: dict) -> None:
    through = [b for b in BRANDS if wholesaler_of(42, b) is not None]
    assert len(through) / len(BRANDS) == pytest.approx(SELLS_THROUGH_OTHERS, abs=0.07)
    for brand, sellers in found.items():
        assert any(sellers) <= (brand in through)


def test_a_wholesaler_has_a_part_of_the_shoes_and_one_wait_for_all(found: dict) -> None:
    parts = []
    for brand, sellers in found.items():
        there = [seller for seller in sellers if seller is not None]
        if wholesaler_of(42, brand) is None:
            continue
        parts.append(len(there) / len(sellers))
        assert len({seller.supplier_id for seller in there}) <= 1
        assert len({seller.lead_days for seller in there}) <= 1
    assert mean(parts) == pytest.approx(0.5, abs=0.06)
    assert min(parts) < 0.3 and max(parts) > 0.7
    days = {s.lead_days for sellers in found.values() for s in sellers if s is not None}
    assert min(days) == LEAD_DAYS[0] and max(days) == LEAD_DAYS[1]


def test_its_price_is_more_often_above_the_brands(found: dict) -> None:
    prices = [s.price for sellers in found.values() for s in sellers if s is not None]
    assert PRICE[0] <= min(prices) < 0.9 and 1.25 < max(prices) <= PRICE[1]
    assert 1.05 < median(prices) < 1.1
    assert 0.1 < mean(price < 1 for price in prices) < 0.3
    assert SecondSeller("wholesaler", 0.9, 3).cents(5005) == 4504
    assert SecondSeller("wholesaler", 0.1, 3).cents(1) == 1


def test_most_owners_ask_when_the_brand_is_out_and_fewer_compare(owners: list) -> None:
    compares = [o.worth_it for o in owners if o.worth_it is not None]
    asks = [o.pays for o in owners if o.pays is not None]
    assert len(compares) / len(owners) == pytest.approx(LOOKS_AT_PRICES, abs=0.03)
    assert len(asks) / len(owners) == pytest.approx(ASKS_WHEN_OUT, abs=0.03)
    assert WORTH_IT[0] <= min(compares) and max(compares) <= WORTH_IT[1]
    assert PAYS_MORE[0] <= min(asks) and max(asks) <= PAYS_MORE[1]
    both = sum(o.worth_it is not None and o.pays is not None for o in owners) / len(owners)
    assert both == pytest.approx(LOOKS_AT_PRICES * ASKS_WHEN_OUT, abs=0.03)


def test_what_takes_an_owner_there() -> None:
    owner = LooksAround(worth_it=0.1, pays=1.2)
    cheap, near, dear, far = (SecondSeller("w", p, 3) for p in (0.9, 0.95, 1.2, 1.25))
    assert [owner.goes_there(s, brand_is_out=False) for s in (cheap, near, dear)] == [1, 0, 0]
    assert [owner.goes_there(s, brand_is_out=True) for s in (cheap, near, dear, far)] == [
        1,
        1,
        1,
        0,
    ]
    never = LooksAround(worth_it=None, pays=None)
    assert not any(never.goes_there(cheap, brand_is_out=out) for out in (True, False))
    # Who only looks for a price does not think of it when the brand is out, and the other way.
    assert not LooksAround(0.1, None).goes_there(cheap, brand_is_out=True)
    assert not LooksAround(None, 1.2).goes_there(cheap, brand_is_out=False)


def test_a_wholesaler_runs_out_and_has_it_again() -> None:
    seller = SecondSeller("wholesaler-of-supplier-1", 1.0, 3)
    days = [DAY + timedelta(n) for n in range(2000)]
    sizes = [f"variant-{n}" for n in range(30)]
    there = {name: [has_it(42, seller, name, day) for day in days] for name in sizes}
    assert mean(map(mean, there.values())) == pytest.approx(1 - mean(WITHOUT), abs=0.05)
    assert all(0.3 < mean(own) < 0.9 for own in there.values())
    # Two sizes do not go and come together, and it is gone for weeks and not for a day.
    assert there[sizes[0]] != there[sizes[1]]
    changes = [sum(a != b for a, b in zip(own, own[1:], strict=False)) for own in there.values()]
    assert 20 < mean(changes) < 100


def test_nothing_hangs_on_what_was_asked_before(found: dict) -> None:
    seller = next(s for sellers in found.values() for s in sellers if s is not None)
    days = [DAY + timedelta(n) for n in range(0, 900, 7)]
    first = [has_it(42, seller, "variant-1", day) for day in days]
    spells.forget()
    again = [has_it(42, seller, "variant-1", day) for day in reversed(days)]
    assert first == again[::-1]
    assert looks_around(42, "store-1") == looks_around(42, "store-1")


def test_every_name_has_a_draw_of_its_own(found: dict) -> None:
    def prices(seed: int, store: str) -> list[float | None]:
        got = [second_seller(seed, store, b, shoe) for b in BRANDS[:60] for shoe in SHOES[:4]]
        return [None if s is None else s.price for s in got]

    here = prices(42, "store-1")
    assert here != prices(7, "store-1")
    there = prices(42, "store-2")
    both = [(a, b) for a, b in zip(here, there, strict=True) if a is not None and b is not None]
    assert both and all(a != b for a, b in both)
    # But who is sold elsewhere is the brand's own matter, in every shop the same.
    lead = {
        b: {
            s.lead_days
            for store in ("store-1", "store-2", "store-3")
            for shoe in SHOES
            if (s := second_seller(42, store, b, shoe)) is not None
        }
        for b in BRANDS[:60]
    }
    assert all(len(days) <= 1 for days in lead.values()) and any(lead.values())
    assert len({looks_around(42, f"store-{n}").pays for n in range(50)}) > 20


def test_nonsense_is_refused() -> None:
    for wrong in (("", 1.0, 3), ("w", 0.0, 3), ("w", float("nan"), 3), ("w", 1.0, 0)):
        with pytest.raises(ValueError, match="impossible second seller"):
            SecondSeller(*wrong)
    for wrong in ((1.0, None), (-0.1, None), (None, 0.0), (None, 11.0)):
        with pytest.raises(ValueError, match="impossible owner"):
            LooksAround(*wrong)
    for ask in (
        lambda: wholesaler_of(42, " "),
        lambda: looks_around(42, ""),
    ):
        with pytest.raises(ValueError, match="missing identity"):
            ask()
