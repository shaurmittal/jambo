"""Look at one store and one department of the M5 data before trying to forecast it.

Run it from ml/:

    uv run python notebooks/look_at_m5.py --store CA_1 --dept FOODS_3

It writes six charts and a summary.md with the numbers behind them into
ml/reports/m5_CA_1_FOODS_3/. That folder stays out of git: the charts are made from M5 data,
which may not be passed on.

How to read this file: the first half works out numbers, the second half draws and writes them.
Three tables do most of the work, and main() at the bottom builds them:

- sales: the full table from load_m5, one row per product and day.
- daily: one row per day, with all products added together.
- products: one row per product, with its average daily sales and its share of zero days.
"""

import argparse
import calendar
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw straight to files and never open a window

import matplotlib.pyplot as plt
import polars as pl
from matplotlib.axes import Axes
from matplotlib.dates import AutoDateLocator, ConciseDateFormatter
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, PercentFormatter, StrMethodFormatter

from jambo_ml.data.m5 import load_m5, m5_data_version
from jambo_ml.paths import ML_ROOT

# A day that sells less than this share of an average day counts as "closed". The data has no
# column that says so. We take it from the sales.
CLOSED_BELOW = 0.05
# The three products in chart 4: how far up the list, from slowest (0) to fastest (1).
PICKS = {"fast": 0.95, "middling": 0.50, "slow": 0.10}
DAYS_SHOWN = 180
RECENT_DAYS = 28

BLUE, PALE_BLUE, GRAY = "#257de0", "#b6d5f8", "#c2c2c2"
INK, SOFT_INK, GRID = "#191919", "#666666", "#e7e7e7"


# --- Working out the numbers ----------------------------------------------------------------


def total_per_day(sales: pl.DataFrame) -> pl.DataFrame:
    """Add all products together: one row per day.

    `usual` is what the same weekday sold on average in the 4 weeks before and the 4 weeks after,
    leaving out closed days. It answers "what would this day have sold if it were ordinary?"
    It looks at later days, so it is for understanding the past, never for forecasting.
    """
    daily = (
        sales.group_by("date")
        .agg(
            pl.col("y").sum().alias("units"),
            pl.len().alias("products"),
            pl.col("weekday", "month", "year", "event_name_1", "event_name_2", "snap").first(),
        )
        .sort("date")
        .with_columns(
            (pl.col("units") < CLOSED_BELOW * pl.col("units").mean()).alias("closed"),
            pl.col("event_name_1").is_not_null().alias("event"),
            pl.col("units").rolling_mean(RECENT_DAYS).alias("average_28_days"),
        )
    )
    units_when_open = pl.when(~pl.col("closed")).then("units")
    weeks_away = [-4, -3, -2, -1, 1, 2, 3, 4]
    return daily.with_columns(
        pl.mean_horizontal([units_when_open.shift(7 * weeks) for weeks in weeks_away]).alias(
            "usual"
        )
    )


def describe_products(sales: pl.DataFrame) -> pl.DataFrame:
    """One row per product, from the slowest seller to the fastest."""
    return (
        sales.sort("series_id", "date")
        .group_by("series_id")
        .agg(
            pl.col("y").mean().alias("average"),
            (pl.col("y") == 0).mean().alias("zero_share"),
            pl.col("y").tail(RECENT_DAYS).sum().alias("recent_units"),
            pl.len().alias("days"),
        )
        .join(longest_gaps(sales), on="series_id")
        .sort("average", "series_id")
    )


def longest_gaps(sales: pl.DataFrame) -> pl.DataFrame:
    """The longest stretch of days without a sale, for each product.

    rle_id gives every unbroken stretch of equal values its own number, so counting the rows
    with the same number gives the length of the stretch.
    """
    stretches = (
        sales.sort("series_id", "date")
        .with_columns((pl.col("y") == 0).alias("no_sale"))
        .with_columns(pl.col("no_sale").rle_id().over("series_id").alias("stretch"))
        .group_by("series_id", "stretch")
        .agg(pl.col("no_sale").sum().alias("length"))
    )
    return stretches.group_by("series_id").agg(pl.col("length").max().alias("longest_gap"))


