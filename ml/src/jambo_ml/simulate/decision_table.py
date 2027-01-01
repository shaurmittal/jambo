"""Buying policies side by side, in dollars: one table from several saved runs of the same stores.

    uv run python -m jambo_ml.simulate.decision_table --runs <run> <run> <run> \\
        --labels a b c --holding-rate 0.20 --out <a new folder>

Each run is one policy: the same stores and the same people walking in, with another way of
buying stock. It writes policy_table.json and policy_table.md. Both hold hidden numbers, so a
model must never read them, and no number in them describes a real store.

Runs are compared only when they are the same world. They need the same seed, the same stores
(id, currency, time zone, first day and number of days), and in every store the same number of
visits on every day: who walks in must not depend on what the owner decided. Anything else is
refused. What shoppers ask for may differ, because a discount wins some of them over. So the
store-days with another number of requests are counted and reported.

Some settings of the world let people answer to what the owner did: they stay at home, wait for a
markdown, come again, or do not ask for what is gone. It is still one world. So the check goes by
who set out for the store before the owner had a say in it (who_set_out in truth.py), and what
the setting changes has lines of its own in the table, which are only there when it is on. What
they mean is in _SETTINGS and _MORE_LINES below, and under the table.

A store that closed for good under any policy is left out of the money of all of them. The first
row counts those stores, the page names them, and a block at its end has what happened in them.
Runs of which no store is left are refused.

US and Canadian dollars are never added together. All money is in whole cents until it is
written down. A share and a rate are not money.

What each number is
-------------------

What a unit cost and its list price are always those on the brand's list of the day a line is
about: of the sale, of the request, of the close. They only change with `price_rises`.

- **Sales lost to empty shelves.** For every request in which the shopper left with nothing, the
  list price of what they asked for first. It is not what the store would have earned:
  the cost is not taken off, some of these shoppers would have paid less in a markdown, and some
  would have brought the item back. Shoppers who took a substitute are not in it.
- **Requests that ended with nothing.** How many requests that was.
- **Requests that ended in a substitute.** Shoppers who bought another variant than they asked
  for first. It is a count only. No money is put on their second choice.
- **First choices missed.** The two counts above together, as a share of all requests.
- **Dead stock.** The units really on the shelf at the last close, at cost, of the variants that
  had been on offer for at least 90 days by then and had no sale in the last 90 days of the run,
  the last day included. A run of less than 90 days cannot say, and then it is not known. It uses
  the real shelf, which a store cannot see. It is not a loss that was taken: the units may still
  sell. A variant that was sold out all that time and came back in on the last day counts too.
- **Gross margin.** What was paid for sales, minus refunds, minus the cost of the units sold, plus
  the cost of the returned units that went back on the shelf. It is not profit: wages, rent,
  holding cost and units that were stolen or broken are not taken off, and neither is stock that
  was bought and did not sell. A return after the last day is not in it. Where a sale was rung up
  as another size or colour (`wrong_rings`), the money is what was paid and the cost is that of
  the unit that really went. Dead stock goes by what really went too.
- **Cash tied up in stock.** The units really on the shelf at closing time, at cost, on average
  over all days of the run, for all stores together. Boxes that came before their variant was
  launched count from the launch day on, because the run has no shelf count before it. Bills that
  were not paid yet are not taken off, so it is the value of the stock and not a bank balance.
- **Holding cost.** Cash tied up in stock x the holding rate x days / 365. The rate is an
  assumption (20% a year unless another one is given) and not something the simulator or a real
  store told us. It stands for the money, space, insurance and ageing that stock costs. No store
  in the run ever paid it.
- **Gross margin after holding cost.** The one minus the other. It is still not profit.
- **Cost of the stock delivered.** The units that really came in during the run x the unit cost on
  their order. Where somebody typed in a wrong number, it is the true one, because the supplier's
  bill is for what came. The opening stock and orders still on their way are not in it.
- **Gross margin per dollar delivered.** Gross margin divided by the cost of the stock delivered.
  It is not a return on that stock alone: part of the margin came from the opening stock, which
  is not in the cost, and part of what was delivered is still on the shelf. So it flatters an
  owner who buys little. Without a delivery there is nothing to divide by.
- **Revenue.** What was paid for sales, with discounts taken off and before refunds.
- **Refunds.** What was given back for returns during the run.
- **Units sold.** Lines on the till. Units that were brought back later are still in it.
- **Stock left at the end.** The units really on the shelf at the last close, at cost.
- **Requests.** Shoppers who asked for a product. Who brings something back and asks for another
  size of it (`exchanges`) is in no count of requests here. Who has something to bring back goes by
  what was on the shelf when they bought it, so two policies do not hear the same number of them.
  What came of it is in the sales, the refunds and the margin.

Memory and time
---------------

One store of one run is read at a time, so memory depends on the largest store and not on how
many there are. Only the visits, the catalog and the settings are read for all stores at once,
which is one small row for each store and day. Every store is looked up in eight files, and that
takes longer when a file has more stores in it. Measured on a laptop on Dec 27, 2026, with two
runs of 365 days: 32 stores took 1 second and 0.3 GB. 1,024 stores (the same 32 copied 32 times)
took 79 seconds and 0.4 GB. So a thousand stores need nothing more than patience.
"""

import argparse
import json
import sys
from collections import Counter
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import asdict, dataclass, fields, replace
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.observations.hidden import ASKED_AGAIN, NOBODY_FREE
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.truth import (
    ASKED_THEN,
    SECOND_WISH,
    closing_days,
    first_wishes,
    has_hidden,
    hidden_table,
    local_day,
    who_set_out,
)
from jambo_ml.simulate.weekly import observed_table, on_the_list

HOLDING_RATE: Final = Decimal("0.20")  # a year. An assumption of the founders, not a measurement
DEAD_AFTER_DAYS: Final = 90
TO_STAFF: Final = "staff/"  # how the reference of a wage bill begins (fixed_costs)
TO_THE_OWNER: Final = "owner"  # the kind of a line about what the owner took (owner_pay)

_WARNING: Final = (
    "Generated data. No number here describes a real store. This file holds hidden numbers, so a "
    "model must never read it."
)
_NOT_RECORDED: Final = "not recorded"  # an option that did not exist when a run was made


