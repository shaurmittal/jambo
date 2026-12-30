# V2 buying for the shared runtime

The numbers in this guide are those of the usual owner. A store can draw its own with
`buyer(..., own_habits=True)`, see [owner habits](OWNER-HABITS.md). That is off by default.

Use once per store per local decision day instead of running the single-line policy separately. Snapshot contains only recorded data available at that decision. The caller chooses announced launch dates from a visible catalog. Never reveal hidden preferences, future sales or unannounced products.

```python
from datetime import date, timedelta
from jambo_ml.simulate.world.buying import Line, buyer, plan
from jambo_ml.simulate.world.merchant import Snapshot, Terms

day = date(2026, 1, 1)
row = Snapshot("store-0/style-1/black/M", day, 0, 0, 0, 0, 50000)
line = Line(
    row, Terms(1000, pack=6, minimum=8, lead_days=7), announced_launch=day + timedelta(days=7)
)
proposal = plan(
    42,
    "store-0",
    day,
    [line],
    buyer(42, "store-0"),
    cash_cents=100000,
    due_cents=10000,
    reserved_cents=5000,
)
assert len(proposal.orders) == 1
```

1. Pass the current ledger cash, unpaid invoices due within your chosen horizon and open commitments not included in those invoices. Snapshot.budget_cents is an additional per-line cap. The shared buffer applies after subtracting obligations. Feed only the current local date and unique store-prefixed variant IDs.
2. Established replenishments with sales rank first by the same availability-adjusted pace used to size orders. First buys follow, with reachable launch dates ahead of missed deadlines. Within each group, sort by distance from the ordering deadline, then variant ID. Zero-sales refills rank last. A launch becomes eligible one promised lead time plus launch_buffer_days before its announced date. If the horizon starts late, delivery may miss launch. Pack and line minimum constraints always apply. Opening units remain independent. Initial buys bypass the routine review and skip schedule. Set launch_packs to zero for a no-launch-buy control.
3. Orders are proposals. On simulated acceptance, increment outstanding units, reserve cents and persist launch_ordered on that variant for its lifetime. Deduplicate by order ID. A full cancellation without a receipt can be retried on a later date by clearing the flag. Never clear it on ordinary sell-through. Release reserved cents on cancellation or convert them to invoiced obligations on receipt. Deferred IDs only cover proposals rejected during final allocation. Recounts and discount proposals require the runtime to decide and apply outcomes.
4. Before [adaptive replenishment](#adaptive-replenishment), the buyer draw uses equal choices of 1, 3, 7 or 14 review days, 0%, 10% or 35% skip probability, 1, 2 or 4 launch packs and 0%, 10% or 30% buffer. These are experimental assumptions. This is a simulated purchasing policy, not a validated recommendation to a merchant.

See tests/world/test_buying.py for competing lines, stale data rejection, launch timing and shared caps.

## Recovering empty shelves in S3

Shaurya’s assembly_back_office can keep calling buyer and plan unchanged.
The default Buyer.keep_stocked=True sets a one-unit minimum target on routine
reviews of established variants. Subtract recorded plus incoming units before
rounding up to a valid supplier lot. An empty shelf can therefore trigger an
order even with no recorded sales for 28 days. A skipped review, negative record,
existing order or insufficient cash can still prevent it. Allocate to recent
sellers first, initial buys second and zero-sales refills last. A floor of one
can require buying a whole pack of slow stock. This is an uncalibrated assumption.

For a matched control use `dataclasses.replace(policy, keep_stocked=False)`
in plan, or pass `keep_stocked=False` directly to merchant.decide. Keep all
other inputs fixed and record the setting alongside the run revision.

Keep announced_launch for in-run launches and clear launch_ordered only on
full cancellation before any receipt. When a first shipment disappears without
recorded sales, do not buy it again on the floor alone. The runtime measures
days_since_sale from launch until a sale. A shorter interval than the age of
the launch proves a later sale. A sale only on launch day is indistinguishable
from no sale once the 28-day window expires. If the owner has confirmed the
product is now established, pass announced_launch=None for routine refills.

### Paired check with runtime b320b65

From ml/ run `uv run pytest -q tests/world/test_buying.py tests/integration/test_sim_world_quarter.py`.
For the comparison use world_store(42, index, date(2026, 1, 5), 90) and run_batch
with default options, once at world revision 72a6c14 and once with this change.
Count launched opening zeros without any purchase order, and compare first_choice
with fulfilled_variant in hidden outcomes for evaluation only.

| Store | Opening zeros never ordered | Unmet first choices | Order lines |
| --- | --- | --- | --- |
| 0 | 68 → 16 | 558 → 509 of 1,088 | 159 → 227 |
| 1 | 48 → 7 | 299 → 235 of 534 | 106 → 147 |

Both runs reconciled. All 23 remaining unpurchased opening zeros were deferred
at least once during budget allocation. These two stores do not establish that
the policy generalizes or that the generated data is fit for training.

## Optional recorded availability for Shaurya’s back office

In WorldBackOffice._line pass `in_stock_days_28d=days` to Snapshot.
Count distinct local dates with positive recorded closing units in the same
28 calendar days as sold_28d, including today at evening review. Count only
records available by the decision. Never use hidden shelf balances or later
corrections. During the first 27 days, count the evenings seen since the
start if they are consecutive and all sales in the window come from those
days. This agrees with the runtime at f6dfe68. Use None when an evening
is missing, earlier sales lack matching history, or observation is off.
Zero means no positive closes over the observed period. A sale can empty
a shelf before close.

Before safety stock, with eight positive closes, 28 visible sales and eight days of cover, the
target rises from 8 to 28 units. Divide by at least seven days to cap the
pace adjustment at four times the old rate. This is a stress assumption.
Incoming stock, pack sizes, cash limits and the zero-sales floor still apply.
Runtime 1da769a supplies this field. Use --no-stock-aware-buying to compare
against the original sales pace for both sizing and priority.

## Launch timing under limited cash

Generated buyers now allow 14 extra calendar days before the supplier’s
promised lead time. This is a separate launch scenario assumption. The 07:30 handoff corrected
the earlier comparison of medians. Use line-level waits for replenishment. It can
reserve cash earlier and may shift spending away from other refills.
It never changes a supplier’s promised day or the launch date. Continue
receiving early shipments into stock while withholding them from shoppers
until launch. Never use a private delivery schedule to set priority.

For a timing control pass `dataclasses.replace(policy, launch_buffer_days=0)`
to plan. Explicit Buyer constructors default to zero for compatibility.
For a joint check run `uv run pytest -q tests/world/test_buying.py tests/integration/test_sim_world_quarter.py`.
Check both launch-day balances and outstanding cash commitments.

## Adaptive replenishment

Shaurya’s WorldBackOffice at e091be8 already calls buyer() and plan().
Generated buyers enable adaptive=True. Pass allowance_floor=True for the new scenario. Direct Buyer constructors and
merchant.decide retain adaptive=False for reproducible controls. To compare
policies, use `replace(buyer(seed, store_id), adaptive=False)` from dataclasses
when constructing each office, including fresh replays. Keep stock-aware
buying on in both arms. Record the revision and policy in the manifest.

Only recorded sales and stock history determine which rules apply.

- With at least seven units sold and at least 0.5 units per exposure day,
  review at least weekly and cap routine skips at 10%. Keep the original
  review dates, adding interim reviews where needed. A forced 100% skip
  still suppresses orders. Use the shorter interval when sizing orders.
- With at least three units sold and no history, use 1.3 times the promised wait,
  rounded up to whole days. This is a synthetic allowance based on the
  line-level comparison in the 07:30 handoff. Keep supplier terms unchanged.
- Multiply the visible pace by planning days plus the review interval and
  round up to a base target. Add ceil(1.3 × sqrt(base target)) safety units
  only for the same three-or-more group. Subtract recorded and incoming
  units before pack rounding. Minimums, line caps, reservations, payables
  and the shared cash buffer still apply. First buys are unchanged.
- With fewer than three sales use the old target. No sales for 28 days can
  still erase a prior best seller’s pace. The one-unit floor still applies
  to established items when enabled.

### Receipt history and the planning allowance

Keep the runtime's existing observation rule. Pass the rounded-up mean
calendar days from placement to first booked box for that store and supplier
as `observed_lead_days`. Use None before the first box or with observations off.

1. Count each order line once. Exclude open lines until their first box
   and exclude full cancellations. This can bias early observations toward
   quick deliveries. Never consult the private delivery schedule.
2. For adaptive refills with at least three sales, the earlier rule used
   the observed mean once available, bounded below by the promised wait.
   With `allowance_floor=True`, the lower bound is ceil(1.3 × promised days).
   This keeps one punctual box from removing the allowance.
3. Keep the cumulative mean for this scenario. A past disruption can
   influence many later reviews. A rolling window is a separate experiment.
4. A booked box with an invoice counts even when its unit entry is zero.
   A cancellation or a missing record alone supplies no delivery evidence.

The allowance affects the reorder quantity only. Supplier promises, launch
dates, payment terms and the receipt schedule retain their own rules.

### Paired checks

Run `uv run pytest -q tests/world tests/integration/test_sim_world_quarter.py`
with the shared runtime. For each row, use world_store(seed, index,
date(2026, 1, 5), 365) with defaults, then run_batch and reconcile.
Compare world 56ed445 with b20c9e4 against the same e091be8 runtime.
Count hidden outcomes whose first and fulfilled variants differ for
evaluation only. Average recorded units across all closing snapshots.

| Seed / store | Missed first choices / requests, before | After | Mean recorded units before → after |
| --- | --- | --- | --- |
| 42 / 14 | 1,107 / 1,982 | 1,096 / 1,981 | 3.54 → 3.87 |
| 42 / 0 | 1,022 / 4,508 | 676 / 4,508 | 7.47 → 8.82 |
| 42 / 7 | 17,992 / 48,358 | 9,249 / 48,477 | 23.40 → 33.43 |
| 7 / 26 | 41,740 / 80,710 | 25,219 / 80,710 | 28.42 → 39.56 |

All eight store-years reconciled and stayed cash-positive. The two busy
stores held substantially more inventory. Store 14 saw little improvement.
Different ordering can change subsequent offers and therefore requests.
These selected stores cannot establish a population-wide gain or a
financially optimal safety margin.

### Comparing delivery rules

Use `buyer(seed, store_id, allowance_floor=True)` for the new scenario.
The original two-argument call, direct Buyer construction and decide
default to False to preserve historic runs. The switch has no effect
without receipt history, with fewer than three sales, or when adaptive
buying is disabled. Keep this separate from seen_wait_buying, which
hides the history altogether.

### Funding gaps before allocation

A refill that passes review but exceeds the snapshot's line budget returns
`order_units=0` and `over_budget=True` from decide. The buyer reports its
variant ID once in `Plan.capped_refills`. This does not reserve money.
An item the buyer skipped, counted instead of ordering, or already covered
does not qualify.

`Plan.deferred` retains the original shared allocation report, including
first buys that failed the line cap in allocation. `Plan.unfunded` appends
the separately blocked refill IDs. For the full hidden count, the runtime
can use `unfunded` in place of `deferred` when the schema notes, data
card, and test for the earlier omission are updated together. Do not add
both lists to the same report. Neither list belongs in forecast features.

### Spreading first buys across sizes

Set `flexible_launch=True` on Buyer for the minimum-first experiment.
With the default False the buyer still buys the whole target or defers
the line. No change is needed to the purchase ledger.

Sellers keep first priority. For new products whose deadline is still
reachable, allocate the smallest legal lot to each affordable variant in
deadline order. Next, spend what remains on extra whole packs in that same
order, never exceeding the original target or that line's cap. Repeat for
missed deadlines. Routine zero-sales refills come last.

For example, with a six-unit pack, an eight-unit minimum and a four-pack
target, the smallest order is twelve. Money for 24 units can now cover
two sizes with twelve each. Money for 30 buys eighteen of the first size
and twelve of the next. With enough cash for both full targets, each
size gets 24 as before.

Partial targets count as first buys. Submit one order per accepted variant
and set launch_ordered as usual. No additional order is owed for omitted
extra packs. A line that cannot afford its smallest legal lot remains
deferred. Refill quantities and recorded supplier terms are unaffected.
