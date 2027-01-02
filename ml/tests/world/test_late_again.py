from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.late_again import (
    LateRule,
    Slips,
    cancels_it,
    fee_cents,
    goes_to_others,
    is_last_in_line,
    is_scarce,
    late_rule,
    patience_of,
    seen_tonight,
    standing_with,
)
from jambo_ml.simulate.world.supplier_credit import supplier_credit

D = date(2026, 1, 5)
RULE = LateRule(
    holds_after=30,
    stops_after=60,
    clean_days=120,
    remembers_days=400,
    fee_bps=120,
    cancels_after=25,
    others_first=0.6,
)


def evening(days: int) -> date:
    return D + timedelta(days=days)


def lives(late: dict[int, int], until: int) -> dict[int, tuple[str, Slips]]:
    """Every evening of a shop that pays the bill due on day k on day late[k]."""
    slips, seen = Slips(), {}
    for day in range(until):
        open_bills = [evening(due) for due, paid in late.items() if due <= day < paid]
        oldest = min(open_bills, default=None)
        slips = seen_tonight(RULE, slips, evening(day), oldest)
        seen[day] = standing_with(RULE, slips, evening(day), oldest), slips
    return seen


def test_the_first_time_all_is_as_before_once_the_bill_is_paid() -> None:
    seen = lives({10: 50}, 200)
    assert {seen[day][0] for day in range(40)} == {"credit"}
    assert {seen[day][0] for day in range(40, 50)} == {"cash"}
    assert {seen[day][0] for day in range(50, 200)} == {"credit"}
    assert seen[199][1] == Slips((evening(40),), evening(49))


def test_the_second_time_the_days_to_pay_are_gone_until_the_shop_was_clean() -> None:
    seen = lives({10: 50, 200: 235}, 400)
    assert seen[229][0] == "credit"
    assert seen[234][1].twice
    # Paid on day 235. The last late evening is 234, and 120 clean days follow.
    assert {seen[day][0] for day in range(230, 354)} == {"cash"}
    assert seen[354][0] == "credit"


def test_a_slip_long_ago_is_forgotten() -> None:
    late_twice = {10: 50, 419: 455}  # held again on day 449, the 400th after day 49
    assert lives(late_twice, 460)[454][1].twice
    assert not lives({10: 50, 420: 455}, 460)[454][1].twice


def test_one_long_slip_is_one_slip_and_ends_in_no_orders() -> None:
    seen = lives({10: 120}, 130)
    assert seen[69][0] == "cash"
    assert seen[70][0] == "stopped"
    assert len(seen[119][1].began) == 1
    assert not seen[119][1].twice
    assert seen[120][0] == "credit"


def test_a_fee_stands_on_every_statement_while_a_bill_is_a_month_late() -> None:
    bill = [(D, 100_000)]  # due on 5 January
    days = [evening(day) for day in range(120)]
    charged = [day for day in days if fee_cents(RULE, day, bill)]
    assert charged == [date(2026, 3, 1), date(2026, 4, 1), date(2026, 5, 1)]
    march = date(2026, 3, 1)
    assert fee_cents(RULE, march, bill) == 1_200
    thirty, fewer = march - timedelta(days=30), march - timedelta(days=29)
    assert fee_cents(RULE, march, [*bill, (thirty, 50_000), (fewer, 70_000)]) == 1_800
    with pytest.raises(ValueError, match="less than nothing"):
        fee_cents(RULE, D, [(D, -1)])


def test_a_seasons_order_is_cancelled_only_from_the_second_time_on() -> None:
    first = Slips((D,), evening(40))
    second = Slips((D, evening(30)), evening(40), twice=True)
    assert not cancels_it(RULE, first, evening(40), D)
    assert cancels_it(RULE, second, evening(40), evening(15))
    assert not cancels_it(RULE, second, evening(40), evening(16))
    # The bill is paid: the boxes come.
    assert not cancels_it(RULE, second, evening(41), D)


def test_scarce_shoes_go_to_others_while_the_shop_is_last_in_line() -> None:
    twice = Slips((D, evening(100)), evening(110), twice=True)
    styles = [f"style-{n}" for n in range(3_000)]

    def gone(slips: Slips, day: int, store: str = "s0") -> list[bool]:
        return [
            goes_to_others(
                1, RULE, slips, evening(day), store_id=store, style_id=one, supplier_id="a"
            )
            for one in styles
        ]

    scarce = [is_scarce(1, "a", one) for one in styles]
    assert mean(scarce) == pytest.approx(0.15, abs=0.02)
    now = gone(twice, 120)
    assert not any(is_gone and not few for is_gone, few in zip(now, scarce, strict=True))
    assert sum(now) / sum(scarce) == pytest.approx(0.6, abs=0.07)
    assert now == gone(twice, 120) != gone(twice, 121)
    assert now != gone(twice, 120, "s1")
    assert not any(gone(twice, 230))  # 120 clean days later
    assert not any(gone(Slips((D,), evening(110)), 120))
    assert is_last_in_line(RULE, twice, evening(229))


def test_every_brand_has_a_rule_of_its_own() -> None:
    rules = [late_rule(1, f"brand-{n}") for n in range(2_000)]
    assert rules == [late_rule(1, f"brand-{n}") for n in range(2_000)]
    assert rules[:50] != [late_rule(2, f"brand-{n}") for n in range(50)]
    assert mean(one.holds_after for one in rules) == pytest.approx(30, abs=1)
    assert mean(one.fee_bps > 0 for one in rules) == pytest.approx(0.5, abs=0.04)
    assert {100 <= one.fee_bps <= 150 for one in rules if one.fee_bps} == {True}
    assert min(one.clean_days for one in rules) >= 90
    assert mean(one.clean_days for one in rules) == pytest.approx(150, abs=4)


def test_the_rest_of_the_credit_stays() -> None:
    credit = supplier_credit(1, "a")
    now = patience_of(RULE, credit)
    assert (now.cash_after, now.stop_after, now.trust_days) == (30, 60, 120)
    assert now.limit_weeks == credit.limit_weeks


@pytest.mark.parametrize(
    "wrong", [{"stops_after": 30}, {"fee_bps": -1}, {"others_first": 1.1}, {"clean_days": 0}]
)
def test_impossible_rules_are_refused(wrong: dict[str, float]) -> None:
    whole = {name: getattr(RULE, name) for name in RULE.__slots__}
    with pytest.raises(ValueError, match="impossible rule"):
        LateRule(**whole | wrong)
    with pytest.raises(ValueError, match="missing supplier"):
        late_rule(1, " ")
