"""The variety gate: are the stores of a generated run different enough to train on?

    uv run python -m jambo_ml.simulate.realism.gate --runs <run folder> ... --out <new folder>
    uv run python -m jambo_ml.simulate.realism.gate --together --runs ... --out <new folder>

It judges every run on every row, writes gate.md and ends with an error unless every row passes
on every run, and the runs are the four development seeds made in the same way. With --together
it judges many small runs of different seeds as one set of stores. A row that the
run's records cannot answer is "not judged", which is no pass. The thresholds are the builders'
own assumptions and come from no real store. docs/realism/GATE.md says why each row is the way
it is.

Row 6 and the limits need hidden records. The gate judges the generator, so it may read them.
"""

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from functools import cache
from inspect import signature
from math import isclose
from pathlib import Path
from typing import Final

import numpy as np
import polars as pl

from jambo_ml.simulate.realism.variety import (
    TRAITS,
    near_copies,
    profile_as_run,
    same_catalogs,
    store_traits,
)
from jambo_ml.simulate.truth import closing_days
from jambo_ml.simulate.weekly import observed_table
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import drawn_range, sized_range, usual_range
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.new_openings import new_opening, what_the_owner_knows
from jambo_ml.simulate.world.operations import OperationRules, operation_rules
from jambo_ml.simulate.world.product import product_rules
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.traffic import traffic_rules

SMALLEST_RUN: Final = 1000
SHORTEST_RUN: Final = 364
SEEDS: Final = (42, 7, 11, 23)
# A run has four suppliers and one weather for each of four regions, whatever its size.
FEWEST_SEEDS: Final = 50

MOST_ON_ONE_COUNT: Final = 0.10
MOST_LIMITED: Final = 0.05
RANGE_RATIO: Final = 2.0
SIZE_BANDS: Final = 20
# Requests agree with units sold at 0.98 today. Visits, the likeliest wrong number, at 0.78.
LEAST_AGREEMENT: Final = 0.9
FEWEST_WITH_A_FORM: Final = 0.05
COPY: Final = 0.02
CLOSE: Final = 0.10
MOST_EVENINGS_SHORT: Final = 0.90
MOST_MISSED: Final = 0.50
# Shaurya's decision of 28 December 2026, after 7 of 1,040 stores did.
MOST_THAT_MISS_OVER_HALF: Final = 0.02
MOST_MISSED_WHEN_SHORT: Final = 0.30

RULE_SETS: Final[dict[str, Callable]] = {
    "traffic_rules": traffic_rules,
    "product_rules": product_rules,
    "operation_rules": operation_rules,
}
EVENTS: Final = ("returns", "shrinkage", "receipt_errors", "late_entries")
# A number that so many made-up stores draw with this few values is a choice from a list.
MADE_UP_STORES: Final = 2000
FEW_VALUES: Final = 10

