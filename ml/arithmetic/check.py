# ruff: noqa: E501
"""Do the calculators say on made-up shops what the readiness audit said? From ml/:

    PYTHONPATH=src python -m arithmetic.check RUN [RUN ...]      (folders under data/synthetic_v1)

Each calculator gets only what a shop knew on that evening. The answer key scores it afterwards.
Nothing is fitted, and nothing is written but the table on the screen.
"""

import sys
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from multiprocessing import get_context
from pathlib import Path
from statistics import median

import polars as pl

from arithmetic import answers, buying, cash, deadstock, stock, suppliers
from arithmetic.shop import SHOE, Tables, between, load, seen

ROOT = Path("data/synthetic_v1")
TABLES = (
    "stores store_days catalog sales snapshots adjustments purchase_orders receipts postings cash"
).split()
EVENINGS = (182, 300, 365, 450, 540)
Row = dict[str, float | int | str | bool | None]


def score(rows: pl.DataFrame, signal: str, truth: str) -> float | None:
    """How often a true case ranks above a false one. 0.5 is a coin."""
    yes = rows[truth].sum()
    no = rows.height - yes
    if yes < 5 or no < 5:
        return None
    ranks = rows[signal].cast(pl.Float64).rank("average")
    return (ranks.filter(rows[truth]).sum() - yes * (yes + 1) / 2) / (yes * no)


def agree(rows: pl.DataFrame, a: str, b: str) -> float | None:
    if rows.height < 20:
        return None
    x = rows.select(pl.corr(a, b, method="spearman")).item()
    return None if x is None or x != x else x


def spread(own: pl.DataFrame, later: pl.DataFrame) -> float | None:
    """Of 100 pairs, how many the one split puts at another size than the other."""
    both = own.join(later, on="size", how="full", coalesce=True).fill_null(0)
    return 50 * both.select((pl.col("a") - pl.col("b")).abs().sum()).item()


def evening_rows(
    run: Path, store: str, shop: Tables, asked: pl.DataFrame, day: date, number: int, last: date
) -> Row:
    known = seen(shop, day)
    out: Row = {"evening": number}
    a_year = number >= 364
    # 1.7, against 1.1's answer table
    truth = answers.wrong_records(run, store, shop, day)
    cost = known["catalog"].select("variant_id", "cost_cents").unique("variant_id")
    off = pl.col("gap").abs() * pl.col("cost_cents")
    wrong = truth.join(cost, on="variant_id").with_columns(off=off)
    listed = stock.count_next(known, day, 20).select("variant_id")
    out["wrong_cents"] = wrong["off"].sum()
    out["wrong_caught"] = wrong.join(listed, on="variant_id", how="semi")["off"].sum()
    out["wrong_best"] = wrong.sort("off", descending=True).head(20)["off"].sum()
    # 5.4
    if day + timedelta(60) <= last:
        weekly = cash._moved(known, day, 91, "sale") / 13
        later = between(shop["cash"], day, 0, 60)["cash_cents"].min()
        out["weeks"] = cash.weeks_in_the_bank(known, day)
        out["runs_low"] = later < weekly
        out["low_now"] = cash.bank(known, day) < weekly
    if day + timedelta(30) <= last:
        # 5.2 and 5.8
        paid = between(shop["postings"], day, 0, 30).filter(pl.col("kind") == "payment")
        bills = cash.open_bills(known, day)
        takes = between(shop["postings"], day, 0, 30).filter(pl.col("kind") == "sale")["cents"]
        out["paid"] = paid["cents"].sum()
        out["paid_known"] = paid.join(bills, on="reference", how="semi")["cents"].sum()
        free = cash.free_for_stock(known, day, 0)
        plan = free.bank + free.takings - free.refunds - free.bills - free.other - free.owner
        end = shop["cash"].filter(pl.col("day") == day + timedelta(30))["cash_cents"]
        if takes.sum() and len(end):
            out["plan_miss"] = abs(plan - free.on_the_way - end.item()) / takes.sum()
            out["today_miss"] = abs(free.bank - end.item()) / takes.sum()
    # 4.1
    if a_year and day + timedelta(91) <= last:
        for days in (28, 91):
            rule = buying.usual_demand(known, day, days)
            rule = rule.filter(pl.col("launch_day") <= day - timedelta(91))
            got = rule.join(answers.wanted(asked, day, 0, days), on=SHOE, how="left")
            got = got.with_columns(pl.col("wanted").fill_null(0).cast(pl.Int64))
            miss = (pl.col("expected") - pl.col("wanted")).abs().sum()
            out[f"miss_{days}"] = got.select(miss).item()
            out[f"wanted_{days}"] = got["wanted"].sum()
            out[f"rule_agree_{days}"] = agree(got, "expected", "wanted")
    # 3.1, 3.2 and 3.4
    if day + timedelta(182) <= last:
        slow = deadstock.slow_shoes(known, day)
        real = answers.left_over(slow, asked, day)
        slow = slow.with_columns(real["left", "wakes"])
        slow = slow.with_columns(
            real_cents=pl.col("left") * pl.col("cost_cents"), dead=~pl.col("wakes")
        )
        settled = slow.filter(pl.col("launch_day") <= day - timedelta(90))
        out["left"], out["in_stock"] = slow["left"].sum(), slow["stock"].sum()
        out["left_cents"], out["rule_cents"] = slow["real_cents"].sum(), slow["left_cents"].sum()
        out["list_cents"] = slow.head(20)["real_cents"].sum()
        out["list_best"] = slow.sort("real_cents", descending=True).head(20)["real_cents"].sum()
        if a_year:
            out["old_left"] = settled["real_cents"].sum()
            out["old_rule"] = settled["left_cents"].sum()
            out["slow_score"] = score(settled, "weeks", "dead")
            out["left_agree"] = agree(settled, "likely_left", "left")
            quiet = settled.filter(pl.col("last_13_weeks") == 0)
            out["quiet"], out["woke"] = quiet.height, quiet["wakes"].sum()
            out["woke_score"] = score(quiet, "season_last_year", "wakes")
    return out


