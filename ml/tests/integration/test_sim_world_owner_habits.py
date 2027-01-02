"""Owners with habits of their own, with owner_habits (ml/docs/world/OWNER-HABITS.md).

Without it every owner looks back 28 days, marks down after 60, thinks about an offer every 28
days and orders exactly what one formula says. With it each store draws its own numbers. The world
draws them and uses most of them. These tests hold the runtime to its part: every number that was
drawn is the one that is used, the manifest has all of them, and the store's records have none.
"""

import json
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import WrittenView, days_from, rows_of, small_office

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import first_campaign_day
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, buyer, plan
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.habits import USUAL, OwnerHabits
from jambo_ml.simulate.world.promotions import Campaign

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
QUARTER = 90

OFF = WorldOptions()
ON = WorldOptions(owner_habits=True)
ALL = replace(PROPOSED, owner_habits=True, supplier_habits=True)
SIMPLE = ("last_month", "weeks_of_stock")
# The fields of Buyer that a store draws for itself. The others follow from the settings.
OF_THE_BUYER = ("review_days", "skip_probability", "launch_packs", "cash_buffer_bps")

# Stores 0 and 1 for 60 days with the settings proposed for training, and what the manifest said
# about stores 0 to 15, both from before there were habits (code 2446002).
SMALL_PROPOSED = "20b1bd4e6a504a361b81eaacb31b8c9d431c445c56803997a81e76899705f739"
SOURCES = {
    OFF: "8c6306dc03bf388163998ce3a5c8187ddb3957068fcaa400fe98b303891296be",
    PROPOSED: "38e555f00af09ad074262c7d2db284fad3e974cac2b7a1859576add05ae254d7",
}


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


def drawn(index: int) -> Buyer:
    return buyer(SEED, f"store-{index}", own_habits=True)


def as_written(own: Buyer) -> dict[str, object]:
    """What the manifest says of this owner. None: drawn, and it can do nothing in this store."""
    numbers = asdict(own.habits) | {name: getattr(own, name) for name in OF_THE_BUYER}
    if not own.habits.changes_share:
        numbers["round_to"] = None
    if not own.habits.doubt_share:
        numbers["doubt_days"] = None
    return json.loads(json.dumps(numbers))


@lru_cache(maxsize=8)  # a run of half a year is large
def lived(index: int, options: WorldOptions = ON, days: int = QUARTER) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def orders_of(result: RunResult) -> list[tuple[str, int]]:
    return [(row.order_id, row.units) for row in result.observed.purchase_orders]


# --- Switched off ---


@pytest.mark.parametrize(
    ("options", "fingerprint"), [(OFF, SMALL_WORLD), (PROPOSED, SMALL_PROPOSED)], ids=["", "all 13"]
)
def test_switched_off_a_small_world_is_the_one_it_was(
    options: WorldOptions, fingerprint: str, tmp_path: Path
) -> None:
    assert (options.owner_habits, options.supplier_habits) == (False, False)
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, options), "small", tmp_path)
    assert run_fingerprint(run_dir) == fingerprint


