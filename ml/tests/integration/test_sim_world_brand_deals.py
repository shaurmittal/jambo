"""A booking earns its discount in a run, and what nobody buys goes back to its brand."""

from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.interfaces import StoreScenario, Visible
from jambo_ml.simulate.core.run import run_batch, run_stores
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, write_run
from jambo_ml.simulate.world.brand_deals import Asked, UnsoldShoe, half_of
from jambo_ml.simulate.world.supplier_offers import offer_habits

FIRST = date(2026, 1, 5)
OFF = WorldOptions(buying=True, core_styles=True, season_orders=True)
BOOKS = replace(OFF, booking_discount=True)
SWAPS = replace(OFF, brand_swaps=True)
SHOPS = ((42, 0), (42, 3), (42, 5), (42, 11), (7, 0), (7, 2))  # seeds and places
DAY = timedelta(days=1)
type Life = tuple[StoreScenario, ObservedLog, HiddenLog]


@cache
def lived(options: WorldOptions) -> list[Life]:
    shops = [world_store(seed, index, FIRST, 300, options) for seed, index in SHOPS]
    lives = [next(iter(run_stores(run_id="deals", scenarios=[shop]))) for shop in shops]
    return [(shop, *life) for shop, life in zip(shops, lives, strict=True)]


def credits_by_brand(observed: ObservedLog) -> Counter[str]:
    """Every bill here is right, so each credit is one of these deals."""
    found: Counter[str] = Counter()
    for row in observed.postings:
        if row.kind == "credit":
            found[row.reference.split("/")[0]] += row.cents
    return found


def test_without_the_settings_nothing_is_asked_and_the_options_need_others() -> None:
    assert not any(observed.brand_deals for _, observed, _ in lived(OFF))
    with pytest.raises(ValueError, match="season_orders"):
        WorldOptions(buying=True, booking_discount=True)
    with pytest.raises(ValueError, match="buying"):
        WorldOptions(buying=False, brand_swaps=True)


def test_in_the_rebuilt_world_brands_say_yes_and_no_and_once_in_half_a_year() -> None:
    options = replace(REBUILT, booking_discount=True, brand_swaps=True)
    shops = [world_store(seed, index, FIRST, 365, options) for seed, index in ((42, 0), (7, 3))]
    answers = set()
    for shop in shops:
        ((observed, _),) = run_stores(run_id="deals", scenarios=[shop])
        evenings = defaultdict(set)
        for row in observed.brand_deals:
            answers.add((row.kind, row.agreed))
            if row.kind == "swap":
                evenings[row.supplier_id, half_of(row.day)].add(row.day)
        assert all(len(days) == 1 for days in evenings.values())
    assert answers == {("swap", True), ("swap", False), ("return", True)}


def test_what_a_brand_takes_leaves_the_next_morning_and_is_sold_to_nobody_else() -> None:
    left = 0
    for _, observed, hidden in lived(SWAPS):
        gone = {(row.day, row.variant_id): row.units for row in hidden.clearances}
        bulk = {row.reference for row in observed.postings if row.kind == "clearing"}
        last = observed.store_days[-1].day
        for row in observed.brand_deals:
            morning = row.day + DAY
            if not row.agreed:
                assert (morning, row.variant_id) not in gone
            elif morning <= last and (morning, row.variant_id) in gone:
                left += gone[morning, row.variant_id]
                assert not any(row.variant_id in name and str(morning) in name for name in bulk)
    assert left > 20


def test_nobody_gets_more_credit_than_went_back() -> None:
    used = 0
    for _, observed, hidden in lived(SWAPS):
        worth: Counter[str] = Counter()
        gone = {(row.day, row.variant_id): row.units for row in hidden.clearances}
        for row in observed.brand_deals:
            units = gone.get((row.day + DAY, row.variant_id), 0)
            worth[row.supplier_id] += units * row.credit_cents * row.agreed
        off = credits_by_brand(observed)
        assert all(cents <= worth[name] for name, cents in off.items())
        used += sum(off.values())
    assert used > 0
    assert not any(credits_by_brand(observed) for _, observed, _ in lived(OFF))


