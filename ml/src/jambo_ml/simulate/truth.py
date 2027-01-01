"""The answer key: what shoppers really wanted each week or day, whatever the shelf held.

This reads the hidden layer, which no real store has. It is for scoring only: a method makes
its forecast from the observed layer, and this table then says how close it came to the
demand that empty shelves hid.

One exception, with the setting baskets: a second wish that a shopper never spoke of, because the
first was not met, is not in here. So this demand then does depend on the shelf, a little. The
hidden table unspoken_wishes has what is left out.

It counts persons and not asks. Whoever comes again for what was gone (comes_again) wanted it once,
on the day they first asked, and their later requests are not counted. If they then get it, the sale
is on a later day than the demand. So with comes_again the units sold are not those who got their
first choice and those who took something else: they are the requests, less those who left with
nothing, plus those who came again and then bought. With baskets one person can want two things, and
each that they asked for is a request of its own here.

It goes by what people wanted, and not by what they asked for. With on_the_wall somebody who sees
that their shoe is not there in any size asks for another one, or leaves without a word. Both count
here for the shoe they wanted, which they did not get. So the requests here are then more than the
rows of outcomes, and got_first_choice is less than what those rows say. Who saw another shoe and
went home to wait for a markdown of it (patient_shoppers) is not here, like everybody who waits.

With busy_floor some leave because nobody was free to help them. They count here for what they
wanted, and left with nothing, though the shop heard of none of them. Whom somebody helped and did
not win over (able_staff) wanted nothing after all, and is not here.

With exchanges some of those who bring a pair back ask for another size of it. Each such ask is a
demand for that size on that day, because a unit is wanted and the shelf decides. But it is no new
person and no first choice, so it has a column of its own, exchange_requests, and is in none of the
others. A score against demand adds the two up (experiments/demand_scores.py).

It goes by what people took home, and not by the till. With wrong_rings now and then a sale is in
the books as another size or colour of the shoe. Then the units sold, which are the store's own
numbers, have one more of the wrong one and one less of the right one, and the counts here do not.
The hidden table wrong_rings says for which sales. A forecast is still scored against both: what
the books say is all that a real store could give it, and what was wanted is here.

Nothing here may become an input of a model. Whether a model may be trained to predict these
numbers (use them as its "target") is a decision the founders have not made yet. Until they
do, do not use these tables for training either.
"""

from datetime import date
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.simulate.observations.hidden import (
    ASKED_AGAIN,
    EXCHANGE,
    LATER_ASK,
    NOBODY_FREE,
)
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.weekly import (
    Level,
    daily_sales_table,
    observed_table,
    series_id,
    weekly_sales_table,
)

# Of the rows of outcomes: whether somebody asks for the first time (is_first_ask in hidden.py).
FIRST_ASK: Final = ~pl.col("event_id").str.contains(LATER_ASK)
# Whether somebody comes again for what was gone (comes_again).
ASKED_THEN: Final = pl.col("event_id").str.contains(ASKED_AGAIN)
# What the second wish of a visit has behind the id of the first (baskets).
SECOND_WISH: Final = "/2"
# And whether somebody who brings an item back asks for another size of it (exchanges).
IN_EXCHANGE: Final = pl.col("event_id").str.ends_with(EXCHANGE)

_KEYS: Final = ["series_id", "week_start"]
_DAY_KEYS: Final = ["series_id", "date"]
_COUNTS: Final = [
    "first_choice_requests",
    "got_first_choice",
    "took_something_else",
    "left_with_nothing",
]


