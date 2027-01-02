# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Cash: what the books say already, what has to be guessed, and how often money runs out."""

import polars as pl
from common import KEY, first_day, hidden, show, signals, table

days = first_day()
post = table("postings").collect()
cash = table("cash").collect().sort(*KEY, "day")
sign = {"sale": 1, "clearing": 1, "loan": 1, "payment": -1, "refund": -1}
print(
    "kinds of line:",
    post.group_by("kind").agg(n=pl.len(), dollars=pl.col("cents").sum() / 100).sort("kind").rows(),
)
owner = post.filter(pl.col("kind") == "owner")
print(
    "owner lines",
    owner.group_by(pl.col("reference").str.extract(r"^(owner/[a-z]+)"))
    .agg(pl.len(), pl.col("cents").sum() / 100)
    .rows(),
    "below 0:",
    (owner["cents"] < 0).sum(),
)
move = (
    post.with_columns(
        x=pl.col("cents") * pl.col("kind").replace_strict(sign, default=None, return_dtype=pl.Int64)
    )
    .with_columns(
        x=pl.when(pl.col("kind") == "owner")
        .then(
            pl.when(
                pl.col("reference").str.starts_with("owner/savings")
                | pl.col("reference").str.starts_with("owner/in")
            )
            .then("cents")
            .otherwise(-pl.col("cents"))
        )
        .otherwise("x")
    )
    .group_by(*KEY, "day")
    .agg(x=pl.col("x").sum())
)
c = cash.join(move, on=[*KEY, "day"], how="left").with_columns(
    pl.col("x").fill_null(0), step=pl.col("cash_cents").diff().over(KEY)
)
print(
    "days on which the lines do not add up to the change of the bank:",
    c.filter(pl.col("step").is_not_null(), pl.col("step") != pl.col("x")).height,
    "of",
    c.height,
)

who = pl.col("reference").str.split("/").list.first()
post = post.with_columns(
    who=pl.when(pl.col("reference").str.contains("/receipt/", literal=True))
    .then(pl.lit("supplier"))
    .otherwise(who)
)
inv = post.filter(pl.col("kind") == "invoice")
show(
    "Bills: who from, and how many days after the bill they fall due",
    inv.group_by("who")
    .agg(
        bills=pl.len(),
        dollars=pl.col("cents").sum() / 100,
        days_to_pay=(pl.col("due_day") - pl.col("day")).dt.total_days().median(),
        shops=pl.struct(KEY).n_unique(),
    )
    .sort("dollars", descending=True),
)
pay = post.filter(pl.col("kind") == "payment")
paid = pay.group_by(*KEY, "reference").agg(paid=pl.col("day").max())
i2 = (
    inv.join(paid, on=[*KEY, "reference"], how="left")
    .join(days, on=KEY)
    .with_columns(over=(pl.coalesce("paid", "end") - pl.col("due_day")).dt.total_days())
    .filter(pl.col("due_day") <= pl.col("end"))
)
show(
    "Paid late",
    i2.group_by("who")
    .agg(
        bills=pl.len(),
        late=(pl.col("over") > 0).mean() * 100,
        over_two_weeks=(pl.col("over") > 14).mean() * 100,
        shops_late=pl.struct(KEY).filter(pl.col("over") > 7).n_unique(),
    )
    .sort("bills", descending=True),
)

# ---- what is known beforehand
cut = (
    days.join(pl.DataFrame({"n": list(range(120, 700, 30))}), how="cross")
    .with_columns(cut=pl.col("start") + pl.duration(days=pl.col("n")))
    .filter(pl.col("cut") + pl.duration(days=60) <= pl.col("end"))
)
now = cut.join(
    cash.select(*KEY, cut="day", bank="cash_cents", owed="payable_cents"), on=[*KEY, "cut"]
)
openb = (
    now.select(*KEY, "cut")
    .join(
        inv.join(paid, on=[*KEY, "reference"], how="left").select(
            *KEY, b="day", p="paid", due="due_day", amount="cents"
        ),
        on=KEY,
    )
    .filter(pl.col("b") <= pl.col("cut"), pl.col("p").is_null() | (pl.col("p") > pl.col("cut")))
)
for h in (30, 60):
    now = now.join(
        openb.filter(pl.col("due") <= pl.col("cut") + pl.duration(days=h))
        .group_by(*KEY, "cut")
        .agg(pl.col("amount").sum().alias(f"known{h}")),
        on=[*KEY, "cut"],
        how="left",
    ).with_columns(pl.col(f"known{h}").fill_null(0))
