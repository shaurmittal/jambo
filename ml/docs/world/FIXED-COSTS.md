# Rent and wages

Without this setting a store pays for goods and for nothing else. Money piles up, and no decision about it
is hard. With it a store owes rent every month and wages every week or two, whether it sells or not. The code
is `world/fixed_costs.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## What a store draws

The amounts are shares of the **gross margin that the owner expects**: what sales leave once the goods are
paid for. It is worked out once, from the requests the owner reckons with (`traffic_guess`), less what is
usually returned, and what a unit of the opening stock leaves. An owner who expects too many shoppers signs a
rent that is too high.

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Rent, share of the expected margin | None | 5% to 35% | Evenly, in 90% of stores | From a side street to a high street |
| No rent | Every store | 10% of stores | | Some owners own the building |
| Wages, share of the expected margin | None | 5% to 40% | Evenly, in 75% of stores | From one helper on Saturdays to a full team |
| No wages | Every store | 25% of stores | | The family runs the shop |
| Day of the rent | | The 1st in 70% of stores, else the 2nd to the 28th | Evenly | Most rents are due on the 1st |
| Payday | | Every 7 or 14 days | Each as likely, on a weekday of its own | Both are common |
| Hours worked | | 10% more or less at each payday | Evenly | No two weeks are the same |
| Kept out of the money for stock (`set_aside`) | | 0 to all of the next rent and payday | Evenly | From an owner who never thinks of it to a careful one |
| In the bank on the first day (`months_in_bank`) | | 1 to 6 months of these costs | Evenly | From a tight start to a safe one |

Together rent and wages take at most three quarters of the margin the owner expects. Owners do not count
on markdowns or on shoppers who leave with nothing, so a store can still earn less than it owes.

## When a store cannot pay

**The owner pays that bill with money of their own** (`out_of_pocket`). In the books it is a credit: the
bill is gone, and the store's cash stays as it was.

We tried two simpler ways first, over the same 128 stores for a year. The base misses 13.8%.

| Way | First choices missed | Stores that miss half or more | What happened |
| --- | ---: | ---: | --- |
| The rent stays owed, no reserve, returns not counted | 15.2% | 9 | Ten stores fell behind with it. In nine of them a bill was over 60 days late, and most stopped buying for good |
| The owner helps, no reserve, returns counted | 14.8% | 6 | Rent was never late, but about six stores ran dry in their first months |
| **The owner helps, and the store opens with a reserve** | **14.0%** | **1, as without this** | One store needed help, five times |

A real shop in that place might close. No store here can close, and an empty one that stays open for months
would only be bad data.

## One trial in the real runtime

32 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with the thirteen settings
proposed for training, `collections`, all the habits, the calendar and the four newest pieces on. Computed
once, by the session that built this. All store-years reconciled.

| 128 stores | Without | With rent and wages |
| --- | ---: | ---: |
| First choices missed | 13.8% | 14.0% |
| Shoppers who left with nothing | 9.6% | 9.8% |
| Stores that miss over 30% | 3 | 5 |
| Cash in all stores at the end | $87.9M | $69.3M |
| Rent and wages in the year | | $25.3M |

- **101 of the 128 stores ordered for the same amounts every week.** They have money enough, as before.
- **11 stores miss at least one point more, and 2 one point less.** The five hit hardest miss 7 to 12
  points more. Those are the stores where money is now tight, and they are what the setting is for.
- **Most stores are still rich.** No owner takes a salary out, and there are no taxes, loans or
  other bills.

**Rent says something about how busy a store is.** From the opening stock alone a simple rule tells
a store's hidden weekly requests with a usual error of 61%. With the rent and the wages it is 48% (1,556
stores, fitted on half and tried on the other half, computed once). A real owner's rent says the same, so it
is no leak, but it is a reason to keep it out of what a model sees until the founders have thought about it.

## What the runtime has to change to switch it on

Nothing here is wired. The names are those of `assembly.py` and `assembly_back_office.py` at `2d937fc`.

1. **A setting in `WorldOptions`,** off by default: `fixed_costs`. It means nothing without an owner at work.
2. **The draw.** `fixed_costs(seed, store, opening, shoppers, habits=habits)`. `opening` is the range before
   collections, the same rows as for `opening_cash_cents`. With all rows, a longer run would have another
   rent. **Where `operation_rules` allow no returns, pass the shoppers with `return_probability=0`.**
3. **Opening cash.** Add `costs.opening_reserve_cents` after `opening_pack_limit` has been worked out, so that
   suppliers do not agree to other packs.
4. **The evening.** In `_pay_bills`, before the suppliers' bills, post every bill of `bills(seed, store, costs,
   today)`. If the cash covers it, pay it. If not, post `out_of_pocket(bill)`. So nothing here is ever
   carried over to the next day.
5. **The buyer.** Add `costs.set_aside_cents` to `due_cents` where `_ask_the_world` calls `plan`.
6. **The books.** The bills are ordinary `invoice` lines, so no new kind is needed. Their references begin with
   `landlord/` and `staff/`. **Whoever reads invoices as goods has to leave those out** (`audit/attacks.py`
   takes every invoice for a supplier's).
7. **The manifest.** `resolved["fixed_costs"]` with every number of the draw. The amounts are the owner's own
   and are seen in the books. `set_aside` and `months_in_bank` are hidden truth.
8. **Papers and tests.** The data card needs a row, the checks lane has to know the name, and
   `FOR_TRAINING` in `simulate/audit/dice.py` needs it.

## What it does not do

- **Rent never rises,** and nobody is hired or let go when it gets busy.
- **No closing down.** See above. Whether a store may fail is a question for the founders.
- **Only rent and wages.** No taxes, power, card fees, loans or money taken out by the owner.
