# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Dead stock: what will still be there, and whether plain arithmetic says so already."""

import polars as pl
from common import KEY, cutoffs, hidden, middle, show, signals, table, wishes

I = [*KEY, "style_id", "color"]
cat = table("catalog").collect()
item = cat.group_by(I).agg(
    launch=pl.col("launch_day").min(),
    cost=pl.col("cost_cents").first(),
    price=pl.col("list_price_cents").first(),
    sizes=pl.len(),
    supplier=pl.col("supplier_id").first(),
)
opened = table("store_days").group_by(KEY).agg(open_day=pl.col("day").min()).collect()
names = cat.select(*I, "variant_id")
cuts = cutoffs((180, 300, 365, 450, 540))
closed = hidden("closings")
end = table("store_days").group_by(KEY).agg(last=pl.col("day").max()).collect()
held = (
    table("snapshots")
    .select(*KEY, "variant_id", "recorded_units", cut="day")
    .join(cuts.lazy().select(*KEY, "cut"), on=[*KEY, "cut"])
    .collect()
    .join(names, on=[*KEY, "variant_id"])
)
d = (
    held.group_by(*I, "cut")
    .agg(
        stock=pl.col("recorded_units").clip(0).sum(),
        sizes_left=(pl.col("recorded_units") > 0).sum(),
    )
    .filter(pl.col("stock") > 0)
    .join(item, on=I)
    .join(opened, on=KEY)
    .join(end, on=KEY)
)
sales = (
    table("sales")
    .select(*KEY, "variant_id", "day", "units")
    .collect()
    .join(names, on=[*KEY, "variant_id"])
    .select(*I, "day", "units")
)
ask = wishes().collect().join(names, on=[*KEY, "variant_id"]).select(*I, "day", units=pl.lit(1))


def window(events, a, b, name):
    """Units between cut + a and cut + b days."""
    global d
    e = (
        d.select(*I, "cut")
        .join(events, on=I)
        .filter(
            pl.col("day") > pl.col("cut") + pl.duration(days=a),
            pl.col("day") <= pl.col("cut") + pl.duration(days=b),
        )
        .group_by(*I, "cut")
        .agg(pl.col("units").sum().alias(name))
    )
    d = d.join(e, on=[*I, "cut"], how="left").with_columns(pl.col(name).fill_null(0))


for a, b, n in (
    (-28, 0, "s28"),
    (-91, 0, "s91"),
    (-364, 0, "s364"),
    (-364, -182, "last_year"),
    (-364, -273, "last_year_q"),
):
    window(sales, a, b, n)