def weekly_true_demand(run_dir: Path) -> pl.DataFrame:
    """What shoppers asked for first, per store, style, colour and week, and how it ended.

    It has exactly the rows of weekly_sales_table (without a cutoff), so the two can be joined
    on series_id and week_start. The columns:

    - first_choice_requests: shoppers who wanted this style and colour first.
    - got_first_choice: those who bought exactly what they wanted.
    - took_something_else: those who bought another variant. That may be another style, whose
      sales then went up, or with next_size another size of this one, whose sales are here too. The
      demand still belongs here.
    - left_with_nothing: those who bought nothing that day, also if they came again and got it.
      That sale is in the week in which they got it, and in none of these columns.
    - exchange_requests: those who brought something back and asked for this instead, whether or not
      they got it. They are in none of the columns before. 0 in a run without exchanges.
    """
    weeks = weekly_sales_table(run_dir).select(_KEYS)
    counts = (
        _first_choices(run_dir)
        .group_by(series_id("style_color"), week_start=pl.col("day").dt.truncate("1w"))
        .agg(
            first_choice_requests=pl.len(),
            got_first_choice=(pl.col("fulfilled_variant") == pl.col("first_choice")).sum(),
            took_something_else=(pl.col("fulfilled_variant") != pl.col("first_choice")).sum(),
            left_with_nothing=pl.col("fulfilled_variant").is_null().sum(),
        )
        .collect()
    )
    exchanges = (
        _with_catalog(run_dir, _exchange_asks(run_dir))
        .group_by(series_id("style_color"), week_start=pl.col("day").dt.truncate("1w"))
        .agg(exchange_requests=pl.len())
        .collect()
    )
    return (
        weeks.join(counts, on=_KEYS, how="left")
        .join(exchanges, on=_KEYS, how="left")
        .with_columns(pl.col(*_COUNTS, "exchange_requests").fill_null(0).cast(pl.Int64))
        .sort(_KEYS)
    )


def daily_true_demand(run_dir: Path, *, level: Level) -> pl.DataFrame:
    """How many shoppers asked for each series first on each day, whether or not they got it.

    It has exactly the rows of daily_sales_table (without a cutoff) at the same level, so the
    two can be joined on series_id and date. The day is the one on the store's own calendar, and
    a day on which nobody asked says 0. The count is in first_choice_requests.

    A shopper who bought something else still counts for what they asked for first. A shopper
    asks for one unit, so this can be put next to the units sold.

    Who brought something back and asked for another size of it is not in that count, and in
    exchange_requests. That is 0 on every day of a run without exchanges.

    With comes_again some sales have no demand on their own day. Somebody asks on day 3, comes again
    on day 20 and buys: here that is 1 on day 3 and 0 on day 20, and the sales have 0 and 1. So a
    daily score marks a forecast that rightly expects the sale on day 20 as too high. Over several
    weeks it only matters when the window begins or ends between the two days.

    Like everything in this file it is for scoring only, and may never be an input of a model.
    """
    days = daily_sales_table(run_dir, level=level).select(_DAY_KEYS)
    # Each request keeps its variant and launch day until it is known to have a place.
    first = _first_choices(run_dir).with_columns(exchange=pl.lit(False))
    asks = _with_catalog(run_dir, _exchange_asks(run_dir)).with_columns(exchange=pl.lit(True))
    requests = (
        pl.concat([first, asks], how="diagonal")
        .with_columns(series_id(level), date="day")
        .collect()
    )
    # The simulator refuses a request for something that has not launched, so this finds none.
    # If that ever changes, a request without a row would vanish from the total without a word.
    # The launch day is looked at too, because a style can be on offer while one size is not.
    lost = pl.concat(
        [
            requests.filter(pl.col("day") < pl.col("launch_day")),
            requests.join(days, on=_DAY_KEYS, how="anti"),
        ]
    )
    if not lost.is_empty():
        store_id, variant_id, day = lost.select("store_id", "variant_id", "day").row(0)
        raise ValueError(
            f"A shopper asked for {variant_id} on {day}, which was not on offer in {store_id} "
            "that day. The answer key has no row to count that request in"
        )
    counts = requests.group_by(_DAY_KEYS).agg(
        first_choice_requests=(~pl.col("exchange")).sum().cast(pl.Int64),
        exchange_requests=pl.col("exchange").sum().cast(pl.Int64),
    )
    return (
        days.join(counts, on=_DAY_KEYS, how="left")
        .with_columns(pl.col("first_choice_requests", "exchange_requests").fill_null(0))
        .sort(_DAY_KEYS)
    )


def has_answer_key(run_dir: Path) -> bool:
    """Whether the run still has the hidden layer these tables are made from."""
    return _hidden_file(run_dir, "outcomes").is_file()


def _first_choices(run_dir: Path) -> pl.LazyFrame:
    """Every first wish with what the catalog says about it, and its local day."""
    return _with_catalog(run_dir, first_wishes(run_dir))