@pytest.mark.parametrize("options", SOURCES, ids=["", "all 13"])
def test_switched_off_the_manifest_says_what_it_said(options: WorldOptions) -> None:
    said = []
    for index in range(16):
        now = dict(source(index, options))
        listed = dict(now["options"])
        # These two, and the five that came after. All are listed, as off.
        names = ("owner_habits", "supplier_habits", "catalog_habits", "demand_habits")
        names += ("drawn_spells", "store_calendar", "season_view")
        assert [listed.pop(name) for name in names] == [False] * 7
        assert listed.pop("markdown_response_share") is None  # later still
        assert listed.pop("first_buys_by_sales") is False  # and later than that
        assert [listed.pop(name) for name in ("shop_sizes", "many_suppliers")] == [False] * 2
        assert listed.pop("range_drops") is False
        assert listed.pop("style_markdowns") is False
        assert listed.pop("markdown_steps") is False
        assert listed.pop("fixed_costs") is False
        assert listed.pop("careful_refills") is False
        assert listed.pop("core_styles") is False
        assert listed.pop("baskets") is False
        assert listed.pop("level_shelves") is False
        assert listed.pop("late_patience") is False
        assert listed.pop("one_back") is False
        assert listed.pop("owner_types") is False
        assert listed.pop("shopper_types") is False
        assert listed.pop("lost_shoppers") is False
        assert listed.pop("patient_shoppers") is False
        assert listed.pop("comes_again") is False
        assert listed.pop("next_size") is False
        assert listed.pop("on_the_wall") is False
        assert listed.pop("supplier_stock") is False
        assert listed.pop("exchanges") is False
        assert listed.pop("steady_start") is False
        assert listed.pop("runs_small") is False
        assert listed.pop("record_habits") is False
        assert listed.pop("pays_by_record") is False
        assert listed.pop("supplier_credit") is False
        assert listed.pop("lasting_loss") is False
        assert listed.pop("other_costs") is False
        assert listed.pop("cuts_hours") is False
        assert listed.pop("fair_beliefs") is False
        assert listed.pop("rescues") is False
        assert listed.pop("nearest_box") is False
        assert listed.pop("order_days") is False
        assert listed.pop("smallest_order") is False
        assert listed.pop("price_rises") is False
        assert listed.pop("season_orders") is False
        assert listed.pop("hits_again") is False
        assert listed.pop("staff_roster") is False
        assert listed.pop("busy_floor") is False
        assert listed.pop("able_staff") is False
        assert listed.pop("stretched_mistakes") is False
        assert listed.pop("boxes_wait") is False
        assert listed.pop("owner_evenings") is False
        assert listed.pop("seasonal_sells_out") is False
        assert listed.pop("credit_line") is False
        assert listed.pop("one_shipment") is False
        assert listed.pop("supplier_kinds") is False
        assert listed.pop("stock_counts") is False
        assert listed.pop("wrong_rings") is False
        assert listed.pop("wrong_boxes") is False
        assert listed.pop("costs_of_sales") is False
        assert listed.pop("new_openings") is False
        assert listed.pop("smallest_shop") is False
        assert listed.pop("largest_shop") is False
        assert listed.pop("owner_pay") is False
        # The settings of the realism rebuild, all off.
        for name in (
            "owner_leaves plans_by_sales settled_mix pay_by_books slow_shoes year_memory "
            "place_year winters price_levels moves_on old_street fills_gaps older_range "
            "season_ends "
            "stocks_as_meant hopes_in_sales "
            "fits_its_sales sale_ladder steady_hours tired_owner quiet_hours wall_room pays_first "
            "goods tag_price price_elsewhere worn_range sale_draws local_trade stock_costs "
            "owner_hears supplier_ends_it counts_are_work shared_shoppers "
            "brand_turns brand_taste broken_runs line_sheets markdown_coin "
            "writes_off bad_spells keeps_up two_sellers "
            "always_follows settled_stock sound_shops sound_returns stock_is_bought reasoned_sales "
            "carry_over next_versions trades_calendar departments size_runs "
            "economy neighbours opening_hours known_dates mishaps overheads "
            "closeouts booking_discount brand_swaps thin_floor paid_cover"
        ).split():
            assert listed.pop(name) is False
        assert listed.pop("adviser") is None
        assert listed.pop("price_level") == 1.0
        said.append(now | {"options": listed})
    assert sha256(json.dumps(said).encode()).hexdigest() == SOURCES[options]


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_every_number_the_owner_drew(options: WorldOptions) -> None:
    for index in range(30):
        says = source(index, options)
        habits, interim = says["resolved"]["owner_habits"], says["interim"]
        own = drawn(index)
        assert habits == as_written(own)
        assert interim["campaign_review_days"] == own.habits.campaign_review_days
        assert interim["recount_rest_days"] == own.habits.recount_rest_days
        assert 1 <= interim["first_campaign_day"] <= own.habits.campaign_review_days


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_owner_buys_by_the_numbers_in_the_manifest(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked = 0

    def watched(
        seed: int, store_id: str, day: date, lines: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        nonlocal asked
        assert as_written(policy) == says
        assert {line.visible.look_back_days for line in lines} == {says["look_back_days"]}
        asked += 1
        return plan(seed, store_id, day, lines, policy, **cents)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    for index in range(4):
        says = source(index, options)["resolved"]["owner_habits"]
        lived.__wrapped__(index, options, 5)
    assert asked == 20


def test_the_manifest_leaves_out_a_number_that_can_do_nothing_in_this_store() -> None:
    kinds = set()
    for index in range(40):
        says = source(index)["resolved"]["owner_habits"]
        assert (says["doubt_days"] is None) == (says["doubt_share"] == 0)
        assert (says["round_to"] is None) == (says["changes_share"] == 0)
        # Every other number is there: None is about these two and nothing else.
        assert {name for name, value in says.items() if value is None} <= {"doubt_days", "round_to"}
        kinds.add((says["doubt_days"] is None, says["round_to"] is None))
    # An owner who follows the rule, one who changes orders, and one who also has doubts.
    assert kinds == {(True, True), (True, False), (False, False)}
    # The draws are what they were. Only what is written down is different.
    assert world_store(SEED, 0, MONDAY, 1, ON).back_office.policy.habits == drawn(0).habits


def test_a_store_without_an_owner_has_no_habits() -> None:
    says = source(0, replace(ON, buying=False))
    assert "owner_habits" not in says["resolved"]


# --- Every number is used: one habit at a time ---


def with_habits(monkeypatch: pytest.MonkeyPatch, **habits: object) -> None:
    """Every owner made from here on has these habits, and reviews the buying every evening."""
    own = Buyer(1, 0, 1, 0, habits=OwnerHabits(**habits))
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: own)


@pytest.mark.parametrize("look_back", [14, 28, 56])
def test_the_owner_sees_the_sales_and_the_stock_of_the_days_they_look_back(
    look_back: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: dict[date, Line] = {}

    def watched(
        seed: int, store_id: str, day: date, given: list[Line], policy: Buyer, **_: int
    ) -> Plan:
        (seen[day],) = given
        return Plan(0, 0, (), (), (), ())

    with_habits(monkeypatch, look_back_days=look_back)
    monkeypatch.setattr(assembly_back_office, "plan", watched)
    office, row = small_office(launch=MONDAY - 10 * DAY, owner_habits=True)
    days = days_from(MONDAY, 100)
    # One unit a day, and nothing on the record every fifth evening.
    sold = {(row.variant_id, day.day): 1 for day in days}
    for number, day in enumerate(days):
        office.evening(day, WrittenView({row.variant_id: 0 if number % 5 == 0 else 3}, sold))
    for number, day in enumerate(days):
        visible = seen[day.day].visible
        window = range(max(0, number - look_back + 1), number + 1)
        assert visible.look_back_days == look_back
        assert visible.sold_28d == look_back or number < look_back
        # The hand-written view has the whole run's sales, so only those up to tonight count.
        assert visible.sold_28d == len(window)
        assert visible.in_stock_days_28d == sum(n % 5 != 0 for n in window)


@pytest.mark.parametrize("after", [40, 90])
def test_an_item_is_marked_down_after_the_owners_own_days_without_a_sale(
    after: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    with_habits(
        monkeypatch, markdown_after_days=after, full_price_share=0.0, markdown_bps=(3300, 3300)
    )
    office, row = small_office(launch=MONDAY, owner_habits=True)
    view = WrittenView({row.variant_id: 4})
    cuts = []
    for day in days_from(MONDAY, after + 5):
        cuts.append(office.morning(day, view).discount_bps.get(row.variant_id, 0))
        office.evening(day, view)
    # Decided on the evening of that day, in the shop from the next morning.
    assert cuts == [0] * (after + 1) + [3300] * 4


@pytest.mark.parametrize("review", [14, 37])
def test_the_owner_thinks_about_an_offer_on_a_beat_of_their_own(
    review: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    drawn_on = []

    def one_day_offer(
        seed: int, store_id: str, start: date, rows: Sequence[Variant], *, habits: OwnerHabits
    ) -> Campaign:
        assert habits.campaign_bps == (1000, 1000)
        drawn_on.append(start)
        return Campaign(store_id, start, start, start + DAY, 1000)

    with_habits(monkeypatch, campaign_review_days=review, campaign_bps=(1000, 1000))
    monkeypatch.setattr(assembly_back_office, "campaign", one_day_offer)
    office, _ = small_office(launch=MONDAY - 10 * DAY, campaigns=True, owner_habits=True)
    for day in days_from(MONDAY, 120):
        office.morning(day, WrittenView())
        office.evening(day, WrittenView())
    first = (drawn_on[0] - MONDAY).days
    assert first == first_campaign_day(SEED, "store-1", review)
    assert drawn_on == [MONDAY + n * DAY for n in range(first, 120, review)]


def test_the_first_offer_can_be_on_any_day_of_the_owners_own_beat() -> None:
    for review in (14, 56):
        days = {first_campaign_day(SEED, f"store-{index}", review) for index in range(600)}
        assert days == set(range(1, review + 1))


@pytest.mark.parametrize("rest", [14, 45])
def test_an_item_that_was_counted_rests_for_the_owners_own_days(
    rest: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    def always_asks(
        seed: int, store_id: str, day: date, given: list[Line], *_: object, **__: int
    ) -> Plan:
        return Plan(0, 0, (), (), (given[0].visible.variant_id,), ())

    with_habits(monkeypatch, recount_rest_days=rest)
    monkeypatch.setattr(assembly_back_office, "plan", always_asks)
    office, row = small_office(launch=MONDAY - 100 * DAY, owner_habits=True)
    view = WrittenView({row.variant_id: 4})
    counted = []
    for number, day in enumerate(days_from(MONDAY, 3 * rest)):
        if office.morning(day, view).recounts:
            counted.append(number)
        office.evening(day, view)
    assert counted == [1, 1 + rest, 1 + 2 * rest]


def test_the_offers_in_the_records_are_the_owners_own() -> None:
    """Every discount is a whole percent between the limits the store drew for itself."""
    seen, usual = set(), {1500, 2500, 4000}
    for index in range(6):
        habits = drawn(index).habits
        limits = habits.markdown_bps, habits.campaign_bps
        for row in lived(index).observed.price_changes:
            if row.discount_bps:
                assert row.discount_bps % 100 == 0
                assert any(low <= row.discount_bps <= high for low, high in limits)
                seen.add(row.discount_bps)
    assert len(seen - usual) > 5


def test_owners_with_habits_do_not_all_order_what_the_rule_says() -> None:
    different = 0
    for index in range(6):
        on, off = lived(index), lived(index, OFF)
        assert orders_of(on)
        different += orders_of(on) != orders_of(off)
        # The shoppers who come are the same. Only what the owner does is another.
        came, usually = (
            [(row.day, row.visits) for row in result.hidden.traffic] for result in (on, off)
        )
        assert came == usually
    assert different == 6


# --- The two simple rules ---

# What a simple rule does not ask the owner: how far back to look, how much to keep and which slow
# items not to believe in. All of these are about how much to reorder.
NOT_ASKED = {
    "look_back_days": 14,
    "cover_pct": 170,
    "margin_pct": 0,
    "doubt_share": 0.3,
    "doubt_days": 90,
}


@pytest.mark.parametrize("rule", SIMPLE)
@pytest.mark.parametrize("index", [0, 2, 3])
def test_a_simple_rule_orders_the_same_when_all_else_about_the_owner_is_the_same(
    index: int, rule: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    options = replace(OFF, buying_rule=rule)
    off = lived(index, options)
    usual = buyer(SEED, f"store-{index}", allowance_floor=True)
    changed = replace(usual, habits=OwnerHabits(**NOT_ASKED))
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: changed)
    on = lived.__wrapped__(index, replace(options, owner_habits=True))
    assert orders_of(on) == orders_of(off) != []
    # And so is everything else that happened.
    assert rows_of(on, f"store-{index}") == rows_of(off, f"store-{index}")


@pytest.mark.parametrize("rule", SIMPLE)
def test_a_simple_rule_leaves_the_other_habits_to_the_owner(
    rule: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The habits about offers, counts, first buys and the cash kept back are the store's own.

    With those the same and only the five above put back to the usual ones, the run is the same.
    """
    options = replace(ON, buying_rule=rule)
    own, usually = lived(3, options), lived(3, replace(OFF, buying_rule=rule))
    assert rows_of(own, "store-3") != rows_of(usually, "store-3")

    back = {name: getattr(USUAL, name) for name in NOT_ASKED}
    real = buyer(SEED, "store-3", allowance_floor=True, own_habits=True)
    monkeypatch.setattr(
        assembly_back_office,
        "buyer",
        lambda *_, **__: replace(real, habits=replace(real.habits, **back)),
    )
    again = lived.__wrapped__(3, options)
    assert rows_of(again, "store-3") == rows_of(own, "store-3")


@pytest.mark.parametrize("rule", SIMPLE)
def test_under_a_simple_rule_the_manifest_says_four_weeks_and_the_rest_as_drawn(rule: str) -> None:
    looked_back = set()
    for index in range(10):
        says = source(index, replace(ON, buying_rule=rule))["resolved"]["owner_habits"]
        as_owner = source(index)["resolved"]["owner_habits"]
        looked_back.add(as_owner["look_back_days"])
        # What a rule never asks about is None, and it looks at four weeks.
        assert says == as_owner | dict.fromkeys(NOT_ASKED) | {"look_back_days": 28}
    assert looked_back != {28}


# --- What is hidden and what is not ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_no_habit_is_in_what_the_store_sees(options: WorldOptions) -> None:
    result, usual = lived(2, options), lived(2, OFF)
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    values: set[object] = set()
    for table in fields(ObservedLog):
        rows = getattr(result.observed, table.name)
        assert {type(row) for row in rows} <= {
            type(row) for row in getattr(usual.observed, table.name)
        }
        columns |= {column.name for row in rows[:1] for column in fields(row)}
        values |= {value for row in rows for value in vars(row).values()}
    assert not columns & ({field.name for field in fields(OwnerHabits)} | set(OF_THE_BUYER))
    text = " ".join(value for value in values if isinstance(value, str))
    assert not any(word in text for word in ("habit", "doubt", "owner", "changes_share"))
    # The shares are the only habits that no number in a store's books could be by chance.
    numbers = source(2, options)["resolved"]["owner_habits"].values()
    shares = {number for number in numbers if isinstance(number, float) and 0 < number < 1}
    assert shares and not shares & {value for value in values if isinstance(value, float)}


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    for index in (0, 2):
        name = f"store-{index}"
        short = lived(index, ALL, 60)
        assert rows_of(short, name) == rows_of(lived(index, ALL), name, MONDAY + 59 * DAY)


# --- Everything still adds up ---


@pytest.mark.parametrize("rule", ["owner", *SIMPLE])
def test_a_year_with_every_setting_adds_up(rule: str) -> None:
    options = replace(ALL, collections=True, buying_rule=rule)
    for index in (2, 3, 10):
        result = lived.__wrapped__(index, options, 365)
        assert reconcile(result.observed, result.hidden) == ()
        by_month: dict[int, int] = defaultdict(int)
        for order in result.observed.purchase_orders:
            by_month[order.day.month] += 1
        assert len(by_month) == 12  # nobody stops buying
        assert min(row.cash_cents for row in result.observed.cash) >= 0


def test_two_years_go_through() -> None:
    result = lived.__wrapped__(3, ALL, 730)
    assert len(result.observed.cash) == 730
    assert reconcile(result.observed, result.hidden) == ()


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--owner-habits"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-owner-habits"


@pytest.mark.parametrize("more", [[], ["--supplier-habits", "--supplier-bills", "--cartons"]])
def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path, more: list[str]) -> None:
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--owner-habits", *more, "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0


def test_the_files_do_not_depend_on_how_many_stores_are_made_at_a_time(tmp_path: Path) -> None:
    settings = Settings(SEED, 5, 30, MONDAY, ALL)
    one = make_dataset(settings, "one", tmp_path, jobs=1)
    four = make_dataset(settings, "four", tmp_path, jobs=4)
    assert run_fingerprint(one) == run_fingerprint(four)
