"""The variety gate: are the stores of a generated run different enough to train on?

    uv run python -m jambo_ml.simulate.realism.gate --runs <run folder> ... --out <new folder>

It judges every run on every row, writes gate.md and ends with an error unless every row passes
on every run, and the runs are the four development seeds made in the same way. A row that the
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
from functools import cache
from math import isfinite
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
from jambo_ml.simulate.weekly import observed_table
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.operations import operation_rules
from jambo_ml.simulate.world.product import product_rules
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.traffic import traffic_rules

SMALLEST_RUN: Final = 1000
SHORTEST_RUN: Final = 364
SEEDS: Final = (42, 7, 11, 23)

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
MOST_MISSED_WHEN_SHORT: Final = 0.30

LIMITS: Final = ("styles", "traffic_floor")
RULE_SETS: Final[dict[str, Callable]] = {
    "traffic_rules": traffic_rules,
    "product_rules": product_rules,
    "operation_rules": operation_rules,
}
# A number that so many made-up stores draw with this few values is a choice from a list.
MADE_UP_STORES: Final = 2000
FEW_VALUES: Final = 10

# The options of the generator whose limits this file can work out by itself. A run made with
# any other option switched on has to say in its manifest which stores a limit moved.
KNOWN_OPTIONS: Final = frozenset(
    (
        "styles trends stock_multiplier conditions seasonal hourly traffic_floor "
        "store_traffic_rules traffic_yearly traffic_weekends traffic_hours traffic_counts "
        "buying markdowns campaigns split_packs stock_aware_buying adaptive_buying "
        "seen_wait_buying wait_floor buying_rule returns shrinkage receipt_errors late_entries "
        "informed_opening price_replay store_product_rules store_operation_rules cartons "
        "supplier_bills store_range low_traffic_floor cash_for_range flexible_launch "
        "partial_refills sold_is_established"
    ).split()
)

ROWS: Final[dict[str, str]] = {
    "1": "No number of styles is carried by more than 10% of the stores",
    "2": "At most 5% of the stores have their range or their traffic moved by a floor or a ceiling",
    "3": "In each third by size, the widest tenth carries twice the styles of the narrowest",
    "3b": "The same in each of twenty bands of stores of nearly one size",
    "4": "Every optional form of a mechanism is in 5% to 95% of the stores",
    "5": "No two stores with one catalog, or within 2% of each other on every trait",
    "6": "No store misses over half, or over 30% while short of money on 90% of order evenings",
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
    """For a run that does not record its limits. None when this file cannot work them out.

    It can while every option that is switched on is one it knows, and the rule for the range
    as it stands here gives every store the range it really has.
    """
    worked_out = []
    for store in stores:
        source = store["source"]
        options, styles = source["options"], source["resolved"]["styles"]
        if any(v not in (None, False) and k not in KNOWN_OPTIONS for k, v in options.items()):
            return None
        if options.get("store_range"):
            return None
        seed, index = source["seed"], source["index"]
        profile = profile_as_run(seed, index, options)
        requests = profile.weekly_visits * preferences(seed, profile).conversion
        wanted = round(24 * requests / 200) if options["styles"] is None else options["styles"]
        given = max(6, min(24, wanted)) if options["styles"] is None else wanted
        if given != styles:
            return None
        unraised = business(seed, index, traffic_floor=False).weekly_visits
        moved = {"styles": wanted != styles, "traffic_floor": profile.weekly_visits != unraised}
        worked_out.append(Drawn(requests, moved))
    return worked_out


def limits_moved(stores: list[dict]) -> list[dict[str, bool]] | None:
    """For each store, whether each limit moved it. None when that is not known.

    A run may say so itself, in resolved["limits"]. Then every store has to name every limit,
    and each has to be a yes or a no.
    """
    recorded = [store["source"]["resolved"].get("limits") for store in stores]
    if all(limits is None for limits in recorded):
        drawn = drawn_stores(stores)
        return None if drawn is None else [store.limits for store in drawn]
    names = set(LIMITS).union(*(limits or {} for limits in recorded))
    whole = all(
        limits is not None
        and set(limits) == names
        and all(type(moved) is bool for moved in limits.values())
        for limits in recorded
    )
    return recorded if whole else None


def few_limited(moved: list[dict[str, bool]] | None) -> Verdict:
    """Row 2. A store moved by two limits counts once."""
    if moved is None:
        return Verdict(None, "the manifest does not say for every store which limits moved it")
    together = sum(any(store.values()) for store in moved)
    parts = ", ".join(f"{name} {sum(store[name] for store in moved)}" for name in moved[0])
    return Verdict(
        together <= MOST_LIMITED * len(moved), f"{together} of {len(moved)} stores ({parts})"
    )


def expected_requests(stores: list[dict]) -> list[float] | None:
    """The weekly requests each range was set from, as recorded or worked out."""
    recorded = [store["source"]["resolved"].get("weekly_requests") for store in stores]
    if all(requests is None for requests in recorded):
        drawn = drawn_stores(stores)
        return None if drawn is None else [store.requests for store in drawn]
    whole = all(type(n) in (int, float) and isfinite(n) and n > 0 for n in recorded)
    return recorded if whole else None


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
    met = pl.col("first_choice").eq_missing(pl.col("fulfilled_variant"))
    missed = hidden("outcomes").group_by("store_id").agg(missed=1 - met.mean())
    return (
        stores.join(short, on="store_id", how="left")
        .join(missed, on="store_id", how="left")
        .select("store_id", "missed", "short")
        .sort("store_id")
        .collect(engine="streaming")
    )


def none_broken(stores: pl.DataFrame, expected: int) -> Verdict:
    """Row 6. A store nobody asked anything of is broken too.

    One that never wanted to order counts as short of money, so what it misses decides.
    """
    if stores.height != expected:
        return Verdict(None, f"{stores.height} of {expected} stores are in the tables")
    short, missed = stores["short"].fill_null(1), stores["missed"].fill_null(1)
    often_short = short >= MOST_EVENINGS_SHORT
    poor = (often_short & (missed > MOST_MISSED_WHEN_SHORT)).sum()
    missing = (missed > MOST_MISSED).sum()
    found = (
        f"{poor} short of money and missing over 30%, {missing} missing over half; "
        f"{often_short.sum()} short of money in all, and the most any store misses is "
        f"{missed.max():.0%}"
    )
    return Verdict(poor == 0 and missing == 0, found)


def not_comparable(manifests: list[dict]) -> list[str]:
    """What keeps these runs from being one test of the generator on all four seeds."""
    problems = []
    seeds = sorted(manifest["seed"] for manifest in manifests)
    if seeds != sorted(SEEDS):
        problems.append(f"the seeds are {seeds}, and the gate asks for {sorted(SEEDS)} once each")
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


def judge(run_dir: Path, manifest: dict) -> dict[str, Verdict]:
    """Every row for one run."""
    stores = manifest["scenario"]["stores"]
    if len(stores) < SMALLEST_RUN or min(store["days"] for store in stores) < SHORTEST_RUN:
        raise ValueError(f"{run_dir}: the gate needs 1,000 stores and a year")
    resolved = [store["source"]["resolved"] for store in stores]
    styles = pl.Series([row["styles"] for row in resolved])
    # The tables sort stores by name, and the manifest has them by number.
    names = pl.DataFrame({"store_id": [store["store_id"] for store in stores]})
    traits = names.join(store_traits(run_dir), on="store_id", how="left", maintain_order="left")
    requests = expected_requests(stores)
    if requests is not None and not follow_sales(
        requests, traits["units"].fill_null(0).cast(pl.Float64).to_list()
    ):
        requests = None
    return {
        "1": one_count(styles),
        "2": few_limited(limits_moved(stores)),
        "3": range_not_size(styles.to_list(), requests, 3),
        "3b": range_not_size(styles.to_list(), requests, SIZE_BANDS),
        "4": forms_found(resolved),
        "5": no_copies(traits.select("store_id", *TRAITS), same_catalogs(run_dir), len(stores)),
        "6": none_broken(troubles(run_dir), len(stores)),
    }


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
    chosen = parser.parse_args(arguments)
    # Before the work and not after it: an earlier verdict is never overwritten.
    chosen.out.mkdir(parents=True)
    manifests = [
        json.loads((run / "manifest.json").read_text(encoding="utf-8")) for run in chosen.runs
    ]
    verdicts = {
        # Two folders can have one name, so the whole path tells the runs apart.
        f"seed {manifest['seed']}, {run}": judge(run, manifest)
        for run, manifest in zip(chosen.runs, manifests, strict=True)
    }
    problems = not_comparable(manifests)
    text = markdown(verdicts, problems)
    (chosen.out / "gate.md").write_text(text, encoding="utf-8")
    print(text)
    if problems or not all(v.passed for judged in verdicts.values() for v in judged.values()):
        sys.exit("The gate is not passed.")


if __name__ == "__main__":
    main()