@dataclass(frozen=True)
class PolicyMoney:
    """What one policy came to in all stores with one currency. The words are at the top."""

    policy: str
    currency: str
    stores: int
    lost_sales_cents: int
    lost_requests: int
    substitutes: int
    first_choices_missed_share: float | None
    dead_stock_cents: int | None  # None: the run is too short to know
    gross_margin_cents: int
    average_stock_cents: int
    holding_cost_cents: int
    margin_after_holding_cents: int
    delivered_cents: int
    margin_per_delivered_dollar: float | None  # None: nothing was delivered
    revenue_cents: int
    refund_cents: int
    units_sold: int
    end_stock_cents: int
    requests: int
    # From here on None, and in no table, unless the setting that a number belongs to is on.
    stayed_home_requests: int | None = None  # lost_shoppers, and the next one
    stayed_home_share: float | None = None  # None too when nobody wanted anything
    waited_requests: int | None = None  # patient_shoppers, and the next two
    waited_back_requests: int | None = None
    waited_gone_cents: int | None = None
    came_again_requests: int | None = None  # comes_again, and the next two
    bought_again_requests: int | None = None
    bought_again_cents: int | None = None
    asked_instead_requests: int | None = None  # on_the_wall, and the next one
    silent_requests: int | None = None
    unspoken_requests: int | None = None  # baskets, and the next one
    unspoken_cents: int | None = None
    nobody_free_requests: int | None = None  # busy_floor, and the next one
    nobody_free_cents: int | None = None
    wages_cents: int | None = None  # cuts_hours
    owner_took_cents: int | None = None  # owner_pay
    closed_stores: int | None = None  # None: no store closed under any of the policies


@dataclass(frozen=True)
class LeftOut:
    """What one policy did in a store that closed for good, under this policy or another one."""

    store_id: str
    policy: str
    currency: str
    closed_on: date | None  # None: not under this policy
    until: date  # that day, or the last day of the run
    revenue_cents: int
    gross_margin_cents: int
    delivered_cents: int


@dataclass(frozen=True)
class Policy:
    label: str
    run_id: str
    code_revision: str | None
    options: dict[str, object]  # only those that are not the same in every run


@dataclass(frozen=True)
class PolicyTable:
    seed: int
    stores: int  # without those that are left out
    holding_rate: Decimal
    policies: tuple[Policy, ...]
    store_days: int  # of one run
    store_days_with_other_requests: int  # not the same number of requests in every run
    stores_with_other_products: int  # not the same variants, costs, prices and launch days
    currencies: dict[str, tuple[PolicyMoney, ...]]  # each in the order of the policies
    settings: tuple[str, ...] = ()  # those of _SETTINGS that are on, in every run
    # Stores that closed for good under some policy. They are in no number above but closed_stores.
    left_out: tuple[LeftOut, ...] = ()

    def to_json(self) -> str:
        about = {"about": _WARNING, "holding_rate_is": "an assumption, as a share of cost a year"}
        numbers = asdict(self) | {"holding_rate": float(self.holding_rate)}
        shown = {line.field for line in _more_lines(self.settings)}
        hidden = {line.field for line in _MORE_LINES} - shown
        if not self.left_out:
            hidden.add("closed_stores")
            del numbers["left_out"]
        numbers["currencies"] = {
            currency: [{name: n for name, n in row.items() if name not in hidden} for row in rows]
            for currency, rows in numbers["currencies"].items()
        }
        if not self.settings:
            del numbers["settings"]
        return json.dumps(about | numbers, indent=2, default=date.isoformat)


def compare_policies(
    runs: Sequence[Path],
    labels: Sequence[str] | None = None,
    holding_rate: Decimal = HOLDING_RATE,
) -> PolicyTable:
    """Work out the table. Runs that are not the same world are refused with a ValueError."""
    if len(runs) < 2:
        raise ValueError("Comparing policies needs at least two runs of the same stores")
    if not (holding_rate.is_finite() and 0 <= holding_rate <= 1):
        raise ValueError(
            f"The holding rate cannot be {holding_rate}. It is a share of the cost: 0.20 is 20% "
            "a year"
        )
    manifests = [read_manifest(run) for run in runs]
    policies = _policies(manifests, labels)
    _check_settings(runs, manifests)
    settings = _settings(runs, manifests)
    everybody = manifests[0]["scenario"]["stores"]
    closed = [closing_days(run) for run in runs]
    traffic = [who_set_out(run) for run in runs]
    _check_visits(runs, everybody, closed, traffic, "people who set out" if settings else "visits")
    gone = {store_id for days in closed for store_id in days}
    stores = [store for store in everybody if store["store_id"] not in gone]
    if not stores:
        raise _nothing_left(runs, closed)
    by_label = dict(zip((policy.label for policy in policies), runs, strict=True))
    counts = {
        label: _count_run(run, stores, settings, set_out)
        for (label, run), set_out in zip(by_label.items(), traffic, strict=True)
    }
    rate = Fraction(holding_rate)
    table = PolicyTable(
        seed=manifests[0]["seed"],
        stores=len(stores),
        holding_rate=holding_rate,
        policies=policies,
        store_days=sum(store["days"] for store in stores),
        store_days_with_other_requests=_differing_rows(
            [rows.drop("visits").filter(_not_in(gone)) for rows in traffic], ["store_id", "day"]
        ),
        stores_with_other_products=_differing_rows(
            [_products(run).filter(_not_in(gone)) for run in runs], ["store_id"]
        ),
        currencies={
            currency: tuple(
                _money(label, currency, by_currency[currency], rate, settings)
                for label, by_currency in counts.items()
            )
            for currency in sorted({store["currency"] for store in stores})
        },
        settings=settings,
    )
    if not gone:
        return table
    left_out = [store for store in everybody if store["store_id"] in gone]
    return replace(
        table,
        left_out=tuple(
            _left_out(label, run, store, days.get(store["store_id"]))
            for store in left_out
            for (label, run), days in zip(by_label.items(), closed, strict=True)
        ),
        currencies={
            currency: tuple(
                replace(money, closed_stores=_how_many(left_out, currency, days))
                for money, days in zip(rows, closed, strict=True)
            )
            for currency, rows in table.currencies.items()
        },
    )


# --- The names of the policies ---