def _exchange_asks(run_dir: Path) -> pl.LazyFrame:
    """The outcomes of everybody who brought something back and asked for another size of it."""
    return hidden_table(run_dir, "outcomes").filter(IN_EXCHANGE)


def _with_catalog(run_dir: Path, asks: pl.LazyFrame) -> pl.LazyFrame:
    """These asks with what the catalog says about their first choice, and their local day."""
    catalog = observed_table(run_dir, "catalog").select(
        "store_id", "variant_id", "style_id", "color", "launch_day"
    )
    wanted = asks.with_columns(variant_id="first_choice").join(
        catalog, on=["store_id", "variant_id"], how="left"
    )
    if unknown := wanted.filter(pl.col("style_id").is_null()).head(1).collect().rows(named=True):
        raise ValueError(
            f"A shopper asked for {unknown[0]['first_choice']}, which is not in the catalog of "
            f"{unknown[0]['store_id']}. The answer key needs a run whose stores have a catalog"
        )
    return wanted.with_columns(day=local_day(run_dir))


def first_wishes(run_dir: Path) -> pl.LazyFrame:
    """What everybody wanted and what they left with: the outcomes of every first ask.

    With on_the_wall first_choice is what they wanted, also when they asked for another shoe.
    Whoever left without a word is here too. They have no row in the outcomes, so all that comes
    from one is empty, and so is what they left with. And so is, with busy_floor, whoever left
    because nobody was free.
    """
    asked = hidden_table(run_dir, "outcomes").filter(FIRST_ASK)
    parts, person = [asked], ["store_id", "event_id"]
    if has_hidden(run_dir, "not_on_the_wall"):  # only a run with a row has it
        changed = hidden_table(run_dir, "not_on_the_wall")
        instead = asked.join(changed.select(*person, "wanted"), on=person, how="left")
        silent = changed.filter(pl.col("asked_for").is_null())
        parts = [
            instead.with_columns(first_choice=pl.coalesce("wanted", "first_choice")).drop("wanted"),
            silent.select(*person, "sequence", "at", first_choice="wanted"),
        ]
    if has_hidden(run_dir, "not_served"):
        alone = _nobody_was_free(run_dir).filter(FIRST_ASK)
        parts.append(alone.select(*person, "sequence", "at", first_choice="wanted"))
    return parts[0] if len(parts) == 1 else pl.concat(parts, how="diagonal")


def _nobody_was_free(run_dir: Path) -> pl.LazyFrame:
    """Those who left because nobody had time for them, also if they came again for it."""
    return hidden_table(run_dir, "not_served").filter(pl.col("why") == NOBODY_FREE)