# The options of the generator that this lane has looked at. A run made with any other option
# switched on is not judged, because the option may change the range, the traffic or a limit.
KNOWN_OPTIONS: Final = frozenset(
    (
        "styles trends stock_multiplier price_level conditions seasonal hourly traffic_floor "
        "store_traffic_rules traffic_yearly traffic_weekends traffic_hours traffic_counts "
        "buying markdowns campaigns split_packs stock_aware_buying adaptive_buying "
        "seen_wait_buying wait_floor buying_rule returns shrinkage receipt_errors late_entries "
        "informed_opening price_replay store_product_rules store_operation_rules cartons "
        "supplier_bills store_range low_traffic_floor cash_for_range flexible_launch "
        "partial_refills sold_is_established flat_weekends_27 collections "
        "owner_habits supplier_habits catalog_habits demand_habits drawn_spells "
        "markdown_response_share store_calendar season_view first_buys_by_sales range_drops "
        "record_habits shop_sizes many_suppliers style_markdowns fixed_costs lost_shoppers "
        "supplier_credit lasting_loss other_costs "
        "level_shelves late_patience shopper_types careful_refills owner_types core_styles "
        "patient_shoppers comes_again pays_by_record baskets markdown_steps next_size on_the_wall "
        "cuts_hours exchanges supplier_stock fair_beliefs "
        "rescues owner_pay smallest_shop largest_shop nearest_box "
        "counts_are_work "
        "order_days stock_counts wrong_rings one_shipment costs_of_sales new_openings "
        "wrong_boxes smallest_order price_rises runs_small "
        "steady_start season_orders credit_line supplier_kinds hits_again "
        "brand_turns brand_taste broken_runs line_sheets markdown_coin"
    ).split()
)
# Options that are being built. The builder may merge them, and a run that uses one is not judged
# until this lane has read its code and moved the name to the list above.
ANNOUNCED_OPTIONS: Final[frozenset[str]] = frozenset(
    (
        "one_back seasonal_sells_out goods tag_price local_trade stock_costs "
        "owner_hears adviser always_follows "
        "sound_returns settled_stock sound_shops reasoned_sales stock_is_bought carry_over "
        "next_versions trades_calendar departments size_runs economy neighbours "
        "price_elsewhere worn_range sale_draws fits_its_sales sale_ladder steady_hours tired_owner "
        "quiet_hours wall_room pays_first booking_discount brand_swaps supplier_ends_it "
        "shared_shoppers writes_off bad_spells keeps_up "
        "owner_leaves two_sellers plans_by_sales settled_mix pay_by_books slow_shoes year_memory "
        "stocks_as_meant hopes_in_sales place_year winters price_levels moves_on old_street "
        "fills_gaps older_range season_ends opening_hours known_dates closeouts overheads mishaps "
        "staff_roster "
        "busy_floor able_staff thin_floor paid_cover stretched_mistakes boxes_wait owner_evenings"
    ).split()
)

ROWS: Final[dict[str, str]] = {
    "1": "No number of styles is carried by more than 10% of the stores",
    "2": "At most 5% of the stores have their range or their traffic moved by a floor or a ceiling",
    "3": "In each third by size, the widest tenth carries twice the styles of the narrowest",
    "3b": "The same in each of twenty bands of stores of nearly one size",
    "4": "Every optional form of a mechanism is in 5% to 95% of the stores",
    "5": "No two stores with one catalog, or within 2% of each other on every trait",
    "6": "At most 2% of the stores miss over half of those who came in. No other "
    "misses over 30% while short of money on 90% of order evenings",
}


@dataclass(frozen=True)
class Verdict:
    """passed is None when the run does not hold what the row needs."""

    passed: bool | None
    found: str


def one_count(styles: pl.Series) -> Verdict:
    """Row 1."""
    most = styles.value_counts(sort=True).row(0)
    allowed = MOST_ON_ONE_COUNT * len(styles)
    return Verdict(most[1] <= allowed, f"{most[1]} of {len(styles)} stores carry {most[0]}")


@dataclass(frozen=True)
class Drawn:
    """What a store was drawn as, and which limits moved it."""

    requests: float
    limits: dict[str, bool]


def drawn_stores(stores: list[dict]) -> list[Drawn] | None:
    """What the world's code gives for every store of the run. None when that is not known.

    A manifest that is wrong must not pass, so nothing in it is taken on trust. It is None when
    an option is switched on that this file does not know, when the range comes out as another
    number of styles than the store has, or when the manifest records other limits or requests
    than the ones worked out here.
    """
    drawn = []
    for store in stores:
        source = store["source"]
        options, resolved = source["options"], source["resolved"]
        if any(
            value is not None and value is not False and name not in KNOWN_OPTIONS
            for name, value in options.items()
        ):
            return None
        seed, index = source["seed"], source["index"]
        profile = profile_as_run(seed, index, options)
        # An owner who guesses the traffic wrong also carries more styles, or fewer.
        own = {}
        if options.get("catalog_habits"):
            habits = catalog_habits(seed, profile.store_id)
            if options.get("new_openings"):
                # Who has a shop already is seldom far off with that guess.
                habits = what_the_owner_knows(new_opening(seed, profile.store_id), habits)
            own["habits"] = habits
        draw = usual_range
        if options.get("store_range"):
            draw = sized_range if options.get("shop_sizes") else drawn_range
        ranged = draw(seed, profile, **own)
        given = ranged.styles if options["styles"] is None else options["styles"]
        unraised = business(seed, index, traffic_floor=False).weekly_visits
        limits = {
            "styles": options["styles"] is None and ranged.moved,
            "traffic_floor": profile.weekly_visits != unraised,
        }
        requests = profile.weekly_visits * preferences(seed, profile).conversion
        recorded = resolved.get("weekly_requests", requests)
        said = resolved["styles"]
        if options.get("steady_start"):
            # For the same money a small store opens with fewer styles than were drawn for it.
            said = resolved.get("styles_drawn", said)
        if (
            given != said
            or resolved["styles"] > said
            or resolved.get("limits", limits) != limits
            or type(recorded) not in (int, float)
            or not isclose(recorded, requests)
        ):
            return None
        drawn.append(Drawn(requests, limits))
    return drawn