def _policies(
    manifests: Sequence[Mapping[str, object]], labels: Sequence[str] | None
) -> tuple[Policy, ...]:
    """Each run with its label and the options in which the runs differ."""
    options = [_options(manifest) for manifest in manifests]
    # The names in the order of the first run, with any that only a later run has at the end.
    names = list(dict.fromkeys(name for given in options for name in given))
    differing = [
        name
        for name in names
        if any(
            given.get(name, _NOT_RECORDED) != options[0].get(name, _NOT_RECORDED)
            for given in options
        )
    ]
    chosen = [{name: given.get(name, _NOT_RECORDED) for name in differing} for given in options]
    if labels is None:
        labels = [_label(given) for given in chosen]
        labels = [
            f"{label} (run {number})" if labels.count(label) > 1 else label
            for number, label in enumerate(labels, start=1)
        ]
    if len(labels) != len(manifests) or len(set(labels)) < len(labels):
        raise ValueError(
            f"Every run needs a label of its own: there are {len(manifests)} runs and the labels "
            f"are {', '.join(labels)}"
        )
    return tuple(
        Policy(label, manifest["run_id"], manifest["code_revision"], given)
        for label, manifest, given in zip(labels, manifests, chosen, strict=True)
    )


def _options(manifest: Mapping[str, object]) -> dict[str, object]:
    """The options of a run. All its stores have the same ones, so the first store is enough."""
    stores = manifest["scenario"]["stores"]
    return stores[0].get("source", {}).get("options", {}) if stores else {}


def _label(options: Mapping[str, object]) -> str:
    """A policy's name: the options that are not at their usual value."""
    usual = {field.name: field.default for field in fields(WorldOptions)}
    parts = []
    for name, value in options.items():
        words = name.replace("_", " ")
        if name in usual and value == usual[name]:
            continue
        if isinstance(value, bool):
            parts.append(words if value else f"no {words}")
        else:
            parts.append(f"{words} {value}")
    return ", ".join(parts) or "usual settings"


# --- Whether the runs are the same world ---


def _check_settings(runs: Sequence[Path], manifests: Sequence[Mapping[str, object]]) -> None:
    """Refuse runs with another seed, other stores or other days. It names the first difference."""
    first_run, first = runs[0], manifests[0]
    ours = {store["store_id"]: store for store in first["scenario"]["stores"]}
    for run, manifest in zip(runs[1:], manifests[1:], strict=True):
        if manifest["seed"] != first["seed"]:
            raise _not_the_same_world(
                f"the seed is {first['seed']} in {first_run} and {manifest['seed']} in {run}"
            )
        theirs = {store["store_id"]: store for store in manifest["scenario"]["stores"]}
        for store_id in [*ours, *theirs]:
            for there, folder in ((ours, first_run), (theirs, run)):
                if store_id not in there:
                    raise _not_the_same_world(f"{store_id} is not in {folder}")
        for store_id, store in ours.items():
            for name, words in (
                ("currency", "currency"),
                ("timezone", "time zone"),
                ("first_day", "first day"),
                ("days", "number of days"),
            ):
                if store[name] != theirs[store_id][name]:
                    raise _not_the_same_world(
                        f"{store_id} has another {words}: {store[name]} in {first_run} and "
                        f"{theirs[store_id][name]} in {run}"
                    )


def _settings(runs: Sequence[Path], manifests: Sequence[Mapping[str, object]]) -> tuple[str, ...]:
    """Which of the settings of _SETTINGS are on. They have to be the same in every run."""
    first = _options(manifests[0])
    for name in _SETTINGS:
        for run, manifest in zip(runs, manifests, strict=True):
            if (now := bool(_options(manifest).get(name))) != bool(first.get(name)):
                on, off = (run, runs[0]) if now else (runs[0], run)
                raise _not_the_same_world(
                    f"{name} is on in {on} and off in {off}. Then the difference is not only what "
                    "the policies did"
                )
    return tuple(name for name in _SETTINGS if first.get(name))


# --- Stores that closed for good ---


def _not_in(gone: Collection[str]) -> pl.Expr:
    return ~pl.col("store_id").is_in(list(gone))


def _nothing_left(runs: Sequence[Path], closed: Sequence[Mapping[str, date]]) -> ValueError:
    """A store that is gone has no stock and pays for nothing, so its rule would look cheap."""
    run, store_id, day = next(
        (run, *min(days.items())) for run, days in zip(runs, closed, strict=True) if days
    )
    return ValueError(
        "Every store closed for good under one policy or another, so there is none left to "
        f"compare: {store_id} closed for good on {day} in {run}. Use more stores, or fewer days"
    )


def _how_many(
    left_out: Sequence[Mapping[str, object]], currency: str, closed: Mapping[str, date]
) -> int:
    """The stores with this currency that closed under one policy."""
    return sum(store["currency"] == currency for store in left_out if store["store_id"] in closed)


def _left_out(
    label: str, run: Path, store: Mapping[str, object], closed_on: date | None
) -> LeftOut:
    """What the store did until it closed, or until the run ended."""
    n, _ = _count_store(run, store, settings=())
    return LeftOut(
        store_id=store["store_id"],
        policy=label,
        currency=store["currency"],
        closed_on=closed_on,
        until=closed_on or _days_of(store)[-1],
        revenue_cents=n["revenue_cents"],
        gross_margin_cents=_margin(n),
        delivered_cents=n["delivered_cents"],
    )


def _check_visits(
    runs: Sequence[Path],
    stores: Sequence[Mapping[str, object]],
    closed: Sequence[Mapping[str, date]],
    traffic: Sequence[pl.DataFrame],
    counted_as: str,
) -> None:
    """Refuse runs in which other numbers of people set out. It names the first difference.

    Of a store that closed under some policy only the days on which all of them had it are looked
    at. Nobody walks in after that.
    """
    last: dict[str, date] = {}  # the first of the days on which the store closed
    for store_id, day in sorted((name, day) for some in closed for name, day in some.items()):
        last.setdefault(store_id, day)
    days = pl.concat(
        pl.DataFrame(
            {
                "store_id": store["store_id"],
                "day": [d for d in _days_of(store) if d <= last.get(store["store_id"], d)],
            }
        )
        for store in stores
    )
    keys = ["store_id", "day"]
    verb = "walks in" if counted_as == "visits" else "sets out"
    counted = [
        days.join(rows, on=keys, how="left", maintain_order="left")["visits"] for rows in traffic
    ]
    for run, visits in zip(runs, counted, strict=True):
        if visits.null_count():
            store_id, day = days.row(visits.is_null().arg_max())
            raise ValueError(
                f"{run} has no count of visits for {store_id} on {day}, so nobody can check that "
                "the runs are the same world"
            )
        if (other := visits != counted[0]).any():
            at = other.arg_max()
            store_id, day = days.row(at)
            raise _not_the_same_world(
                f"{store_id} had {counted[0][at]} {counted_as} on {day} in {runs[0]} and "
                f"{visits[at]} in {run}. Who {verb} must not depend on what the owner decides"
            )


def _not_the_same_world(difference: str) -> ValueError:
    return ValueError(
        "These runs are not the same world, so their dollars cannot be compared: " + difference
    )


