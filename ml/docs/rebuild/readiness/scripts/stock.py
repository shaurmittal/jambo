# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Inventory: how often the record is wrong, why, and what a shop can see of it."""

import polars as pl
from common import KEY, V, auc, cutoffs, hidden, show, signals, table

snap = table("snapshots").select(*V, "day", "recorded_units")
bal = hidden("balances").select(*V, "day", "physical_units")
both = snap.join(bal, on=[*V, "day"], how="inner").with_columns(
    gap=pl.col("recorded_units") - pl.col("physical_units")
)
shops = table("store_days").select(KEY).unique().collect().height

# Boxes that stand in the back. Booked in at the door they are on the record and not on the shelf.
# "first came" is the first change that anyone could have made wrong, so each gap has an age.
wait = (
    hidden("waiting_boxes")
    .filter(pl.col("booked_at_the_door"))
    .select(*V, "units", a=pl.col("at").dt.date(), b=pl.col("on_shelf_at").dt.date())
    .collect()
)

month = both.filter(pl.col("day").dt.day() == 15).collect()
show(
    "Wrong records on the 15th of each month",
    month.group_by(quarter=pl.col("day").dt.truncate("1q"))
    .agg(
        sizes=pl.len(),
        wrong=(pl.col("gap") != 0).mean() * 100,
        too_many=(pl.col("gap") > 0).mean() * 100,
        empty_but_says_some=(
            (pl.col("recorded_units") > 0) & (pl.col("physical_units") <= 0)
        ).mean()
        * 100,
        below_zero=(pl.col("recorded_units") < 0).mean() * 100,
    )
    .sort("quarter"),
)
of_shop = month.group_by(KEY).agg(wrong=(pl.col("gap") != 0).mean() * 100, sizes=pl.len())
show(
    "The same by shop (spread over shops)",
    of_shop.select(
        shops=pl.len(),
        least=pl.col("wrong").min(),
        q1=pl.col("wrong").quantile(0.25),
        middle=pl.col("wrong").median(),
        q3=pl.col("wrong").quantile(0.75),
        most=pl.col("wrong").max(),
    ),
)
show(
    "Size of a wrong record, units",
    month.filter(pl.col("gap") != 0).group_by("gap").len().sort("len", descending=True).head(10),
)


# ---- what makes a record wrong
def count(name, by=None):
    t = hidden(name)
    if t is None:
        return
    d = t.collect()
    per = d.group_by(KEY).len()
    extra = (
        ""
        if by is None
        else " "
        + str({r[0]: r[1] for r in d.group_by(by).len().sort("len", descending=True).rows()})
    )
    print(
        f"{name}: {d.height} rows, {per.height} of {shops} shops have one, middle of those {per['len'].median()}, most {per['len'].max()}{extra}"
    )


print("\n## Events that make a record wrong, two years")
count("losses", "cause")
count("receipt_errors")
count("wrong_boxes")
count("wrong_rings")
count("late_entries", "cause")
count("walked_out", "why")
adj = (
    table("adjustments")
    .collect()
    .join(
        hidden("adjustment_causes")
        .select(*KEY, event_id="observed_event_id", cause="cause")
        .collect(),
        on=[*KEY, "event_id"],
        how="left",
    )
)
show(
    "Adjustments",
    adj.group_by("cause").agg(
        rows=pl.len(),
        moved=(pl.col("delta_units") != 0).sum(),
        up=(pl.col("delta_units") > 0).sum(),
        down=(pl.col("delta_units") < 0).sum(),
    ),
)

# ---- can a shop see which record is wrong tonight?
cuts = cutoffs()
night = both.join(cuts.lazy().select(*KEY, day="cut"), on=[*KEY, "day"]).collect()
sales = table("sales").select(*V, "day", "units").collect()
counted = adj.filter(pl.col("cause") == "recount").select(*V, "day", "delta_units")
came = (
    table("receipts")
    .filter(pl.col("received_units") > 0)
    .select(*V, "day", "received_units")
    .collect()
)
ends = night.select(*V, cut="day")


def since(events, name):
    return (
        ends.join(events.select(*V, "day"), on=V)
        .filter(pl.col("day") <= pl.col("cut"))
        .group_by(*V, "cut")
        .agg(pl.col("day").max().alias(name))
    )


def sold(days, name):
    return (
        ends.join(sales, on=V)
        .filter(
            pl.col("day") <= pl.col("cut"), pl.col("day") > pl.col("cut") - pl.duration(days=days)
        )
        .group_by(*V, "cut")
        .agg(pl.col("units").sum().alias(name))
    )


