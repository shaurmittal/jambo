"""A sale brings people in, in a run (world/sale_draws.py)."""

from dataclasses import replace
from datetime import date

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, business_days, world_store
from jambo_ml.simulate.world.sale_draws import LATER_DAYS

FIRST = date(2026, 1, 5)
OFF = WorldOptions(core_styles=True, goods=True, tag_price=True)


def shop(drawn: bool) -> WorldDemand:
    return world_store(42, 2, FIRST, 60, replace(OFF, sale_draws=drawn)).demand


def visits(demand: WorldDemand, sale: range) -> list[float]:
    """How many people each day can expect, with the whole shop 20% off on the days of the sale."""
    everything = {row.variant_id: 2000 for row in demand.rows}
    found = []
    for n, day in enumerate(business_days(demand.store, FIRST, 50)):
        demand.requests_for(day, everything if n in sale else {})
        found.append(sum(demand._traffic(day)))
    return found


def test_more_come_while_it_lasts_and_fewer_after() -> None:
    demand = shop(True)
    plain, sale = visits(demand, range(0)), visits(demand, range(5, 9))
    assert plain == visits(shop(False), range(5, 9))  # without it a sale is quiet at the door
    assert sale[:5] == plain[:5]
    assert all(new > old for old, new in zip(plain[5:9], sale[5:9], strict=True) if old)
    later = range(9, 9 + LATER_DAYS - 4)
    assert all(sale[n] < plain[n] for n in later if plain[n])
    assert sale[9 + LATER_DAYS :] == plain[9 + LATER_DAYS :]
    assert sum(sale) > sum(plain)


def test_a_second_run_of_the_same_shop_starts_with_no_memory() -> None:
    demand = shop(True)
    assert visits(demand, range(5, 9)) == visits(demand, range(5, 9))


def test_a_sale_that_never_ends_is_no_news() -> None:
    demand = shop(True)
    plain, always = visits(demand, range(0)), visits(demand, range(50))
    days = [n for n in range(50) if plain[n]]
    first, last = days[0], days[-1]
    assert always[first] / plain[first] > always[last] / plain[last]