def _days_of(store: Mapping[str, object]) -> list[date]:
    first_day = date.fromisoformat(store["first_day"])
    return [first_day + timedelta(days=number) for number in range(store["days"])]


def _products(run: Path) -> pl.DataFrame:
    return (
        observed_table(run, "catalog")
        .select("store_id", "variant_id", "launch_day", "cost_cents", "list_price_cents")
        .collect()
    )


def _differing_rows(tables: Sequence[pl.DataFrame], keys: Sequence[str]) -> int:
    """For how many values of the keys the tables do not all have the same rows."""
    first = tables[0]
    differing = [
        rows.join(others, on=first.columns, how="anti").select(keys)
        for table in tables[1:]
        for rows, others in ((first, table), (table, first))
    ]
    return pl.concat(differing).n_unique()


# --- Counting one run ---


@dataclass
class _Counts:
    """What the stores with one currency add up to. Nothing is rounded yet."""

    whole: Counter[str]  # cents, units and requests
    average_stock_cents: Fraction
    stock_cent_days: int  # the value of the shelf at each close, added up over the days
    knows_dead_stock: bool


def _count_run(
    run: Path,
    stores: Sequence[Mapping[str, object]],
    settings: Sequence[str],
    set_out: pl.DataFrame,
) -> dict[str, _Counts]:
    """Every currency's counts, read one store at a time."""
    wanted = dict(set_out.group_by("store_id").agg(pl.col("requests").sum()).rows())
    together: dict[str, _Counts] = {}
    for store in stores:
        added = together.setdefault(store["currency"], _Counts(Counter(), Fraction(0), 0, True))
        counts, stock_cent_days = _count_store(run, store, settings)
        added.whole.update(counts)
        added.whole["wanted_something"] += wanted[store["store_id"]]
        added.average_stock_cents += Fraction(stock_cent_days, store["days"])
        added.stock_cent_days += stock_cent_days
        added.knows_dead_stock &= store["days"] >= DEAD_AFTER_DAYS
    return together


def _count_store(
    run: Path, store: Mapping[str, object], settings: Sequence[str]
) -> tuple[Counter[str], int]:
    """One store's counts, and the value of its shelf at each close added up over the days."""

    def of_store(rows: pl.LazyFrame, *columns: str) -> pl.DataFrame:
        return rows.filter(pl.col("store_id") == store["store_id"]).select(columns).collect()

    catalog = of_store(observed_table(run, "catalog"), "variant_id", "launch_day")

    def with_product(rows: pl.DataFrame) -> pl.DataFrame:
        """The rows with what a unit cost on the list of their day, and its full price on it."""
        # A row without a cost would be left out of a sum without a word.
        rows = _joined(rows, catalog, "variant_id", f"the catalog of {store['store_id']}")
        named = rows.lazy().with_columns(store_id=pl.lit(store["store_id"]))
        priced = on_the_list(run, named).drop("store_id").collect()
        if not (lost := priced.filter(pl.col("cost_cents").is_null())).is_empty():
            raise ValueError(
                f"Nobody knows what {lost['variant_id'][0]} cost in {store['store_id']} on "
                f"{lost['day'][0] or 'the day of a sale that is in no table'}"
            )
        return priced

    # What a unit cost and whether it still sells go by the unit itself, not by what was rung up.
    sales = with_product(
        of_store(_really_sold(run, "sales", "event_id"), "variant_id", "day", "units", "paid_cents")
    )
    # What goes back on the shelf puts back what its sale took off, whatever it costs by then.
    returns = with_product(
        of_store(
            _with_day_of_sale(run, _really_sold(run, "returns", "sale_id")),
            *("variant_id", "day", "refund_cents", "restocked"),
        )
    )
    shelf = with_product(
        of_store(hidden_table(run, "balances"), "variant_id", "day", "physical_units")
    ).with_columns(cents=pl.col("physical_units") * pl.col("cost_cents"))
    day = local_day(run)
    wishes = of_store(
        first_wishes(run).with_columns(day=day),
        *("event_id", "day", "first_choice", "fulfilled_variant"),
    )
    unspoken = wishes.clear()
    if "baskets" in settings and has_hidden(run, "unspoken_wishes"):
        unspoken = _never_got(
            of_store(
                hidden_table(run, "unspoken_wishes").with_columns(day=day),
                *("event_id", "day", "first_choice"),
            ),
            wishes,
        )
    asked = with_product(
        pl.concat([wishes, unspoken], how="diagonal").rename({"first_choice": "variant_id"})
    )
    orders = of_store(observed_table(run, "purchase_orders"), "order_id", "unit_cost_cents")
    boxes = _joined(
        of_store(observed_table(run, "receipts"), "event_id", "order_id", "received_units"),
        orders,
        "order_id",
        f"the orders of {store['store_id']}",
    )
    typed_wrong = of_store(
        hidden_table(run, "receipt_errors"), "observed_event_id", "true_units"
    ).rename({"observed_event_id": "event_id"})
    came = boxes.join(typed_wrong, on="event_id", how="left").with_columns(
        units=pl.coalesce("true_units", "received_units")
    )

    last_day = _days_of(store)[-1]
    # The last 90 days with the last day itself. A variant that launched on the first of them
    # was on offer for all 90.
    since = last_day - timedelta(days=DEAD_AFTER_DAYS - 1)
    sold_lately = sales.filter(pl.col("day") >= since, pl.col("units") > 0)
    at_the_end = shelf.filter(pl.col("day") == last_day)
    dead = at_the_end.filter(pl.col("launch_day") <= since).join(
        sold_lately, on="variant_id", how="anti"
    )
    left = asked.filter(pl.col("fulfilled_variant").is_null())
    counts = Counter(
        stores=1,
        requests=asked.height,
        lost_requests=left.height,
        lost_sales_cents=left["list_price_cents"].sum(),
        # Someone who left with nothing has no variant here, and is not counted.
        substitutes=(asked["fulfilled_variant"] != asked["variant_id"]).sum(),
        units_sold=sales["units"].sum(),
        revenue_cents=sales["paid_cents"].sum(),
        refund_cents=returns["refund_cents"].sum(),
        cost_of_sales_cents=(sales["units"] * sales["cost_cents"]).sum(),
        # One return is one item.
        restocked_cents=returns.filter("restocked")["cost_cents"].sum(),
        dead_stock_cents=dead["cents"].sum(),
        end_stock_cents=at_the_end["cents"].sum(),
        delivered_cents=(came["units"] * came["unit_cost_cents"]).sum(),
    )
    if "lost_shoppers" in settings:
        stayed = of_store(hidden_table(run, "stayed_home"), "requests")
        counts["stayed_home_requests"] = stayed["requests"].sum()
    if "patient_shoppers" in settings and has_hidden(run, "waiting_shoppers"):
        waited = with_product(
            of_store(hidden_table(run, "waiting_shoppers"), "variant_id", "day", "came_back_day")
        )
        gone = waited.filter(pl.col("came_back_day").is_null())
        counts["waited_requests"] = waited.height
        counts["waited_back_requests"] = waited.height - gone.height
        counts["waited_gone_cents"] = gone["list_price_cents"].sum()
    if "comes_again" in settings:
        asks = of_store(
            hidden_table(run, "outcomes").filter(ASKED_THEN), "event_id", "fulfilled_variant"
        ).with_columns(pl.col("event_id").str.replace(ASKED_AGAIN, ""))
        # Whoever asks a second time has the id of their first wish, with /again-1 behind it.
        came_again = asked.join(asks, on="event_id", how="semi")
        bought = asked.join(asks.drop_nulls("fulfilled_variant"), on="event_id", how="semi")
        counts["came_again_requests"] = came_again.height
        counts["bought_again_requests"] = bought.height
        counts["bought_again_cents"] = bought["list_price_cents"].sum()
    if "on_the_wall" in settings and has_hidden(run, "not_on_the_wall"):
        changed = of_store(hidden_table(run, "not_on_the_wall"), "event_id", "asked_for")
        # Who saw another shoe and went home to wait for that one never asked, and is in no line.
        seen = asked.join(changed, on="event_id", how="inner")
        counts["silent_requests"] = seen["asked_for"].null_count()
        counts["asked_instead_requests"] = seen["asked_for"].count()
    if "baskets" in settings:
        unheard = asked.join(unspoken, on="event_id", how="semi")
        counts["unspoken_requests"] = unheard.height
        counts["unspoken_cents"] = unheard["list_price_cents"].sum()
    if "busy_floor" in settings:
        counts |= {"nobody_free_requests": 0, "nobody_free_cents": 0}
        if has_hidden(run, "not_served"):
            left_alone = of_store(hidden_table(run, "not_served"), "event_id", "why")
            alone = left_alone.filter(pl.col("why") == NOBODY_FREE)
            unheard = asked.join(alone, on="event_id", how="semi")
            counts["nobody_free_requests"] = unheard.height
            counts["nobody_free_cents"] = unheard["list_price_cents"].sum()
    if "cuts_hours" in settings:
        bills = observed_table(run, "postings").filter(
            pl.col("kind") == "invoice", pl.col("reference").str.starts_with(TO_STAFF)
        )
        counts["wages_cents"] = of_store(bills, "cents")["cents"].sum()
    if "owner_pay" in settings:
        taken = observed_table(run, "postings").filter(pl.col("kind") == TO_THE_OWNER)
        counts["owner_took_cents"] = of_store(taken, "cents")["cents"].sum()
    return counts, shelf["cents"].sum()