start = table("catalog").select(*V, "launch_day", "style_id", "color", "size_index").collect()
opened = table("store_days").group_by(KEY).agg(open_day=pl.col("day").min()).collect()
back = (
    night.select(*V, cut="day")
    .join(wait, on=V)
    .filter(pl.col("a") <= pl.col("cut"), pl.col("b") > pl.col("cut"))
    .group_by(*V, "cut")
    .agg(in_back=pl.col("units").sum())
)
d = (
    night.rename({"day": "cut"})
    .join(back, on=[*V, "cut"], how="left")
    .with_columns(pl.col("in_back").fill_null(0))
)
print(
    "\n## Wrong records that are only a box not unpacked yet:",
    d.filter(pl.col("gap") != 0, pl.col("gap") == pl.col("in_back")).height,
    "of",
    d.filter(pl.col("gap") != 0).height,
)
# Such a pair is in the building. From here on a record is wrong when it does not fit the building.
d = d.with_columns(
    gap=pl.col("gap") - pl.col("in_back"),
    physical_units=pl.col("physical_units") + pl.col("in_back"),
)
d = d.join(start, on=V).join(opened, on=KEY)
for e, n in ((sales, "last_sale"), (counted, "last_count"), (came, "last_box")):
    d = d.join(since(e, n), on=[*V, "cut"], how="left")
for days, n in ((28, "sold_28"), (180, "sold_180")):
    d = d.join(sold(days, n), on=[*V, "cut"], how="left").with_columns(pl.col(n).fill_null(0))
begins = pl.max_horizontal("launch_day", "open_day")
d = d.with_columns(
    wrong=pl.col("gap") != 0,
    phantom=(pl.col("recorded_units") > 0) & (pl.col("physical_units") <= 0),
    quiet=(pl.col("cut") - pl.coalesce("last_sale", begins)).dt.total_days(),
    uncounted=(pl.col("cut") - pl.coalesce("last_count", begins)).dt.total_days(),
    box_since_count=(pl.col("last_box") >= pl.coalesce("last_count", begins))
    .fill_null(False)
    .cast(pl.Int64),
)
# The sales one would have expected since the last one, at the pace of the half year before.
d = d.with_columns(missed_sales=pl.col("quiet") * pl.col("sold_180") / 180)
moves = pl.concat([x.select(*V, "day") for x in (sales, came)])
since_count = (
    ends.join(d.select(*V, "cut", "last_count"), on=[*V, "cut"])
    .join(moves, on=V)
    .filter(
        pl.col("day") <= pl.col("cut"),
        (pl.col("day") > pl.col("last_count")) | pl.col("last_count").is_null(),
    )
    .group_by(*V, "cut")
    .agg(moves_since=pl.len())
)
d = d.join(since_count, on=[*V, "cut"], how="left").with_columns(pl.col("moves_since").fill_null(0))
# What was found in this shop's own counts before: how many of its counts moved the record.
past = (
    ends.select(*KEY, "cut")
    .unique()
    .join(counted, on=KEY)
    .filter(pl.col("day") <= pl.col("cut"))
    .group_by(*KEY, "cut")
    .agg(shop_found=(pl.col("delta_units") != 0).mean())
)
d = d.join(past, on=[*KEY, "cut"], how="left")
signals(
    "Is this record wrong tonight",
    d,
    "wrong",
    [
        "uncounted",
        "moves_since",
        "box_since_count",
        "quiet",
        "missed_sales",
        "recorded_units",
        "sold_180",
        "shop_found",
    ],
)
on = d.filter(pl.col("recorded_units") > 0)
signals(
    "The record says some: is the shelf empty",
    on,
    "phantom",
    ["uncounted", "moves_since", "quiet", "missed_sales", "recorded_units", "shop_found"],
)
d.write_parquet("data/ready_stock.parquet")

print("\n## A list of 20 to count, each shop and cut-off: of 20, how many are wrong")
for n in ("missed_sales", "moves_since", "uncounted"):
    top = d.sort(n, descending=True).group_by(*KEY, "cut").head(20)
    print(f"by {n}: {20 * top['wrong'].mean():.1f}   phantoms {20 * top['phantom'].mean():.1f}")
print(f"at random: {20 * d['wrong'].mean():.1f}   phantoms {20 * d['phantom'].mean():.2f}")

# The bare list by money: units on record times cost, since more units can be wrong by more.
print("dollars wrong (at cost) caught by 20 counts, of 100 that are wrong:")
cost = table("catalog").select(*V, "cost_cents").collect()
w = d.join(cost, on=V).with_columns(
    off=pl.col("gap").abs() * pl.col("cost_cents"),
    worth=pl.col("recorded_units").clip(0) * pl.col("cost_cents"),
    mv=pl.col("moves_since") * pl.col("cost_cents"),
)
for n in ("worth", "mv", "uncounted"):
    print(
        f"  by {n}: {100 * w.sort(n, descending=True).group_by(*KEY, 'cut').head(20)['off'].sum() / w['off'].sum():.1f}",
        end="",
    )