def test_a_booking_has_its_percent_off_each_bill_and_longer_to_pay() -> None:
    found = late = 0
    for shop, observed, _ in lived(BOOKS):
        office = shop.back_office.fresh()
        bills = {row.reference: row for row in observed.postings if row.kind == "invoice"}
        paid = {row.reference: row.day for row in observed.postings if row.kind == "payment"}
        for row in observed.postings:
            if row.kind != "credit":
                continue
            bill, name = bills[row.reference], row.reference.split("/")[0]
            steps = offer_habits(office.seed, name).ladder
            assert row.cents in {bill.cents * step.percent_off // 100 for step in steps}
            assert row.day == bill.day
            found += 1
            late += row.reference in paid and paid[row.reference] > bill.due_day
    assert found > 20 and late > 0


def test_some_owners_order_more_to_earn_it_and_nobody_less() -> None:
    def ahead(observed: ObservedLog) -> int:
        rows = observed.purchase_orders
        return sum(row.units for row in rows if row.day == FIRST)

    both = list(zip(lived(OFF), lived(BOOKS), strict=True))
    units = [(ahead(before), ahead(after)) for (_, before, _), (_, after, _) in both]
    assert all(before <= after for before, after in units)
    assert any(before < after for before, after in units)


def test_what_went_back_is_not_bought_again_the_next_month() -> None:
    for _, observed, _ in lived(SWAPS):
        for row in observed.brand_deals:
            if row.agreed:
                item = row.variant_id.rsplit("/", 1)[0]
                later = (
                    order.variant_id
                    for order in observed.purchase_orders
                    if row.day <= order.day <= row.day + 28 * DAY
                )
                assert not any(name.rsplit("/", 1)[0] == item for name in later)


def test_wrong_bills_and_deals_go_together() -> None:
    """A bill in dispute, a box nobody opened and a discount all meet on one bill."""
    messy = replace(
        OFF,
        booking_discount=True,
        brand_swaps=True,
        supplier_bills=True,
        supplier_habits=True,
        pays_by_record=True,
    )
    for _, observed, _ in lived(messy):
        owed: Counter[str] = Counter()
        for row in observed.postings:
            if row.kind == "invoice":
                owed[row.reference] += row.cents
            elif row.kind in ("credit", "payment"):
                owed[row.reference] -= row.cents
                assert owed[row.reference] >= 0


def test_a_run_with_deals_survives_the_disk(tmp_path: Path) -> None:
    both = replace(OFF, booking_discount=True, brand_swaps=True)
    shops = [world_store(42, index, FIRST, 215, both) for index in (0, 5)]
    result = run_batch(run_id="deals", seed=42, scenarios=shops)
    assert result.observed.brand_deals
    folder = write_run(result, tmp_path)
    assert (read_observed(folder), read_hidden(folder)) == (result.observed, result.hidden)


def test_from_the_inside_only_what_may_go_back_is_offered(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every evening of one rebuilt shop, with what its back office knows at that moment."""
    send, take, sell = (
        WorldBackOffice._send_back,
        WorldBackOffice._take_off_the_credits,
        WorldBackOffice._sell_the_leftovers,
    )
    seen: Counter[str] = Counter()

    def send_back(
        self: WorldBackOffice, today: date, visible: Visible, ordered: set[str]
    ) -> tuple[str, ...]:
        ask = self._accounts.ask

        def spy(day: date, shoes: Sequence[UnsoldShoe], **rest: object) -> tuple[Asked, ...]:
            for shoe in shoes:
                item = tuple(shoe.item.split("/"))
                assert item not in self._from_closeouts
                sizes = [row.variant_id for row in self.rows if (row.style_id, row.color) == item]
                assert not any(name in ordered or self._on_order(name) for name in sizes)
                if shoe.boxes:
                    assert shoe.quiet_days <= (day - shoe.boxes[-1][0]).days
                seen["shoes"] += 1
            return ask(day, shoes, **rest)

        monkeypatch.setattr(self._accounts, "ask", spy)
        back = send(self, today, visible, ordered)
        monkeypatch.setattr(self._accounts, "ask", ask)
        return back

    def take_off(self: WorldBackOffice, today: date) -> None:
        waiting = {one[2].reference for one in self._to_compare}
        before = len(self._posted)
        credit, looked_at = self._accounts.credit, set()

        def spy(name: str, cents: int, day: date) -> int:
            looked_at.add(name)
            return credit(name, cents, day)

        monkeypatch.setattr(self._accounts, "credit", spy)
        take(self, today)
        monkeypatch.setattr(self._accounts, "credit", credit)
        assert not waiting & looked_at, "the owner has not compared these with their boxes yet"
        seen["waiting"] += len(waiting)
        seen["credits"] += len(self._posted) - before

    def sell_leftovers(self: WorldBackOffice, today: date, visible: Visible) -> tuple:
        lines = sell(self, today, visible)
        assert not {line.reference.split("/", 1)[1].rsplit("/", 1)[0] for line in lines} & (
            self._went_back
        )
        seen["went back"] += len(self._went_back)
        return lines

    monkeypatch.setattr(WorldBackOffice, "_send_back", send_back)
    monkeypatch.setattr(WorldBackOffice, "_take_off_the_credits", take_off)
    monkeypatch.setattr(WorldBackOffice, "_sell_the_leftovers", sell_leftovers)
    options = replace(REBUILT, booking_discount=True, brand_swaps=True)
    for _ in run_stores(run_id="deals", scenarios=[world_store(42, 0, FIRST, 240, options)]):
        pass
    assert all(seen[what] for what in ("shoes", "waiting", "credits", "went back"))