def _really_sold(run: Path, table: str, sale_id: str) -> pl.LazyFrame:
    """An observed table of sales or returns, with the variant that really left the shelf.

    That is another one only where a sale was rung up as another size or colour (wrong_rings).
    """
    rows = observed_table(run, table)
    if not has_hidden(run, "wrong_rings"):
        return rows
    wrong = hidden_table(run, "wrong_rings").select("store_id", "observed_event_id", "bought")
    there = ["store_id", "observed_event_id"]
    return rows.join(wrong, left_on=["store_id", sale_id], right_on=there, how="left").with_columns(
        variant_id=pl.coalesce("bought", "variant_id")
    )


def _with_day_of_sale(run: Path, returns: pl.LazyFrame) -> pl.LazyFrame:
    """The returns with the day of the sale each one undoes, in the place of their own."""
    sales = observed_table(run, "sales").select("store_id", "day", sale_id="event_id")
    return returns.drop("day").join(sales, on=["store_id", "sale_id"], how="left")


def _never_got(unspoken: pl.DataFrame, wishes: pl.DataFrame) -> pl.DataFrame:
    """The second wishes without those for the very shoe that this person left with.

    Who sees that their first shoe is gone (on_the_wall) may ask at once for the second. Then the
    second wish is unspoken too, but they have it.
    """
    person = unspoken.with_columns(person=pl.col("event_id").str.strip_suffix(SECOND_WISH))
    left_with = wishes.select(person="event_id", first_choice="fulfilled_variant")
    return person.join(left_with, on=["person", "first_choice"], how="anti").drop("person")


def _joined(rows: pl.DataFrame, others: pl.DataFrame, key: str, name: str) -> pl.DataFrame:
    """The rows with the columns of the others. A row that finds nothing there is refused."""
    if not (lost := rows.join(others, on=key, how="anti")).is_empty():
        raise ValueError(f"{lost[key][0]} is not in {name}, so it cannot be put in dollars")
    return rows.join(others, on=key, how="left")


def _missed(n: Counter[str]) -> float | None:
    """The share of first choices that were missed. Only here is it said who counts.

    Who stayed at home (lost_shoppers) is not in it, above or below the line. Missed is who came,
    wanted to buy and left without it. Who stays away is a lost regular, and has two rows of their
    own right under this one. So a rule that drives its people away does not look better unseen.
    """
    return _share(n["lost_requests"] + n["substitutes"], n["requests"])


def _margin(n: Counter[str]) -> int:
    earned = n["revenue_cents"] - n["refund_cents"]
    return earned - n["cost_of_sales_cents"] + n["restocked_cents"]


def _money(
    label: str,
    currency: str,
    counts: _Counts,
    holding_rate: Fraction,
    settings: Sequence[str],
) -> PolicyMoney:
    """The numbers of the table. Only here is anything rounded, to the nearest cent."""
    n = counts.whole
    margin = _margin(n)
    # The average x the days is what all the closes add up to.
    holding = round(counts.stock_cent_days * holding_rate / 365)
    return PolicyMoney(
        policy=label,
        currency=currency,
        stores=n["stores"],
        lost_sales_cents=n["lost_sales_cents"],
        lost_requests=n["lost_requests"],
        substitutes=n["substitutes"],
        first_choices_missed_share=_missed(n),
        dead_stock_cents=n["dead_stock_cents"] if counts.knows_dead_stock else None,
        gross_margin_cents=margin,
        average_stock_cents=round(counts.average_stock_cents),
        holding_cost_cents=holding,
        margin_after_holding_cents=margin - holding,
        delivered_cents=n["delivered_cents"],
        margin_per_delivered_dollar=_share(margin, n["delivered_cents"]),
        revenue_cents=n["revenue_cents"],
        refund_cents=n["refund_cents"],
        units_sold=n["units_sold"],
        end_stock_cents=n["end_stock_cents"],
        requests=n["requests"],
        **{line.field: n[line.field] for line in _more_lines(settings)}
        | (
            # Of the people who wanted something. Each is one, also with two wishes.
            {"stayed_home_share": _share(n["stayed_home_requests"], n["wanted_something"])}
            if "lost_shoppers" in settings
            else {}
        ),
    )


