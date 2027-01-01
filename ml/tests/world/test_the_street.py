"""Good and bad times, the shops around, and the hours of a door (docs/world/THE-STREET.md)."""

from collections.abc import Callable
from datetime import date, timedelta
from math import log
from statistics import mean

import pytest

from jambo_ml.simulate.world import economy as eco
from jambo_ml.simulate.world import known_dates as dates
from jambo_ml.simulate.world import neighbours as near
from jambo_ml.simulate.world import opening_hours as door
from jambo_ml.simulate.world.owner_types import OwnerType

FIRST = date(2026, 1, 5)
START = date(2026, 6, 1)
DAY = timedelta(days=1)
SHOPS = [f"store-{n}" for n in range(1500)]


# --- Good and bad times ---


def test_slumps_last_as_long_and_come_as_often_as_since_1945() -> None:
    found = [spell for seed in range(200) for spell in eco.slumps(seed)]
    months = [(spell.ends - spell.begins).days / eco.A_MONTH for spell in found]
    assert 5.9 < min(months) and max(months) < 18.1
    days = [FIRST + timedelta(days=30 * n) for n in range(40)]
    falling = [
        any(s.begins <= day < s.ends for s in eco.slumps(seed))
        for seed in range(300)
        for day in days
    ]
    assert 0.10 < mean(falling) < 0.20  # 0.127 of all months since 1945


def test_a_slump_is_worst_at_its_end_and_is_made_good() -> None:
    spell = next(s for s in eco.slumps(7) if s.begins >= FIRST)
    at = {d: eco.times(7, "USD", d) for d in (spell.begins, spell.ends)}
    assert at[spell.begins] >= 0
    assert at[spell.ends] == pytest.approx(-spell.depth)
    over = spell.ends + timedelta(days=spell.recovers_days)
    assert eco.times(7, "USD", over) == pytest.approx(0)
    levels = [
        eco.times(7, "USD", spell.begins + n * DAY) for n in range((over - spell.begins).days)
    ]
    assert min(levels) == pytest.approx(-spell.depth)
    assert all(abs(a - b) < 0.01 for a, b in zip(levels, levels[1:], strict=False))
    half = spell.begins + (spell.ends - spell.begins) / 2
    before = eco.times(7, "USD", spell.begins)
    assert eco.times(7, "USD", half) == pytest.approx(before / 2 - spell.depth / 4, abs=0.002)


def test_every_day_of_80_years_has_a_level_without_a_jump() -> None:
    for seed in range(4):
        days = [date(1990, 1, 1) + n * DAY for n in range(0, 29000, 5)]
        levels = [eco.times(seed, "USD", day) for day in days]
        assert -eco.DEPTH[1] <= min(levels) and max(levels) <= eco.BEST[1]
        assert max(abs(a - b) for a, b in zip(levels, levels[1:], strict=False)) < 0.02


def test_canada_shares_the_slump_and_not_all_of_it() -> None:
    parts = []
    for seed in range(60):
        spell = next(s for s in eco.slumps(seed) if s.begins >= FIRST)
        parts.append(eco.times(seed, "CAD", spell.ends) / eco.times(seed, "USD", spell.ends))
    assert min(parts) >= eco.CANADA[0] and max(parts) <= eco.CANADA[1]
    assert max(parts) - min(parts) > 0.4


def test_bad_times_bring_fewer_people_who_mind_prices_more() -> None:
    spell = next(s for s in eco.slumps(7) if s.begins >= FIRST)
    rule = eco.Economy(1.0, 0.7)
    comes = eco.share_that_comes_out(rule, 7, "USD", spell.ends)
    assert log(comes) == pytest.approx(-0.7 * spell.depth)
    assert eco.minds_prices(rule, 7, "USD", spell.ends) == pytest.approx(1.5 * spell.depth)
    gains = eco.Economy(-0.5, 0.7)
    assert eco.share_that_comes_out(gains, 7, "USD", spell.ends) > 1
    # Those who come to it used to buy somewhere dearer, so they mind a price as well.
    assert eco.minds_prices(gains, 7, "USD", spell.ends) == pytest.approx(0.75 * spell.depth)