best = w.sort("off", descending=True).group_by(*KEY, "cut").head(20)["off"].sum()
print(
    f"  best possible: {100 * best / w['off'].sum():.1f}  at random: {100 * (20 / w.group_by(*KEY, 'cut').len()['len'].mean()):.1f}"
)
fits = d.filter(pl.col("sold_180") >= 12, pl.col("recorded_units") > 0)
signals(
    "Only sizes that sell every other week or more: says some, is empty",
    fits,
    "phantom",
    ["missed_sales", "quiet", "uncounted", "recorded_units"],
)

# ---- neighbours: a swapped box or a wrong ring leaves one too many beside one too few
pairs = d.filter("wrong").select(*KEY, "cut", "style_id", "color", "size_index", "gap")
opposite = (
    pairs.join(pairs, on=[*KEY, "cut", "style_id"], suffix="_o")
    .filter(pl.col("gap") * pl.col("gap_o") < 0)
    .select(*KEY, "cut", "style_id", "color", "size_index")
    .unique()
    .height
)
print(
    f"\n## Wrong records with an opposite one in the same style: {100 * opposite / max(1, pairs.height):.0f} of 100"
)

# ---- what a count that moves the record finds, and what made it
ev = [
    hidden("losses").select(*V, day="day", why="cause", sign=pl.lit(-1)),
    hidden("receipt_errors").select(
        *V,
        day=pl.col("at").dt.date(),
        why=pl.lit("typed wrong"),
        sign=(pl.col("true_units") - pl.col("typed_units")).sign().cast(pl.Int32),
    ),
    hidden("wrong_rings").select(
        *KEY,
        variant_id="bought",
        day=pl.col("at").dt.date(),
        why=pl.lit("wrong ring"),
        sign=pl.lit(-1),
    ),
    hidden("wrong_rings").select(
        *KEY,
        variant_id="rung_up",
        day=pl.col("at").dt.date(),
        why=pl.lit("wrong ring"),
        sign=pl.lit(1),
    ),
    hidden("wrong_boxes").select(
        *KEY,
        variant_id="pair",
        day=pl.col("at").dt.date(),
        why=pl.lit("wrong box"),
        sign=pl.lit(-1),
    ),
    hidden("wrong_boxes").select(
        *KEY, variant_id="box", day=pl.col("at").dt.date(), why=pl.lit("wrong box"), sign=pl.lit(1)
    ),
]
ev = pl.concat(ev, how="vertical_relaxed").collect()
found = counted.filter(pl.col("delta_units") != 0).with_row_index("f")
prev = (
    found.join(counted.select(*V, before="day"), on=V, how="left")
    .filter(pl.col("before") < pl.col("day"))
    .group_by("f")
    .agg(pl.col("before").max())
)
found = found.join(prev, on="f", how="left")
hit = (
    found.join(ev.rename({"day": "then"}), on=V)
    .filter(
        pl.col("then") <= pl.col("day"),
        (pl.col("then") >= pl.col("before")) | pl.col("before").is_null(),
    )
    .group_by("f")
    .agg(whys=pl.col("why").unique().sort().str.join("+"), first=pl.col("then").min())
)
found = found.join(hit, on="f", how="left").with_columns(
    age=(pl.col("day") - pl.col("first")).dt.total_days(), sign=pl.col("delta_units").sign()
)
show(
    "Counts that moved the record: what had happened since the count before (none = before the run, or a late sale)",
    found.group_by(pl.col("whys").fill_null("none"))
    .agg(
        counts=pl.len(),
        down=(pl.col("sign") < 0).sum(),
        up=(pl.col("sign") > 0).sum(),
        days_until_found=pl.col("age").median(),
    )
    .sort("counts", descending=True)
    .head(14),
)
box = came.select(*V, box_day="day")
f2 = (
    found.join(box, on=V, how="left")
    .filter(pl.col("box_day").is_null() | (pl.col("box_day") <= pl.col("day")))
    .group_by("f", "whys", "delta_units", "before")
    .agg(boxes=(pl.col("box_day") > pl.coalesce("before", pl.date(2000, 1, 1))).sum())
)
one = f2.filter(pl.col("whys").is_in(["theft", "damage", "typed wrong", "wrong box", "wrong ring"]))
signals(
    "Cause of a gap found: was it a delivery typed wrong",
    one.with_columns(
        t=pl.col("whys") == "typed wrong",
        size=pl.col("delta_units").abs(),
        up=pl.col("delta_units").sign(),
        run_id=pl.lit("a"),
        store_id=pl.lit("a"),
    ),
    "t",
    ["boxes", "size", "up"],
)
loss = one.filter(pl.col("whys").is_in(["theft", "damage"]))
print(
    "Theft against damage: size of the gap, AUC",
    auc(
        loss.with_columns(t=pl.col("whys") == "theft", size=pl.col("delta_units").abs()),
        "size",
        "t",
    ),
)