def _share(part: int, whole: int) -> float | None:
    """A share of nothing is unknown. Writing 0 would say something was measured."""
    return part / whole if whole else None


# --- The written table ---


def _dollars(cents: int | None) -> str:
    if cents is None:
        return "not known"
    dollars, rest = divmod(abs(cents), 100)
    return f"{'-' if cents < 0 else ''}{dollars:,}.{rest:02}"


def _count(number: int) -> str:
    return f"{number:,}"


def _percent(share: float | None) -> str:
    return "nothing to measure" if share is None else f"{share:.1%}"


def _per_dollar(share: float | None) -> str:
    return "nothing delivered" if share is None else f"{share:.2f}"


# The rows of the table: the name, where the number is, and how it is written.
_ROWS: Final = (
    ("Sales lost to empty shelves", "lost_sales_cents", _dollars),
    ("Requests that ended with nothing", "lost_requests", _count),
    ("Requests that ended in a substitute", "substitutes", _count),
    ("First choices missed", "first_choices_missed_share", _percent),
    ("Dead stock", "dead_stock_cents", _dollars),
    ("Gross margin", "gross_margin_cents", _dollars),
    ("Cash tied up in stock", "average_stock_cents", _dollars),
    ("Holding cost", "holding_cost_cents", _dollars),
    ("Gross margin after holding cost", "margin_after_holding_cents", _dollars),
    ("Cost of the stock delivered", "delivered_cents", _dollars),
    ("Gross margin per dollar delivered", "margin_per_delivered_dollar", _per_dollar),
    ("Revenue", "revenue_cents", _dollars),
    ("Refunds", "refund_cents", _dollars),
    ("Units sold", "units_sold", _count),
    ("Stock left at the end", "end_stock_cents", _dollars),
    ("Requests", "requests", _count),
)
ROW_NAMES: Final = tuple(name for name, _, _ in _ROWS)


# --- The settings with which people answer to what the owner did ---


@dataclass(frozen=True)
class _Line:
    """A row that is only in the table when a setting is on."""

    setting: str
    name: str
    field: str
    write: Callable[[int | float | None], str]
    meaning: str