window(sales, 0, 91, "next91")
window(sales, 0, 182, "next182")
window(ask, 0, 182, "asked182")
window(ask, 0, 91, "asked91")
last = (
    d.select(*I, "cut")
    .join(sales, on=I)
    .filter(pl.col("day") <= pl.col("cut"))
    .group_by(*I, "cut")
    .agg(last_sale=pl.col("day").max())
)
d = d.join(last, on=[*I, "cut"], how="left")
marks = table("price_changes").collect().join(names, on=[*KEY, "variant_id"])
tag = (
    d.select(*I, "cut")
    .join(marks.select(*I, "day", "discount_bps"), on=I)
    .filter(pl.col("day") <= pl.col("cut"))
    .sort("day")
    .group_by(*I, "cut")
    .agg(off=pl.col("discount_bps").last())
)
d = d.join(tag, on=[*I, "cut"], how="left").with_columns(pl.col("off").fill_null(0))
d = d.with_columns(
    age=(pl.col("cut") - pl.max_horizontal("launch", "open_day")).dt.total_days(),
    quiet=(
        pl.col("cut") - pl.coalesce("last_sale", pl.max_horizontal("launch", "open_day"))
    ).dt.total_days(),
    run_left=pl.col("sizes_left") / pl.col("sizes"),
)
d = d.with_columns(
    cover28=pl.col("stock") / (pl.col("s28") + 0.5),
    cover91=pl.col("stock") / (pl.col("s91") + 0.5),
    cover_best=pl.col("stock")
    / (pl.max_horizontal(pl.col("s91") * 2, "last_year", pl.col("s364") / 2) + 0.5),
    left_by_rule=(pl.col("stock") - pl.max_horizontal(pl.col("s91") * 2, "last_year")).clip(0),
)
d = d.filter(pl.col("last") >= pl.col("cut") + pl.duration(days=182)).with_columns(
    nothing=pl.col("next91") == 0,
    dead=pl.col("asked182") < pl.col("stock") / 2,
    left=(pl.col("stock") - pl.col("asked182")).clip(0),
    old=pl.col("age") >= 90,
)
d.write_parquet("data/ready_dead.parquet")
show(
    "Shoes (style and colour) in stock at a cut-off",
    d.select(
        cases=pl.len(),
        shops=pl.struct(KEY).n_unique(),
        nothing_sold_13w=pl.col("nothing").mean() * 100,
        more_than_half_unasked_26w=pl.col("dead").mean() * 100,
        pairs_unasked_26w=pl.col("left").sum() / pl.col("stock").sum() * 100,
        marked_down=(pl.col("off") > 0).mean() * 100,
    ),
)
show(
    "By shop, pairs that nobody asks for in 26 weeks, of 100",
    d.group_by(KEY)
    .agg(x=pl.col("left").sum() / pl.col("stock").sum() * 100)
    .select(
        least=pl.col("x").min(),
        q1=pl.col("x").quantile(0.25),
        middle=pl.col("x").median(),
        q3=pl.col("x").quantile(0.75),
        most=pl.col("x").max(),
    ),
)
S = ["quiet", "cover28", "cover91", "cover_best", "age", "run_left", "price", "off", "stock"]
o = d.filter("old")
signals("Sells nothing in 13 weeks (on sale for 90 days or more)", o, "nothing", S)
signals("Over half its pairs unasked for in 26 weeks", o, "dead", S)
signals(
    "The same for shoes on sale for less than 90 days",
    d.filter(~pl.col("old")),
    "dead",
    ["cover28", "cover91", "price", "stock"],
)
y = o.filter(pl.col("cut") >= pl.col("open_day") + pl.duration(days=364))
signals("With a whole year behind it", y, "dead", ["cover28", "cover91", "cover_best"])
rho = middle
print(
    "Pairs left over after 26 weeks: rank agreement with the rule, middle shop:",
    rho(y, "left_by_rule", "left"),
    "stock alone:",
    rho(y, "stock", "left"),
)
print(
    "In dollars of a shop: rule",
    y.select((pl.col("left_by_rule") * pl.col("cost")).sum() / 100).item(),
    "truth",
    y.select((pl.col("left") * pl.col("cost")).sum() / 100).item(),
)
top = y.with_columns(
    worth=pl.col("left_by_rule") * pl.col("cost"), lost=pl.col("left") * pl.col("cost")
)
pick = top.sort("worth", descending=True).group_by(*KEY, "cut").head(20)["lost"].sum()
best = top.sort("lost", descending=True).group_by(*KEY, "cut").head(20)["lost"].sum()
rand = (
    top.group_by(*KEY, "cut")
    .agg(pl.col("lost").mean() * pl.min_horizontal(pl.len(), 20))["lost"]
    .sum()
)
print(
    f"A list of 20 shoes: the rule's list holds {100 * pick / best:.0f} of 100 of what the best list holds; a random list {100 * rand / best:.0f}"
)
# What looks dead and sells again
q = o.with_columns(season=pl.col("cut").dt.quarter())
show(
    "Nothing sold for 13 weeks: what of it is asked for in the next 26",
    q.filter(pl.col("s91") == 0).select(
        cases=pl.len(),
        asked_at_all=(pl.col("asked182") > 0).mean() * 100,
        asked_for_half=(pl.col("asked182") >= pl.col("stock") / 2).mean() * 100,
        sold_that_season_last_year=(pl.col("last_year") > 0).mean() * 100,
    ),
)

