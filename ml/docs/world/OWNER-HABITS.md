# An owner's own habits

Until now every owner had the same habits: a markdown after 60 days, a look back
over 28 days, one exact formula for every order. A model can learn those numbers
by heart instead of learning about stores. With this setting each store draws its
own. The code is `world/habits.py`, `merchant.py`, `buying.py` and `promotions.py`.

**It is off by default.** Nothing changes until a caller asks for
`buyer(seed, store_id, own_habits=True)`. `tests/world/test_owner_golden.py` holds
hashes of 40,000 drawn answers, made on the code before the change.

**Every number below is our assumption.** None was measured in a store, and none
comes from a dataset. A range holds the value every store has today, and its ends
are as far apart as we could put them without one that a shop owner would call
impossible. Replace them when owners have answered.

## The ranges

"By ratio" means that half of today's value is about as likely as twice that value.
We use it for lengths of time and small counts. "Evenly" means that every value is
as likely as any other. Each habit has a random stream of its own, keyed by the
seed, the store and the habit's name. A store keeps its habits for the whole run.

| Field | What it is | Today, in every store | How it is drawn | Range |
| --- | --- | --- | --- | --- |
| `markdown_after_days` | Days without a sale before a markdown | 60 | By ratio | 20 to 180 |
| `full_price_share` | Share of those items that keep their price | 0.25 | Evenly | 0 to 0.5 |
| `markdown_bps` | Depth of a markdown, in hundredths of a percent | 1500, 2500 or 4000 | Two limits per store, whole percents between them per item | 500 to 7000 |
| `campaign_bps` | Discount of a campaign, the same unit | 1500, 2500 or 4000 | Two limits per store, whole percents between them per campaign | 500 to 6000 |
| `campaign_review_days` | Days between two campaign decisions | 28 | By ratio | 14 to 56 |
| `look_back_days` | Days of sales the owner looks at | 28 | By ratio | 14 to 56 |
| `cover_pct` | The wait the owner plans for, in percent of the promise | 130 | Evenly | 100 to 170 |
| `margin_pct` | Safety margin, in percent of a square root | 130 | Evenly | 0 to 260 |
| `quiet_days` | Days without a sale after which an item is counted | 28 | By ratio | 14 to 56 |
| `quiet_gaps_pct` | Or sooner: silence in percent of the usual time between sales | 200 | By ratio | 120 to 350 |
| `quiet_least_days` | But never before this many days | 3 | By ratio | 2 to 7 |
| `recount_rest_days` | Days before the same item is counted again | 28 | By ratio | 14 to 56 |
| `changes_share` | Share of orders that are not what the rule says | 0 | Evenly | 0 to 0.5 |
| `doubt_share` | Share of slow items the owner does not reorder for now | 0 | Evenly | 0 to 0.3 |
| `doubt_days` | How long such a doubt lasts | no doubts | By ratio | 14 to 90 |
| `review_days` | Days between two buying reviews | 1, 3, 7 or 14 | By ratio | 1 to 21 |
| `skip_probability` | Share of review evenings skipped | 0, 0.1 or 0.35 | Evenly | 0 to 0.4 |
| `launch_packs` | Packs in a first buy | 1, 2 or 4 | By ratio | 1 to 6 |
| `cash_buffer_bps` | Free cash kept back, in hundredths of a percent | 0, 1000 or 3000 | Evenly | 0 to 4000 |

The last four are fields of `Buyer`. The others are fields of `OwnerHabits`, which
is `Buyer.habits`. The mildest discount of a store is at most 30%.

Why these: the first eight decide how prices and orders follow from past sales, so
we think a fixed value there misleads a model most. The counting habits decide when a wrong stock
record is put right. The last four had three or four values where the real thing is
a number, so a model could learn that nothing lies between them.

## The owner's hand

One owner in four orders exactly what the rule says. The others change some orders.

- With the store's own chance (`changes_share`) an order is one pack more or one
  pack less, each as often. One pack less than the smallest legal order means no
  order that evening.
- Four in five of these owners like a number: 5, 6, 10 or 12 (`round_to`). A changed
  order of at least that size goes to the nearest legal order near a multiple of it.
  When that changes nothing, it is one pack more or less. This is a short list on
  purpose: people round to tens and dozens, not to sevens.