def test_the_town() -> None:
    news = eco.TownNews("an employer leaves", START, -0.2, 100, START + 400 * DAY)
    rule = eco.Economy(1.0, 0.7, (news,))
    at = [eco.of_the_town(rule, START + n * DAY) for n in (-1, 49, 99, 399, 449, 499, 900)]
    assert at == pytest.approx([1, 0.9, 0.8, 0.8, 0.9, 1, 1])


def test_what_shops_draw_of_the_economy() -> None:
    drawn = [eco.economy(42, shop, FIRST) for shop in SHOPS]
    assert drawn == [eco.economy(42, shop, FIRST) for shop in SHOPS]
    assert mean(rule.reach <= 0 for rule in drawn) == pytest.approx(eco.GAINS, abs=0.03)
    for what, (chance, sizes) in eco.TOWN.items():
        news = [n for rule in drawn for n in rule.town if n.what == what]
        assert len(news) / len(SHOPS) == pytest.approx(chance, abs=0.03)
        assert all(sizes[0] <= n.size <= sizes[1] for n in news)


# --- The shops around ---


def quiet(*changes: near.Change) -> near.Neighbours:
    return near.Neighbours(changes, 0, 0.0, 0.0)


def comes(around: near.Neighbours, *days: int) -> list[float]:
    return [near.share_that_comes_by(1, "store-1", around, START + n * DAY) for n in days]


def test_a_rival_that_opens_takes_most_while_it_is_new() -> None:
    change = near.Change(near.OPENS, START, -0.1, 1, new_days=30, while_new=2.0, minds=0.2)
    assert comes(quiet(change), -1, 0, 29, 30, 900) == pytest.approx([1, 0.8, 0.8, 0.9, 0.9])
    assert near.minds_a_rival(quiet(change), START - DAY) == 0
    assert near.minds_a_rival(quiet(change), START) == 0.2


def test_a_rival_that_opened_may_sell_out_and_be_gone() -> None:
    ends = START + 300 * DAY
    change = near.Change(
        near.OPENS, START, -0.1, 1, ends=ends, sells_out_days=40, sells_out=0.2, minds=0.2
    )
    assert comes(quiet(change), 259, 260, 299, 300) == pytest.approx([0.9, 0.72, 0.72, 1])
    assert near.minds_a_rival(quiet(change), ends) == 0


def test_a_rival_that_closes_hurts_first_and_helps_afterwards() -> None:
    change = near.Change(near.CLOSES, START, 0.1, 100, sells_out_days=50, sells_out=0.2)
    assert comes(quiet(change), -51, -50, -1, 49, 99, 500) == pytest.approx(
        [1, 0.8, 0.8, 1.05, 1.1, 1.1]
    )


def test_a_large_shop_that_closes_is_a_slow_loss() -> None:
    change = near.Change(near.DRAW_CLOSES, START, -0.2, 365)
    found = comes(quiet(change), 0, 29, 364, 800)
    assert found[0] > 0.99 and 0.97 < found[1] < 1 and found[2:] == pytest.approx([0.8, 0.8])


def test_sales_of_the_others_end_and_a_closed_shop_holds_none() -> None:
    around = near.Neighbours((), 3, 1.0, 0.1)
    found = [near.share_that_comes_by(1, "s", around, START + n * DAY) for n in range(280)]
    assert set(map(lambda x: round(x, 6), found)) <= {1.0, 0.9, 0.81, 0.729}
    assert 0.2 < mean(share < 1 for share in found) < 0.95
    closed = tuple(near.Change(near.CLOSES, START, 0.1, 10**6) for _ in range(3))
    after = [
        near.share_that_comes_by(1, "s", near.Neighbours(closed, 3, 1.0, 0.1), START + n * DAY)
        for n in range(1, 280)
    ]
    assert min(after) >= 1