def whole_shop(run: Path, store: str, shop: Tables, asked: pl.DataFrame, first: date) -> Row:
    last = shop["store_days"]["day"].max()
    hidden = load(run, store, ("receipt_errors", "losses"), "hidden")
    out: Row = {}
    # 1.5
    lines = stock.check_deliveries(shop)
    errors = hidden.get("receipt_errors")
    bad = pl.DataFrame(schema={"event_id": pl.String, "true_units": pl.Int64})
    if errors is not None:
        bad = errors.select("true_units", event_id="observed_event_id")
    lines = lines.join(bad, on="event_id", how="left")
    wrong = pl.col("true_units").is_not_null()
    out["typed_wrong"] = bad.height
    out["ask"] = lines.filter(pl.col("verdict") == "ask").height
    out["ask_right"] = lines.filter(pl.col("verdict") == "ask", wrong).height
    # 2.6
    bills = suppliers.check_bills(shop).join(bad, on="event_id", how="left")
    came = pl.coalesce("true_units", "received_units") * pl.col("unit_cost_cents")
    bills = bills.with_columns(bad_bill=pl.col("bill_cents") != came)
    out["bills"], out["bad_bills"] = bills.height, bills["bad_bill"].sum()
    out["bills_flagged"] = bills.filter(pl.col("off_cents") != 0).height
    out["bills_found"] = bills.filter("bad_bill", pl.col("off_cents") != 0).height
    # 1.6, at the end of the run
    out["said"] = stock.vanished(shop)
    sent = load(run, store, ("brand_deals",))
    out["said_noted"] = stock.vanished(shop | sent)
    held = stock.usually_held(shop)
    lost = hidden["losses"]["units"].sum() if "losses" in hidden else 0
    out["lost"] = 100 * lost / held if held else None
    # 2.2
    wait = suppliers.further_wait(seen(shop, last), 7)
    out["wait_middle"], out["wait_most"] = wait or (None, None)
    # 4.3 and 2.7: what the first year says about the second
    if (last - first).days >= 727:
        half = first + timedelta(363)
        known = seen(shop, half)
        ahead = between(asked, half, 0, 364).join(
            shop["catalog"].select("variant_id", "size").unique(), on="variant_id"
        )
        kinds = buying.size_shares(known, half)
        ahead = ahead.with_columns(
            kind=pl.col("size").str.extract(r"^([a-z]+)", 1).fill_null("-")
        ).with_columns(n=pl.len().over("kind"))
        misses = []
        for (kind,), part in ahead.filter(pl.col("n") >= 200).group_by("kind"):
            own = kinds.filter(pl.col("kind") == kind).select("size", a="share")
            then = part.group_by("size").agg(b=pl.len() / part.height)
            misses.append(spread(own, then))
        out["size_miss"] = median(misses) if misses else None
    return out


def one_shop(job: tuple[str, str]) -> tuple[list[Row], Row]:
    name, store = job
    run = ROOT / name
    shop = load(run, store, TABLES)
    days = shop["store_days"]["day"]
    first, last = days.min(), days.max()
    asked = answers.wishes(run, store, shop["catalog"])
    rows = [
        {"run": name, "store": store}
        | evening_rows(run, store, shop, asked, first + timedelta(n), n, last)
        for n in EVENINGS
        if first + timedelta(n) < last
    ]
    return rows, {"run": name, "store": store} | whole_shop(run, store, shop, asked, first)


