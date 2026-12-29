# A supplier's own habits (off by default)

**All causes of a late box together make half of all pairs late.** [SUPPLIER-KINDS.md](SUPPLIER-KINDS.md) is the setting that holds the sum to what a founder said.

Without this, every supplier is late equally often, splits orders equally often and makes the same
two mistakes on its bills. A model could learn those numbers by heart. With it, each supplier has
habits of its own, drawn once and the same in every store.

**Every number here is our assumption.** None was measured in a store and none comes from a
dataset. The ranges are wide on purpose, and each one holds the value that every supplier has
today, so today's suppliers stay possible.

It is off unless the caller passes `habits=`. Without it every function answers exactly as before
(`tests/world/test_supplier_habits_off.py` holds hashes taken from the code before the change).

```python
from jambo_ml.simulate.world.supplier_habits import supplier_habits

habits = supplier_habits(seed, supplier_id)  # hidden: only for the private manifest
```

## The ranges

Each habit has a random stream of its own. All are drawn evenly over the range, except the
delivery time, which is drawn evenly on a log scale so that short ones are commoner.

| What (field) | Today, for every supplier | Range | Why this range |
| --- | --- | --- | --- |
| Promised delivery time (`lead_days`) | 7, 14 or 28 days | 3 to 45 days | From a warehouse nearby to goods from overseas. The average stays near today's |
| Pack of one size, also the least it sells (`pack`) | 1, 6 or 12 | 1 to 12 units | Every number in between. Small stores still get it cut to a whole part of the pack |
| Days to pay (`net_days`) | 30 | 0 to 60 days | From cash on delivery to two months |
| How often late (`late_probability`) | 25% | 5% to 50% | From careful to careless |
| How late on average (`late_days`) | 14.5 days, evenly from 1 to 28 | 3 to 25 days | Most late boxes are less late than this and a few much later, up to 120 days |
| How often early (`early_probability`) | never | 0% to 25% | Boxes do come early, but not as a rule |
| How early at most (`early_days_most`) | - | 1 to 7 days | A few days. Never before the day after the order |
| How often in two boxes (`split_probability`) | 20% | 2% to 50% | From almost never to every other order |
| Wait for the second box, on average (`rest_days`) | 7.5 days, evenly from 1 to 14 | 2 to 25 days | Same shape as lateness, up to 90 days |
| The second box never comes (`rest_never_probability`) | never by itself | 0% to 25% of split orders | The supplier ran out. The rest is cancelled |
| Last or only box cancelled (`cancel_probability`) | 5% | 0% to 15% | On top of the line above |
| Bad fortnights (`trouble_probability`) | 0%, 8% or 25% | 0% to 30% of fortnights | A number and not three levels |
| Order cancelled in a bad fortnight (`trouble_cancel_probability`) | 15% | 0% to 35% | Some suppliers drop orders, some only delay them |
| How often a bill is wrong (`bill_error_probability`) | 0%, 1%, 5% or 10% | 0% to 12% | About today's values, with everything in between |
| Wrong by units and not by price (`unit_error_share`) | none, half or all | 0% to 100% | Any mix |
| Wrong bills that are too low (`undercharge_share`) | never | 0% to 50% | Mistakes go both ways, but not mostly in the store's favour |
| Most units wrong (`wrong_units_most`) | 1 | 1 to 6 | Drawn per bill from 1 up. Never more than the units that came |
| Most the price is wrong (`wrong_price_most_bps`) | always 5% | 2% to 25% | Drawn per bill from 0.5% up |
| Gives a credit at all (`credit_probability`) | 50%, 90% or 100% | 40% to 100% | About today's values |
| Credits only a part (`part_credit_probability`) | never | 0% to 40% of credits | The part is drawn per credit, from 10% to 95% of the overcharge |
| Usual wait for a credit (`credit_days`) | 0, 7, 14 or 30 days | 0 to 45 days | From the same day to the month after next |
| How far around it (`credit_spread_days`) | 0: exact to the day | 0 to 15 days | Drawn per credit. About two in three come within this many days of the usual wait |

## What is drawn per order, bill or credit

- **All causes together have a limit too: no box comes more than 120 days after its promise.** A late box,
  a late rest and a bad fortnight could add up to more (the latest was 157 days in four test runs). Such
  an order is squeezed as a whole to end 91 to 120 days late, on a day of its own. An assumption.
