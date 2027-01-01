# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Suppliers: how often a box is late or short, and whether a brand's past says so beforehand."""

import polars as pl
from common import KEY, auc, auc_within, first_day, hidden, show, signals, table

S = [*KEY, "supplier_id"]
days = first_day()
orders = (
    table("purchase_orders")
    .select(*S, "order_id", "variant_id", "units", "unit_cost_cents", "promised_day", placed="day")
    .collect()
)
plans = hidden("delivery_plans").collect()
plan = plans.group_by(*KEY, "order_id").agg(
    left_brand=pl.col("arrives_day").filter(pl.col("units_to_receive") > 0).max(),
    first_part=pl.col("arrives_day").filter(pl.col("units_to_receive") > 0).min(),
    never=pl.col("units_to_cancel").sum(),
    parts=(pl.col("units_to_receive") > 0).sum(),
    known=pl.col("arrives_day").max(),
)
booked = (
    table("receipts")
    .filter(pl.col("received_units") > 0)
    .group_by(*KEY, "order_id")
    .agg(booked=pl.col("day").max())
    .collect()
)
by_owner = hidden("owner_cancellations")
line = (
    orders.join(plan, on=[*KEY, "order_id"], how="left")
    .join(booked, on=[*KEY, "order_id"], how="left")
    .join(days, on=KEY)
)
line = line.with_columns(
    late=(pl.col("first_part") - pl.col("promised_day")).dt.total_days(),
    seen_late=(pl.col("booked") - pl.col("promised_day")).dt.total_days(),
    lead=(pl.col("promised_day") - pl.col("placed")).dt.total_days(),
)
show(
    "Order lines",
    line.select(
        lines=pl.len(),
        units=pl.col("units").sum(),
        suppliers=pl.struct(S).n_unique(),
        nothing_came=(pl.col("left_brand").is_null()).mean() * 100,
        some_never=(pl.col("never") > 0).mean() * 100,
        units_never=pl.col("never").sum() / pl.col("units").sum() * 100,
        two_parts=(pl.col("parts") > 1).mean() * 100,
        lead_middle=pl.col("lead").median(),
        lead_90=pl.col("lead").quantile(0.9),
    ),
)
if by_owner is not None:
    print("orders that the owner cancelled:", by_owner.collect().height)

# A box is what was ordered from one brand on one evening for one day.
B = [*S, "placed", "promised_day"]
L = line.filter(pl.col("first_part").is_not_null())
show(
    "Lines and units that came after the promised day (first part of a split one)",
    L.select(
        lines=(pl.col("late") > 0).mean() * 100,
        units=pl.col("units").filter(pl.col("late") > 0).sum() / pl.col("units").sum() * 100,
        lines_over_two_weeks=(pl.col("late") > 14).mean() * 100,
    ),
)
box = line.group_by(B).agg(
    lines=pl.len(),
    late=pl.col("late").median(),
    late_any=pl.col("late").max(),
    seen_late=pl.col("seen_late").max(),
    short=(pl.col("never") > 0).any(),
    came=pl.col("left_brand").is_not_null().any(),
    arrived=pl.col("left_brand").max(),
    known=pl.col("known").max(),
    split=(pl.col("parts") > 1).any(),
    start=pl.col("start").first(),
    end=pl.col("end").first(),
    lead=pl.col("lead").first(),
    cost=(pl.col("units") * pl.col("unit_cost_cents")).sum(),
)
all_boxes = box
box = box.filter(pl.col("promised_day") < pl.col("end") - pl.duration(days=45))
# Most brands bring nothing on a weekend and promise it all the same: two days are not late.
ok = box.filter("came").with_columns(
    is_late=pl.col("late") > 2, is_very=pl.col("late") > 14, is_early=pl.col("late") < 0
)
show(
    "Boxes that should have come",
    ok.select(
        boxes=pl.len(),
        of_all=pl.len() / box.height * 100,
        one_day_late=(pl.col("late") > 0).mean() * 100,
        late=pl.col("is_late").mean() * 100,
        over_two_weeks=pl.col("is_very").mean() * 100,
        early=pl.col("is_early").mean() * 100,
        short=pl.col("short").mean() * 100,
        split=pl.col("split").mean() * 100,
        booked_late=(pl.col("seen_late") > 0).mean() * 100,
    ),
)
print(
    "Of boxes the shop booked in late, how many the brand delivered on time (they stood in the back):",
    f"{100 * ok.filter(pl.col('seen_late') > 0).select((pl.col('late') <= 0).mean()).item():.0f} of 100",
)
per = ok.group_by(S).len()
show(
    "Boxes of one brand in one shop, two years",
    per.select(
        pairs=pl.len(),
        q1=pl.col("len").quantile(0.25),
        middle=pl.col("len").median(),
        q3=pl.col("len").quantile(0.75),
        under_10=(pl.col("len") < 10).mean() * 100,
    ),
)
show(
    "Brands that one shop buys from",
    per.group_by(KEY)
    .len()
    .select(least=pl.col("len").min(), middle=pl.col("len").median(), most=pl.col("len").max()),
)