# ---- why
drop = hidden("range_drops")
if drop is not None:
    dr = d.join(drop.select(*I, dropped="day").collect().unique(I), on=I, how="left").with_columns(
        was_dropped=(pl.col("dropped") <= pl.col("cut")).fill_null(False)
    )
    show(
        "Dropped by the owner already",
        dr.group_by("was_dropped").agg(cases=pl.len(), dead=pl.col("dead").mean() * 100),
    )
b = d.with_columns(
    broken=pl.col("run_left").cut([0.34, 0.67, 0.99]), pace=pl.col("s91") / pl.col("sizes")
)
show(
    "Broken size runs: of shoes that sold the last 13 weeks, sales per size left in the next 13",
    b.filter(pl.col("s91") >= 3)
    .group_by("broken")
    .agg(
        cases=pl.len(),
        before_per_size=pl.col("s91").sum() / pl.col("sizes").sum(),
        after_per_size_left=pl.col("next91").sum() / pl.col("sizes_left").sum(),
        asked_after_per_size=pl.col("asked91").sum() / pl.col("sizes").sum(),
    )
    .sort("broken"),
)

# ---- cuts
m = marks.join(opened, on=KEY).with_columns(
    since=(pl.col("day") - pl.col("open_day")).dt.total_days()
)
ev = (
    m.group_by(*I, "day")
    .agg(off=pl.col("discount_bps").max(), since=pl.col("since").first())
    .sort(*I, "day")
    .with_columns(was=pl.col("off").shift(1).over(I).fill_null(0))
)
cut = ev.filter(pl.col("off") > pl.col("was"))
show(
    "Cuts on a shoe",
    cut.select(
        cuts=pl.len(),
        shops=pl.struct(KEY).n_unique(),
        shoes=pl.struct(I).n_unique(),
        first_week=(pl.col("since") <= 7).mean() * 100,
        second_or_later=(pl.col("was") > 0).mean() * 100,
    ),
)
show(
    "Depth, percent off", cut.group_by((pl.col("off") // 1000 * 10).alias("off")).len().sort("off")
)
show(
    "Different depths that one shop ever uses",
    cut.group_by(KEY)
    .agg(n=pl.col("off").n_unique(), cuts=pl.len())
    .select(
        least=pl.col("n").min(),
        middle=pl.col("n").median(),
        most=pl.col("n").max(),
        cuts_least=pl.col("cuts").min(),
        cuts_middle=pl.col("cuts").median(),
    ),
)
f = cut.filter(pl.col("was") == 0, pl.col("since") >= 35).select(*I, "day", "off")
w = (
    f.join(sales.rename({"day": "sd"}), on=I, how="left")
    .with_columns(k=(pl.col("sd") - pl.col("day")).dt.total_days())
    .group_by(*I, "day", "off")
    .agg(
        before=pl.col("units").filter(pl.col("k").is_between(-28, -1)).sum(),
        after=pl.col("units").filter(pl.col("k").is_between(0, 27)).sum(),
    )
)
show(
    "First cuts: pairs sold four weeks before and after (not the effect of the cut: the owner picks what sells slowly)",
    w.with_columns(deep=pl.col("off").cut([1500, 2500, 3500, 5000]))
    .group_by("deep")
    .agg(shoes=pl.len(), before=pl.col("before").mean(), after=pl.col("after").mean())
    .sort("deep"),
)
print(
    "Does the depth follow from what the shop saw? within one shop, rank agreement of depth with sales before:",
    rho(w, "off", "before"),
)
cl = hidden("clearances")
if cl is not None:
    c = cl.collect()
    print("Bulk clearances:", c.height, "rows, shops", c.select(KEY).unique().height, c.columns)
    money = table("postings").filter(pl.col("kind") == "clearing").collect()
    print("money in, lines", money.height)