def few_limited(moved: list[dict[str, bool]] | None) -> Verdict:
    """Row 2. A store moved by two limits counts once."""
    if moved is None:
        return Verdict(None, "the manifest and the world's code do not give the same stores")
    together = sum(any(store.values()) for store in moved)
    parts = ", ".join(f"{name} {sum(store[name] for store in moved)}" for name in moved[0])
    return Verdict(
        together <= MOST_LIMITED * len(moved), f"{together} of {len(moved)} stores ({parts})"
    )


def carried_styles(run_dir: Path, stores: list[dict]) -> list[int]:
    """How many styles each store opened with. An error when the catalog holds another number.

    The catalog also lists the styles of later collections, and the manifest says how many they
    are. The rows on the range judge what was drawn for a store of its size, which is the
    opening range. A store that closed never listed the collections after that day, so there the
    styles of its first day have to be right, and no more in all than were planned. A collection it
    had heard of before the run is on the first day's list too, and is not of the opening range.
    """
    catalog = observed_table(run_dir, "catalog")

    def count(rows: pl.LazyFrame) -> dict[str, int]:
        styles = rows.group_by("store_id").agg(pl.col("style_id").n_unique())
        return dict(styles.collect().iter_rows())

    counted, closed = count(catalog), closing_days(run_dir)
    first_day = {}
    if closed:
        arrivals = [
            (store["store_id"], date.fromisoformat(day))
            for store in stores
            for day in (store["source"]["resolved"].get("collections") or {}).get(
                "arrival_days", []
            )
        ]
        coming = pl.LazyFrame(
            arrivals, schema={"store_id": pl.String, "launch_day": pl.Date}, orient="row"
        )
        first_list = catalog.filter(pl.col("at") == pl.col("at").min().over("store_id"))
        first_day = count(first_list.join(coming, on=["store_id", "launch_day"], how="anti"))
    opened, wrong = [], []
    for store in stores:
        resolved = store["source"]["resolved"]
        added = (resolved.get("collections") or {}).get("styles_added", 0)
        name, planned = store["store_id"], resolved["styles"] + added
        if name in closed:
            right = first_day.get(name) == resolved["styles"] and counted[name] <= planned
        else:
            right = counted.get(name) == planned
        if not right:
            wrong.append(name)
        opened.append(resolved["styles"])
    if wrong:
        raise ValueError(f"{len(wrong)} stores have another catalog than recorded: {wrong[:3]}")
    return opened


def follow_sales(requests: list[float], units: list[float]) -> bool:
    """Whether the expected requests put the stores in about the order that units sold do.

    A wrongly recorded number would mix small and large stores in one band, and rows 3 and 3b
    would then find a wide range where there is none.
    """
    places = pl.DataFrame({"a": requests, "b": units}).select(pl.all().rank())
    if places["a"].n_unique() < 2 or places["b"].n_unique() < 2:
        return False
    return float(np.corrcoef(places["a"], places["b"])[0, 1]) >= LEAST_AGREEMENT


def range_ratios(styles: Sequence[float], requests: Sequence[float], bands: int) -> list[float]:
    """In bands of equally many stores by requests: styles of the widest over the narrowest tenth.

    Each tenth is taken as its average.
    """
    carried, order = np.asarray(styles, dtype=float), np.argsort(requests, kind="stable")
    ratios = []
    for band in np.array_split(order, bands):
        ranked = np.sort(carried[band])
        tenth = max(1, round(len(ranked) / 10))
        ratios.append(float(ranked[-tenth:].mean() / ranked[:tenth].mean()))
    return ratios