def pick_products(products: pl.DataFrame) -> dict[str, dict[str, object]]:
    """Pick a fast, a middling and a slow seller by their place in the list, not by eye."""
    long_enough = products.filter(pl.col("days") >= DAYS_SHOWN)
    return {
        name: long_enough.row(round(place * (long_enough.height - 1)), named=True)
        for name, place in PICKS.items()
    }


def average_by(daily: pl.DataFrame, column: str) -> pl.DataFrame:
    """Average units per day for each value of `column`, and how that compares with all days."""
    return (
        daily.group_by(column)
        .agg(pl.col("units").mean())
        .sort(column)
        .with_columns((pl.col("units") / daily["units"].mean() - 1).alias("against_average"))
    )


def whole_years(daily: pl.DataFrame) -> pl.DataFrame:
    """Keep only the years with every day in the data.

    Otherwise the months are not compared fairly: a month that is missing from a quiet year
    would look busier than it is.
    """
    days_in_year = pl.col("date").count().over("year")
    return daily.filter(days_in_year >= 365)


def month_range_across_years(daily: pl.DataFrame) -> pl.DataFrame:
    """Each month against its own year's average, then the lowest and highest year."""
    return (
        daily.with_columns((pl.col("units") / pl.col("units").mean().over("year")).alias("level"))
        .group_by("year", "month")
        .agg(pl.col("level").mean() - 1)
        .group_by("month")
        .agg(pl.col("level").min().alias("lowest"), pl.col("level").max().alias("highest"))
        .sort("month")
    )


def difference(daily: pl.DataFrame, flag: str) -> float:
    """How much more days with this flag sell than days without it: 0.1 means 10% more."""
    with_flag = daily.filter(pl.col(flag))["units"].mean()
    without = daily.filter(~pl.col(flag))["units"].mean()
    return with_flag / without - 1


def event_effects(daily: pl.DataFrame) -> pl.DataFrame:
    """For each event, how its days compare with `usual` (see total_per_day)."""
    names = pl.concat(
        [
            daily.select("units", "usual", pl.col(column).alias("name"))
            for column in ("event_name_1", "event_name_2")
        ]
    ).drop_nulls("name")
    return (
        names.with_columns((pl.col("units") / pl.col("usual") - 1).alias("effect"))
        .group_by("name")
        .agg(pl.col("effect").mean(), pl.len().alias("days"))
        .sort("effect", "name")
    )


def weekly_price_changes(sales: pl.DataFrame) -> pl.DataFrame:
    """One row per product and week, saying whether the price differs from the week before.

    Each product's first week is left out, since it has nothing to be compared with.
    """
    return (
        sales.group_by("series_id", "wm_yr_wk")
        .agg(pl.col("sell_price").first())
        .sort("series_id", "wm_yr_wk")
        .with_columns(pl.col("sell_price").shift().over("series_id").alias("before"))
        .drop_nulls("before")
        .select("series_id", (pl.col("sell_price") != pl.col("before")).alias("changed"))
    )


def closed_every_year(daily: pl.DataFrame) -> list[str]:
    """The dates, such as "Dec 25", that are closed in every year of the data."""
    dates = (
        daily.group_by(pl.col("date").dt.strftime("%b %d").alias("day"))
        .agg(pl.col("closed").all(), pl.len().alias("years"))
        .filter(pl.col("closed"), pl.col("years") > 1)
    )
    return dates["day"].sort().to_list()


def snap_days_of_month(daily: pl.DataFrame) -> tuple[list[int], bool]:
    """The days of the month that are SNAP days, and whether they are the same every month."""
    share = daily.group_by(pl.col("date").dt.day().alias("day")).agg(pl.col("snap").mean())
    snap_days = share.filter(pl.col("snap") > 0).sort("day")
    return snap_days["day"].to_list(), bool((snap_days["snap"] == 1).all())


