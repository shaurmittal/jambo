"""Paired runs of WP-05: the same shops, with one thing about the staff or the owner changed.

Every arm runs the same shops on the same days. Each run is kept in memory and only its sums
are written, one JSON line for each shop, so nothing large is left behind:

    uv run python scripts/realism_rebuild/staff_runs.py --arms "today;all" --out data/rebuild/staff

Each arm goes to a file of its own. What is there already is not run again. staff_report.py makes
the tables of the paper from them.

The rules here that no owner has ("least hours", "a third more hours", one more person on some hours
of the week, a seller who leaves on a day) are questions to the simulator and no part of it.
"""

import argparse
import json
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from datetime import date, timedelta
from multiprocessing import get_context
from pathlib import Path

from jambo_ml.simulate import assembly_back_office as office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_staff import WorldStaff
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.audit.paired import boiled_down
from jambo_ml.simulate.core.clock import business_days, local_day
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.store_run import StoreRun
from jambo_ml.simulate.observations.hidden import NOBODY_FREE, HiddenLog, is_first_ask
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.world.busy_floor import load_by_hour
from jambo_ml.simulate.world.people import OWNER

SEEDS = (42, 7, 11, 23)
SHOPS = 8  # of each seed
FIRST_DAY = date(2026, 1, 5)
DAYS = 364  # whole weeks
SETTINGS = (
    "staff_roster",
    "busy_floor",
    "able_staff",
    "stretched_mistakes",
    "boxes_wait",
    "owner_evenings",
)
ALL = replace(EVERYTHING, **dict.fromkeys(SETTINGS, True))
# The two rules that the joint branch had for a part of the same.
THE_OTHER_TWO = replace(EVERYTHING, floor_staff=True, owner_time=True)
# The other settings of the joint branch, for --joint. The shops are then not the ones without it.
JOINT = (
    "goods",
    "tag_price",
    "local_trade",
    "stock_costs",
    "owner_hears",
    "sound_returns",
    "sound_shops",
    "reasoned_sales",
    "stock_is_bought",
    "trades_calendar",
    "departments",
    "size_runs",
    "carry_over",
    "next_versions",
)
MORE = 4 / 3  # of the hours, for "a third more hours"
EXTRA_HOURS = 4  # of one more person, on one day of the week
# The best seller leaves on this day, and somebody new begins six weeks later.
LEAVES = FIRST_DAY + timedelta(days=16 * 7)
AWAY_DAYS = 6 * 7

type Change = Callable[[StoreScenario], StoreScenario]


# --- What is changed ---


def as_it_is(shop: StoreScenario) -> StoreScenario:
    return shop


def more_hours(shop: StoreScenario) -> StoreScenario:
    """A third more hours all year, and a wage bill for them. In a family shop they are paid too."""
    team, books = shop.crew.team, shop.back_office
    extra = team.hours * (MORE - 1)
    costs = books.fixed_costs
    wages = costs.wages_cents + round(extra * team.hour_costs_cents * costs.pay_every / 7)
    grown = "family_hours" if team.family_hours else "paid_hours"
    crew = replace(team, **{grown: team.hours + extra})
    return replace(
        shop,
        crew=replace(shop.crew, team=crew),
        back_office=replace(books, fixed_costs=replace(costs, wages_cents=wages)),
    )


def one_more_on(busiest: bool) -> Change:
    """One more person for some hours of every week, when most people come or when fewest do."""

    def change(shop: StoreScenario) -> StoreScenario:
        usual = shop.crew.usual
        spans = [
            (sum(hours[start : start + EXTRA_HOURS]), weekday, start)
            for weekday, hours in enumerate(usual)
            if sum(hours)
            for start in range(len(hours) - EXTRA_HOURS + 1)
        ]
        _, weekday, start = max(spans) if busiest else min(spans)
        days = (shop.first_day + timedelta(days=n) for n in range(shop.days))
        extra = {day: ((start, start + EXTRA_HOURS),) for day in days if day.weekday() == weekday}
        return replace(shop, crew=replace(shop.crew, extra=extra))

    return change


def best_seller_leaves(shop: StoreScenario) -> StoreScenario:
    """Whoever sells best of those who are there leaves, and somebody new begins weeks later."""
    staff: WorldStaff = shop.crew
    there = [one for one in staff.everybody if one.works_on(LEAVES)]
    if not there:
        return shop
    best = max(there, key=lambda one: staff._ability(one.person_id))
    others = tuple(
        one for one in staff.everybody if one.place != best.place or one.begins < best.begins
    )
    begins = LEAVES + timedelta(days=AWAY_DAYS)
    after = replace(best, person_id="replacement", begins=begins, leaves=None)
    changed = (*others, replace(best, leaves=LEAVES), after)
    return replace(shop, crew=replace(staff, everybody=changed))