# ---- does the past say it? Only boxes whose fate the shop knew on the evening of the order.
ok = ok.with_row_index("i")
known = ok.select(
    *S,
    b_known=pl.max_horizontal("arrived", "promised_day"),
    b_late="is_late",
    b_very="is_very",
    b_short="short",
    b_days=pl.col("late").clip(0),
    b_promised="promised_day",
)
past = (
    ok.select("i", *S, "placed")
    .join(known, on=S)
    .filter(pl.col("b_known") < pl.col("placed"))
    .sort("i", "b_known")
    .group_by("i")
    .agg(
        seen=pl.len(),
        past_late=pl.col("b_late").mean(),
        past_very=pl.col("b_very").mean(),
        past_short=pl.col("b_short").mean(),
        past_days=pl.col("b_days").mean(),
        last_five=pl.col("b_late").tail(5).mean(),
    )
)
shop = (
    ok.select("i", *KEY, "placed")
    .join(known, on=KEY)
    .filter(pl.col("b_known") < pl.col("placed"))
    .group_by("i")
    .agg(shop_late=pl.col("b_late").mean())
)
ok = ok.join(past, on="i", how="left").join(shop, on="i", how="left")
# The same with a pull towards the shop's own average, as ten boxes would pull: written down before looking.
ok = ok.with_columns(
    pulled=(
        pl.col("past_late").fill_null(0) * pl.col("seen").fill_null(0) + 10 * pl.col("shop_late")
    )
    / (pl.col("seen").fill_null(0) + 10)
)
five = ok.filter(pl.col("seen") >= 5)
signals(
    "Will this box be late, brands with five boxes or more behind them",
    five,
    "is_late",
    ["past_late", "last_five", "pulled", "past_days", "lead", "lines", "cost"],
)
signals(
    "Will it be over two weeks late",
    five,
    "is_very",
    ["past_very", "past_late", "past_days", "lead", "lines"],
)
signals(
    "Will any line not come (refused, called off or sent short; more.py takes them apart)",
    five,
    "short",
    ["past_short", "past_late", "lines", "lead"],
)
show(
    "Late, by what share was late before (five boxes or more)",
    five.with_columns(before=pl.col("past_late").cut([0.05, 0.15, 0.25, 0.4]))
    .group_by("before")
    .agg(boxes=pl.len(), late=pl.col("is_late").mean() * 100, brands=pl.struct(S).n_unique())
    .sort("before"),
)

# ---- two halves of one brand's boxes
ok = ok.with_columns(half=(pl.col("promised_day") - pl.col("start")).dt.total_days() < 365)
for who, name in ((S, "in one shop"), (["run_id", "supplier_id"], "over all shops of a run")):
    for what in ("is_late", "short"):
        h = (
            ok.group_by(*who, "half")
            .agg(n=pl.len(), s=pl.col(what).mean())
            .filter(pl.col("n") >= 8)
        )
        a = h.filter("half").join(h.filter(~pl.col("half")), on=who, suffix="_2")
        print(
            f"{what}, first year against second, brands with 8 boxes in each, {name}: rho {a.select(pl.corr('s', 's_2', method='spearman')).item()} over {a.height}; drift of the mean {a['s_2'].mean() - a['s'].mean():+.3f}"
            if a.height > 3
            else f"{what} {name}: too few ({a.height})"
        )

b = ok.group_by(S).agg(n=pl.len(), x=pl.col("is_late").mean()).filter(pl.col("n") >= 20)
show(
    "Late boxes of 100, by brand with 20 boxes or more",
    b.select(
        brands=pl.len(),
        least=pl.col("x").min() * 100,
        q1=pl.col("x").quantile(0.25) * 100,
        middle=pl.col("x").median() * 100,
        q3=pl.col("x").quantile(0.75) * 100,
        most=pl.col("x").max() * 100,
    ),
)