def main(names: list[str]) -> None:
    jobs = []
    for name in names:
        ids = pl.read_parquet(ROOT / name / "observed/synthetic_observed_stores.parquet")
        jobs += [(name, s) for s in ids["store_id"].unique().sort()]
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as pool:
        done = list(pool.map(one_shop, jobs))
    e = pl.DataFrame([r for rows, _ in done for r in rows], infer_schema_length=None)
    w = pl.DataFrame([row for _, row in done], infer_schema_length=None)

    def part(frame: pl.DataFrame, a: str, b: str) -> float:
        both = frame.filter(pl.col(a).is_not_null(), pl.col(b).is_not_null())
        return 100 * both[a].sum() / both[b].sum()

    def middle(frame: pl.DataFrame, a: str) -> float:
        """The middle shop, each by the mean of its evenings."""
        return frame.group_by("run", "store").agg(pl.col(a).mean())[a].median()

    weeks = e.filter(pl.col("weeks").is_not_null(), pl.col("runs_low").is_not_null())
    weeks = weeks.with_columns(few=-pl.col("weeks"))
    lines: list[tuple[str, Callable[[], float | None]]] = [
        ("1.5 typing mistakes that were asked about, of 100", lambda: part(w, "ask_right", "typed_wrong")),
        ("1.5 of 100 questions, right", lambda: part(w, "ask_right", "ask")),
        ("1.6 what counts say against what was lost, agreement over shops", lambda: agree(w, "said", "lost")),
        ("1.6 the same, if the shop notes what it sent back", lambda: agree(w, "said_noted", "lost")),
        ("1.7 wrong dollars in 20 counts, of 100", lambda: part(e, "wrong_caught", "wrong_cents")),
        ("1.7 the best possible 20", lambda: part(e, "wrong_best", "wrong_cents")),
        ("2.2 a week over: middle further wait, middle shop", lambda: w["wait_middle"].median()),
        ("2.2 a week over: 9 in 10 within, middle shop", lambda: w["wait_most"].median()),
        ("2.6 wrong bills found, of 100", lambda: part(w, "bills_found", "bad_bills")),
        ("2.6 of 100 bills flagged, wrong", lambda: part(w, "bills_found", "bills_flagged")),
        ("3.1 slow or not, by weeks of stock, in a shop", lambda: middle(e, "slow_score")),
        ("3.1 a list of 20 holds of the best list's dollars, of 100", lambda: part(e, "list_cents", "list_best")),
        ("3.2 pairs in stock that nobody asks for, of 100", lambda: part(e, "left", "in_stock")),
        ("3.2 pairs left, agreement with the rule, in a shop", lambda: middle(e, "left_agree")),
        ("3.2 dollars that the rule says, of 100 that are left", lambda: part(e, "rule_cents", "left_cents")),
        ("3.2 the same, with a year behind it", lambda: part(e, "old_rule", "old_left")),
        ("3.4 silent shoes that wake up, of 100", lambda: part(e, "woke", "quiet")),
        ("3.4 by last year's same season, in a shop", lambda: middle(e, "woke_score")),
        ("4.1 rule misses for each pair wanted, 4 weeks", lambda: part(e, "miss_28", "wanted_28") / 100),
        ("4.1 rule misses for each pair wanted, 13 weeks", lambda: part(e, "miss_91", "wanted_91") / 100),
        ("4.1 agreement in a shop, 4 weeks", lambda: middle(e, "rule_agree_28")),
        ("4.1 agreement in a shop, 13 weeks", lambda: middle(e, "rule_agree_91")),
        ("4.3 pairs at a wrong size, of 100, middle shop", lambda: w["size_miss"].median()),
        ("5.2 payments of 30 days whose bill was there, of 100", lambda: part(e, "paid_known", "paid")),
        ("5.3 bank in 30 days by adding up, miss of takings", lambda: e["plan_miss"].median()),
        ("5.3 bank in 30 days as today, miss of takings", lambda: e["today_miss"].median()),
        ("5.4 running low in 60 days, by weeks in the bank", lambda: score(weeks, "few", "runs_low")),
        ("5.4 the same, of those not there yet", lambda: score(weeks.filter(~pl.col("low_now")), "few", "runs_low")),
    ]  # fmt: skip
    print(f"{w.height} shops, {e.height} evenings")
    for name, of in lines:
        x = of()
        print(f"| {name} | {'none' if x is None else format(x, '.2f')} |")


if __name__ == "__main__":
    main(sys.argv[1:])
