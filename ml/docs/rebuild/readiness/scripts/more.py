# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Follow-up questions that the first measurements raised."""

import polars as pl
from common import KEY, auc, auc_within, first_day, hidden, show, table

S = [*KEY, "supplier_id"]
V = [*KEY, "variant_id"]
days = first_day()

# 1. How many weeks of stock do these shops hold?
snap = (
    table("snapshots")
    .filter(pl.col("day").dt.day() == 1)
    .group_by(*KEY, "day")
    .agg(units=pl.col("recorded_units").clip(0).sum())
    .collect()
)
sold = table("sales").group_by(*KEY, "day").agg(n=pl.len()).collect()
w = (
    snap.rename({"day": "cut"})
    .join(sold, on=KEY)
    .filter(pl.col("day") > pl.col("cut") - pl.duration(days=182), pl.col("day") <= pl.col("cut"))
    .group_by(*KEY, "cut", "units")
    .agg(pl.col("n").sum())
    .join(days, on=KEY)
    .filter(pl.col("cut") >= pl.col("start") + pl.duration(days=182))
    .with_columns(weeks=pl.col("units") / (pl.col("n") / 26))
)
p = w.group_by(KEY).agg(pl.col("weeks").median())
show(
    "Weeks of stock by the sales of the half-year before, by shop",
    p.select(
        shops=pl.len(),
        least=pl.col("weeks").min(),
        q1=pl.col("weeks").quantile(0.25),
        middle=pl.col("weeks").median(),
        q3=pl.col("weeks").quantile(0.75),
        most=pl.col("weeks").max(),
        within_13_to_20=pl.col("weeks").is_between(13, 20).mean() * 100,
    ),
)

# 2. The most that any method could know of a late box: the brand's own share over the whole run, without this box.
o = table("purchase_orders").select(*S, "order_id", "promised_day", placed="day").collect()
a = (
    hidden("delivery_plans")
    .filter(pl.col("units_to_receive") > 0)
    .group_by(*KEY, "order_id")
    .agg(came=pl.col("arrives_day").min(), rest=pl.len())
    .collect()
)
c = (
    hidden("delivery_plans")
    .group_by(*KEY, "order_id")
    .agg(never=pl.col("units_to_cancel").sum())
    .collect()
)
# A line that the brand refused at once (it has none) or that the owner called off is not a short box.
told = table("supplier_answers").select(*KEY, "order_id", told=pl.lit(True)).collect().unique()
off = hidden("owner_cancellations").collect().select(*KEY, "order_id", off=pl.lit(True)).unique()
line = (
    o.join(c, on=[*KEY, "order_id"])
    .join(told, on=[*KEY, "order_id"], how="left")
    .join(off, on=[*KEY, "order_id"], how="left")
    .with_columns(
        refused=pl.col("told").fill_null(False), called_off=pl.col("off").fill_null(False)
    )
)
line = line.with_columns(gone=(pl.col("never") > 0) & ~pl.col("refused") & ~pl.col("called_off"))
print(
    f"Lines of 100: refused at once {100 * line['refused'].mean():.1f}, called off by the owner {100 * line['called_off'].mean():.1f}, sent short {100 * line['gone'].mean():.1f}"
)
b = (
    line.filter(~pl.col("refused"))
    .join(a, on=[*KEY, "order_id"], how="left")
    .group_by(*S, "placed", "promised_day")
    .agg(
        late=(pl.col("came") - pl.col("promised_day")).dt.total_days().median() > 2,
        short=pl.col("gone").any(),
        lines=pl.len(),
    )
    .filter(pl.col("late").is_not_null())
    .sort(*S, "placed", "promised_day")
    .with_row_index("i")
)
B = ["run_id", "supplier_id"]
print(
    f"Boxes {b.height}: late {100 * b['late'].mean():.1f}, short {100 * b['short'].mean():.1f} of 100"
)
# The brand's share is taken from its other boxes only: every second box tells about the ones between.
# It may look ahead, so it is the most a shop could know with time, and no forecast.
b = b.with_columns(h=pl.col("i") % 2)
for y in ("late", "short"):
    g = (
        b.group_by(*B, "h")
        .agg(n=pl.len(), knows=pl.col(y).mean())
        .filter(pl.col("n") >= 10)
        .with_columns(h=1 - pl.col("h").cast(pl.Int64))
    )
    f = b.with_columns(pl.col("h").cast(pl.Int64)).join(g, on=[*B, "h"])
    x, k = auc_within(f, "knows", y)
    print(
        f"Knows the brand's share from ten other boxes or more, {y}: AUC {auc(f, 'knows', y):.3f}, inside the middle shop {x:.3f} ({k} shops), boxes {f.height}; number of lines {auc(f, 'lines', y):.3f}"
    )