def nobody_leaves(shop: StoreScenario) -> StoreScenario:
    """The same shop with everybody there who is there that day, for as long as it runs."""
    staff: WorldStaff = shop.crew
    stay = tuple(
        replace(one, leaves=None) if one.works_on(LEAVES) else one
        for one in staff.everybody
        if one.begins <= LEAVES
    )
    return replace(shop, crew=replace(staff, everybody=stay))


# Rules for the hours that go by nothing the shop does, as parts of the usual ones.
HOURS = {"least hours": None, "half the hours": 5_000, "everybody home": 0}


def _without(name: str) -> WorldOptions:
    return replace(ALL, **{name: False})


ARMS: dict[str, tuple[WorldOptions, Change]] = {
    "today": (EVERYTHING, as_it_is),
    "all": (ALL, as_it_is),
    "all, no cuts": (_without("cuts_hours"), as_it_is),
    "today, no cuts": (replace(EVERYTHING, cuts_hours=False), as_it_is),
    "least hours": (ALL, as_it_is),  # and see _run for these three
    "half the hours": (ALL, as_it_is),
    "everybody home": (ALL, as_it_is),
    "a third more hours": (_without("cuts_hours"), more_hours),
    "one more, busiest": (_without("cuts_hours"), one_more_on(busiest=True)),
    "one more, quietest": (_without("cuts_hours"), one_more_on(busiest=False)),
    "nobody leaves": (_without("cuts_hours"), nobody_leaves),
    "best seller leaves": (
        _without("cuts_hours"),
        lambda shop: best_seller_leaves(nobody_leaves(shop)),
    ),
    "the other two": (THE_OTHER_TWO, as_it_is),
    "the other two, no cuts": (replace(THE_OTHER_TWO, cuts_hours=False), as_it_is),
    "the other two, least hours": (THE_OTHER_TWO, as_it_is),
    "the other two, half the hours": (THE_OTHER_TWO, as_it_is),
    "the other two, everybody home": (THE_OTHER_TWO, as_it_is),
    **{f"all but {name}": (_without(name), as_it_is) for name in SETTINGS[2:]},
}


def _run(arm: str, seed: int, index: int, days: int, joint: bool) -> dict[str, object]:
    for name, bps in HOURS.items():
        if arm.endswith(name):
            # From the first evening on, whatever the books say. Only in this process.
            office.hours_from_now_on = lambda rule, hours_bps, books, bps=bps: (
                rule.least_bps if bps is None else bps
            )
            office.looks_tonight = lambda rule, first_day, today: True
    options, change = ARMS[arm]
    if joint:
        options = replace(options, **dict.fromkeys(JOINT, True))
    shop = change(world_store(seed, index, FIRST_DAY, days, options))
    observed, hidden = StoreRun("staff", shop).run()
    row = {"arm": arm, "seed": seed, "index": index, **sums(shop, observed, hidden)}
    # What the joint branch counts of a run, with its scorecard.
    row["paired"] = boiled_down(observed, hidden, days, shop.source["resolved"])
    return row


# --- What is kept of a run ---