# ---- deliveries typed wrong, on the morning itself
orders = (
    table("purchase_orders")
    .select(*KEY, "order_id", "units", "unit_cost_cents", "supplier_id")
    .collect()
)
r = table("receipts").collect().join(orders, on=[*KEY, "order_id"])
errs = (
    hidden("receipt_errors").select(*KEY, event_id="observed_event_id", true="true_units").collect()
)
r = r.join(errs, on=[*KEY, "event_id"], how="left").with_columns(bad=pl.col("true").is_not_null())
bill = (
    table("postings")
    .filter(pl.col("kind") == "invoice")
    .select(*KEY, "reference", bill="cents", billed_on="day")
    .collect()
)
r = r.with_columns(reference=pl.col("supplier_id") + "/receipt/" + pl.col("delivery_id")).join(
    bill, on=[*KEY, "reference"], how="left"
)
r = r.with_columns(
    ordered_left=pl.col("units") - pl.col("cancelled_units"),
    billed=pl.col("bill") / pl.col("unit_cost_cents"),
)
got = r.filter((pl.col("received_units") > 0) | pl.col("bad"))
got = got.with_columns(
    off_order=(pl.col("received_units") != pl.col("ordered_left")),
    off_bill=(pl.col("billed") - pl.col("received_units")).abs() > 1e-6,
    no_bill=pl.col("bill").is_null(),
)
show(
    "Delivery lines: typed wrong or not, against the order and the bill",
    got.group_by("off_order", "off_bill", "no_bill")
    .agg(lines=pl.len(), typed_wrong=pl.col("bad").sum(), of_100=pl.col("bad").mean() * 100)
    .sort("lines", descending=True),
)
show(
    "The true number, where it was typed wrong: who has it",
    got.filter("bad").select(
        lines=pl.len(),
        order_has_it=(pl.col("ordered_left") == pl.col("true")).mean() * 100,
        bill_has_it=((pl.col("billed") - pl.col("true")).abs() < 1e-6).mean() * 100,
        either=(
            (pl.col("ordered_left") == pl.col("true"))
            | ((pl.col("billed") - pl.col("true")).abs() < 1e-6)
        ).mean()
        * 100,
    ),
)

# ---- what vanishes in a shop: what its counts say against the truth
true_loss = hidden("losses").group_by(KEY).agg(lost=pl.col("units").sum()).collect()
said = counted.group_by(KEY).agg(
    down=-pl.col("delta_units").filter(pl.col("delta_units") < 0).sum(),
    net=-pl.col("delta_units").sum(),
    counts=pl.len(),
)
stock = month.group_by(KEY).agg(held=pl.col("physical_units").sum() / pl.col("day").n_unique())
sh = (
    said.join(stock, on=KEY)
    .join(true_loss, on=KEY, how="left")
    .with_columns(pl.col("lost").fill_null(0))
    .with_columns(
        rate=pl.col("lost") / pl.col("held"),
        down_rate=pl.col("down") / pl.col("held"),
        net_rate=pl.col("net") / pl.col("held"),
    )
)
show(
    "Shrink by shop: rank agreement of what the counts took off with what was really lost",
    sh.select(
        shops=pl.len(),
        no_loss=(pl.col("lost") == 0).sum(),
        lost_middle=pl.col("lost").median(),
        per_100_held=pl.col("rate").median() * 100,
        rho_down=pl.corr("rate", "down_rate", method="spearman"),
        rho_net=pl.corr("rate", "net_rate", method="spearman"),
    ),
)
h1 = (
    hidden("losses")
    .collect()
    .join(opened, on=KEY)
    .with_columns(half=(pl.col("day") - pl.col("open_day")).dt.total_days() < 365)
    .group_by(*KEY, "half")
    .agg(pl.col("units").sum())
)
p = h1.pivot("half", index=KEY, values="units").fill_null(0).join(stock, on=KEY)
if {"true", "false"} <= set(p.columns):
    print(
        "Same shop, first year against second, units lost per unit held: rho",
        p.select(
            pl.corr(
                pl.col("true") / pl.col("held"), pl.col("false") / pl.col("held"), method="spearman"
            )
        ).item(),
    )
