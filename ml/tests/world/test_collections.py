"""New styles through the year: a store's habit, its collection days and what they bring."""

from collections import Counter
from dataclasses import asdict, replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.collections import (
    Collection,
    CollectionRule,
    arrival_days,
    collection_rule,
    collections_in_run,
)

SEED = 42
MONDAY = date(2026, 1, 5)
YEAR = 365
A_DAY = timedelta(days=1)
RULE = CollectionRule(a_year=4, renewed_share=0.5, first_day_of_year=40, notice_days=30)


def rule_of(index: int, seed: int = SEED) -> CollectionRule:
    return collection_rule(seed, f"store-{index}")


# --- The habit of a store ---


def test_every_draw_is_inside_its_range_and_differs_from_store_to_store() -> None:
    rules = [rule_of(index) for index in range(500)]
    assert all(0.10 <= rule.renewed_share <= 0.80 for rule in rules)
    assert all(1 <= rule.first_day_of_year <= 365 for rule in rules)
    assert all(type(rule.notice_days) is int and 30 <= rule.notice_days <= 120 for rule in rules)
    assert len({rule.renewed_share for rule in rules}) == 500
    assert len({rule.first_day_of_year for rule in rules}) > 200
    assert len({rule.notice_days for rule in rules}) > 80


def test_every_number_of_collections_a_year_is_there_and_none_is_rare() -> None:
    counts = Counter(rule_of(index).a_year for index in range(500))
    assert set(counts) == {0, 1, 2, 4, 6}
    assert 0.15 * 500 <= counts[0] <= 0.25 * 500
    assert min(counts.values()) >= 0.10 * 500


def test_a_rule_follows_from_the_seed_and_the_store_alone() -> None:
    assert rule_of(3) == rule_of(3)
    assert rule_of(3) != rule_of(4)
    assert rule_of(3) != rule_of(3, seed=7)
    with pytest.raises(ValueError, match="store"):
        collection_rule(SEED, " ")


@pytest.mark.parametrize(
    "change",
    [
        {"a_year": 3},
        {"a_year": True},
        {"renewed_share": 1.2},
        {"first_day_of_year": 0},
        {"first_day_of_year": 366},
        {"notice_days": 0},
        {"notice_days": 30.0},
    ],
)
def test_an_impossible_rule_is_refused(change: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="collection rule"):
        replace(RULE, **change)


# --- The days ---


def test_the_days_follow_the_calendar_at_even_steps() -> None:
    # Day 40 is February 9. Steps of 91.25 days, rounded down, give days 131, 222 and 313.
    days = arrival_days(RULE, date(2026, 1, 1) - 60 * A_DAY, 60 + YEAR)
    assert days == (date(2026, 2, 9), date(2026, 5, 11), date(2026, 8, 10), date(2026, 11, 9))


def test_no_collection_comes_in_the_first_60_days() -> None:
    first = date(2026, 5, 11)
    # Day 60 still belongs to the launches of the opening range. The day after does not.
    assert first not in arrival_days(RULE, first - 60 * A_DAY, YEAR)
    assert first in arrival_days(RULE, first - 61 * A_DAY, YEAR)


def test_a_run_has_the_collections_the_store_hears_of_by_its_last_day() -> None:
    launch = date(2026, 5, 11)
    start = launch - 100 * A_DAY
    # The store hears of it 30 days ahead, on day 71 of this run. It launches on day 101.
    assert arrival_days(RULE, start, 70) == ()
    for days in (71, 72, 100, 101, 102):
        assert arrival_days(RULE, start, days) == (launch,)
    # With long notice it knows of one before the run, even when the run is a single day.
    assert arrival_days(replace(RULE, notice_days=120), start, 1) == (launch,)


def test_a_collection_of_the_year_after_the_run_is_there_when_the_store_has_heard_of_it() -> None:
    # February 9, 2027 less 60 days is December 11, 2026.
    rule = replace(RULE, notice_days=60)
    heard, launch = date(2026, 12, 11), date(2027, 2, 9)
    days = (heard - MONDAY).days + 1
    assert launch in arrival_days(rule, MONDAY, days)
    assert launch not in arrival_days(rule, MONDAY, days - 1)


