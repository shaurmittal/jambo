"""Which throws of the dice do two stores share, and which do two effects share?

    uv run python -m jambo_ml.simulate.audit.dice [--habits]

Every use of chance in the simulator starts from a name, such as
"traffic-day-v1/42/store-3/2026-03-02/...". Leave the store out of a name, and every store has
its good and bad days on the same dates. Give two effects one name, and they move together. Both
faults leave every table in good order, so a test that looks at one store's rows does not see
them.

This makes a few stores and writes down every name and the place in the code that used it.
"""

import argparse
import random
import re
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from importlib import import_module
from pathlib import Path
from types import FrameType, ModuleType
from typing import Final

import jambo_ml.simulate as simulate
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores

# The thirteen settings proposed for training data.
FOR_TRAINING: Final = WorldOptions(
    price_replay=True,
    flexible_launch=True,
    partial_refills=True,
    sold_is_established=True,
    store_traffic_rules=True,
    store_product_rules=True,
    store_range=True,
    low_traffic_floor=True,
    cash_for_range=True,
    cartons=True,
    supplier_bills=True,
    store_operation_rules=True,
    flat_weekends_27=True,
)
# The same with every habit on. It throws other dice in place of some, so both are looked at.
WITH_HABITS: Final = replace(
    FOR_TRAINING,
    collections=True,
    catalog_habits=True,
    demand_habits=True,
    drawn_spells=True,
    store_calendar=True,
    season_view=True,
    owner_habits=True,
    supplier_habits=True,
)

# And with the wider shops and what came with them. They draw their range and their suppliers from
# other dice again.
WITH_SHOPS: Final = replace(
    WITH_HABITS,
    first_buys_by_sales=True,
    shop_sizes=True,
    many_suppliers=True,
    range_drops=True,
    style_markdowns=True,
    record_habits=True,
    fixed_costs=True,
    lost_shoppers=True,
    supplier_credit=True,
    lasting_loss=True,
    other_costs=True,
    level_shelves=True,
    late_patience=True,
    shopper_types=True,
    careful_refills=True,
    owner_types=True,
)
# Every setting that is wired. The audit's own tests go by this one. Tests of others stand on
# WITH_SHOPS, and some look at what happens in one store, so a new setting does not go there.
EVERYTHING: Final = replace(
    WITH_SHOPS,
    core_styles=True,
    patient_shoppers=True,
    pays_by_record=True,
    comes_again=True,
    baskets=True,
    markdown_steps=True,
    next_size=True,
    on_the_wall=True,
    cuts_hours=True,
    exchanges=True,
    supplier_stock=True,
    fair_beliefs=True,
    rescues=True,
    owner_pay=True,
    nearest_box=True,
    smallest_shop=True,
    largest_shop=True,
    order_days=True,
    stock_counts=True,
    wrong_rings=True,
    one_shipment=True,
    costs_of_sales=True,
    new_openings=True,
    wrong_boxes=True,
    smallest_order=True,
    price_rises=True,
    runs_small=True,
    steady_start=True,
    season_orders=True,
    supplier_kinds=True,
    hits_again=True,
)

# And with the rules of the realism rebuild (docs/rebuild/CONSOLIDATION.md). Left out on purpose:
# always_follows and adviser, which are experiments, and stock_is_bought, which is for one of them.
REBUILT: Final = replace(
    EVERYTHING,
    goods=True,
    tag_price=True,
    staff_roster=True,
    busy_floor=True,
    able_staff=True,
    thin_floor=True,
    paid_cover=True,
    steady_hours=True,
    tired_owner=True,
    stretched_mistakes=True,
    boxes_wait=True,
    owner_evenings=True,
    quiet_hours=True,
    wall_room=True,
    pays_first=True,
    supplier_ends_it=True,
    counts_are_work=True,
    worn_range=True,
    shared_shoppers=True,
    booking_discount=True,
    brand_swaps=True,
    brand_turns=True,
    brand_taste=True,
    broken_runs=True,
    line_sheets=True,
    writes_off=True,
    bad_spells=True,
    keeps_up=True,
    owner_leaves=True,
    plans_by_sales=True,
    pay_by_books=True,
    settled_mix=True,
    slow_shoes=True,
    two_sellers=True,
    stock_costs=True,
    local_trade=True,
    owner_hears=True,
    sound_returns=True,
    sound_shops=True,
    settled_stock=True,
    fits_its_sales=True,
    reasoned_sales=True,
    sale_ladder=True,
    carry_over=True,
    next_versions=True,
    trades_calendar=True,
    departments=True,
    size_runs=True,
    economy=True,
    neighbours=True,
    opening_hours=True,
    known_dates=True,
    mishaps=True,
    overheads=True,
    closeouts=True,
    price_elsewhere=True,
    sale_draws=True,
)