def range_not_size(
    styles: Sequence[float], requests: Sequence[float] | None, bands: int
) -> Verdict:
    """Rows 3 and 3b."""
    if requests is None:
        return Verdict(None, "no usable record of how many requests each store expects")
    ratios = range_ratios(styles, requests, bands)
    enough = sum(ratio >= RANGE_RATIO for ratio in ratios)
    shown = f"{enough} of {bands} reach 2; the lowest is {min(ratios):.2f}"
    return Verdict(enough == bands, shown)


@cache
def possible_forms(rule_set: str) -> dict[str, frozenset[str]]:
    """Every value the generator can give a rule, from drawing it for many made-up stores.

    Rules that are drawn from a range, such as the height of a wave, have no forms.
    """
    draws = [asdict(RULE_SETS[rule_set](0, f"made-up-{n}")) for n in range(MADE_UP_STORES)]
    forms = {rule: frozenset(json.dumps(draw[rule]) for draw in draws) for rule in draws[0]}
    return {rule: values for rule, values in forms.items() if len(values) <= FEW_VALUES}


def forms_found(resolved: list[dict]) -> Verdict:
    """Row 4. A form is one value of a rule that is chosen from a list."""
    missing = [
        f"{rule_set}.{rule}"
        for rule_set in RULE_SETS
        for rule in possible_forms(rule_set)
        if any(rule not in (store.get(rule_set) or {}) for store in resolved)
    ]
    if missing:
        sets = sorted({name.split(".")[0] for name in missing})
        return Verdict(None, f"not in the manifest of every store: {', '.join(sets)}")
    outside, forms = [], 0
    for rule_set in RULE_SETS:
        for rule, possible in possible_forms(rule_set).items():
            seen = [json.dumps(store[rule_set][rule]) for store in resolved]
            for form in sorted(possible | set(seen)):
                forms += 1
                share = seen.count(form) / len(seen)
                if not FEWEST_WITH_A_FORM <= share <= 1 - FEWEST_WITH_A_FORM:
                    outside.append(f"{rule_set}.{rule} {form} {share:.1%}")
    if outside:
        return Verdict(False, "; ".join(outside))
    return Verdict(True, f"all {forms} forms")


def no_copies(traits: pl.DataFrame, repeated: int, stores: int) -> Verdict:
    """Row 5. The pairs within 10% are shown and decide nothing."""
    unknown = stores - traits.fill_nan(None).drop_nulls().height
    if unknown:
        return Verdict(None, f"{unknown} of {stores} stores lack a trait")
    copies, close = (near_copies(traits, within).height for within in (COPY, CLOSE))
    found = f"{repeated} repeated catalogs, {copies} pairs within 2% ({close} within 10%)"
    return Verdict(repeated == 0 and copies == 0, found)


