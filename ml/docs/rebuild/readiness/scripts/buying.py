# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Buying: what the past says about what will be wanted, and what stands between that and an order."""

import polars as pl
from common import KEY, cutoffs, first_day, hidden, middle, show, table, wishes

I = [*KEY, "style_id", "color"]
V = [*KEY, "variant_id"]
cat = (
    table("catalog")
    .select(
        *I,
        "variant_id",
        "size_index",
        "size",
        "supplier_id",
        "launch_day",
        "cost_cents",
        "list_price_cents",
    )
    .collect()
)
days = first_day()
want = wishes().collect().join(cat.select(*I, "variant_id", "size_index"), on=V)
sales = (
    table("sales")
    .select(*V, "day", "units")
    .collect()
    .join(cat.select(*I, "variant_id", "size_index"), on=V)
)
show(
    "Wishes and what came of them",
    want.select(
        wishes=pl.len(),
        got=(pl.col("got") == pl.col("variant_id")).fill_null(False).mean() * 100,
        something_else=(pl.col("got") != pl.col("variant_id")).fill_null(False).mean() * 100,
        nothing=pl.col("got").is_null().mean() * 100,
    ),
)

cuts = cutoffs((180, 300, 365, 450, 540))
base = (
    cuts.select(*KEY, "cut", "start", "end")
    .join(cat, on=KEY)
    .filter(
        pl.col("launch_day") <= pl.col("cut"), pl.col("end") >= pl.col("cut") + pl.duration(days=91)
    )
)


def add(f, keys, ev, a, b, name, of=None):
    e = (
        f.select(*keys, "cut")
        .unique()
        .join(ev, on=keys)
        .filter(
            pl.col("day") > pl.col("cut") + pl.duration(days=a),
            pl.col("day") <= pl.col("cut") + pl.duration(days=b),
        )
        .group_by(*keys, "cut")
        .agg((pl.len() if of is None else pl.col(of).sum()).cast(pl.Int64).alias(name))
    )
    return f.join(e, on=[*keys, "cut"], how="left").with_columns(pl.col(name).fill_null(0))


item = (
    base.select(*I, "cut", "start", "launch_day")
    .group_by(*I, "cut", "start")
    .agg(pl.col("launch_day").min())
)
for a, b, n in ((-28, 0, "s28"), (-91, 0, "s91"), (-364, -336, "ly28"), (-364, -273, "ly91")):
    item = add(item, I, sales, a, b, n)
for b, n in ((28, "w28"), (91, "w91")):
    item = add(item, I, want, 0, b, n)
    item = add(item, I, sales, 0, b, "n" + n)
old = item.filter(pl.col("launch_day") <= pl.col("cut") - pl.duration(days=91))
year = old.filter(pl.col("cut") >= pl.col("start") + pl.duration(days=364))
print(
    "\n## Wishes for a shoe in the weeks after a cut-off: rank agreement inside a shop, the middle shop (shops)"
)
for f, name in ((old, "all cut-offs"), (year, "a year or more of history")):
    for target in ("w28", "w91"):
        print(
            f"{name}, {target}:",
            {s: middle(f, s, target) for s in ("s28", "s91", "ly28", "ly91")},
            "cases",
            f.height,
        )
for f in (year,):
    for t, sigs in (
        (
            "w28",
            {
                "last 28 days": pl.col("s28"),
                "last year": pl.col("ly28"),
                "half and half": (pl.col("s28") + pl.col("ly28")) / 2,
                "nothing": pl.lit(0),
            },
        ),
        (
            "w91",
            {
                "last 91 days": pl.col("s91"),
                "last year": pl.col("ly91"),
                "half and half": (pl.col("s91") + pl.col("ly91")) / 2,
                "nothing": pl.lit(0),
            },
        ),
    ):
        print(
            f"error of plain rules, {t}, units off for each unit wanted:",
            {
                k: round(f.select((v - pl.col(t)).abs().sum() / pl.col(t).sum()).item(), 2)
                for k, v in sigs.items()
            },
            "| bias:",
            {
                k: round(f.select((v - pl.col(t)).sum() / pl.col(t).sum()).item(), 2)
                for k, v in sigs.items()
            },
        )