# What each of them does to the rows above. They have to be the same in every run.
_SETTINGS: Final[Mapping[str, str]] = {
    "lost_shoppers": "Who was let down too often stays at home for a while. They are lost regulars "
    "and not missed first choices, because they never came. **So First choices missed leaves them "
    "out, and the two rows right under it say how many they were.** Read the three together: a "
    "rule that drives its people away has fewer left to let down.",
    "patient_shoppers": "Who sees many markdowns may go home and wait for one. They set out like "
    "the others and are no request on that day. They are no missed demand either, because what "
    "they wanted was for sale. Who comes back is a request of the day they come, and can find it "
    "gone.",
    "comes_again": "Some of those who left with nothing come again for it. They are one person, "
    "so every count of requests has them once, with what became of their first ask. What they buy "
    "in the end is in the revenue, and what they wanted is still in the sales lost to empty "
    "shelves. The line on its list price says how much of those lost sales that is.",
    "on_the_wall": "Some shoppers see that a shoe is gone and do not ask for it. A rule that "
    "empties the shelves would hear less of what it misses, and look better for it. So every "
    "count here goes by what they wanted, also when they asked for another shoe or left without a "
    "word. Who got the other shoe they asked for ended in a substitute.",
    "baskets": "Some shoppers want two things, and most of them ask for the second only when they "
    "got something the first time. So a rule that empties the shelves hears of fewer second "
    "wishes. The requests here are wishes, a second one is a request of its own, and one that "
    "nobody heard ended with nothing. The second wish of somebody who stayed at home or went "
    "home to wait for a markdown is written nowhere and in no line.",
    "busy_floor": "Each person on the floor helps one shopper at a time, and some shoppers leave "
    "before it is their turn. They wanted something, so they are requests that ended with nothing, "
    "also when it was on the shelf. A rule that lets the owner pay for more hours, or fewer, moves "
    "how many they are. With `able_staff` some are helped and not won over. Like those who only "
    "look they are in no line.",
    "cuts_hours": "An owner whose store loses money pays for fewer hours of staff, and a rule that "
    "earns more keeps more of them. So two rules do not pay the same wages. Gross margin is before "
    "wages, so no number above has them. Take the line on wages off the margin to see what is left "
    "of it after them. Rent and other bills are in no line.",
    "price_rises": "Brands raise their prices during the run. What a sold pair cost, what is on "
    "the shelf and what was lost to an empty one are all counted at what the shoe costs on the "
    "list of the day. So a pair that was bought before a rise and sold after it counts as 3 to 7% "
    "dearer than it was, and the margin comes out slightly low for a rule that holds a lot of "
    "stock. The cost of the stock delivered is what was really paid.",
    "rescues": "An owner whose shop runs out of money tries to save it: a sale on everything, old "
    "stock marked down, no new shoes, a loan. What they try goes by how their shop does, so two "
    "rules do not have the same sales and markdowns, and one can stop buying where the other goes "
    "on. The difference between two rules has that in it. Money from a loan is in no line.",
    "owner_pay": "Owners take money out of the shop to live on, and a rule that earns more leaves "
    "its owner more to take. That is no cost of the shop. **So nothing above has it taken off:** "
    "gross margin is what a rule earned, also when all of it went home, and the line on it says "
    "how much did. It does come back in another way: what went home is not there to buy with, so "
    "an owner who takes a lot orders less later on, and that is in the sales.",
}
_MORE_LINES: Final = (
    _Line(
        "lost_shoppers",
        "Lost regulars, who stayed at home",
        "stayed_home_requests",
        _count,
        "Shoppers who would have asked for something that day, and stayed away because the store "
        "had let many down lately. Nobody knows what they would have bought, so no money is put on "
        "them here. What the store earned without them is in the revenue and the margin.",
    ),
    _Line(
        "lost_shoppers",
        "Lost regulars, as a share of those who would have come",
        "stayed_home_share",
        _percent,
        "Of everybody who set out that day and wanted something. A person is counted once here, "
        "also with two wishes. Who only wanted to look is not in it.",
    ),
    _Line(
        "patient_shoppers",
        "Went home to wait for a markdown",
        "waited_requests",
        _count,
        "Shoppers who would have asked at the full price, and did not on that day.",
    ),
    _Line(
        "patient_shoppers",
        "Came back for that markdown",
        "waited_back_requests",
        _count,
        "How many of them came back before the run ended. What they bought is in the revenue.",
    ),
    _Line(
        "patient_shoppers",
        "List price of what the others waited for",
        "waited_gone_cents",
        _dollars,
        "The list price of what those who had not come back by the last day wanted. It was for "
        "sale, so it is not in the sales lost to empty shelves. Some would still have come after "
        "the last day. If they wanted a second thing too, that is written nowhere.",
    ),
    _Line(
        "comes_again",
        "Came again for what was gone",
        "came_again_requests",
        _count,
        "How many of those who had left with nothing came again. Who came three times is one.",
    ),
    _Line(
        "comes_again",
        "Left with something that time",
        "bought_again_requests",
        _count,
        "How many of them then bought what they had wanted, or something instead of it.",
    ),
    _Line(
        "comes_again",
        "List price of what these had wanted",
        "bought_again_cents",
        _dollars,
        "Take it off the sales lost to empty shelves to have what was never sold to them.",
    ),
    _Line(
        "on_the_wall",
        "Asked for another shoe than they wanted",
        "asked_instead_requests",
        _count,
        "They saw that theirs was gone. Whatever they asked for, the counts above have them for "
        "what they wanted. With `patient_shoppers` some go home to wait for that other shoe, and "
        "those are only in the lines about who waits.",
    ),
    _Line(
        "on_the_wall",
        "Left without a word",
        "silent_requests",
        _count,
        "They saw that theirs was gone and asked nobody. They are requests that ended with "
        "nothing, and the store never heard of them.",
    ),
    _Line(
        "baskets",
        "Second wishes that nobody heard",
        "unspoken_requests",
        _count,
        "The shopper left before saying it, because the first thing was gone. They are among the "
        "requests that ended with nothing. Who wanted as a second thing just what they took "
        "instead of the first is not here, because they have it.",
    ),
    _Line(
        "baskets",
        "List price of these",
        "unspoken_cents",
        _dollars,
        "It is part of the sales lost to empty shelves, at the full price like all of them.",
    ),
    _Line(
        "busy_floor",
        "Left because nobody was free",
        "nobody_free_requests",
        _count,
        "They wanted something, waited, and left before somebody had time for them. They are "
        "among the requests that ended with nothing, whatever was on the shelf, and the store "
        "never heard of them.",
    ),
    _Line(
        "busy_floor",
        "List price of what they wanted",
        "nobody_free_cents",
        _dollars,
        "It is part of the sales lost to empty shelves, though the shelf may not have been empty.",
    ),
    _Line(
        "cuts_hours",
        "Wages that fell due",
        "wages_cents",
        _dollars,
        "All wage bills of the run, paid by its last day or not. Without `busy_floor` a shop with "
        "fewer hours is open as long and serves nobody worse, so a lower wage bill costs no sale. "
        "That is an assumption, and it flatters an owner who had to cut. With it fewer hours can "
        "cost sales, and those are in the lines about who left because nobody was free.",
    ),
    _Line(
        "owner_pay",
        "Taken out by the owner",
        "owner_took_cents",
        _dollars,
        "What the owner paid themselves, and what was over and went home. It is a part of what the "
        "rule earned and of what was in the bank before, and must not be taken off the margin.",
    ),
)


def _rows_of(table: PolicyTable) -> list[tuple[str, str, Callable[..., str]]]:
    """The rows of this table. Lost regulars stand right under the missed first choices."""
    more = [(line.setting, (line.name, line.field, line.write)) for line in _MORE_LINES]
    lost = [row for setting, row in more if setting == "lost_shoppers"]
    others = [row for setting, row in more if setting != "lost_shoppers"]
    under = [field for _, field, _ in _ROWS].index("first_choices_missed_share") + 1
    shown = {line.field for line in _more_lines(table.settings)}
    rows = [*_ROWS[:under], *lost, *_ROWS[under:], *others]
    rows = [row for row in rows if row in _ROWS or row[1] in shown]
    if table.left_out:
        rows.insert(0, ("Stores that closed for good", "closed_stores", _count))
    return rows


def _more_lines(settings: Sequence[str]) -> list[_Line]:
    return [line for line in _MORE_LINES if line.setting in settings]


def _about_the_settings(table: PolicyTable) -> list[str]:
    """What the settings that are on change in this table. Nothing when none is."""
    if not table.settings:
        return []
    return [
        "",
        "## What these settings change",
        "",
        *(f"- **`{name}`.** {_SETTINGS[name]}" for name in table.settings),
        "",
        *(f"- **{line.name}.** {line.meaning}" for line in _more_lines(table.settings)),
    ]


def table_markdown(table: PolicyTable) -> str:
    """The table for people, with what was checked above it and what each number is below it."""
    rows_of_all = _rows_of(table)
    came = "people walking in every day."
    checked = "The number of visits is the same"
    if table.settings:
        came = "people who set out for it every day, before the owner had a say in it."
        checked = "The number of people who set out, before the owner had a say in it, is the same"
    lines = [
        "# Buying policies compared in dollars",
        "",
        _WARNING,
        "",
        f"Generated stores: {table.stores}, seed {table.seed}. Every policy had the same stores "
        f"and the same number of {came}",
        "",
        "## The policies",
        "",
        *(
            f"- **{policy.label}**: {_in_words(policy.options)}. Run `{policy.run_id}`, code "
            f"{policy.code_revision or _NOT_RECORDED}."
            for policy in table.policies
        ),
        *_who_closed(table),
    ]
    for currency, rows in table.currencies.items():
        labels = [money.policy.replace("|", "\\|") for money in rows]
        lines += [
            "",
            f"## {currency}, stores: {rows[0].stores}",
            "",
            f"Money is in {currency}, in dollars and cents.",
            "",
            f"| Number | {' | '.join(labels)} |",
            f"|---|{'---:|' * len(rows)}",
            *(
                f"| {name} | {' | '.join(write(getattr(money, field)) for money in rows)} |"
                for name, field, write in rows_of_all
            ),
        ]
    lines += [
        "",
        "## What was checked first",
        "",
        "- The seed, the stores, their currencies and time zones, the first day and the number of "
        "days are the same in every run.",
        f"- {checked} in every run on all {table.store_days:,} store-days.",
        "- The number of requests is not the same in every run on "
        f"{table.store_days_with_other_requests:,} of {table.store_days:,} store-days. That is "
        "allowed: a discount wins shoppers over, and policies lead to other discounts.",
        f"- The runs differ in {table.stores_with_other_products:,} of {table.stores:,} stores in "
        "the products, their costs, list prices or launch days. Above 0, this compares more than "
        "how stock was bought.",
        "",
        "## What each number is, and what it is not",
        "",
        f"Holding stock is taken to cost {_rate(table.holding_rate)} of its cost a year. That "
        "rate is an assumption, and nothing in the runs supports or contradicts it.",
        "",
        _definitions(),
        *_about_the_settings(table),
        *_what_they_did(table),
    ]
    return "\n".join(lines) + "\n"