def troubles(run_dir: Path) -> pl.DataFrame:
    """Per store: the share of its ordering evenings it was short of money, and of misses.

    An ordering evening is one on which the owner ordered something or put an order off. Many
    owners look at an item once in two weeks, so in a small store most evenings are neither.
    """

    def hidden(table: str) -> pl.LazyFrame:
        return pl.scan_parquet(run_dir / "hidden" / f"synthetic_hidden_{table}.parquet")

    stores = observed_table(run_dir, "store_days").select("store_id").unique()
    put_off = hidden("deferred_orders").select("store_id", "day", short=pl.lit(1))
    ordered = observed_table(run_dir, "purchase_orders").select("store_id", "day", short=pl.lit(0))
    evenings = pl.concat([put_off, ordered]).group_by("store_id", "day").agg(pl.col("short").max())
    short = evenings.group_by("store_id").agg(pl.col("short").mean())
    on_the_wall = (run_dir / "hidden" / "synthetic_hidden_not_on_the_wall.parquet").is_file()

    def missed_one(wish: str) -> pl.Expr:
        return 1 - pl.col(wish).eq_missing(pl.col("fulfilled_variant")).cast(pl.Int64)

    # One person counts once, by their first wish: with comes_again they can ask again for it, and
    # with baskets they can want a second thing. With exchanges they can bring something back and
    # ask for another size.
    later = pl.col("event_id").str.contains(r"/(2|again-\d+|exchange)$")
    first_asks = hidden("outcomes").filter(~later)
    if on_the_wall:
        # Who sees that a shoe is not there asks for another one, or for nothing. They still did not
        # get what they came for, so the row goes by what they wanted. What they asked for is shown.
        changed = hidden("not_on_the_wall").filter(~later)
        unspoken = changed.filter(pl.col("asked_for").is_null()).select(
            "store_id", asked=pl.lit(1), missed=pl.lit(1), said=pl.lit(0), refused=pl.lit(0)
        )
        others = changed.select("store_id", "event_id", "wanted")
        spoken = first_asks.join(others, on=["store_id", "event_id"], how="left").select(
            "store_id",
            "first_choice",
            "fulfilled_variant",
            wanted=pl.coalesce("wanted", "first_choice"),
        )
    else:
        unspoken = None
        spoken = first_asks.with_columns(wanted=pl.col("first_choice"))
    asked = spoken.select(
        "store_id",
        asked=pl.lit(1),
        missed=missed_one("wanted"),
        said=pl.lit(1),
        refused=missed_one("first_choice"),
    )
    if unspoken is not None:
        asked = pl.concat([asked, unspoken], how="vertical_relaxed")
    missed = (
        asked.group_by("store_id")
        .agg(pl.col("asked", "missed", "said", "refused").sum())
        .select(
            "store_id",
            "asked",
            missed=pl.col("missed") / pl.col("asked"),
            missed_asked=pl.when(pl.col("said") > 0).then(pl.col("refused") / pl.col("said")),
        )
    )
    found = stores.join(short, on="store_id", how="left").join(missed, on="store_id", how="left")
    columns = ["store_id", "missed", "short", *(["missed_asked"] if on_the_wall else [])]
    if (run_dir / "hidden" / "synthetic_hidden_stayed_home.parquet").is_file():
        # With lost_shoppers. Missed is who came and left without it. Who stays away after being
        # let down is a lost regular and is counted apart (Ishnoor, 29 December 2026).
        lost = hidden("stayed_home").group_by("store_id").agg(lost=pl.col("requests").sum())
        everybody = pl.col("asked").fill_null(0) + pl.col("lost").fill_null(0)
        found = found.join(lost, on="store_id", how="left").with_columns(
            stayed_home=pl.when(everybody > 0).then(pl.col("lost").fill_null(0) / everybody)
        )
        columns.append("stayed_home")
    return found.select(columns).sort("store_id").collect(engine="streaming")


def none_broken(stores: pl.DataFrame, expected: int, closed: int = 0) -> Verdict:
    """Row 6. A few stores may miss over half. One that nobody asked anything of is one of them.

    Any other store that is nearly always short of money and misses over 30% fails the row.

    One that never wanted to order counts as short of money, so what it misses decides.
    A store that closed for good is judged on the days it was there. How many did is only shown.
    So are the lost regulars, or a store that drives people away would look better unseen.
    """
    if stores.height != expected:
        return Verdict(None, f"{stores.height} of {expected} stores are in the tables")
    short, missed = stores["short"].fill_null(1), stores["missed"].fill_null(1)
    often_short = short >= MOST_EVENINGS_SHORT
    over_half = missed > MOST_MISSED
    missing = over_half.sum()
    poor = (often_short & (missed > MOST_MISSED_WHEN_SHORT) & ~over_half).sum()
    found = (
        f"{missing} of {expected} missing over half; {poor} short of money and missing 30 to 50%; "
        f"{often_short.sum()} short of money in all, and the most any store misses is "
        f"{missed.max():.0%}"
    )
    if "missed_asked" in stores.columns:
        said = (stores["missed_asked"].fill_null(1) > MOST_MISSED).sum()
        found += f"; {said} missing over half by what they asked for"
    if "stayed_home" in stores.columns:
        away = stores["stayed_home"].fill_null(0)
        with_them = (missed * (1 - away) + away > MOST_MISSED).sum()
        found += (
            f"; lost regulars, who are not counted, are {away.mean():.0%} of those who would have "
            f"asked in the average store and {away.max():.0%} in the worst, and with them "
            f"{with_them} would miss over half"
        )
    if closed:
        found += f"; {closed} closed for good"
    return Verdict(poor == 0 and missing <= MOST_THAT_MISS_OVER_HALF * expected, found)