# ---- bad fortnights: is another box of the brand late at the same time
ok = ok.with_columns(f=pl.col("promised_day").dt.epoch("d") // 14)
g = ok.join(ok.select(*S, "f", "i", "is_late", "promised_day"), on=[*S, "f"], suffix="_o").filter(
    pl.col("promised_day") != pl.col("promised_day_o")
)
b = ok.group_by(S).agg(base=pl.col("is_late").mean())
g = g.join(b, on=S)
show(
    "Two boxes of one brand due in the same fortnight, not on the same day",
    g.group_by(other_late="is_late_o").agg(
        pairs=pl.len(),
        late=pl.col("is_late").mean() * 100,
        this_brand_usually=pl.col("base").mean() * 100,
    ),
)

# The same as a shop sees it: two days before a box is due, is another box of this brand overdue by three days or more?
see = (
    ok.select("i", *S, look=pl.col("promised_day") - pl.duration(days=2))
    .join(ok.select(*S, j="i", p="promised_day", a="arrived"), on=S)
    .filter(
        pl.col("j") != pl.col("i"),
        pl.col("p") <= pl.col("look") - pl.duration(days=3),
        pl.col("p") >= pl.col("look") - pl.duration(days=45),
        pl.col("a") > pl.col("look"),
    )
    .group_by("i")
    .agg(overdue_now=pl.len())
)
ok = ok.join(see, on="i", how="left").with_columns(pl.col("overdue_now").fill_null(0))
signals(
    "Two days before it is due: will this box be late",
    ok.filter(
        pl.col("seen") >= 5, pl.col("arrived") > pl.col("promised_day") - pl.duration(days=2)
    ),
    "is_late",
    ["overdue_now", "past_late"],
)
show(
    "By whether another box of the brand is overdue",
    ok.filter(pl.col("arrived") > pl.col("promised_day") - pl.duration(days=2))
    .group_by(another_is_overdue=pl.col("overdue_now") > 0)
    .agg(boxes=pl.len(), late=pl.col("is_late").mean() * 100),
)

# ---- already overdue: how much longer
for n in (0, 7, 14, 28):
    o = ok.filter(pl.col("late") > n)
    print(
        f"Over by {n} days and not there: {o.height} boxes; middle further wait {(o['late'] - n).median()}, 90 of 100 within {(o['late'] - n).quantile(0.9)}"
    )
late = ok.filter("is_late", pl.col("seen") >= 5)
if late.height > 20:
    print(
        "How late, among late boxes: agreement with the brand's past average days late",
        late.select(pl.corr("late", "past_days", method="spearman")).item(),
        "over",
        late.height,
    )

# ---- refused: none at the brand
ans = table("supplier_answers")
if ans is not None:
    a = ans.collect().join(
        orders.select(*KEY, "order_id", "supplier_id", "placed"), on=[*KEY, "order_id"], how="left"
    )
    show(
        "Orders the brand refused",
        a.select(
            rows=pl.len(),
            shops=pl.struct(KEY).n_unique(),
            of_lines=pl.len() / orders.height * 100,
            never_again=pl.col("more_from_day").is_null().mean() * 100,
            days_until_more=(pl.col("more_from_day") - pl.col("day")).dt.total_days().median(),
        ),
    )
    ref = a.select(*KEY, "order_id", refused=pl.lit(True))
    x = (
        orders.join(ref, on=[*KEY, "order_id"], how="left")
        .with_columns(pl.col("refused").fill_null(False))
        .with_row_index("j")
    )
    prior = (
        x.select("j", *S, "placed")
        .join(a.select(*S, seen_on="day"), on=S)
        .filter(
            pl.col("seen_on") < pl.col("placed"),
            pl.col("seen_on") >= pl.col("placed") - pl.duration(days=180),
        )
        .group_by("j")
        .agg(before=pl.len())
    )
    tot = x.select("j", *S, "placed").unique(["placed", *S])
    ord_before = (
        tot.join(x.select(*S, p="placed"), on=S)
        .filter(
            pl.col("p") < pl.col("placed"), pl.col("p") >= pl.col("placed") - pl.duration(days=180)
        )
        .group_by(*S, "placed")
        .agg(n=pl.len())
    )
    x = (
        x.join(prior, on="j", how="left")
        .join(ord_before, on=[*S, "placed"], how="left")
        .with_columns(share=pl.col("before").fill_null(0) / pl.col("n"))
    )
    same = (
        x.select("j", *KEY, "variant_id", "placed")
        .join(a.select(*KEY, "variant_id", seen_on="day"), on=[*KEY, "variant_id"])
        .filter(
            pl.col("seen_on") < pl.col("placed"),
            pl.col("seen_on") >= pl.col("placed") - pl.duration(days=60),
        )
        .group_by("j")
        .agg(same=pl.len())
    )
    x = x.join(same, on="j", how="left").with_columns(
        pl.col("same").fill_null(0), month=pl.col("placed").dt.month()
    )
    signals("Will the brand refuse this line", x, "refused", ["share", "same", "units"])

# ---- bills
bill = (
    table("postings")
    .filter(pl.col("kind") == "invoice", pl.col("reference").str.contains("/receipt/"))
    .select(*KEY, "reference", bill="cents")
    .collect()
)
rec = (
    table("receipts")
    .collect()
    .join(orders, on=[*KEY, "order_id"])
    .join(
        hidden("receipt_errors")
        .select(*KEY, event_id="observed_event_id", true="true_units")
        .collect(),
        on=[*KEY, "event_id"],
        how="left",
    )
)
rec = rec.with_columns(
    reference=pl.col("supplier_id") + "/receipt/" + pl.col("delivery_id"),
    came=pl.coalesce("true", "received_units"),
).join(bill, on=[*KEY, "reference"])
rec = rec.with_columns(
    wrong=pl.col("bill") != pl.col("came") * pl.col("unit_cost_cents"),
    flag=pl.col("bill") != pl.col("received_units") * pl.col("unit_cost_cents"),
    over=pl.col("bill") - pl.col("came") * pl.col("unit_cost_cents"),
)
show(
    "Bills: wrong, against the plain comparison with order price and typed units",
    rec.group_by("flag").agg(
        bills=pl.len(),
        wrong=pl.col("wrong").sum(),
        too_high=(pl.col("over") > 0).sum(),
        dollars_over=pl.col("over").filter(pl.col("over") > 0).sum() / 100,
    ),
)
credit = (
    table("postings")
    .filter(pl.col("kind") == "credit")
    .select(*KEY, "reference", credit="cents")
    .collect()
    .group_by(*KEY, "reference")
    .agg(pl.col("credit").sum())
)
o = rec.filter(pl.col("over") > 0).join(credit, on=[*KEY, "reference"], how="left")
print(
    "Too high bills:",
    o.height,
    "credited:",
    o["credit"].is_not_null().sum(),
    "shops with one:",
    o.select(KEY).unique().height,
)

# ---- choice and shortcuts
cat = table("catalog").select(*KEY, "variant_id", "supplier_id", "style_id").collect()
print(
    "Shoes that two brands sell to one shop:",
    cat.group_by(*KEY, "variant_id")
    .agg(pl.col("supplier_id").n_unique())
    .filter(pl.col("supplier_id") > 1)
    .height,
)
many = per.group_by("run_id", "supplier_id").len()
print(
    "Brands that more than one shop of a run buys from:",
    f"{100 * (many['len'] > 1).mean():.0f} of 100; most shops for one brand {many['len'].max()}",
)
names = per.select("run_id", "supplier_id").unique().group_by("supplier_id").len()
print(
    "Brand names that stand in more than one run (another brand under the same name):",
    names.filter(pl.col("len") > 1).height,
    "of",
    names.height,
)
loo = (
    ok.select("i", "run_id", "store_id", "supplier_id")
    .join(
        ok.select("run_id", "supplier_id", o="store_id", l="is_late"), on=["run_id", "supplier_id"]
    )
    .filter(pl.col("store_id") != pl.col("o"))
    .group_by("i")
    .agg(elsewhere=pl.col("l").mean(), n=pl.len())
    .filter(pl.col("n") >= 8)
)
z = ok.join(loo, on="i")
if z.height:
    print(
        "What the same brand did at other shops says it this well (a shop cannot see it; a model with brand names would learn it): AUC",
        auc(z, "elsewhere", "is_late"),
        auc_within(z, "elsewhere", "is_late"),
        z.height,
    )