def test_a_run_of_two_years_has_its_collections_on_the_same_days_of_both_years() -> None:
    for index in range(60):
        rule = rule_of(index)
        days = arrival_days(rule, MONDAY, 730)
        late = {(day.month, day.day) for day in days if day.year == 2026}
        again = {(day.month, day.day) for day in days if day.year == 2027}
        assert late <= again
        assert len(again) == rule.a_year  # all of 2027 is in the run
        # Of the days of 2027, only those of the first 60 days are missing in 2026.
        assert all(date(2026, *day) <= MONDAY + 60 * A_DAY for day in again - late)


def test_a_leap_year_moves_no_collection_to_another_date() -> None:
    days = arrival_days(RULE, date(2026, 10, 1), 3 * YEAR)
    by_year = {year: [(d.month, d.day) for d in days if d.year == year] for year in (2027, 2028)}
    assert by_year[2027] == by_year[2028] != []


def test_a_store_that_never_renews_has_no_days() -> None:
    assert arrival_days(replace(RULE, a_year=0), MONDAY, 730) == ()


# --- How many styles ---


def test_a_whole_year_brings_the_renewed_share_spread_evenly() -> None:
    for index in range(200):
        rule = rule_of(index)
        # A run of this many days hears of every collection of one year exactly once.
        days = 61 + YEAR - rule.notice_days
        for styles in (2, 7, 24, 120):
            made = collections_in_run(SEED, f"store-{index}", rule, styles, MONDAY, days)
            wanted = round(styles * rule.renewed_share) if rule.a_year else 0
            assert sum(c.styles for c in made) == wanted
            counts = [c.styles for c in made]
            assert all(count > 0 for count in counts)
            if wanted >= rule.a_year > 0:
                assert len(made) == rule.a_year
                assert max(counts) - min(counts) <= 1


def test_the_left_over_styles_do_not_always_go_to_the_first_collection() -> None:
    larger = Counter()
    days = 61 + YEAR - RULE.notice_days
    for index in range(200):
        made = collections_in_run(SEED, f"store-{index}", RULE, 10, MONDAY, days)
        larger.update(c.day for c in made if c.styles == 2)  # 5 styles over 4 collections
    assert len(larger) == 4
    assert min(larger.values()) > 25


def test_a_shorter_run_has_the_first_collections_of_the_longer_one() -> None:
    whole = collections_in_run(SEED, "store-1", RULE, 24, MONDAY, 730)
    assert len(whole) == 7
    for days in (1, 100, 200, 365, 500):
        last = MONDAY + (days - 1) * A_DAY
        part = collections_in_run(SEED, "store-1", RULE, 24, MONDAY, days)
        assert part == tuple(c for c in whole if c.day - RULE.notice_days * A_DAY <= last)
    assert all(isinstance(c, Collection) for c in whole)


# --- The catalog ---


def both(
    index: int, days: int = YEAR, styles: int | None = None, seed: int = SEED, **more: bool
) -> tuple[tuple, tuple]:
    store = business(seed, index)
    usual = catalog(seed, store, MONDAY, styles, **more)
    return usual, catalog(seed, store, MONDAY, styles, days=days, collections=True, **more)


def test_switched_off_the_catalog_is_the_one_it_was() -> None:
    for index in range(12):
        store = business(SEED, index)
        for styles in (None, 24):
            usual = catalog(SEED, store, MONDAY, styles)
            assert catalog(SEED, store, MONDAY, styles, days=YEAR, collections=False) == usual
            assert all(row.announced is None for row in usual)


@pytest.mark.parametrize("own_range", [False, True])
@pytest.mark.parametrize("informed", [False, True])
def test_the_opening_range_stays_row_for_row(own_range: bool, informed: bool) -> None:
    longer = 0
    for index in range(24):
        usual, on = both(index, own_range=own_range, informed_opening=informed)
        assert on[: len(usual)] == usual
        longer += len(on) > len(usual)
    assert longer > 12