def not_comparable(manifests: list[dict], together: bool = False) -> list[str]:
    """What keeps these runs from being one test of the generator."""
    problems = []
    seeds = sorted(manifest["seed"] for manifest in manifests)
    if together:
        if len(set(seeds)) < len(seeds):
            problems.append("a seed is in the set twice")
        if len(set(seeds)) < FEWEST_SEEDS:
            problems.append(f"{len(set(seeds))} seeds, and the gate asks for {FEWEST_SEEDS}")
    elif seeds != sorted(SEEDS):
        # Never the seeds themselves: those of the final data are secret.
        problems.append(f"the seeds are not {sorted(SEEDS)}, once each")
    versions = {manifest.get("code_revision") for manifest in manifests}
    if len(versions) > 1:
        problems.append("the runs were made by different versions of the code")
    # Two runs with uncommitted changes can carry one name and still come from different code.
    if any(not version or version.endswith("-dirty") for version in versions):
        problems.append("a run was made by code that was not committed")
    if any(
        store["source"]["seed"] != manifest["seed"]
        for manifest in manifests
        for store in manifest["scenario"]["stores"]
    ):
        problems.append("a run has stores of another seed than its own")
    settings = {
        json.dumps([store["first_day"], store["days"], store["source"]["options"]], sort_keys=True)
        for manifest in manifests
        for store in manifest["scenario"]["stores"]
    }
    if len(settings) > 1:
        problems.append("the stores differ in their options, first day or length")
    return problems


def same_run(run_dir: Path, manifest: dict) -> None:
    """An error when the tables are not the ones that this manifest was written for.

    Runs of one seed have the same stores, so tables of one run with the manifest of another
    look right until the rows are counted.
    """
    tables = {table.relative_to(run_dir).as_posix() for table in run_dir.rglob("*.parquet")}
    if tables != set(manifest["tables"]):
        raise ValueError(f"{run_dir}: the manifest lists other tables than the folder has")
    for name, rows in manifest["tables"].items():
        table = pl.scan_parquet(run_dir / name)
        found, first, last = (
            table.select(pl.len(), first=pl.col("run_id").min(), last=pl.col("run_id").max())
            .collect()
            .row(0)
        )
        if found != rows:
            raise ValueError(f"{run_dir}: {name} has {found} rows, and the manifest says {rows}")
        if found and {first, last} != {manifest["run_id"]}:
            raise ValueError(f"{run_dir}: {name} is from another run than {manifest['run_id']}")
    covered = (
        observed_table(run_dir, "store_days")
        .group_by("store_id")
        .agg(first=pl.col("day").min(), last=pl.col("day").max(), days=pl.col("day").n_unique())
        .collect()
    )
    found = {store: (str(first), str(last), days) for store, first, last, days in covered.rows()}
    said, closed = {}, closing_days(run_dir)
    for store in manifest["scenario"]["stores"]:
        first = date.fromisoformat(store["first_day"])
        # A store that went out of business has no rows after its last evening.
        last = closed.get(store["store_id"], first + timedelta(days=store["days"] - 1))
        said[store["store_id"]] = (str(first), str(last), (last - first).days + 1)
    if found != said:
        raise ValueError(f"{run_dir}: the stores have other days than the manifest says")


def own_rules(store: dict) -> bool:
    """Whether the recorded rules are the ones that the world's code draws for this store."""
    source, seed, name = store["source"], store["source"]["seed"], store["store_id"]
    options = source["options"]
    for rule_set, draw in RULE_SETS.items():
        drawn = None
        if options.get(f"store_{rule_set}"):
            # With exchanges more stores take nothing back. A world from before that has no swaps.
            swaps = options.get("exchanges") and "swaps" in signature(draw).parameters
            rules = draw(seed, name, swaps=True) if swaps else draw(seed, name)
            if rule_set == "operation_rules":
                rules = rules.allowed_by(OperationRules(*(options[e] for e in EVENTS)))
            drawn = json.loads(json.dumps(asdict(rules)))
        if source["resolved"].get(rule_set) != drawn:
            return False
    return True


def judge(run_dir: Path, manifest: dict) -> dict[str, Verdict]:
    """Every row for one run."""
    return judge_together([(run_dir, manifest)])


