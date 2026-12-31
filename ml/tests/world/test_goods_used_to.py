"""People get used to a sale, so one that never ends is only a lower price."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.goods import (
    GETS_USED_TO,
    Goods,
    GoodsRule,
    Item,
    a_day_later,
    goods_of,
    goods_rule,
)

DAY = date(2026, 1, 5)
STORE = business(42, 0)
ROWS = tuple(v for v in catalog(42, STORE, DAY) if v.launch <= DAY)
ITEMS = sorted({(v.style_id, v.color) for v in ROWS})
# One whose tag is the usual one, so that every cut ends below it.
KEEN = GoodsRule(elasticity=2.2, bargain=1.6, weather=0.0, a_year_later=1.0, used_to_after=30.0)


def shop(rule: GoodsRule = KEEN) -> Goods:
    goods = goods_of(
        42,
        STORE,
        ROWS,
        None,
        DAY,
        {},
        price_level=1.0,
        prices_matter=True,
        appeal=dict.fromkeys(ITEMS, 1.0),
    )
    tags = {style: round(goods.costs[style] * 2) for style in goods.tags}
    return replace(goods, rule=rule, tags=tags, at_first=1.0)


def a_sale(rule: GoodsRule, cuts: list[int], item: Item = ITEMS[0]) -> list[float]:
    """What people are used to on the morning of each day, and after the last."""
    used_to: dict[Item, float] = {}
    found = [0.0]
    for cut in cuts:
        used_to = a_day_later(rule, used_to, {item: cut} if cut else {})
        found.append(used_to.get(item, 0.0))
    return found


def test_half_the_cut_is_no_news_after_the_days_the_rule_says() -> None:
    found = a_sale(KEEN, [2_000] * 400)
    assert found[30] == pytest.approx(1_000, rel=0.01)
    assert found[60] == pytest.approx(1_500, rel=0.01)
    assert found[-1] == pytest.approx(2_000, rel=0.01)
    assert found == sorted(found) and max(found) <= 2_000


def test_it_is_forgotten_as_slowly_once_the_sale_is_over() -> None:
    found = a_sale(KEEN, [2_000] * 60 + [0] * 400)
    assert found[90] == pytest.approx(found[60] / 2, rel=0.01)
    assert found[-1] == 0


def test_a_sale_that_never_ends_is_only_a_lower_price() -> None:
    goods, item = shop(), ITEMS[0]
    for cut in (500, 2_000, 4_000):
        used_to = {item: a_sale(KEEN, [cut] * 400)[-1]}
        no_bargain = replace(goods, rule=replace(KEEN, bargain=1.0)).priced(DAY, item, cut)
        assert goods.priced(DAY, item, cut) > 1.02 * no_bargain
        assert goods.priced(DAY, item, cut, used_to=used_to) == pytest.approx(no_bargain, rel=0.01)


def test_ending_it_for_a_day_brings_the_bargain_back_by_next_to_nothing() -> None:
    always = a_sale(KEEN, [2_000] * 400)[-1]
    with_breaks = a_sale(KEEN, ([2_000] * 29 + [0]) * 14)[-1]
    assert with_breaks == pytest.approx(always, rel=0.06)


def test_a_deeper_cut_is_a_bargain_again_for_the_part_that_is_new() -> None:
    goods, item = shop(), ITEMS[0]
    used_to = {item: 2_000.0}
    same, deeper = (goods.priced(DAY, item, cut, used_to=used_to) for cut in (2_000, 3_000))
    flat = replace(goods, rule=replace(KEEN, bargain=1.0))
    assert same == pytest.approx(flat.priced(DAY, item, 2_000))
    assert deeper > 1.05 * flat.priced(DAY, item, 3_000)
    assert deeper < goods.priced(DAY, item, 3_000)


def test_nobody_pays_less_or_more_attention_to_a_tag_with_nothing_off() -> None:
    goods, item = shop(), ITEMS[0]
    assert goods.priced(DAY, item, 0, used_to={item: 2_000.0}) == goods.priced(DAY, item, 0)
    assert goods.priced(DAY, item, 2_000, used_to={ITEMS[1]: 2_000.0}) == goods.priced(
        DAY, item, 2_000
    )


def test_people_never_get_used_to_it_under_the_older_rule() -> None:
    assert GoodsRule(2.2, 1.2, 0.1, 0.5).used_to_after == 0
    assert a_day_later(replace(KEEN, used_to_after=0.0), {}, {ITEMS[0]: 2_000}) == {}


def test_every_shop_has_days_of_its_own() -> None:
    days = [goods_rule(42, f"store-{n}").used_to_after for n in range(300)]
    assert GETS_USED_TO[0] <= min(days) < 25 and 55 < max(days) <= GETS_USED_TO[1]
    with pytest.raises(ValueError, match="impossible way"):
        replace(KEEN, used_to_after=-1.0)


def test_over_a_year_five_percent_off_for_ever_earns_what_the_lower_price_earns() -> None:
    """The money pump that the audit found: a sale sign that never comes down."""

    def year(rule: GoodsRule) -> float:
        goods, item, used_to, earned = shop(rule), ITEMS[0], {}, 0.0
        for _ in range(365):
            asked = goods.priced(DAY, item, 500, used_to=used_to)
            earned += asked * (goods.tags[item[0]] * 0.95 - goods.costs[item[0]])
            used_to = a_day_later(rule, used_to, {item: 500})
        return earned

    pump, lower = [], []
    for number in range(100):
        rule = goods_rule(42, f"store-{number}")
        price = year(replace(rule, bargain=1.0))
        pump.append(year(replace(rule, used_to_after=0.0)) / price)
        lower.append(year(rule) / price)
    assert max(pump) > 1.08
    assert max(lower) < 1.04
    assert sum(lower) / 100 < 1.01