def test_the_added_styles_go_on_counting_and_launch_on_the_stores_collection_days() -> None:
    for index in range(40):
        usual, on = both(index)
        opening = len({row.style_id for row in usual})
        added = on[len(usual) :]
        store_id = f"store-{index}"
        made = collections_in_run(SEED, store_id, rule_of(index), opening, MONDAY, YEAR)
        # The styles in order, each with the day of its collection.
        expected = [c.day for c in made for _ in range(c.styles)]
        numbers = list(dict.fromkeys(row.style_id for row in added))
        assert numbers == [f"style-{opening + n}" for n in range(len(expected))]
        launches = {row.style_id: row.launch for row in added}
        assert [launches[style] for style in numbers] == expected
        for row in added:
            assert row.launch == launches[row.style_id]  # all its colours on one day
            assert row.launch > MONDAY + 60 * A_DAY
            assert row.launch - rule_of(index).notice_days * A_DAY < MONDAY + YEAR * A_DAY
            assert row.opening_units == 0
        assert len({row.variant_id for row in on}) == len(on)


def test_an_added_style_is_drawn_like_any_other() -> None:
    styles: dict[tuple[str, str], list] = {}
    for index in range(80):
        usual, on = both(index)
        labels = {row.size_index: row.size for row in usual}
        for row in on[len(usual) :]:
            styles.setdefault((row.store_id, row.style_id), []).append(row)
            assert labels.get(row.size_index, row.size) == row.size
    assert len(styles) > 200
    colours, sizes = Counter(), Counter()
    for rows in styles.values():
        assert len({(row.supplier_id, row.cost_cents, row.price_cents) for row in rows}) == 1
        assert 500 <= rows[0].cost_cents <= 12000
        assert 1.34 < rows[0].price_cents / rows[0].cost_cents < 3.51
        names = list(dict.fromkeys(row.color for row in rows))
        assert names == ["black", "blue", "sand"][: len(names)]
        colours[len(names)] += 1
        sizes.update(Counter(row.color for row in rows).values())
    assert set(colours) == {1, 2, 3} and min(colours.values()) > len(styles) / 5
    assert len(sizes) > 3  # some leave sizes out
    assert {rows[0].supplier_id for rows in styles.values()} == {f"supplier-{n}" for n in range(4)}
    assert len({rows[0].cost_cents for rows in styles.values()}) > 0.9 * len(styles)


def test_the_store_hears_of_a_style_its_notice_ahead() -> None:
    from_the_start = later = 0
    for index in range(40):
        usual, on = both(index)
        for row in on[len(usual) :]:
            heard = row.launch - rule_of(index).notice_days * A_DAY
            if heard <= MONDAY:
                assert row.announced is None
                from_the_start += 1
            else:
                assert row.announced == heard
                later += 1
    assert from_the_start and later


def test_a_store_that_never_renews_keeps_its_catalog() -> None:
    never = [index for index in range(40) if rule_of(index).a_year == 0]
    assert never
    for index in never:
        usual, on = both(index, days=730)
        assert on == usual


def test_a_shorter_run_has_the_first_rows_of_the_longer_one() -> None:
    for index in range(16):
        _, short = both(index, days=200)
        _, long = both(index, days=YEAR)
        assert long[: len(short)] == short
        assert all(row.announced >= MONDAY + 200 * A_DAY for row in long[len(short) :])


@pytest.mark.parametrize(
    "wrong",
    [
        {"collections": True},
        {"collections": 1, "days": YEAR},
        {"collections": True, "days": 0},
        {"collections": True, "days": 30.0},
        {"collections": False, "days": True},
    ],
)
def test_the_two_arguments_are_checked(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="days|collections"):
        catalog(SEED, business(SEED, 0), MONDAY, None, **wrong)


def test_the_rule_can_be_written_down() -> None:
    assert asdict(RULE) == {
        "a_year": 4,
        "renewed_share": 0.5,
        "first_day_of_year": 40,
        "notice_days": 30,
    }


# --- A steady start ---


def starts(index: int, steady: bool, **options: object) -> tuple:
    store = business(SEED, index)
    told = {"own_range": True, "days": YEAR, "collections": True} | options
    return store, catalog(SEED, store, MONDAY, None, steady_start=steady, **told)