# What stores share on purpose: the weather and the fashion of a region, and the suppliers.
SHARED_ON_PURPOSE: Final[Mapping[str, str]] = {
    "weather-v1": "stores in one time zone have the same weather",
    "economy-v2": "stores in one time zone have the same mood about prices",
    "trend-v2": "stores in one time zone have the same trend",
    "network-v2": "a supplier in trouble is late for all its stores",
    "billing-v1": "a supplier makes the same kind of mistake on every bill",
    "runtime-v1/interim-supplier-terms": "a supplier has the same terms for all its stores",
}
SHARED_WITH_HABITS: Final[Mapping[str, str]] = {
    "economy-spells-v1": "stores in one time zone change their mood about prices together",
    "economy-spell-v1": "stores in one time zone have the same mood about prices",
    "trend-spells-v1": "trends begin on the same days in one time zone",
    "trend-spell-v1": "stores in one time zone have the same trend",
    "network-habits-v1": "a supplier in trouble is in trouble for all its stores",
    "supplier-habits-v1": "a supplier has the same habits with every store",
}
# And with the wider shops as well.
SHARED_WITH_SHOPS: Final[Mapping[str, str]] = {
    "supplier-credit-v1": "a supplier is as patient with every store that pays late",
    "supplier-kind-v1": "a brand is of one kind for every store",
    "supplier-stock-v1": "a supplier runs out as often for every store",
    "ships-v1": "a supplier packs in the same way for every store",
    "smallest-order-v1": "a brand wants the same smallest order from every store",
    "price-list-v1": "a brand sends its new list to every store on one day",
    "season-book-v1": "a brand closes its book for a season on one day for every store",
    "tariffs-v1": "a year of tariffs is one for every store",
    "final-sale-v1": "each run has its own share of shops with final sale",
    "rescues-shares-v1": "each run has its own share of anxious, early and late owners",
    "new-openings-v1": "each run has its own share of new openings",
    "smallest-shop-v1": "each run has its own line for the smallest shop",
    "largest-shop-v1": "each run has its own line for the largest shop",
}
# And with the rules of the rebuild.
SHARED_WITH_REBUILT: Final[Mapping[str, str]] = {
    "two-sellers-v1": "a brand sells through the same wholesaler to every store",
    "place-v1": "shops of one region have the same weather and the same months of trade",
    "winters-v1": "the first snow falls on the same day for every shop of a region",
    "season-lean-v1": "a mild winter is mild for every shop of a region",
    "refund-year-v1": "tax refunds are late for every store or for none",
    "supplier-offers-v1": "a brand makes the same kind of offers to every store",
    "closeout-v1": "a brand shows its closeout to all its stores on the same day",
    "slumps-v1": "good and bad times are one for every store of a run",
    "pays-first-v1": "a brand waits as long for its money from every store",
    "ends-it-v1": "a supplier has had enough after as long with every store, and does the same",
    "brand-taste-v1": "most of what people think of a brand is the same in every town",
    "brand-turns-v1": "a brand gets worse or better for all its stores on the same day",
    "network-spells-v1": "a brand's trouble begins on the same day for all its stores",
    "network-spell-v1": "a brand in trouble is in trouble for all its stores",
    "owner-leaves-shares-v1": "how many owners of a run retire in a year, and how many fall ill",
}

SHARED: Final = SHARED_ON_PURPOSE | SHARED_WITH_HABITS | SHARED_WITH_SHOPS | SHARED_WITH_REBUILT

# Two places that throw the same dice on purpose, by how the names end that they may share.
SAME_LOOK: Final = frozenset(
    {
        "simulate.world.markdown_steps.deeper",
        "simulate.world.style_markdowns.markdowns_by_shoe",
    }
)
# An owner looks at a shoe on the same evenings, for a first markdown and for a deeper one.
OF_ONE_LOOK: Final = re.compile(r"^style-markdown-v1/.*/(phase|skip/[0-9-]+)$")

# With fewer stores, two may never put something on offer on the same day, and then dice they
# share there are not seen.
STORES: Final = 16
DAYS: Final = 40

type Place = str
# For every name: the places in the code that used it.
type Dice = dict[str, set[Place]]


