"""The owner everybody had before owners got habits of their own, kept to the last cent.

The hashes were made with the code as it was at 6797cdb, before world/habits.py existed. They
stand for every answer of the owner's rules on drawn cases. A change here means that the runs
made so far cannot be made again.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import replace
from datetime import date, timedelta
from hashlib import sha256
from random import Random

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, buyer, plan
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.promotions import campaign, prices

D = date(2026, 1, 5)


def digest(answers: Iterable[object]) -> str:
    """Plain numbers and texts only, so a new field with a default does not change the hash."""
    total = sha256()
    for answer in answers:
        total.update(repr(answer).encode() + b"\n")
    return total.hexdigest()


def drawn_terms(rng: Random) -> Terms:
    return Terms(
        rng.randint(100, 12_000),
        pack=rng.choice((1, 1, 2, 3, 6, 12)),
        minimum=rng.choice((1, 1, 6, 8, 12)),
        lead_days=rng.choice((1, 7, 14, 28)),
    )


def drawn_snapshot(rng: Random, variant_id: str, day: date) -> Snapshot:
    sold = rng.choice((0, 0, rng.randint(1, 4), rng.randint(3, 40), rng.randint(20, 400)))
    return Snapshot(
        variant_id,
        day,
        recorded=rng.choice((0, 0, rng.randint(-3, 5), rng.randint(0, 60))),
        on_order=rng.choice((0, 0, rng.randint(1, 30))),
        sold_28d=sold,
        days_since_sale=rng.randint(0, 27) if sold else rng.randint(0, 200),
        budget_cents=rng.choice((rng.randint(0, 30_000), 5_000_000)),
        in_stock_days_28d=rng.choice((None, rng.randint(0, 28))),
        observed_lead_days=rng.choice((None, rng.randint(1, 45))),
    )


def test_every_single_decision_is_what_it_was() -> None:
    answers, seen = [], Counter()
    for case in range(30_000):
        rng = Random(f"golden-decide/{case}")
        day = D + timedelta(days=rng.randrange(365))
        snapshot = drawn_snapshot(rng, f"store-{case % 50}/style-{case % 7}/black/M", day)
        made = decide(
            rng.randrange(5),
            snapshot,
            drawn_terms(rng),
            review_days=rng.choice((1, 1, 3, 7, 14)),
            skip_probability=rng.choice((0, 0.1, 0.35, 1)),
            keep_stocked=rng.random() < 0.8,
            adaptive=rng.random() < 0.7,
            allowance_floor=rng.random() < 0.7,
        )
        answers.append((made.order_units, made.markdown_bps, made.recount, made.over_budget))
        seen["order"] += made.order_units > 0
        seen["markdown"] += made.markdown_bps > 0
        seen["count"] += made.recount
        seen["over budget"] += made.over_budget
    # The cases reach every kind of answer, or the hash would say little.
    assert min(seen.values()) > 500 and len(seen) == 4, seen
    assert digest(answers) == ("071fb5f0bd8e919db8b5b55a3782d83a5e6731f67a891e89bec05a1feab67fd4")


def drawn_line(rng: Random, variant_id: str, day: date) -> Line:
    snapshot, terms = drawn_snapshot(rng, variant_id, day), drawn_terms(rng)
    if rng.random() < 0.6:
        return Line(snapshot, terms)
    launch = day + timedelta(days=rng.randint(-60, 45))
    if rng.random() < 0.7:
        snapshot = replace(snapshot, recorded=0, on_order=0, sold_28d=0)
    return Line(snapshot, terms, announced_launch=launch, launch_ordered=rng.random() < 0.3)


def test_every_plan_is_what_it_was() -> None:
    answers, seen = [], Counter()
    for case in range(10_000):
        rng = Random(f"golden-plan/{case}")
        store_id, day = f"store-{case % 60}", D + timedelta(days=rng.randrange(365))
        lines = [
            drawn_line(rng, f"{store_id}/style-{i}/black/M", day) for i in range(rng.randint(1, 14))
        ]
        policy = replace(
            buyer(rng.randrange(5), store_id, allowance_floor=rng.random() < 0.7),
            adaptive=rng.random() < 0.8,
            flexible_launch=rng.random() < 0.5,
            partial_refills=rng.random() < 0.5,
        )
        if rng.random() < 0.3:
            policy = Buyer(1, 0, rng.randrange(5), rng.choice((0, 1000)))
        made = plan(
            rng.randrange(5),
            store_id,
            day,
            lines,
            policy,
            cash_cents=rng.choice((rng.randint(-5_000, 100_000), rng.randint(0, 2_000_000))),
            due_cents=rng.randint(0, 20_000),
            reserved_cents=rng.randint(0, 20_000),
        )
        answers.append(
            (
                made.available_cents,
                made.remaining_cents,
                tuple((o.order_id, o.variant_id, str(o.placed), o.units) for o in made.orders),
                made.deferred,
                made.recounts,
                made.discounts,
                made.capped_refills,
                made.trimmed,
            )
        )
        for name in ("orders", "deferred", "recounts", "discounts", "capped_refills", "trimmed"):
            seen[name] += len(getattr(made, name))
    assert min(seen.values()) > 200 and len(seen) == 6, seen
    assert digest(answers) == "aaf2210d2a83139d8c3bdf91502b76c7953a5813a4f362a51abe185481336f44"


def test_every_buyer_campaign_and_price_is_what_it_was() -> None:
    answers: list[object] = []
    for seed in range(4):
        for index in range(100):
            made = buyer(seed, f"store-{index}")
            answers.append(
                (made.review_days, made.skip_probability, made.launch_packs, made.cash_buffer_bps)
                + (made.keep_stocked, made.launch_buffer_days, made.adaptive, made.allowance_floor)
            )
    for index in range(20):
        store = business(42, index)
        rows = catalog(42, store, D)
        for week in range(20):
            day = D + timedelta(weeks=week)
            offer = campaign(42, store.store_id, day, rows)
            offers = [] if offer is None else [offer]
            if offer is not None:
                answers.append((str(offer.stop), offer.bps, offer.style, offer.color))
            marked = {rows[0].variant_id: 2_000}
            shown = prices(store.store_id, day, rows, offers, accepted=marked)
            answers.append((sorted(shown.discounts.items()), sorted(shown.cents.items())))
    assert digest(answers) == ("264429af8692c0128b3ca918a3d7480cbfb2a3e92c2b248c0fb5c91b90d7d522")