# The least any rule can be off when it knows the true average and only chance is left (a count with that mean).
t = year.filter(pl.col("w28") > 0)
print(
    "wishes for one shoe in 28 days: middle",
    year["w28"].median(),
    "mean",
    year["w28"].mean(),
    "none at all",
    f"{100 * (year['w28'] == 0).mean():.0f} of 100",
)
var = base.select(*V, "cut", *["style_id", "color"])
var = add(var, V, want, 0, 28, "w28")
print(
    "wishes for one size in 28 days: none at all",
    f"{100 * (var['w28'] == 0).mean():.0f} of 100, one {100 * (var['w28'] == 1).mean():.0f}, more {100 * (var['w28'] > 1).mean():.0f}",
)

# ---- sales are not demand
snap = (
    table("snapshots")
    .select(*V, "day", "recorded_units")
    .join(cuts.lazy().select(*KEY, "cut"), on=KEY)
    .filter(pl.col("day") > pl.col("cut") - pl.duration(days=28), pl.col("day") <= pl.col("cut"))
    .group_by(*V, "cut")
    .agg(in_stock=(pl.col("recorded_units") > 0).mean())
    .collect()
)
v = base.select(*V, "cut", "style_id", "color").join(snap, on=[*V, "cut"], how="left")
v = add(add(v, V, want, -28, 0, "wished"), V, sales, -28, 0, "sold")
show(
    "The last 28 days of a size, by how long the record had it",
    v.with_columns(had=pl.col("in_stock").cut([0.01, 0.5, 0.99]))
    .group_by("had")
    .agg(
        sizes=pl.len(),
        wished=pl.col("wished").sum(),
        sold=pl.col("sold").sum(),
        sold_for_100_wished=pl.col("sold").sum() / pl.col("wished").sum() * 100,
    )
    .sort("had"),
)
notes = table("request_notes")
if notes is not None:
    n = notes.collect()
    k = n.select(KEY).unique()
    missed = want.filter(pl.col("got").is_null() | (pl.col("got") != pl.col("variant_id"))).join(
        k, on=KEY
    )
    print(
        f"Shops with a notebook: {k.height} of {days.height}; lines {n.height} for {missed.height} wishes not met as asked ({100 * n.height / missed.height:.0f} of 100)"
    )

# ---- size curve
cat = cat.with_columns(kind=pl.col("size").str.extract(r"^([a-z]+)", 1).fill_null("-"))
w = (
    want.join(cat.select(*V, "kind", "size"), on=V)
    .join(days, on=KEY)
    .with_columns(half=(pl.col("day") - pl.col("start")).dt.total_days() < 365)
)
s2 = (
    sales.join(cat.select(*V, "kind", "size"), on=V)
    .join(days, on=KEY)
    .with_columns(half=(pl.col("day") - pl.col("start")).dt.total_days() < 365)
)
curve = lambda f: (
    f.group_by(*KEY, "kind", "size", "half")
    .len()
    .with_columns(share=pl.col("len") / pl.col("len").sum().over(*KEY, "kind", "half"))
)
cw, cs = curve(w), curve(s2)
j = cs.filter("half").join(cw.filter(~pl.col("half")), on=[*KEY, "kind", "size"], suffix="_next")
big = j.with_columns(n=pl.col("len").sum().over(*KEY, "kind")).filter(pl.col("n") >= 200)
run = (
    w.filter(~pl.col("half"))
    .group_by("run_id", "kind", "size")
    .len()
    .with_columns(world=pl.col("len") / pl.col("len").sum().over("run_id", "kind"))
    .drop("len")
)
big = big.join(run, on=["run_id", "kind", "size"])
part = big.group_by(*KEY, "kind").agg(
    own=(pl.col("share") - pl.col("share_next")).abs().sum() / 2,
    everybody=(pl.col("world") - pl.col("share_next")).abs().sum() / 2,
)
show(
    "Share of sizes: what of the second year's wishes is put at the wrong size by (a) this shop's own first-year sales, (b) the average of all shops (not visible to a shop)",
    part.select(
        curves=pl.len(),
        own=pl.col("own").median() * 100,
        everybody=pl.col("everybody").median() * 100,
        own_is_better=(pl.col("own") < pl.col("everybody")).mean() * 100,
    ),
)