def test_what_happens_around_shops() -> None:
    drawn = [near.neighbours(42, shop, FIRST) for shop in SHOPS]
    assert drawn == [near.neighbours(42, shop, FIRST) for shop in SHOPS]
    alone = mean(around.rivals == 0 for around in drawn)
    for what, (chance, _) in near.KINDS.items():
        here = mean(any(c.what == what for c in around.changes) for around in drawn)
        assert here == pytest.approx(chance * (1 - alone if what == near.CLOSES else 1), abs=0.03)
    opened = [c for around in drawn for c in around.changes if c.what == near.OPENS]
    assert mean(c.size > 0 for c in opened) == pytest.approx(near.BRINGS_PEOPLE, abs=0.05)
    assert mean(c.ends is not None for c in opened) == pytest.approx(near.FAILS, abs=0.07)
    # Over a year the street gives and takes, and nobody is left with hardly anybody.
    after = [
        near.share_that_comes_by(42, shop, around, FIRST + 500 * DAY)
        for shop, around in zip(SHOPS, drawn, strict=True)
    ]
    assert 0.9 < mean(after) < 1.01 and min(after) >= 0.3 and max(after) > 1.05


# --- The hours of a door ---


def test_people_who_find_it_shut_come_in_part_at_another_hour() -> None:
    visits = (1.0, 2.0, 3.0, 4.0)
    assert door.visits_when_open(visits, 0, 0, 0.5) == visits
    found = door.visits_when_open(visits, 1, 1, 0.5)
    assert found[0] == found[3] == 0
    assert sum(found) == pytest.approx(5 + 0.5 * 5)
    assert found[2] / found[1] == pytest.approx(1.5)
    assert door.visits_when_open((0.0, 0.0, 0.0), 1, 0, 0.5) == (0.0, 0.0, 0.0)


def test_short_sundays_short_winters_and_slips() -> None:
    rule = door.OpeningHours(2, 1, 1, 0.0, 0.5)
    sunday, monday = date(2026, 6, 7), date(2026, 6, 8)
    assert door.shut_hours(1, "s", rule, sunday, 10) == (2, 1)
    assert door.shut_hours(1, "s", rule, monday, 10) == (0, 0)
    assert door.shut_hours(1, "s", rule, date(2026, 1, 7), 10) == (0, 0)
    assert door.shut_hours(1, "s", rule, date(2026, 1, 8), 10) == (0, 1)
    assert door.shut_hours(1, "s", rule, date(2026, 2, 28), 10) == (0, 1)
    assert door.shut_hours(1, "s", rule, sunday, 6) == (2, 0)  # some hours are left
    late = door.OpeningHours(0, 0, 0, 0.1, 0.5)
    days = [door.shut_hours(1, "s", late, FIRST + n * DAY, 10) for n in range(4000)]
    assert mean(day != (0, 0) for day in days) == pytest.approx(0.1, abs=0.02)
    assert all(sum(day) <= door.SLIP_HOURS[1] for day in days)


def test_careless_owners_come_late_more_often() -> None:
    def slips(careful: float) -> float:
        owner = OwnerType(careful)
        return mean(door.opening_hours(42, shop, owner).slips for shop in SHOPS)

    assert slips(-1.5) > 1.5 * slips(1.5)
    plain = [door.opening_hours(42, shop) for shop in SHOPS]
    assert mean(rule.sunday_later > 0 for rule in plain) == pytest.approx(0.55, abs=0.04)
    assert max(rule.slips for rule in plain) <= door.SLIPS