now = now.join(
    openb.filter(pl.col("due") < pl.col("cut"))
    .group_by(*KEY, "cut")
    .agg(overdue=pl.col("amount").sum()),
    on=[*KEY, "cut"],
    how="left",
).with_columns(pl.col("overdue").fill_null(0))
po = (
    table("purchase_orders")
    .select(
        *KEY,
        "order_id",
        "day",
        "promised_day",
        "supplier_id",
        value=pl.col("units") * pl.col("unit_cost_cents"),
    )
    .collect()
    .join(
        table("receipts").group_by(*KEY, "order_id").agg(done=pl.col("day").max()).collect(),
        on=[*KEY, "order_id"],
        how="left",
    )
)
terms = (
    inv.filter(pl.col("who") == "supplier")
    .group_by(*KEY, supplier_id=who)
    .agg(net=(pl.col("due_day") - pl.col("day")).dt.total_days().median())
)
po = po.join(terms, on=[*KEY, "supplier_id"], how="left").with_columns(
    falls=pl.col("promised_day") + pl.duration(days=pl.col("net").fill_null(30))
)
coming = (
    now.select(*KEY, "cut")
    .join(po, on=KEY)
    .filter(
        pl.col("day") <= pl.col("cut"), pl.col("done").is_null() | (pl.col("done") > pl.col("cut"))
    )
)


def add(ev, a, b, name, col="cents"):
    global now
    e = (
        now.select(*KEY, "cut")
        .join(ev, on=KEY)
        .filter(
            pl.col("day") > pl.col("cut") + pl.duration(days=a),
            pl.col("day") <= pl.col("cut") + pl.duration(days=b),
        )
        .group_by(*KEY, "cut")
        .agg(pl.col(col).sum().alias(name))
    )
    now = now.join(e, on=[*KEY, "cut"], how="left").with_columns(pl.col(name).fill_null(0))


take = post.filter(pl.col("kind") == "sale").group_by(*KEY, "day").agg(pl.col("cents").sum())
back = post.filter(pl.col("kind") == "refund").group_by(*KEY, "day").agg(pl.col("cents").sum())
fixed = pay.filter(pl.col("who") != "supplier").select(*KEY, "day", "cents")
supp = pay.filter(pl.col("who") == "supplier").select(*KEY, "day", "cents")
own = owner.select(*KEY, "day", "cents")
outs = pay.select(*KEY, "day", "cents", "reference")
bill_day = inv.select(*KEY, "reference", billed="day")
for h in (30, 60):
    now = now.join(
        coming.filter(pl.col("falls") <= pl.col("cut") + pl.duration(days=h))
        .group_by(*KEY, "cut")
        .agg(pl.col("value").sum().alias(f"ordered{h}")),
        on=[*KEY, "cut"],
        how="left",
    ).with_columns(pl.col(f"ordered{h}").fill_null(0))
    for ev, n in ((take, "take"), (fixed, "fixed"), (supp, "supp"), (own, "own"), (back, "back")):
        add(ev, 0, h, f"{n}{h}")
        add(ev, -h, 0, f"{n}_was{h}")
        add(ev, -364, -364 + h, f"{n}_ly{h}")
    k = (
        now.select(*KEY, "cut")
        .join(outs.join(bill_day, on=[*KEY, "reference"], how="left"), on=KEY)
        .filter(pl.col("day") > pl.col("cut"), pl.col("day") <= pl.col("cut") + pl.duration(days=h))
        .group_by(*KEY, "cut")
        .agg(
            out=pl.col("cents").sum(),
            had_bill=pl.col("cents").filter(pl.col("billed") <= pl.col("cut")).sum(),
        )
    )
    print(
        f"Of what goes out in the next {h} days, the bill is in the books already: {100 * k['had_bill'].sum() / k['out'].sum():.0f} of 100 dollars"
    )
    fut = (
        now.select(*KEY, "cut")
        .join(cash.select(*KEY, "day", "cash_cents"), on=KEY)
        .filter(pl.col("day") > pl.col("cut"), pl.col("day") <= pl.col("cut") + pl.duration(days=h))
        .group_by(*KEY, "cut")
        .agg(
            pl.col("cash_cents").min().alias(f"low{h}"),
            pl.col("cash_cents").sort_by("day").last().alias(f"end{h}"),
        )
    )
    now = now.join(fut, on=[*KEY, "cut"])