@contextmanager
def written_down(modules: Iterable[ModuleType]) -> Iterator[Dice]:
    """While this is open, every name given to Random in these modules is written down.

    The simulator remembers some answers. They are forgotten first: a remembered answer throws
    no dice, and its name would be missed.
    """
    names: Dice = defaultdict(set)

    class Watched(random.Random):
        def __init__(self, name: object = None) -> None:
            super().__init__(name)
            names[str(name)].add(_place(sys._getframe(1)))

    changed = []
    for module in modules:
        for thing in vars(module).values():
            if forget := getattr(thing, "cache_clear", None):
                forget()
        if getattr(module, "Random", None) is random.Random:
            module.Random = Watched
            changed.append(module)
    try:
        yield names
    finally:
        for module in changed:
            module.Random = random.Random


def _place(frame: FrameType) -> Place:
    """The function that asked for the dice.

    stream() only passes the question on, and so does the stream that leans with the owner's type.
    """
    while frame.f_back is not None and (
        frame.f_code.co_name == "stream" or frame.f_code.co_qualname == "_Leaning.__init__"
    ):
        frame = frame.f_back
    return f"{frame.f_globals['__name__'].removeprefix('jambo_ml.')}.{frame.f_code.co_qualname}"


def effect(name: str, seed: int) -> str:
    """The part of a name that says what it is for: what comes before the seed.

    The streams of the runtime all begin with runtime-v1, so there it is the next part too.
    """
    before, _, after = name.partition(f"/{seed}")
    first = after.strip("/").split("/")[0]
    return f"{before}/{first}" if before == "runtime-v1" else before


def shared_by_stores(stores: Sequence[Dice], seed: int) -> dict[str, str]:
    """Effects in which two stores used the very same dice, each with one such name.

    What stores share on purpose is left out.
    """
    seen: set[str] = set()
    found: dict[str, str] = {}
    for dice in stores:
        for name in sorted(seen & dice.keys()):
            if effect(name, seed) not in SHARED:
                found.setdefault(effect(name, seed), name)
        seen |= dice.keys()
    return found


def used_in_two_places(stores: Sequence[Dice]) -> dict[tuple[Place, ...], str]:
    """The places in the code that threw the same dice, each group with one such name."""
    found: dict[tuple[Place, ...], str] = {}
    for dice in stores:
        for name, places in sorted(dice.items()):
            if places == SAME_LOOK and OF_ONE_LOOK.match(name):
                continue
            if len(places) > 1:
                found.setdefault(tuple(sorted(places)), name)
    return found


def _the_simulator() -> list[ModuleType]:
    """Every module that makes a run. They are found by file: world/ is not a package."""
    (folder,) = map(Path, simulate.__path__)
    names = (
        ".".join(file.relative_to(folder).with_suffix("").parts)
        for file in sorted(folder.rglob("*.py"))
        if file.name != "__init__.py"
    )
    return [
        import_module(f"{simulate.__name__}.{name}")
        for name in names
        if not name.startswith(("audit.", "realism."))
    ]


def dice_of_stores(
    seed: int, stores: int, days: int, first_day: date, options: WorldOptions = FOR_TRAINING
) -> list[Dice]:
    """Make each of the first stores on its own, and give back the dice it used."""
    modules = _the_simulator()
    result = []
    for index in range(stores):
        with written_down(modules) as names:
            scenario = world_store(seed, index, first_day, days, options)
            for _ in run_stores(run_id="dice", scenarios=[scenario]):
                pass
        result.append(dict(names))
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Look for dice that two stores or effects share.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--stores", type=int, default=STORES)
    parser.add_argument("--days", type=int, default=DAYS)
    parser.add_argument("--habits", action="store_true", help="switch every habit on")
    parser.add_argument("--shops", action="store_true", help="the habits, and the wider shops")
    parser.add_argument("--everything", action="store_true", help="every setting that is wired")
    parser.add_argument("--rebuilt", action="store_true", help="and the rules of the rebuild")
    given = parser.parse_args(argv)
    options = WITH_SHOPS if given.shops else WITH_HABITS if given.habits else FOR_TRAINING
    options = EVERYTHING if given.everything else options
    options = REBUILT if given.rebuilt else options
    dice = dice_of_stores(given.seed, given.stores, given.days, date(2026, 1, 5), options)
    print(f"{len(set().union(*dice)):,} names of dice in {given.stores} stores")
    by_stores, in_places = shared_by_stores(dice, given.seed), used_in_two_places(dice)
    for what, name in by_stores.items():
        print(f"Two stores share the dice of {what}, for example {name}")
    for places, name in in_places.items():
        print(f"{' and '.join(places)} use the same dice, for example {name}")
    if not (by_stores or in_places):
        print("No two stores and no two effects share dice that they should not")
    return int(bool(by_stores or in_places))


if __name__ == "__main__":
    sys.exit(main())