# --- Drawing --------------------------------------------------------------------------------


def new_chart(title: str, note: str, rows: int = 1, columns: int = 1) -> tuple[Figure, list[Axes]]:
    """Start a chart: a title that says what to notice, and a smaller note on how it is made."""
    height = 5.2 if rows == 1 else 7.6
    fig, grid = plt.subplots(
        rows, columns, figsize=(10, height), squeeze=False, sharex=rows > 1, sharey=columns > 1
    )
    fig.text(0.02, 0.975, title, fontsize=14, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.975 - 0.32 / height, note, fontsize=10, color=SOFT_INK, va="top")
    # Leave room above the drawing for the title and the note.
    fig.set_layout_engine("constrained", rect=(0.01, 0.01, 0.98, 1 - 0.95 / height))
    axes = list(grid.flat)
    for ax in axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRAY)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SOFT_INK, length=0)
        ax.xaxis.label.set_color(SOFT_INK)
        ax.yaxis.label.set_color(SOFT_INK)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    return fig, axes


def save(fig: Figure, path: Path) -> None:
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def draw_total_per_day(daily: pl.DataFrame, path: Path) -> None:
    closed = daily.filter("closed")
    fig, [ax] = new_chart(
        "Sales rise and fall with the seasons, and a few days drop to zero"
        if closed.height
        else "Sales rise and fall with the seasons",
        "Units sold per day, all products together. "
        f"The thick line is the average of the last {RECENT_DAYS} days.",
    )
    ax.plot(daily["date"], daily["units"], color=PALE_BLUE, linewidth=0.8, label="Each day")
    ax.plot(
        daily["date"],
        daily["average_28_days"],
        color=BLUE,
        linewidth=2,
        label=f"{RECENT_DAYS}-day average",
    )
    if closed.height:
        ax.plot(
            closed["date"],
            closed["units"],
            linestyle="none",
            marker="o",
            markersize=7,
            color=INK,
            label=f"Store closed ({closed.height} days)",
            clip_on=False,
            zorder=3,
        )
    ax.set_ylim(bottom=0, top=daily["units"].max() * 1.12)
    ax.set_ylabel("Units sold per day")
    ax.set_xlabel("Date (each mark is January 1 of that year)")
    ax.legend(loc="upper left", ncols=3, frameon=False, labelcolor=SOFT_INK)
    save(fig, path)


def draw_bars(
    table: pl.DataFrame, names: list[str], average: float, title: str, note: str, path: Path
) -> None:
    """One bar per weekday or month, with the average as a line and the extremes labelled."""
    fig, [ax] = new_chart(title, note)
    units = table["units"].to_list()
    clear = {"facecolor": "white", "edgecolor": "none", "pad": 1}  # hides the grid behind a label
    bars = ax.bar(names, units, width=0.62, color=BLUE)
    against = table["against_average"].to_list()
    labels = [f"{level:+.0%}" if level in (min(against), max(against)) else "" for level in against]
    ax.bar_label(bars, labels, padding=5, color=INK, fontweight="bold", bbox=clear)
    ax.axhline(average, color=INK, linewidth=1.2)
    ax.annotate(
        f"Average day\n{average:,.0f}",
        (1.0, average),
        xycoords=("axes fraction", "data"),
        xytext=(6, 0),
        textcoords="offset points",
        va="center",
        color=INK,
    )
    ax.set_ylabel("Average units sold per day")
    save(fig, path)