@pytest.mark.parametrize(
    "wrong",
    [
        lambda: eco.Economy(9.0, 0.5),
        lambda: eco.TownNews("x", START, -1.0, 10, None),
        lambda: eco.TownNews("x", START, 0.1, 10, START),
        lambda: near.Change("a fair", START, 0.1, 1),
        lambda: near.Change(near.OPENS, START, -0.1, 1, ends=START),
        lambda: door.OpeningHours(-1, 0, 0, 0.0, 0.5),
    ],
)
def test_what_cannot_be_is_refused(wrong: Callable[[], object]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        wrong()


# --- Dates that everybody knows ---


def test_the_dates_of_a_shop_come_back_every_year() -> None:
    fair = dates.Fair("street fair", 24, 2, 1.5)
    rule = dates.KnownDates(3, 0.4, 0.5, 0.1, 0.1, (fair,))
    on = {d: dates.names_of(rule, d) for d in (date(2026, 1, 1) + n * DAY for n in range(730))}
    assert [d for d, names in on.items() if dates.TAX_HOLIDAY in names] == [
        *(date(2026, 8, 7) + n * DAY for n in range(3)),
        *(date(2027, 8, 6) + n * DAY for n in range(3)),
    ]
    assert [d for d, names in on.items() if "street fair" in names] == [
        *(date(2026, 6, 13) + n * DAY for n in range(2)),
        *(date(2027, 6, 19) + n * DAY for n in range(2)),
    ]
    assert dates.share_that_comes_on(rule, 1, date(2026, 6, 13)) == pytest.approx(1.5)
    assert dates.share_that_comes_on(rule, 1, date(2026, 6, 15)) == 1


def test_a_tax_holiday_takes_a_part_from_the_weeks_around_it() -> None:
    for days in (3, 7):
        rule = dates.KnownDates(days, 0.4, 0.5, 0.0, 0.0, ())
        july = [dates.share_that_comes_on(rule, 1, date(2026, 7, 1) + n * DAY) for n in range(80)]
        assert max(july) == pytest.approx(1.4)
        assert sum(july) - 80 == pytest.approx(0.4 * days * 0.5)


def test_easter_moves_and_the_people_with_it() -> None:
    rule = dates.KnownDates(0, 0.0, 0.0, 0.2, 0.0, ())

    def more(year: int, month: int) -> float:
        days = [date(year, month, n) for n in range(1, 31)]
        return sum(dates.share_that_comes_on(rule, 1, day) for day in days) - 30

    assert more(2027, 3) > 3 and more(2027, 4) == pytest.approx(0)  # Easter is on 28 March
    assert more(2028, 4) > 2.8 and more(2028, 3) < 0.4  # and on 16 April


def test_refunds_are_late_for_everybody_or_nobody() -> None:
    rule = dates.KnownDates(0, 0.0, 0.0, 0.0, 0.1, ())
    first = {
        seed: next(
            d
            for d in (date(2026, 2, 1) + n * DAY for n in range(60))
            if dates.share_that_comes_on(rule, seed, d) > 1
        )
        for seed in range(300)
    }
    assert set(first.values()) == {date(2026, 2, 16), date(2026, 3, 2)}
    assert mean(d.month == 3 for d in first.values()) == pytest.approx(0.15, abs=0.06)


def test_what_shops_draw_of_the_dates() -> None:
    here = [dates.known_dates(42, shop, "USD") for shop in SHOPS]
    assert mean(rule.tax_days > 0 for rule in here) == pytest.approx(0.35, abs=0.04)
    assert mean(rule.refund_lift > 0 for rule in here) == pytest.approx(0.6, abs=0.04)
    assert mean(bool(rule.fairs) for rule in here) == pytest.approx(0.6, abs=0.04)
    north = [dates.known_dates(42, shop, "CAD") for shop in SHOPS]
    assert not any(rule.tax_days or rule.refund_lift for rule in north)
    assert [rule.fairs for rule in north] == [rule.fairs for rule in here]
    with pytest.raises(ValueError, match="impossible"):
        dates.KnownDates(3, -0.1, 0.0, 0.0, 0.0, ())