def plan(h, seasonal):
    """The balance by adding up: bank + takings like before (or like last year) - bills known - orders on the way - the usual fixed costs, refunds and owner's pay."""
    t = (
        pl.col(f"take_was{h}")
        if not seasonal
        else pl.when(pl.col(f"take_ly{h}") > 0).then(f"take_ly{h}").otherwise(f"take_was{h}")
    )
    return (
        pl.col("bank")
        + t
        - pl.col(f"known{h}")
        - pl.col(f"ordered{h}")
        - pl.col(f"fixed_was{h}")
        - pl.col(f"back_was{h}")
        - pl.col(f"own_was{h}")
    )


for h in (30, 60):
    now = now.with_columns(plan(h, False).alias(f"plan{h}"), plan(h, True).alias(f"season{h}"))
    e = now.with_columns(t=pl.col(f"take{h}")).filter(pl.col("t") > 0)
    y = e.filter(pl.col("n") >= 364)
    for f, nm in ((e, "all"), (y, "with a year behind it")):
        print(
            f"Bank in {h} days, {nm}, error as a part of the takings of those days, middle case:",
            {
                k: round(
                    f.select(((pl.col(v) - pl.col(f"end{h}")).abs() / pl.col("t")).median()).item(),
                    2,
                )
                for k, v in (
                    ("as today", "bank"),
                    ("added up", f"plan{h}"),
                    ("added up, last year's takings", f"season{h}"),
                )
            },
            "cases",
            f.height,
        )
    print(
        f"   takings themselves, {h} days:",
        {
            k: round(y.select(((pl.col(v) - pl.col("t")).abs() / pl.col("t")).median()).item(), 2)
            for k, v in (("as before", f"take_was{h}"), ("as last year", f"take_ly{h}"))
        },
    )
