"""The plans of owners with habits, beliefs and first buys by sales, kept to the last unit.

test_owner_golden.py holds the plans of the usual owner. These are the newer settings, as they
answered before owners could plan for a season. A change here means that the runs made so far
cannot be made again.
"""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from hashlib import sha256
from random import Random

from jambo_ml.simulate.world.buying import Line, buyer, plan
from jambo_ml.simulate.world.merchant import Snapshot, Terms

D = date(2026, 1, 5)


def drawn_lines(rng: Random, store_id: str, day: date, back: int) -> list[Line]:
    lines = []
    for style in range(rng.randint(2, 14)):
        pack = rng.choice((1, 1, 2, 6))
        terms = Terms(rng.randint(300, 9_000), pack, pack * rng.choice((1, 2)), rng.randint(3, 40))
        launch = day + timedelta(days=rng.randint(-60, 45)) if rng.random() < 0.4 else None
        sold = rng.choice((0, rng.randint(1, 4), rng.randint(3, 40), rng.randint(20, 400)))
        waiting = launch is not None and rng.random() < 0.7
        snapshot = Snapshot(
            f"{store_id}/style-{style}/black/{rng.choice('SML')}",
            day,
            recorded=0 if waiting else rng.randint(-2, 60),
            on_order=0 if waiting else rng.choice((0, rng.randint(1, 30))),
            sold_28d=0 if waiting else sold,
            days_since_sale=rng.randint(0, 27),
            budget_cents=rng.choice((rng.randint(0, 30_000), 5_000_000)),
            in_stock_days_28d=rng.choice((None, rng.randint(0, back))),
            observed_lead_days=rng.choice((None, rng.randint(1, 45))),
            look_back_days=back,
        )
        belief = rng.choice((None, rng.uniform(0.2, 5)))
        lines.append(Line(snapshot, terms, launch, rng.random() < 0.3, belief))
    return lines


def test_every_plan_of_an_owner_with_habits_is_what_it_was() -> None:
    total, seen = sha256(), Counter()
    for case in range(6_000):
        rng = Random(f"golden-habits-plan/{case}")
        store_id, day = f"store-{case % 60}", D + timedelta(days=rng.randrange(365))
        policy = replace(
            buyer(rng.randrange(5), store_id, allowance_floor=True, own_habits=True),
            flexible_launch=rng.random() < 0.5,
            partial_refills=rng.random() < 0.5,
            belief_pull=rng.choice((0.0, rng.random())),
            first_buy_by_sales=rng.random() < 0.5,
        )
        lines = drawn_lines(rng, store_id, day, policy.habits.look_back_days)
        made = plan(
            rng.randrange(5),
            store_id,
            day,
            lines,
            policy,
            cash_cents=rng.choice((rng.randint(0, 100_000), rng.randint(0, 2_000_000))),
            due_cents=rng.randint(0, 20_000),
            reserved_cents=rng.randint(0, 20_000),
        )
        # Plain numbers and texts only, so a new field with a default does not change the hash.
        answer = (
            (made.available_cents, made.remaining_cents)
            + tuple((order.order_id, order.units) for order in made.orders)
            + (made.deferred, made.recounts, made.discounts, made.capped_refills, made.trimmed)
        )
        total.update(repr(answer).encode() + b"\n")
        for name in ("orders", "deferred", "recounts", "discounts", "capped_refills", "trimmed"):
            seen[name] += len(getattr(made, name))
        waiting = {
            line.visible.variant_id
            for line in lines
            if line.announced_launch and not (line.launch_ordered or line.visible.sold_28d)
        }
        seen["first buys"] += sum(order.variant_id in waiting for order in made.orders)
    # The cases reach every kind of answer, or the hash would say little.
    assert min(seen.values()) > 100 and len(seen) == 7, seen
    assert total.hexdigest() == "918258884d30226557db1618d0a2c31af71e352db323951874a5a4562a91ad7a"