# 3. Where is the uncertainty of the bank balance? Put the truth in for one part at a time.
post = (
    table("postings")
    .collect()
    .with_columns(goods=pl.col("reference").str.contains("/receipt/", literal=True))
)
bank = table("cash").select(*KEY, "day", "cash_cents").collect()
cut = (
    days.join(pl.DataFrame({"n": list(range(180, 700, 30))}), how="cross")
    .with_columns(cut=pl.col("start") + pl.duration(days=pl.col("n")))
    .filter(pl.col("cut") + pl.duration(days=30) <= pl.col("end"))
    .join(bank.rename({"day": "cut", "cash_cents": "now"}), on=[*KEY, "cut"])
    .join(bank.select(*KEY, then="day", later="cash_cents"), on=KEY)
    .filter(pl.col("then") == pl.col("cut") + pl.duration(days=30))
)
kind = (
    pl.when(pl.col("kind") == "payment")
    .then(pl.when("goods").then(pl.lit("goods")).otherwise(pl.lit("fixed")))
    .when(pl.col("kind") == "owner")
    .then(pl.lit("owner"))
    .when(pl.col("kind") == "sale")
    .then(pl.lit("take"))
    .when(pl.col("kind") == "refund")
    .then(pl.lit("back"))
    .otherwise(pl.lit("other"))
)
m = (
    post.filter(~pl.col("kind").is_in(["invoice", "credit"]))
    .with_columns(k=kind)
    .group_by(*KEY, "day", "k")
    .agg(pl.col("cents").sum())
)
for a_, b_, s in ((0, 30, "t"), (-30, 0, "p")):
    e = (
        cut.select(*KEY, "cut")
        .join(m, on=KEY)
        .filter(
            pl.col("day") > pl.col("cut") + pl.duration(days=a_),
            pl.col("day") <= pl.col("cut") + pl.duration(days=b_),
        )
        .group_by(*KEY, "cut", "k")
        .agg(pl.col("cents").sum())
        .pivot("k", index=[*KEY, "cut"], values="cents")
    )
    cut = cut.join(
        e.rename({c: f"{c}_{s}" for c in e.columns if c not in (*KEY, "cut")}),
        on=[*KEY, "cut"],
        how="left",
    ).fill_null(0)
sign = {"take": 1, "other": 1, "goods": -1, "fixed": -1, "owner": -1, "back": -1}


def err(known):
    x = pl.col("now") + sum(
        sg * pl.col(f"{k}_{'t' if k in known else 'p'}") for k, sg in sign.items()
    )
    return cut.select(((x - pl.col("later")).abs() / pl.col("take_t").clip(1)).median()).item()


print(
    "Bank in 30 days, error as a part of takings:",
    {
        "as today": round(
            cut.select(
                ((pl.col("now") - pl.col("later")).abs() / pl.col("take_t").clip(1)).median()
            ).item(),
            3,
        ),
        "last month again": round(err(()), 3),
        **{f"true {k}": round(err((k,)), 3) for k in sign},
        "true takings and goods": round(err(("take", "goods")), 3),
        "all true": round(err(tuple(sign)), 3),
    },
)

# 4. How does the next month of takings hang on this one and on the calendar? Error of plain rules by shop, whole shop.
print(
    "shops with three months of no goods ordered:",
    table("purchase_orders")
    .group_by(KEY)
    .agg(n=pl.col("day").dt.truncate("1mo").n_unique())
    .collect()
    .join(days, on=KEY)
    .filter((pl.col("end") - pl.col("start")).dt.total_days() / 30 - pl.col("n") >= 3)
    .height,
)

# 5. Do swapped boxes and rings explain most wrong records? Shop's own rate by cause.
ev = (
    pl.concat(
        [
            hidden(n).group_by(KEY).agg(n=pl.len()).with_columns(cause=pl.lit(n))
            for n in ("losses", "receipt_errors", "wrong_boxes", "wrong_rings")
        ]
    )
    .collect()
    .pivot("cause", index=KEY, values="n")
    .fill_null(0)
)
t = ev.with_columns(all=pl.sum_horizontal("losses", "receipt_errors", "wrong_boxes", "wrong_rings"))
show(
    "Largest single cause of a shop's mistakes",
    t.with_columns(
        most=pl.when(
            pl.col("losses")
            == pl.max_horizontal("losses", "receipt_errors", "wrong_boxes", "wrong_rings")
        )
        .then(pl.lit("losses"))
        .when(
            pl.col("wrong_boxes")
            == pl.max_horizontal("losses", "receipt_errors", "wrong_boxes", "wrong_rings")
        )
        .then(pl.lit("boxes"))
        .when(
            pl.col("wrong_rings")
            == pl.max_horizontal("losses", "receipt_errors", "wrong_boxes", "wrong_rings")
        )
        .then(pl.lit("rings"))
        .otherwise(pl.lit("typed"))
    )
    .group_by("most")
    .len(),
)