now = now.with_columns(
    weeks=pl.col("bank") / ((pl.col("fixed_was60") + pl.col("supp_was60")) / 8.6 + 1),
    ratio=pl.col("plan60") / (pl.col("take_was60") + 1),
    ratio_s=pl.col("season60") / (pl.col("take_was60") + 1),
    debt=pl.col("owed") / (pl.col("take_was60") + 1),
    late_share=pl.col("overdue") / (pl.col("take_was60") + 1),
    fall=pl.col("take_was60") / (pl.col("take_ly60") + 1),
)
week = pl.col("take_was60") / 8.6
now = now.with_columns(
    short=pl.col("low60") < week,
    below=pl.col("low60") <= 0,
    minus_weeks=-pl.col("weeks"),
    minus_ratio=-pl.col("ratio"),
    minus_season=-pl.col("ratio_s"),
)
print(
    "lowest bank ever, by shop, dollars:",
    sorted(
        round(x / 100) for x in cash.group_by(KEY).agg(pl.col("cash_cents").min())["cash_cents"]
    )[:12],
    "shops ever at or below 0:",
    cash.filter(pl.col("cash_cents") <= 0).select(KEY).unique().height,
    "of",
    days.height,
)
print(
    "shops with less than a week of takings in the bank at some cut-off's next 60 days:",
    now.filter("short").select(KEY).unique().height,
)
signals(
    "Bank falls under one week of takings within 60 days",
    now,
    "short",
    ["minus_weeks", "minus_ratio", "minus_season", "debt", "late_share"],
)
fresh = now.filter(pl.col("bank") >= week)
signals(
    "The same, of those who are not there yet",
    fresh,
    "short",
    ["minus_weeks", "minus_ratio", "minus_season", "debt", "late_share"],
)
late = (
    i2.filter(pl.col("who") != "owner", pl.col("over") > 7)
    .select(*KEY, day=pl.col("due_day") + pl.duration(days=7))
    .unique()
    .with_columns(one=pl.lit(1))
)
add(late, 0, 60, "gets_late", "one")
add(late, -60, 0, "was_late", "one")
now = now.with_columns(gets=pl.col("gets_late") > 0)
signals(
    "A bill goes over a week late within 60 days",
    now,
    "gets",
    ["minus_weeks", "minus_ratio", "minus_season", "debt", "late_share", "was_late"],
)
signals(
    "The same, none late in the 60 days before",
    now.filter(pl.col("was_late") == 0),
    "gets",
    ["minus_weeks", "minus_ratio", "minus_season", "debt"],
)
cl = hidden("closings")
closed = cl.collect() if cl is not None else None
print("\n## Shops that closed:", 0 if closed is None else closed.height, "of", days.height)
if closed is not None:
    gone = (
        closed.select(*KEY, gone="day")
        .join(days, on=KEY)
        .with_columns(after=(pl.col("gone") - pl.col("start")).dt.total_days())
    )
    print(
        "closed in the first year",
        (gone["after"] < 365).sum(),
        "in the second",
        (gone["after"] >= 365).sum(),
        "days:",
        sorted(gone["after"]),
    )
    print(
        "how:",
        None
        if hidden("rescue_steps") is None
        else hidden("rescue_steps")
        .collect()
        .filter(pl.col("effort") == "close")
        .group_by("step")
        .len()
        .rows(),
    )
    near = now.join(closed.select(*KEY, gone="day"), on=KEY, how="left").with_columns(
        goes=(pl.col("gone") <= pl.col("cut") + pl.duration(days=182)).fill_null(False)
    )
    signals(
        "Closes within 26 weeks", near, "goes", ["minus_weeks", "minus_ratio", "debt", "late_share"]
    )
st = hidden("rescue_steps")
if st is not None:
    s = st.collect()
    show(
        "What owners do when it gets tight",
        s.group_by("effort", "step")
        .agg(times=pl.len(), shops=pl.struct(KEY).n_unique())
        .sort("times", descending=True),
    )
loans = post.filter(pl.col("kind") == "loan")
print("loans:", loans.height, "in", loans.select(KEY).unique().height, "shops")
# ---- does it matter whom one pays? what follows from paying a brand late, in the records
sup = i2.filter(pl.col("who") == "supplier").with_columns(supplier_id=who)
ls = sup.group_by(*KEY, "supplier_id").agg(worst=pl.col("over").max())
print(
    "brand and shop pairs with a bill ever over 5 days late:",
    (ls["worst"] > 5).sum(),
    "over 30:",
    (ls["worst"] > 30).sum(),
    "of",
    ls.height,
)
# ---- bills in the order they were paid: does anybody ever choose
od = i2.filter(pl.col("paid").is_not_null(), pl.col("over") > 0)
sw = (
    od.select(*KEY, "who", "reference", "due_day", "paid")
    .join(od.select(*KEY, d2="due_day", p2="paid", w2="who"), on=KEY)
    .filter(pl.col("due_day") < pl.col("d2"), pl.col("paid") > pl.col("p2"))
    if od.height < 20000
    else None
)
print(
    "bills paid late:",
    od.height,
    "pairs of late bills of brands paid out of turn:",
    None
    if sw is None
    else sw.filter(pl.col("who") == "supplier", pl.col("w2") == "supplier").height,
)