def who_set_out(run_dir: Path) -> pl.DataFrame:
    """For every store and day the people who set out for it, before the owner had a say in it.

    visits is all of them, and requests those who wanted something. In a run without settings that
    let people answer to what the owner did, both are the traffic. With lost_shoppers those who
    stayed at home are in them too. With patient_shoppers so is who went home to wait for a
    markdown, on the day they went and not on the day they came back. With comes_again nobody is
    here for the second time. So two owners of one world have the same visits here. Their requests
    can still differ, because a discount wins some over. With on_the_wall who left without a word
    wanted something too, and with busy_floor so did who left because nobody was free. Whom nobody
    won over (able_staff) is a visit and no request, so there the requests of two owners differ
    when one of them pays for fewer hours. Who only came because the owner tried to win shoppers
    back is not here.
    """
    keys = ["store_id", "day"]
    parts = [hidden_table(run_dir, "traffic").select(*keys, "visits", "requests")]

    def also(people: pl.LazyFrame, count: int) -> None:
        """Each row is one person who wanted something. They count, or are taken off again."""
        one = pl.lit(count, dtype=pl.Int64)
        parts.append(people.select(*keys, visits=one, requests=one))

    if has_hidden(run_dir, "stayed_home"):
        parts.append(hidden_table(run_dir, "stayed_home").select(*keys, "visits", "requests"))
    if has_hidden(run_dir, "waiting_shoppers"):
        waiting = hidden_table(run_dir, "waiting_shoppers")
        also(waiting, 1)
        back = waiting.filter(pl.col("came_back_day").is_not_null())
        also(back.with_columns(day="came_back_day"), -1)
    again = hidden_table(run_dir, "outcomes").filter(ASKED_THEN)
    also(again.with_columns(day=local_day(run_dir)), -1)
    if has_hidden(run_dir, "not_on_the_wall"):
        # The visits have whoever left without a word, but the requests do not, unless that person
        # asked for a second thing (baskets), which has the same id with /2 behind it.
        silent = hidden_table(run_dir, "not_on_the_wall").filter(pl.col("asked_for").is_null())
        first = silent.filter(~pl.col("event_id").str.ends_with(SECOND_WISH))
        spoke = [hidden_table(run_dir, "outcomes").select("store_id", "event_id")]
        if has_hidden(run_dir, "waiting_shoppers"):  # it has them already
            waiting = hidden_table(run_dir, "waiting_shoppers")
            spoke.append(waiting.select("store_id", event_id="visit_id"))
        spoke = pl.concat(spoke).with_columns(pl.col("event_id").str.strip_suffix(SECOND_WISH))
        unheard = first.join(spoke, on=["store_id", "event_id"], how="anti")
        rows = unheard.with_columns(day=local_day(run_dir))
        parts.append(rows.select(*keys, visits=pl.lit(0, pl.Int64), requests=pl.lit(1, pl.Int64)))
    if has_hidden(run_dir, "not_served"):
        # The visits have all of them, and the requests nobody.
        unserved = hidden_table(run_dir, "not_served").with_columns(day=local_day(run_dir))
        back = pl.col("event_id").str.contains(ASKED_AGAIN)
        first = unserved.filter(~back, pl.col("why") == NOBODY_FREE)
        for people, visits, requests in ((first, 0, 1), (unserved.filter(back), -1, 0)):
            counts = {"visits": visits, "requests": requests}
            parts.append(
                people.select(*keys, **{n: pl.lit(c, pl.Int64) for n, c in counts.items()})
            )
    if has_hidden(run_dir, "won_back"):
        won = hidden_table(run_dir, "won_back")
        parts.append(won.select(*keys, visits=-pl.col("visits"), requests=-pl.col("requests")))
    everybody = pl.concat(parts, how="vertical_relaxed")
    return everybody.group_by(keys).agg(pl.col("visits", "requests").sum()).sort(keys).collect()


def has_hidden(run_dir: Path, table: str) -> bool:
    """Whether the run has this hidden table. Some have a file only when there is a row for it."""
    return _hidden_file(run_dir, table).is_file()


def hidden_table(run_dir: Path, table: str) -> pl.LazyFrame:
    """One hidden table of a saved run. For checking and scoring only."""
    return pl.scan_parquet(_hidden_file(run_dir, table))


def closing_days(run_dir: Path) -> dict[str, date]:
    """The last day of every store that closed for good during the run. Usually there is none."""
    if not _hidden_file(run_dir, "closings").is_file():  # only a run with such a store has it
        return {}
    return dict(hidden_table(run_dir, "closings").select("store_id", "day").collect().rows())


def closed_on_purpose(run_dir: Path) -> frozenset[str]:
    """The stores whose owners closed them for good, and not the landlord or the staff."""
    if not has_hidden(run_dir, "rescue_steps"):  # only a run with an owner who tried something
        return frozenset()
    steps = hidden_table(run_dir, "rescue_steps")
    why = pl.col("effort").is_in(["close", "retires", "illness"])
    ended = steps.filter(why, pl.col("step") == "ends")
    return frozenset(ended.select("store_id").collect()["store_id"])


def _hidden_file(run_dir: Path, table: str) -> Path:
    return run_dir / "hidden" / f"synthetic_hidden_{table}.parquet"


def local_day(run_dir: Path) -> pl.Expr:
    """The date on the store's own calendar. A request is stored with its UTC time only."""
    stores = read_manifest(run_dir)["scenario"]["stores"]
    return pl.coalesce(
        pl.when(
            pl.col("store_id").is_in([s["store_id"] for s in stores if s["timezone"] == zone])
        ).then(pl.col("at").dt.convert_time_zone(zone).dt.date())
        for zone in sorted({store["timezone"] for store in stores})
    )
