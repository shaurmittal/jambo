"""Check purchase and demand dates directly at 97aa2cc without modifying the simulator."""

from dataclasses import replace
from datetime import date, timedelta

from jambo_ml.simulate.world.core_styles import core_rule, season_buy, season_of, wanted_now

DAY = timedelta(days=1)


def inspect(start: date) -> tuple[int, int, int]:
    base = core_rule(42, "store-0")
    tested = off = purchases = 0
    for days in range(90, 211):
        rule = replace(base, season_days=days)
        for year in range(2025, 2033):
            launch = date(
                year,
                start.month,
                min(start.day, 28) if start.month == 2 and year % 4 else start.day,
            )
            last = launch + (days - 1) * DAY
            for d in (launch - DAY, launch, last, last + DAY):
                left, right = season_of(start, days, d)
                active = left <= d <= right
                full = wanted_now(rule, start, d) == 1
                assert active == (launch <= d <= last)
                off += int(full != active)
                tested += 1
            for lead in (1, 7, 14, 28):
                for early in (0, 7):
                    due = launch - (lead + early) * DAY
                    assert season_buy(rule, (launch, last), due - DAY, lead, early) is None
                    opening = season_buy(rule, (launch, last), due, lead, early)
                    assert opening and opening.days == days and opening.starts == launch
                    edge = last - (lead + 13) * DAY
                    final = season_buy(rule, (launch, last), edge, lead, early)
                    assert final and final.days == 14
                    assert season_buy(rule, (launch, last), edge + DAY, lead, early) is None
                    purchases += 4
    return tested, off, purchases


if __name__ == "__main__":
    for begin in (date(2024, 1, 1), date(2024, 2, 28), date(2024, 2, 29), date(2024, 12, 31)):
        print(begin, inspect(begin))
    first = date(2024, 2, 29)
    example = replace(core_rule(42, "store-0"), season_days=90, wanted_after=0.16)
    for d in [date(2028, 2, 28), date(2028, 2, 29), date(2028, 5, 28)]:
        print(d, season_of(first, 90, d), wanted_now(example, first, d))