def draw_three_products(
    sales: pl.DataFrame, picks: dict[str, dict[str, object]], path: Path
) -> None:
    fig, axes = new_chart(
        "A fast seller sells most days. A slow one mostly shows gaps",
        f"The last {DAYS_SHOWN} days of three products, picked by average daily sales: the "
        + "{:.0f}th, {:.0f}th and {:.0f}th".format(*(place * 100 for place in PICKS.values()))
        + " percentile\n(the 95th percentile sells more than 95% of products). "
        "A gap is a day with no sale. Each chart has its own scale.",
        rows=3,
    )
    for ax, (name, product) in zip(axes, picks.items(), strict=True):
        shown = sales.filter(pl.col("series_id") == product["series_id"]).tail(DAYS_SHOWN)
        ax.bar(shown["date"], shown["y"], width=0.8, color=BLUE)
        zero_days = (shown["y"] == 0).sum()
        ax.set_title(
            f"{name.capitalize()}: {product['series_id']}, "
            f"no sale on {zero_days} of these {DAYS_SHOWN} days",
            loc="left",
            fontsize=11,
            color=INK,
        )
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
        ax.set_ylabel("Units per day")
    locator = AutoDateLocator()
    axes[-1].xaxis.set_major_locator(locator)
    axes[-1].xaxis.set_major_formatter(ConciseDateFormatter(locator))
    axes[-1].set_xlabel("Date")
    save(fig, path)


def draw_share_of_zero_days(products: pl.DataFrame, path: Path) -> None:
    middle = products["zero_share"].median()
    fig, [ax] = new_chart(
        f"Half of the products sell nothing on at least {middle:.0%} of their days",
        "How many products have few or many days without a sale, counted from each product's "
        "first sale.",
    )
    edges = [tenth / 10 for tenth in range(11)]
    ax.hist(products["zero_share"], bins=edges, color=BLUE, edgecolor="white", linewidth=2)
    ax.axvline(middle, color=INK, linewidth=1.2)
    ax.set_ylim(top=ax.get_ylim()[1] * 1.1)
    ax.annotate(
        f"Middle product: {middle:.0%}",
        (middle, 1),
        xycoords=("data", "axes fraction"),
        xytext=(6, -4),
        textcoords="offset points",
        va="top",
        color=INK,
    )
    ax.set_xticks(edges)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1))
    ax.set_xlabel("Share of the product's days with no sale")
    ax.set_ylabel("Number of products")
    save(fig, path)


def draw_snap_and_events(open_days: pl.DataFrame, path: Path) -> None:
    snap, event = difference(open_days, "snap"), difference(open_days, "event")
    fig, axes = new_chart(
        f"SNAP days sell {more_or_less(snap)}. Event days, lumped together, {more_or_less(event)}",
        "SNAP days are when food benefits can be spent. Event days are holidays, big games and "
        "the like.\nDays when the store was closed are left out.",
        columns=2,
    )
    for ax, flag, name in zip(axes, ["snap", "event"], ["SNAP days", "Event days"], strict=True):
        groups = [open_days.filter(pl.col(flag)), open_days.filter(~pl.col(flag))]
        labels = [
            f"{label}\n({group.height:,} days)"
            for label, group in zip([name, "Other days"], groups, strict=True)
        ]
        bars = ax.bar(
            labels, [group["units"].mean() for group in groups], width=0.5, color=[BLUE, GRAY]
        )
        ax.bar_label(bars, fmt="{:,.0f}", padding=4, color=INK, fontweight="bold")
    axes[0].set_ylabel("Average units sold per day")
    save(fig, path)


# --- Writing the summary --------------------------------------------------------------------


def more_or_less(change: float) -> str:
    """0.1 becomes "10% more" and -0.1 becomes "10% less"."""
    if abs(change) < 0.005:
        return "about the same"
    return f"{abs(change):.0%} {'more' if change > 0 else 'less'}"


def signed(change: float) -> str:
    """0.1 becomes "+10%". A change that rounds to nothing becomes "0%", never "-0%"."""
    text = f"{change:+.0%}"
    return "0%" if text in ("+0%", "-0%") else text


def day_text(day: object) -> str:
    return f"{day:%b} {day.day}, {day.year}"


def list_events(effects: pl.DataFrame) -> str:
    return ", ".join(f"{row['name']} ({signed(row['effect'])})" for row in effects.to_dicts())