# ---- a shoe nobody has sold yet
new = (
    cat.join(days, on=KEY)
    .filter(
        pl.col("launch_day") > pl.col("start") + pl.duration(days=180),
        pl.col("launch_day") <= pl.col("end") - pl.duration(days=91),
    )
    .group_by(*I)
    .agg(
        launch=pl.col("launch_day").min(),
        price=pl.col("list_price_cents").first(),
        supplier_id=pl.col("supplier_id").first(),
        sizes=pl.len(),
    )
)
n91 = (
    new.select(*I, cut=pl.col("launch"))
    .join(want, on=I)
    .filter(pl.col("day") <= pl.col("cut") + pl.duration(days=91))
    .group_by(I)
    .agg(wanted=pl.len())
)
bought = (
    table("purchase_orders")
    .select(*V, "units", placed="day")
    .collect()
    .join(cat.select(*I, "variant_id"), on=V)
    .join(new.select(*I, "launch"), on=I)
    .filter(pl.col("placed") <= pl.col("launch"))
    .group_by(I)
    .agg(first_buy=pl.col("units").sum())
)
new = (
    new.join(n91, on=I, how="left")
    .join(bought, on=I, how="left")
    .with_columns(pl.col("wanted", "first_buy").fill_null(0))
)
pace = sales.join(cat.select(*V, "supplier_id", "list_price_cents", "launch_day"), on=V)


def before(key, name):
    """Average sales a shoe of the same brand (or colour) made in the half year before the launch."""
    e = (
        new.select(*I, "launch", *(x for x in key if x not in I))
        .join(
            pace.select(*KEY, *(x for x in key), "day", st="style_id", co="color"), on=[*KEY, *key]
        )
        .filter(
            pl.col("day") < pl.col("launch"),
            pl.col("day") >= pl.col("launch") - pl.duration(days=182),
        )
        .group_by(I)
        .agg((pl.len() / pl.struct("st", "co").n_unique()).alias(name))
    )
    return new.join(e, on=I, how="left")


new = before(["supplier_id"], "brand_pace")
new = before(["color"], "color_pace")
twin = (
    new.select(*I, "launch")
    .join(sales.select(*KEY, "style_id", "day", o="color"), on=[*KEY, "style_id"])
    .filter(pl.col("o") != pl.col("color"), pl.col("day") < pl.col("launch"))
    .group_by(I)
    .agg(twin=pl.len())
)
new = new.join(twin, on=I, how="left")
print(
    "\n## New shoes: wishes in the first 13 weeks. Shoes",
    new.height,
    "in",
    new.select(KEY).unique().height,
    "shops; middle",
    new["wanted"].median(),
    "none at all",
    f"{100 * (new['wanted'] == 0).mean():.0f} of 100",
)
print(
    "rank agreement inside a shop (shops with 10 or more):",
    {
        k: middle(new.drop_nulls(k), k, "wanted", 10)
        for k in ("price", "brand_pace", "color_pace", "sizes", "first_buy", "twin")
    },
)
m = new.with_columns(month=pl.col("launch").dt.month())
print(
    "first buy against the wishes of 13 weeks: bought",
    new["first_buy"].sum(),
    "wanted",
    new["wanted"].sum(),
)
e = (
    new.select(*I, "launch", "wanted")
    .join(want.select(*I, "day"), on=I)
    .filter(pl.col("day") <= pl.col("launch") + pl.duration(days=13))
    .group_by(I)
    .agg(two_weeks=pl.len())
)
later = (
    new.select(*I, "launch")
    .join(want.select(*I, "day"), on=I)
    .filter(
        pl.col("day") > pl.col("launch") + pl.duration(days=13),
        pl.col("day") <= pl.col("launch") + pl.duration(days=91),
    )
    .group_by(I)
    .agg(rest=pl.len())
)
z = (
    new.join(e, on=I, how="left")
    .join(later, on=I, how="left")
    .with_columns(pl.col("two_weeks", "rest").fill_null(0))
)
print(
    "after two weeks on sale: agreement of the first two weeks with the eleven after:",
    middle(z, "two_weeks", "rest", 10),
)