def judge_together(runs: Sequence[tuple[Path, dict]]) -> dict[str, Verdict]:
    """Every row for the stores of all these runs, taken as one set."""
    stores = [store for _, manifest in runs for store in manifest["scenario"]["stores"]]
    if len(stores) < SMALLEST_RUN or min(store["days"] for store in stores) < SHORTEST_RUN:
        raise ValueError(f"{runs[0][0]}: the gate needs 1,000 stores and a year")
    for run_dir, manifest in runs:
        same_run(run_dir, manifest)
    resolved = [store["source"]["resolved"] for store in stores]
    forms = Verdict(None, "some stores have other rules than the world's code draws for them")
    if all(own_rules(store) for store in stores):
        forms = forms_found(resolved)
    styles = [n for run, made in runs for n in carried_styles(run, made["scenario"]["stores"])]
    drawn = drawn_stores(stores)
    # The tables sort stores by name, and the manifest has them by number. Every run has a
    # store-0, so the place of the run goes in front of the name.
    names = pl.DataFrame(
        {
            "store_id": [
                f"{place}/{store['store_id']}"
                for place, (_, manifest) in enumerate(runs)
                for store in manifest["scenario"]["stores"]
            ]
        }
    )
    traits = names.join(
        _of_all(runs, store_traits), on="store_id", how="left", maintain_order="left"
    )
    requests = None if drawn is None else [store.requests for store in drawn]
    if requests is not None and not follow_sales(
        requests, traits["units"].fill_null(0).cast(pl.Float64).to_list()
    ):
        requests = None
    repeated = same_catalogs(*(run_dir for run_dir, _ in runs))
    return {
        "1": one_count(pl.Series(styles)),
        "2": few_limited(None if drawn is None else [store.limits for store in drawn]),
        "3": range_not_size(styles, requests, 3),
        "3b": range_not_size(styles, requests, SIZE_BANDS),
        "4": forms,
        "5": no_copies(traits.select("store_id", *TRAITS), repeated, len(stores)),
        "6": none_broken(
            _of_all(runs, troubles), len(stores), sum(len(closing_days(run)) for run, _ in runs)
        ),
    }


def _of_all(
    runs: Sequence[tuple[Path, dict]], table: Callable[[Path], pl.DataFrame]
) -> pl.DataFrame:
    """One table of all runs, with the place of the run in front of every store's name."""
    return pl.concat(
        [
            table(run_dir).with_columns(store_id=pl.format(f"{place}/{{}}", "store_id"))
            for place, (run_dir, _) in enumerate(runs)
        ],
        how="vertical_relaxed",
    )


def markdown(verdicts: dict[str, dict[str, Verdict]], problems: list[str]) -> str:
    """What is wrong with the set of runs, then a table per row of the gate."""
    words = {True: "passed", False: "FAILED", None: "NOT JUDGED"}
    lines = ["# The variety gate", "", "Generated data, no real store.", ""]
    lines += [f"**Not a full gate:** {problem}." for problem in problems]
    for row, meaning in ROWS.items():
        lines += [f"## {row}. {meaning}", "", "| Run | Verdict | Found |", "|---|---|---|"]
        for run, judged in verdicts.items():
            lines.append(f"| {run} | {words[judged[row].passed]} | {judged[row].found} |")
        lines.append("")
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--together", action="store_true", help="judge the runs as one set of stores"
    )
    chosen = parser.parse_args(arguments)
    # Before the work and not after it: an earlier verdict is never overwritten.
    chosen.out.mkdir(parents=True)
    manifests = [
        json.loads((run / "manifest.json").read_text(encoding="utf-8")) for run in chosen.runs
    ]
    runs = list(zip(chosen.runs, manifests, strict=True))
    if chosen.together:
        verdicts = {f"{len(runs)} runs together": judge_together(runs)}
    else:
        # Two folders can have one name, so the whole path tells the runs apart.
        # Only a development seed is named, because those of the final data are secret.
        verdicts = {
            f"seed {made['seed']}, {run}" if made["seed"] in SEEDS else str(run): judge(run, made)
            for run, made in runs
        }
    problems = not_comparable(manifests, chosen.together)
    text = markdown(verdicts, problems)
    (chosen.out / "gate.md").write_text(text, encoding="utf-8")
    print(text)
    if problems or not all(v.passed for judged in verdicts.values() for v in judged.values()):
        sys.exit("The gate is not passed.")


if __name__ == "__main__":
    main()