def sums(shop: StoreScenario, observed: ObservedLog, hidden: HiddenLog) -> dict[str, object]:
    zone = shop.store.timezone
    cost = {variant.variant_id: variant.cost_cents for variant in shop.variants}
    returned = {row.sale_id for row in observed.returns}
    weeks: dict[int, Counter[str]] = defaultdict(Counter)

    def week(day: date) -> Counter[str]:
        return weeks[(day - FIRST_DAY).days // 7]

    for row in observed.sales:
        now = week(row.day)
        now["units"] += row.units
        now["sales_cents"] += row.paid_cents
        if row.event_id not in returned:
            now["kept_cents"] += row.paid_cents
            now["margin_cents"] += row.paid_cents - row.units * cost[row.variant_id]
    for row in hidden.outcomes:
        now = week(local_day(row.at, zone))
        if is_first_ask(row.event_id):
            now["asks"] += 1
            missed = row.fulfilled_variant != row.first_choice
            now["missed"] += missed
            now["saved"] += missed and row.fulfilled_variant is not None
        now["seconds"] += row.event_id.endswith("/2") and row.fulfilled_variant is not None
    for row in hidden.not_served:
        now = week(local_day(row.at, zone))
        now["left_alone" if row.why == NOBODY_FREE else "not_won"] += 1
    for row in hidden.walked_out:  # floor_staff
        week(local_day(row.at, zone))["left_alone"] += 1
    for row in hidden.traffic:
        week(row.day)["visits"] += row.visits
    for row in observed.shifts:
        hours = (row.ends_at - row.starts_at).total_seconds() / 3600
        week(row.day)["owner_hours" if row.person_id == OWNER else "staff_hours"] += hours
    for row in observed.postings:
        if row.kind == "invoice" and row.reference.startswith("staff/"):
            week(row.day)["wages_cents"] += row.cents
    end = shop.first_day + timedelta(days=shop.days)
    closed = [row.day for row in hidden.closings]
    evenings = len(observed.cash)
    short = len({row.day for row in hidden.deferred_orders})
    return {
        "store_id": shop.store.store_id,
        "segment": shop.store.segment,
        "weeks": [dict(weeks[n]) for n in range(shop.days // 7)],
        "days": evenings,
        "closed": closed[0].isoformat() if closed else None,
        "end": end.isoformat(),
        "short_of_money": short / evenings,
        "last_cash_cents": observed.cash[-1].cash_cents,
        "team": None if shop.crew is None else shop.crew.settings(),
        "bills": bills(observed),
        "gaps": gaps(shop, observed),
        "mistakes": mistakes(shop, observed, hidden),
        "boxes": boxes(shop, observed, hidden),
        "evenings": evenings_of(hidden),
    }


def bills(observed: ObservedLog) -> dict[str, int]:
    """The bills of suppliers that were paid, by how many days after they were due."""
    due = {
        row.reference: row.due_day
        for row in observed.postings
        if row.kind == "invoice" and "/receipt/" in row.reference
    }
    paid = Counter()
    for row in observed.postings:
        if row.kind == "payment" and (day := due.pop(row.reference, None)) is not None:
            paid[str((row.day - day).days)] += 1
    last = observed.cash[-1].day
    paid["unpaid"] = sum(day < last for day in due.values())
    return dict(paid)


def gaps(shop: StoreScenario, observed: ObservedLog) -> dict[str, int]:
    """The longest time without anything that the owner did, in days, and the days on which they
    did something. With the bills they paid, and without."""
    buys = {row.day for row in observed.purchase_orders}
    buys |= {row.day for row in observed.adjustments}
    # A tag that is there from this morning on was changed last night.
    prices = {row.day for row in observed.price_changes}
    buys |= {day - timedelta(days=1) for day in prices if day > shop.first_day}
    pays = buys | {
        row.day
        for row in observed.postings
        if row.kind == "payment" and "/receipt/" in row.reference
    }
    last = observed.cash[-1].day

    def longest(days: set[date]) -> int:
        ends = [shop.first_day - timedelta(days=1), *sorted(days), last + timedelta(days=1)]
        return max((b - a).days - 1 for a, b in zip(ends, ends[1:], strict=False))

    return {
        "longest": longest(pays),
        "longest_without_bills": longest(buys),
        "days_with_action": len(pays),
    }


def mistakes(
    shop: StoreScenario, observed: ObservedLog, hidden: HiddenLog
) -> dict[str, list[list[float]]]:
    """For every open day how stretched it was, what could go wrong, and what did, by kind."""
    if not hidden.helped:
        return {}
    zone, floor = shop.store.timezone, shop.crew.floor
    days = {day.day: day for day in business_days(shop.store, shop.first_day, shop.days)}
    hours = shop.store.close_hour - shop.store.open_hour
    came: dict[date, Counter[int]] = defaultdict(Counter)
    here: dict[date, list[int]] = defaultdict(lambda: [0] * hours)

    def hour_of(at: object, day: date) -> int:
        return int((at - days[day].opens_at).total_seconds() // 3600)

    for row in (*hidden.helped, *hidden.not_served):
        day = local_day(row.at, zone)
        came[day][hour_of(row.at, day)] += 1
    for row in observed.shifts:
        for hour in range(hour_of(row.starts_at, row.day), hour_of(row.ends_at, row.day)):
            here[row.day][hour] += 1
    load = {
        day: load_by_hour(came[day], people, floor.minutes_each) for day, people in here.items()
    }
    whole = {
        day: sum(came[day].values()) * floor.minutes_each / 60 / sum(people)
        for day, people in here.items()
    }
    sales = Counter()
    by_hour: dict[tuple[date, int], Counter[str]] = defaultdict(Counter)
    for row in observed.sales:
        sales[row.day] += 1
    for row in hidden.outcomes:
        if row.event_id.endswith("/exchange"):
            continue
        day = local_day(row.at, zone)
        by_hour[day, hour_of(row.at, day)]["asks"] += 1
    for table, kind in ((hidden.wrong_rings, "rings"), (hidden.wrong_boxes, "boxes")):
        for row in table:
            day = local_day(row.at, zone)
            by_hour[day, hour_of(row.at, day)][kind] += 1
    received = Counter(row.day for row in observed.receipts if row.received_units)
    typed_wrong = Counter(local_day(row.at, zone) for row in hidden.receipt_errors)
    late = {local_day(row.at, zone) for row in hidden.late_entries}
    return {
        "hours": [
            [round(load[day][hour], 4), n["asks"], n["rings"], n["boxes"]]
            for (day, hour), n in sorted(by_hour.items())
            if 0 <= hour < hours
        ],
        "days": [
            [round(whole[day], 4), sales[day], received[day], typed_wrong[day], int(day in late)]
            for day in sorted(whole)
        ],
    }


def boxes(shop: StoreScenario, observed: ObservedLog, hidden: HiddenLog) -> list[list[object]]:
    """Of each box the month it landed, the days until it was shelved, and until a first sale."""
    zone = shop.store.timezone
    landed = {row.event_id: row for row in hidden.waiting_boxes}
    if not landed:  # without the setting a box is there when it lands
        rows = [(r.variant_id, r.day, 0.0) for r in observed.receipts if r.received_units]
    else:
        rows = [
            (
                r.variant_id,
                local_day(r.at, zone),
                None if r.on_shelf_at is None else (r.on_shelf_at - r.at).total_seconds() / 86400,
            )
            for r in landed.values()
        ]
    sold = defaultdict(list)
    for row in observed.sales:
        sold[row.variant_id].append(row.day)
    found = []
    for variant_id, day, wait in rows:
        after = min((d for d in sold[variant_id] if d >= day), default=None)
        found.append([day.month, wait, None if after is None else (after - day).days])
    return found


def evenings_of(hidden: HiddenLog) -> dict[str, float]:
    rows = hidden.owner_evenings
    found = Counter()
    for row in rows:
        found["evenings"] += 1
        found["away"] += row.away is not None
        for name in ("minutes", "minutes_used", "shoes_due", "shoes_seen", "orders_left"):
            found[name] += getattr(row, name)
        for name in ("tags_left", "checks_left", "bills_left", "counts_left"):
            found[name] += getattr(row, name) > 0
    return dict(found)


# --- Running them ---


def shops(seeds: tuple[int, ...], count: int) -> Iterator[tuple[int, int]]:
    return ((seed, index) for seed in seeds for index in range(count))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--arms", default=";".join(ARMS), help="some of: " + "; ".join(ARMS))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", default=",".join(map(str, SEEDS)))
    parser.add_argument("--shops", type=int, default=SHOPS)
    parser.add_argument("--days", type=int, default=DAYS)
    parser.add_argument("--joint", action="store_true", help="with the rest of the joint branch")
    parser.add_argument("--jobs", type=int, default=4)
    given = parser.parse_args()
    given.out.mkdir(parents=True, exist_ok=True)
    seeds = tuple(int(seed) for seed in given.seeds.split(","))
    paths = {
        arm: given.out / f"{arm.replace(', ', '-').replace(' ', '-')}.jsonl"
        for arm in given.arms.split(";")
    }
    asked = list(shops(seeds, given.shops))
    rows: dict[str, list[dict[str, object]]] = {
        arm: [] for arm, path in paths.items() if not path.exists()
    }
    # Every shop gets a process of its own, so what one arm changes reaches no other.
    with ProcessPoolExecutor(
        given.jobs, mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        work = {
            pool.submit(_run, arm, *shop, given.days, given.joint): arm
            for arm in rows
            for shop in asked
        }
        for one in as_completed(work):
            arm = work.pop(one)
            rows[arm].append(one.result())
            if len(rows[arm]) == len(asked):
                done = sorted(
                    rows.pop(arm), key=lambda row: asked.index((row["seed"], row["index"]))
                )
                paths[arm].write_text("".join(json.dumps(row) + "\n" for row in done))
                print(f"{arm}: {len(done)} shops", flush=True)


if __name__ == "__main__":
    main()