- **Lateness in a bad fortnight.** The trouble is still shared by all of a supplier's orders
  promised in that fortnight. Each order now sits it out for a time of its own, from a quarter of
  the shared delay to one and three quarters of it.
- **The size and direction of a wrong bill.** A bill always has at least one unit at one cent or
  more. A box of one unit cannot be billed too few units, so there the price is wrong instead.
- **The wait and the size of a credit.** A bill that is too low gets no credit. A credit is never
  more than the overcharge and never comes before the bill.

## Checks

| The habit a review found | Without habits | With habits |
| --- | --- | --- |
| The commonest delay of a supplier's other orders for that day is this order's delay too (bad fortnights, 300 suppliers) | 77% | 4% |
| A credit takes as long as the supplier's first one, to the day (200 suppliers, 150 bills each) | 100% | 7% |
| A wrong bill is exactly one unit or 5% too high (same bills) | 100% | 16% |
| A credit is the whole overcharge (same bills) | 100% | 80% |

With habits, 27% of the wrong bills are too low, 19% of second boxes never come, and 33% of second
boxes are due more than 14 days after the first. These are numbers from the tests' own made-up
orders and bills, not from a full run.

## What a bad fortnight still gives away

The checks lane found that one late box still names the day of another a little too often: right in 79 of 1,000
cases, against 22 for an honest guess (`docs/realism/LEAKS.md`). We looked for the reason on 48 suppliers and 34
fortnights with twelve orders each (seeds 42, 7, 11 and 23, computed once). Two boxes held up by the same trouble
come on the same day in 3.9% of cases, against 1.5% for the supplier's commonest delay. **It is the short troubles:**

| The trouble holds boxes up for about | Two boxes are late by the same number of days |
| --- | ---: |
| 3 to 7 days | 7.9% |
| 8 to 17 days | 4.5% |
| 18 to 35 days | 2.6% |

**We leave it as it is.** A box that waits about five days can only come on one of a few days, so two of them often
meet. An owner whose supplier was shut for a few days sees the same thing. To take it away, the boxes of one
trouble would have to come on days that have nothing to do with each other, and then it is no shared trouble.

## To switch it on in the runtime

**Done on 28 Dec 2026** as the setting `supplier_habits` (`--supplier-habits`, merged in `9ee649e`). The
list is kept as the record. In `assembly_back_office.py`:

1. Draw `self.habits = {name: supplier_habits(seed, name) for name in suppliers}` behind a new
   option, before `self.suppliers`. With the option off, use `None` for every supplier.
2. Pass `habits=` for the order's supplier to `supplier_terms`, `deliveries`, `billing_rules`,
   `bill_for_receipt` and `scheduled_credit`. Give it to all three billing functions or to none:
   the rules say how often a bill is wrong, and the habits say how.
3. In `_place`, use `habits.net_days` instead of `NET_DAYS`. `interim_settings` writes `net_days`
   to the manifest, so that line has to change with it.
4. For cartons, call `carton_deliveries_by_habit` from `world.carton_habits` instead of
   `carton_deliveries`. In `_ask_for_cartons`, use
   `replace(offer, lead_days=self.suppliers[offer.supplier_id].lead_days)`. Otherwise a carton
   keeps the old delivery time. A carton still has payment days of its own.
5. Write the habits to the private manifest. They are hidden and must never be a model feature.
6. Stop assuming that a wrong bill is too high, or that a credit is for the whole overcharge. The
   books need no change for either. The comments and the integration tests for bills say so today.

## What it does not do

- **No order comes in three boxes.** The purchase ledger (`settle` in `commitments.py`) accepts one
  `/partial` and one `/final` and refuses any other event. `match_invoice` and `bill_for_receipt`
  check for the same two names. So a first box is still followed by exactly one more event, though
  that event may now say that nothing more comes.
- **Without `catalog_habits` one run has four suppliers,** the same four in every store. With it a store buys from
  1 to 6 of 40, and with `many_suppliers` too from 1 to 60 of 400.
- **Bad fortnights start on the same day for every supplier,** and the shared delay is drawn from
  3 to 35 days for all of them.
- **Habits do not change during a run,** and no habit goes with another: a supplier that is often
  late is no more likely to send wrong bills.
- **It does not say that real suppliers are like this.** It only stops them from being all alike.