# ---- orders
po = (
    table("purchase_orders")
    .collect()
    .join(cat.select(*V, "launch_day", "style_id", "color"), on=V)
    .join(days, on=KEY)
    .with_columns(lead=(pl.col("promised_day") - pl.col("day")).dt.total_days())
)
po = po.with_columns(
    what=pl.when(pl.col("day") <= pl.col("launch_day"))
    .then(pl.lit("first buy"))
    .when(pl.col("lead") > 75)
    .then(pl.lit("for a season"))
    .otherwise(pl.lit("refill"))
)
show(
    "Orders",
    po.group_by("what").agg(
        lines=pl.len(),
        units=pl.col("units").sum(),
        middle_units=pl.col("units").median(),
        lead_middle=pl.col("lead").median(),
        dollars=(pl.col("units") * pl.col("unit_cost_cents")).sum() / 100,
        shops=pl.struct(KEY).n_unique(),
    ),
)
ev = po.group_by(*KEY, "supplier_id", "day").agg(lines=pl.len(), units=pl.col("units").sum())
show(
    "Orders to one brand in one evening, by shop",
    ev.group_by(KEY)
    .agg(n=pl.len(), lines=pl.col("lines").median())
    .select(
        shops=pl.len(),
        orders_least=pl.col("n").min(),
        orders_middle=pl.col("n").median(),
        orders_most=pl.col("n").max(),
        lines=pl.col("lines").median(),
    ),
)
small = hidden("orders_too_small")
if small is not None:
    q = small.collect()
    show(
        "Lines that did not go out because the brand wants a larger order",
        q.group_by("too_small").agg(
            rows=pl.len(), shops=pl.struct(KEY).n_unique(), sizes=pl.struct(V).n_unique()
        ),
    )
df = hidden("deferred_orders")
if df is not None:
    q = df.collect()
    print(
        "put off for want of money: rows",
        q.height,
        "shops",
        q.select(KEY).unique().height,
        "size-evenings a shop, middle",
        q.group_by(KEY).len()["len"].median(),
    )

# ---- offers
of = table("supplier_offers")
if of is not None:
    o = of.collect().join(cat.select(*V, "cost_cents", "style_id", "color"), on=V)
    g = o.group_by(*KEY, "offer_id").agg(
        lines=pl.len(),
        shoes=pl.struct("style_id", "color").n_unique(),
        off=(1 - pl.col("unit_cost_cents") / pl.col("cost_cents")).mean(),
        taken=pl.col("ordered").sum(),
        day=pl.col("day").first(),
        open_days=(pl.col("until_day") - pl.col("day")).dt.total_days().first(),
        units=pl.col("units_left").sum(),
    )
    show(
        "Closeout offers",
        g.select(
            offers=pl.len(),
            shops=pl.struct(KEY).n_unique(),
            taken_from=(pl.col("taken") > 0).mean() * 100,
            off_middle=pl.col("off").median() * 100,
            off_least=pl.col("off").min() * 100,
            off_most=pl.col("off").max() * 100,
            sizes=pl.col("lines").median(),
            shoes=pl.col("shoes").median(),
            open_days=pl.col("open_days").median(),
        ),
    )
    f = (
        o.join(want.select(*V, wd="day"), on=V, how="left")
        .with_columns(
            inside=(pl.col("wd") > pl.col("day"))
            & (pl.col("wd") <= pl.col("day") + pl.duration(days=182))
        )
        .group_by(*KEY, "offer_id", "variant_id", "day", "unit_cost_cents", "cost_cents", "ordered")
        .agg(wish=pl.col("inside").sum().fill_null(0))
    )
    rs = (
        table("snapshots")
        .select(*V, "day", "recorded_units")
        .join(f.lazy().select(*V, "day").unique(), on=[*V, "day"])
        .collect()
    )
    f = (
        f.join(rs, on=[*V, "day"], how="left")
        .with_columns(short=pl.col("wish") > pl.col("recorded_units").fill_null(0).clip(0))
        .join(days, on=KEY)
        .filter(pl.col("day") <= pl.col("end") - pl.duration(days=182))
    )
    show(
        "Sizes on offer: would another pair have been asked for within 26 weeks",
        f.group_by(bought=pl.col("ordered") > 0).agg(
            sizes=pl.len(), another_pair_wanted=pl.col("short").mean() * 100
        ),
    )
up = table("price_list_changes")
if up is not None:
    u = up.collect().join(cat.select(*V, old="cost_cents"), on=V)
    print(
        "New price lists: days",
        u.select("run_id", "store_id", "day").unique().height,
        "shops",
        u.select(KEY).unique().height,
        "middle rise %",
        ((u["cost_cents"] / u["old"] - 1) * 100).median(),
    )