def test_without_a_steady_start_a_third_of_the_range_is_new_in_the_first_60_days() -> None:
    late, whole = 0, 0
    for index in range(40):
        for color in {(row.style_id, row.color, row.launch) for row in starts(index, False)[1]}:
            whole += color[2] <= MONDAY + 60 * A_DAY
            late += MONDAY < color[2] <= MONDAY + 60 * A_DAY
    assert late / whole == pytest.approx(1 / 3, abs=0.04)


def test_with_one_the_whole_opening_range_is_there_on_the_first_day() -> None:
    for index in range(20):
        store, rows = starts(index, True, days=None, collections=False)
        _, before = starts(index, False, days=None, collections=False)
        assert all(row.launch <= MONDAY for row in rows)
        # Nothing else of a shoe is another, and what had launched before keeps its day.
        old = {row.variant_id: row for row in before}
        assert [row.variant_id for row in rows] == [
            v for v in old if v in {r.variant_id for r in rows}
        ]
        for row in rows:
            was = old.pop(row.variant_id)
            assert row == replace(
                was, launch=min(was.launch, MONDAY), opening_units=row.opening_units
            )
        # A shoe is there with all its sizes or not at all, and only a late one is not.
        there = {(row.style_id, row.color) for row in rows}
        for row in old.values():
            assert row.launch > MONDAY and (row.style_id, row.color) not in there


def test_and_it_opens_with_stock_for_the_same_money_whatever_its_size() -> None:
    """Shoes in a small shop hold one pair of a size, so more of them would be more stock."""

    def cost(rows: tuple) -> int:
        return sum(row.opening_units * row.cost_cents for row in rows)

    def units(rows: tuple) -> int:
        return sum(row.opening_units for row in rows)

    def shoes(rows: tuple) -> int:
        return len({(row.style_id, row.color) for row in rows if row.launch <= MONDAY})

    told = {"days": None, "collections": False, "shop_sizes": True}
    pairs = [[starts(n, steady, **told)[1] for steady in (False, True)] for n in range(120)]
    pairs.sort(key=lambda pair: units(pair[0]))
    for quarter in (pairs[n : n + 30] for n in range(0, 120, 30)):
        ratios = sorted(cost(new) / cost(old) for old, new in quarter)
        assert ratios[15] == pytest.approx(1, abs=0.04)
        assert sum(ratios) / 30 == pytest.approx(1, abs=0.06)
        # Never richer by more than half a shoe.
        assert ratios[-1] < 1.06
        # For the same money there are more shoes, but for a few of the smallest shops.
        assert sum(shoes(new) > shoes(old) for old, new in quarter) >= 27
        assert all(shoes(new) >= 0.9 * shoes(old) for old, new in quarter)


def test_what_is_new_in_the_first_60_days_is_a_collection_of_the_stores_own() -> None:
    early = found_early = 0
    for index in range(40):
        store, rows = starts(index, True)
        rule = collection_rule(SEED, store.store_id)
        new = {row.launch for row in rows if row.launch > MONDAY}
        days = arrival_days(rule, MONDAY, YEAR, steady_start=True)
        assert new <= set(days)
        found_early += len({day for day in new if day <= MONDAY + 60 * A_DAY})
        assert days[len(days) - len(arrival_days(rule, MONDAY, YEAR)) :] == arrival_days(
            rule, MONDAY, YEAR
        )
        soon = [day for day in days if day <= MONDAY + 60 * A_DAY]
        assert all(day > MONDAY for day in soon)
        early += len(soon)
        year = [day for day in days if day <= MONDAY + YEAR * A_DAY]
        assert len(year) == rule.a_year
    assert early >= found_early > 5
    # What comes on the first day itself is the opening range.
    first = replace(RULE, first_day_of_year=MONDAY.timetuple().tm_yday)
    assert arrival_days(first, MONDAY, 200, steady_start=True)[0] == date(2026, 4, 6)
    with pytest.raises(ValueError, match="steady_start"):
        catalog(SEED, business(SEED, 1), MONDAY, None, steady_start=1)


def test_a_steady_start_and_a_shorter_run_begin_the_longer_one() -> None:
    for index in range(10):
        short, long = starts(index, True, days=90)[1], starts(index, True, days=400)[1]
        assert long[: len(short)] == short