def snap_days_text(daily: pl.DataFrame) -> str:
    days, same_every_month = snap_days_of_month(daily)
    if same_every_month and days == list(range(days[0], days[-1] + 1)):
        return f"always days {days[0]} to {days[-1]} of the month"
    often = "always" if same_every_month else "not always the same days, but only ever"
    return f"{often} on these days of the month: {', '.join(map(str, days))}"


def weekday_table(open_days: pl.DataFrame) -> list[str]:
    rows = average_by(open_days, "weekday").to_dicts()
    return [
        "| Weekday | Average units per day | Against the average day |",
        "| --- | ---: | ---: |",
        *(
            f"| {calendar.day_name[row['weekday'] - 1]} | {row['units']:,.0f} "
            f"| {signed(row['against_average'])} |"
            for row in rows
        ),
    ]


def month_table(open_days_of_full_years: pl.DataFrame) -> list[str]:
    rows = average_by(open_days_of_full_years, "month").join(
        month_range_across_years(open_days_of_full_years), on="month", maintain_order="left"
    )
    return [
        "| Month | Average units per day | Against the average day | Lowest and highest year |",
        "| --- | ---: | ---: | ---: |",
        *(
            f"| {calendar.month_name[row['month']]} | {row['units']:,.0f} "
            f"| {signed(row['against_average'])} "
            f"| {signed(row['lowest'])} to {signed(row['highest'])} |"
            for row in rows.to_dicts()
        ),
    ]