def _who_closed(table: PolicyTable) -> list[str]:
    """Which store closed under which policy, for the top of the page. Nothing when none did."""
    if not table.left_out:
        return []
    stores = len({row.store_id for row in table.left_out})
    lines = []
    for policy in table.policies:
        ruined = [
            f"{row.store_id} on {row.closed_on}"
            for row in table.left_out
            if row.policy == policy.label and row.closed_on is not None
        ]
        lines.append(f"- **{policy.label}**: {len(ruined)}. {', '.join(ruined)}".rstrip())
    or_else = ", or the owner gave up" if "rescues" in table.settings else ""
    return [
        "",
        "## Stores that closed for good",
        "",
        *lines,
        "",
        f"Rent or wages stayed unpaid there{or_else}. A store that is gone has no stock and pays "
        "for nothing, so the policy that ruined it would look cheap. **So a store that closed "
        f"under any policy is left out of the money of all of them.** Left out here: {stores}. "
        "Every number of the tables is without them, but the count of those that closed. What each "
        "policy did in them is at the end of this page. A currency in which no store is left has "
        "no table, so the counts here are the whole ones.",
    ]


def _what_they_did(table: PolicyTable) -> list[str]:
    """The stores that were left out, so that nothing that happened is missing from the page."""
    if not table.left_out:
        return []
    return [
        "",
        "## What happened in the stores that were left out",
        "",
        "**These lines are not over the same days, and must not be compared line by line.** Each "
        "is up to the day the store closed, or to the last day of the run.",
        "",
        "| Store | Policy | Closed | Until | Revenue | Gross margin | Cost of stock delivered |",
        "|---|---|---|---|---:|---:|---:|",
        *(
            f"| {row.store_id} | {row.policy.replace('|', '\\|')} | "
            f"{'yes' if row.closed_on else 'no'} | {row.until} | "
            f"{_dollars(row.revenue_cents)} {row.currency} | "
            f"{_dollars(row.gross_margin_cents)} {row.currency} | "
            f"{_dollars(row.delivered_cents)} {row.currency} |"
            for row in table.left_out
        ),
    ]


def _in_words(options: Mapping[str, object]) -> str:
    if not options:
        return "the same options as the others"
    return ", ".join(
        f"{name.replace('_', ' ')}: "
        + (("on" if value else "off") if isinstance(value, bool) else str(value))
        for name, value in options.items()
    )


def _rate(rate: Decimal) -> str:
    return f"{(rate * 100).normalize():f}%"


def _definitions() -> str:
    """The list at the top of this file, so that the table and the code cannot say two things."""
    after = __doc__.split("What each number is\n", 1)[1]
    return after[after.index("- **") :].split("\n\n", 1)[0]


# --- The command ---


def main(argv: Sequence[str] | None = None) -> int:
    """Compare the runs and write the table. Returns 0 when all is well."""
    parser = argparse.ArgumentParser(
        prog="python -m jambo_ml.simulate.decision_table",
        description="Compare buying policies in dollars, from saved runs of the same generated "
        "stores. None of it describes a real store.",
    )
    parser.add_argument(
        "--runs", type=Path, nargs="+", required=True, help="the folders of the runs, one a policy"
    )
    parser.add_argument(
        "--labels",
        nargs="+",
        help="a name for each run, in the same order. Left out, they are made from the options "
        "in which the runs differ",
    )
    parser.add_argument(
        "--holding-rate",
        type=_decimal,
        default=HOLDING_RATE,
        help="what holding stock costs in a year, as a share of its cost. An assumption: 0.20 "
        "unless you say otherwise",
    )
    parser.add_argument("--out", type=Path, required=True, help="the new folder for the table")
    given = parser.parse_args(argv)
    if given.out.exists():
        print(
            f"There already is something at {given.out}, and a table is never written over. Pass "
            "another folder with --out.",
            file=sys.stderr,
        )
        return 2
    try:
        table = compare_policies(given.runs, given.labels, given.holding_rate)
    except (ValueError, FileNotFoundError) as error:
        print(error, file=sys.stderr)
        return 2
    given.out.mkdir(parents=True)
    (given.out / "policy_table.json").write_text(table.to_json() + "\n", encoding="utf-8")
    (given.out / "policy_table.md").write_text(table_markdown(table), encoding="utf-8")
    print(summary(table, given.out))
    return 0


def _decimal(text: str) -> Decimal:
    try:
        return Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"{text} is not a number") from None


def summary(table: PolicyTable, out: Path) -> str:
    """The few lines the command prints."""
    came = "Those who set out" if table.settings else "Visits"
    return "\n".join(
        [
            f"Compared {len(table.policies)} policies over the same {table.stores} generated "
            "stores.",
            *(
                f"  {currency}, {money.policy}: gross margin {_dollars(money.gross_margin_cents)}, "
                f"sales lost to empty shelves {_dollars(money.lost_sales_cents)}, cash tied up "
                f"{_dollars(money.average_stock_cents)}"
                for currency, rows in table.currencies.items()
                for money in rows
            ),
            f"  Requests differ on {table.store_days_with_other_requests:,} of "
            f"{table.store_days:,} store-days. {came} are the same on all of them.",
            *(
                f"  {row.store_id} closed for good on {row.closed_on} under {row.policy}, and is "
                "left out of the money of every policy."
                for row in table.left_out
                if row.closed_on is not None
            ),
            f"  Folder: {out}. It holds hidden numbers, so a model must never read it.",
        ]
    )


if __name__ == "__main__":
    sys.exit(main())