- Half of these owners also have doubts. An item with fewer than three sales in the
  days they look at is then left off the order for `doubt_days`. Each item starts
  its doubts on days of its own. What sells is never doubted.
- A first buy is changed in the same way, but never called off and never doubted.

The hand uses the seed, the item, the day and the order itself. It sees nothing
hidden. An order always respects the pack and the minimum. When the owner's own
number does not fit the line's budget, it is what the rule says. The shared money
of the evening is handed out after that, by the same rules as before.

## One trial

A scratch copy of the runtime's owner with changes 1 to 5 below ran stores 10 to 25
of seed 42 for a year from 5 January 2026. The settings `flexible_launch`,
`partial_refills`, `sold_is_established`, `store_traffic_rules` and
`store_product_rules` were on. This is one seed and 16 stores, so it shows that the
habits work and not how large their effect is in general.

- All 16 store-years reconciled.
- 9.1% of 16,497 order lines were not what the store's own rule says. It was none in
  the 6 stores that follow the rule, and 3.6% to 29.6% in the other 10.
- 17.3% of first choices were not met, against 15.9% for the usual owners in the same
  stores. There were 16,497 order lines against 18,541.

## What the runtime has to change to switch it on

**Done on 28 Dec 2026** as the setting `owner_habits` (`--owner-habits`, merged in `9ee649e`). The list is
kept as the record. The names are those
of `assembly_back_office.py` at `6797cdb`.

1. **The buyer.** Call `buyer(seed, store_id, allowance_floor=..., own_habits=True)`,
   behind a new setting in `WorldOptions` that is off by default. `plan` needs no
   new argument: it reads `policy.habits`. The `replace(policy, ...)` calls keep it.
2. **The look back.** `policy.habits.look_back_days` takes the place of
   `LOOK_BACK_DAYS` in three places: `first_day` in `_line` (for `sold_28d`),
   `first_evening` in `_in_stock_days`, and the memory `deque(maxlen=...)`. The
   memory has to be made in `__post_init__`, after the policy, because its length
   is now the store's own.
3. **The snapshot.** Pass `Snapshot(..., look_back_days=policy.habits.look_back_days)`.
   `sold_28d` and `in_stock_days_28d` keep their names and are over that window,
   tonight included. `decide` raises a `ValueError` when the snapshot's window is
   not the owner's, so a forgotten line shows up on the first evening.
4. **Campaigns.** Call `campaign(..., habits=policy.habits)`. Use
   `policy.habits.campaign_review_days` for `CAMPAIGN_REVIEW_DAYS`, both in
   `_maybe_start_a_campaign` and as the upper end in `first_campaign_day`.
5. **Counts.** Use `policy.habits.recount_rest_days` for `RECOUNT_REST_DAYS` in
   `_count_is_due`.
6. **The manifest.** `interim_settings` writes the three constants and the first
   campaign day. It has to write the store's own. Add `asdict(policy.habits)` and
   the four `Buyer` numbers to `settings()`. All of it is hidden truth and never a
   feature.
7. **The two simple rules.** `last_month` and `weeks_of_stock` read `sold_28d` as
   four weeks of sales. For them use
   `replace(policy, habits=replace(policy.habits, look_back_days=28))`, or their
   answers are wrong without an error.
8. **Papers and tests.** The data card needs a row for the new setting, and the
   checks lane has to know its name.

## What it does not do

- It does not make a store's own beat uneven. A store that thinks about campaigns
  every 37 days does so exactly every 37 days. That needs a change in the runtime.
- It leaves these the same in every store: the 14 extra days before a first buy, the
  weekly review and the 10% skips for fast sellers, the three sales before a margin
  is added, the week that sales are spread over at least, the one unit that is
  always kept, and how long a campaign lasts and what it covers.
- An owner's habits do not change during a run, and an item is marked down once and
  not deeper later.
- The habits are drawn apart from each other. An owner who counts often is not more
  careful with orders.
- It does not touch the two simple buying rules or carton orders.
- It does not show that a model gets better on a real store. Only a trained model on
  real data can show that.