def write_summary(
    sales: pl.DataFrame, daily: pl.DataFrame, products: pl.DataFrame, store: str, dept: str
) -> str:
    """Put the numbers into sentences. Every number is worked out here, none is typed in."""
    open_days, closed = daily.filter(~pl.col("closed")), daily.filter("closed")
    full = whole_years(daily).filter(~pl.col("closed"))
    first_year, last_year = full["year"].min(), full["year"].max()

    zero_share = (sales["y"] == 0).mean()
    low, middle, high = (products["average"].quantile(q, "linear") for q in (0.25, 0.5, 0.75))
    slow = products.filter(pl.col("average") < 1).height
    silent = products.filter(pl.col("recent_units") == 0).height
    long_gap = products.filter(pl.col("longest_gap") >= RECENT_DAYS).height

    weekdays = average_by(open_days, "weekday").sort("units")
    quiet, busy = weekdays.row(0, named=True), weekdays.row(-1, named=True)
    quiet_name, busy_name = (calendar.day_name[row["weekday"] - 1] for row in (quiet, busy))
    months = average_by(full, "month").sort("units")
    quiet_month, busy_month = months.row(0, named=True), months.row(-1, named=True)

    years = daily.group_by("year").agg(pl.col("units", "products").mean()).sort("year")
    year_text = ", ".join(f"{row['units']:,.0f} in {row['year']}" for row in years.to_dicts())
    on_sale_first, on_sale_last = daily["products"][0], daily["products"][-1]

    snap = difference(open_days, "snap")
    snap_by_year = [difference(group, "snap") for _, group in open_days.group_by("year")]
    event_all, event_open = difference(daily, "event"), difference(open_days, "event")
    effects = event_effects(open_days)
    changes = weekly_price_changes(sales)
    never_changed = (~changes.group_by("series_id").agg(pl.col("changed").any())["changed"]).sum()
    no_price = sales["sell_price"].null_count()

    closed_text = "; ".join(
        f"{day_text(day)} ({units:,.0f} sold)" for day, units in closed["date", "units"].rows()
    )
    yearly = closed_every_year(daily)
    closed_rule = f" Forecast 0 for {' and '.join(yearly)}: closed every year." if yearly else ""

    price_note = (
        " Every product keeps a price until the last day, even those that stopped selling, so "
        "prices do not tell us what was taken off the shelf."
        if no_price == 0 and silent
        else ""
    )

    month_span = busy_month["against_average"] - quiet_month["against_average"]
    weekday_span = busy["against_average"] - quiet["against_average"]
    month_or_weekday = "less" if month_span < weekday_span else "more"
    month_text = " and ".join(
        f"{calendar.month_name[row['month']]} {signed(row['against_average'])}"
        for row in (quiet_month, busy_month)
    )

    lines = [
        f"# A first look at M5: store {store}, department {dept}",
        "",
        f"Made by `notebooks/look_at_m5.py` from {m5_data_version(store, dept)}. The data is for "
        "practice only and may not be passed on, so this folder stays out of git.",
        "",
        "## What is in the data",
        "",
        f"- {products.height:,} products over {daily.height:,} days, from "
        f"{day_text(daily['date'].min())} to {day_text(daily['date'].max())}.",
        f"- {sales.height:,} rows, one per product and day. A product's rows start on the day of "
        "its first sale, because earlier zeros most likely mean it was not on sale yet.",
        f"- {on_sale_first:,} products already sold on the first day. By the last day "
        f"{on_sale_last:,} had made a first sale. We cannot tell which of them the store has "
        "stopped selling, because the data does not say.",
        "",
        "## How much sells, and how often nothing does",
        "",
        f"- **{zero_share:.1%} of the rows are zero**: that product sold nothing that day.",
        f"- The average is {sales['y'].mean():.2f} units per product per day, but the middle "
        f"product (the median: as many products sell more as sell less) sells only "
        f"{middle:.2f}. A few fast sellers pull the average up.",
        f"- Quartiles cut the list of products into four equal groups. A quarter sell less than "
        f"{low:.2f} units a day, half less than {middle:.2f}, and three quarters less than "
        f"{high:.2f}. The fastest sells {products['average'].max():.1f}.",
        f"- {slow:,} of the {products.height:,} products ({slow / products.height:.0%}) sell less "
        "than 1 unit a day on average.",
        f"- {silent:,} products have no sale at all in the last {RECENT_DAYS} days.",
        f"- {long_gap:,} products ({long_gap / products.height:.0%}) went at least "
        f"{RECENT_DAYS} days in a row without a sale at some point after their first one. The "
        f"longest gap is {products['longest_gap'].max():,} days. The data does not say whether "
        "the shelf was empty, the product was taken away for a while, or nobody wanted it.",
        "",
        "## Ups and downs over the years",
        "",
        f"- Average units per day, all products together: {year_text}. The first and last of "
        "these years are only partly in the data.",
        f"- Closed days (we call a day closed when it sells under {CLOSED_BELOW:.0%} of an "
        "average day): "
        f"{closed_text or 'none'}. The quietest of the other days sold "
        f"{open_days['units'].min():,.0f} units.",
        "",
        "The comparisons below leave out the closed days, unless they say otherwise.",
        "",
        "## Days of the week",
        "",
        *weekday_table(open_days),
        "",
        "## Months",
        "",
        f"Only {first_year} to {last_year}, the years that are complete. Otherwise a month that "
        "is missing from a slow year would look better than it is. The last column compares each "
        "month with its own year's average, and shows how much that differs between years.",
        "",
        *month_table(full),
        "",
        "## SNAP days and events",
        "",
        f"- SNAP days (when food benefits can be spent) sell {more_or_less(snap)} than other "
        f"days. Year by year the difference runs from {signed(min(snap_by_year))} to "
        f"{signed(max(snap_by_year))}.",
        f"- In this state SNAP days are {snap_days_text(daily)}. So this slice alone cannot tell "
        "us whether the difference comes from SNAP or from something else about those days.",
        f"- The {daily['event'].sum()} days with an event sell {more_or_less(event_all)} than "
        f"other days, or {more_or_less(event_open)} once closed days are left out.",
        "- That average hides events that pull in opposite directions. Compared with the same "
        "weekday in the 4 weeks before and after, the lowest are "
        f"{list_events(effects.head(4))}. The highest are {list_events(effects.tail(4)[::-1])}. "
        f"Each event has only {effects['days'].min()} to {effects['days'].max()} days in the "
        "data, so these are rough.",
        "",
        "## Prices",
        "",
        f"- The price differs from the week before in {changes['changed'].mean():.1%} of "
        f"product-weeks (one product in one week): {changes['changed'].sum():,} changes out of "
        f"{changes.height:,}.",
        f"- {never_changed:,} products never changed price.",
        f"- Rows without a price: {no_price:,}.{price_note}",
        "",
        "## What this means for forecasting",
        "",
        f"- **Expect zeros.** {zero_share:.0%} of the rows are zero and the middle product sells "
        f"{middle:.1f} a day, so we need methods made for small counts. On any one day such a "
        "product may sell none or several, so a range is more honest than a single number.",
        f"- **The day of the week matters.** {busy_name} sells "
        f"{busy['units'] / quiet['units']:.1f} times as much as {quiet_name}. The first simple "
        'method to beat is "the same as this day last week".',
        "- **The overall level moves.** The yearly average ranged from "
        f"{years['units'].min():,.0f} to {years['units'].max():,.0f} units a day, so a forecast "
        "should start from recent weeks, not from the average of all years. The month matters "
        f"{month_or_weekday} than the weekday ({month_text}), and its effect changes from year "
        "to year.",
        f"- **SNAP is worth giving to a model** (a {signed(snap)} difference), but we should not "
        "say it is the cause.",
        f'- **Use the name of the event, not just "there is an event".** Together they come to '
        f"{signed(event_open)}, while single events run from {signed(effects['effect'].min())} to "
        f"{signed(effects['effect'].max())}. With so few days of each, a model can learn only "
        f"roughly how big each one is.{closed_rule}",
        f"- **Long gaps are the hard part.** {long_gap:,} products had a gap of {RECENT_DAYS} days "
        'or more, and we cannot see why. A model would read an empty shelf as "nobody wants '
        'it". Jambo needs real stock counts to tell the two apart.',
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Chart one store and department of the M5 data.")
    parser.add_argument("--store", default="CA_1", help="a store, such as CA_1")
    parser.add_argument("--dept", default="FOODS_3", help="a department, such as FOODS_3")
    choice = parser.parse_args()
    start = time.perf_counter()

    sales = load_m5(choice.store, choice.dept)
    daily = total_per_day(sales)
    products = describe_products(sales)
    open_days = daily.filter(~pl.col("closed"))
    full = whole_years(daily).filter(~pl.col("closed"))
    weekdays, months = average_by(open_days, "weekday"), average_by(full, "month")

    folder = ML_ROOT / "reports" / f"m5_{choice.store}_{choice.dept}"
    folder.mkdir(parents=True, exist_ok=True)

    draw_total_per_day(daily, folder / "01_total_per_day.png")
    busiest = weekdays.sort("units")["weekday"].to_list()
    draw_bars(
        weekdays,
        [calendar.day_name[day - 1] for day in weekdays["weekday"]],
        open_days["units"].mean(),
        f"{calendar.day_name[busiest[-1] - 1]} is the busiest day and "
        f"{calendar.day_name[busiest[0] - 1]} the quietest",
        "Average units sold per day, all products together. Days when the store was closed are "
        "left out.",
        folder / "02_by_weekday.png",
    )
    busiest = months.sort("units")["month"].to_list()
    draw_bars(
        months,
        [calendar.month_abbr[month] for month in months["month"]],
        full["units"].mean(),
        f"{calendar.month_name[busiest[-1]]} is the busiest month and "
        f"{calendar.month_name[busiest[0]]} the quietest",
        f"Average units sold per day, all products together, {full['year'].min()} to "
        f"{full['year'].max()} (the complete years). Closed days are left out.",
        folder / "03_by_month.png",
    )
    draw_three_products(sales, pick_products(products), folder / "04_three_products.png")
    draw_share_of_zero_days(products, folder / "05_share_of_zero_days.png")
    draw_snap_and_events(open_days, folder / "06_snap_and_events.png")

    summary = write_summary(sales, daily, products, choice.store, choice.dept)
    (folder / "summary.md").write_text(summary, encoding="utf-8")
    print(f"Wrote 6 charts and summary.md to {folder} in {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
