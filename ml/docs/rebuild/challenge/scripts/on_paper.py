# ruff: noqa: ANN001, ANN201, ANN202, B023, B905, E501
"""What the rules allow on paper, without a run: price, sale, staff, leans. From ml/. A few seconds.

Seeds 313, 577 and 911, 200 shops each. Every number is what the code gives, not a real shop.
"""

import random
from collections import Counter
from datetime import date, timedelta
from statistics import mean, median, quantiles

from jambo_ml.simulate.world.floor_staff import FloorStaff, floor_rule, share_helped
from jambo_ml.simulate.world.goods import (
    MOVES_DAYS,
    SEASON_SWING,
    goods_rule,
    markdown_factor,
    price_factor,
)
from jambo_ml.simulate.world.place import season_lean, trade, warmth

SHOPS = [(seed, f"store-{n}") for seed in (313, 577, 911) for n in range(200)]
RULES = [goods_rule(*shop) for shop in SHOPS]


def spread(name, numbers, form="{:.2f}"):
    cut = quantiles(numbers, n=10)
    print(
        f"  {name}: middle {form.format(median(numbers))}, "
        f"8 of 10 shops {form.format(cut[0])} to {form.format(cut[-1])}"
    )


print("PRICE. Money kept on goods, against the usual price, for a shop that keeps 45 of 100")
for times in (0.8, 0.9, 1.1, 1.25, 2, 5, 10, 20, 30, 50, 100, 1000):
    won = [price_factor(r, times, 1) * (times - 0.55) / 0.45 for r in RULES]
    print(
        f"  tag x{times:<5} middle x{median(won):8.2f}   better in {mean(w > 1 for w in won):4.0%}"
    )

print(
    "SALE THAT IS NONE. The tag goes up and the discount brings it back: the shopper pays the same"
)
for off in (1000, 2000, 3333, 5000, 6000):
    asks = [price_factor(r, 1 / (1 - off / 1e4), 1) * markdown_factor(r, off) for r in RULES]
    print(
        f"  {off / 100:.0f}% off a raised tag: asks middle x{median(asks):.2f}, "
        f"most x{max(asks):.2f}, more in {mean(a > 1 for a in asks):4.0%}"
    )

print("SALE FOR EVER. Money kept, everything so much off, against no sale; shop keeps 45, then 55")
for keeps in (0.45, 0.55):
    for off in (1000, 2000, 3000, 4000):
        won = [markdown_factor(r, off) * (keeps - off / 1e4) / keeps for r in RULES]
        print(
            f"  keeps {keeps:.0%}, {off / 100:.0f}% off: middle x{median(won):.2f}, "
            f"better in {mean(w > 1 for w in won):4.0%}"
        )

print("STAFF. Of 100 shoppers of a year, how many walk out, by how busy a shop is")
for asks_an_hour in (0.5, 2, 5, 15, 40):
    lost = {share: [] for share in (1.0, 0.5, 0.0)}
    sellers = []
    for seed, store in SHOPS[::12]:
        rule = floor_rule(seed, store, asks_an_hour)
        sellers.append(rule.sellers)
        staff = FloorStaff(seed, store, rule)
        for share in lost:
            asked = gone = 0
            for n in range(0, 364, 13):
                day = date(2026, 1, 5) + timedelta(days=n)
                dice = random.Random(f"{store}/{n}")
                asks = []
                for hour in range(10, 19):
                    left = 0.0
                    while (left := left + dice.expovariate(asks_an_hour)) < 1:
                        asks.append((f"{n}/{hour}/{len(asks)}", hour))
                asked += len(asks)
                gone += len(staff.who_walks_out(day, asks, share))
            lost[share].append(100 * gone / max(1, asked))
    print(
        f"  {asks_an_hour:>4} askers an hour, sellers {Counter(sellers).most_common(3)}: "
        + ", ".join(f"hours {share:.0%} lose {median(found):.1f}" for share, found in lost.items())
    )

print("ONE CROWDED HOUR. Sellers wanted against sellers there, and the share that is still helped")
for times in (2, 4, 10):
    rules = [floor_rule(seed, store, 10) for seed, store in SHOPS]
    spread(f"x{times}", [share_helped(r, round(100 * times), 100 / r.one_seller) for r in rules])

print("WEATHER TO COME. Does demand today know a season that has not begun?")
print(
    f"  goods for the cold in July to September lean on October to March: x e^({SEASON_SWING} x lean),"
)
print(f"  and the start of the season, usually 7 September, moves {MOVES_DAYS} days for one lean.")
both = []
for seed in range(3000, 3400):
    lean = season_lean(seed, "America/Toronto", 2026, "cold-half")
    warm = mean(
        warmth(seed, "America/Toronto", date(2026, 10, 1) + timedelta(days=n)) for n in range(182)
    )
    both.append((lean, warm))
mx, my = mean(a for a, _ in both), mean(b for _, b in both)
r = (
    sum((a - mx) * (b - my) for a, b in both)
    / (sum((a - mx) ** 2 for a, _ in both) * sum((b - my) ** 2 for _, b in both)) ** 0.5
)
print(f"  that lean against how warm the winter then is: correlation {r:.2f} over 400 worlds")

print(
    "TRADE OF A REGION. Month on the same month a year before; official US shoe stores: -14 to +10%"
)
yoy = []
for seed in range(3000, 3060):
    for month in range(1, 13):
        a, b = (
            mean(trade(seed, "America/Toronto", date(y, month, d)) for d in range(1, 29))
            for y in (2026, 2027)
        )
        yoy.append(100 * (b / a - 1))
cut = quantiles(yoy, n=40)
print(f"  38 of 40 months from {cut[0]:.0f}% to {cut[-1]:.0f}%")
