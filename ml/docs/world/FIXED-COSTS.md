# Rent and wages

Without this setting a store pays for goods and for nothing else. Money piles up, and no decision about it
is hard. With it a store owes rent every month and wages every week or two, whether it sells or not,
**and it can go broke and close.** The code is `world/fixed_costs.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## What a store draws

The amounts are shares of the **gross margin that the owner expects**: what sales leave once the goods are
paid for. It is worked out once, from the requests the owner reckons with (`traffic_guess`), less what is
usually returned, and what a unit of the opening stock leaves. An owner who expects too many shoppers signs a
rent that is too high.

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Rent, share of the expected margin | None | 5% to 45% | Evenly, in 90% of stores | From a side street to a high street |
| No rent | Every store | 10% of stores | | Some owners own the building |
| Wages, share of the expected margin | None | 5% to 55% | Evenly, in 75% of stores | From one helper on Saturdays to a full team |
| No wages | Every store | 25% of stores | | The family runs the shop |
| Day of the rent | | The 1st in 70% of stores, else the 2nd to the 28th | Evenly | Most rents are due on the 1st |
| Payday | | Every 7 or 14 days | Each as likely, on a weekday of its own | Both are common |
| Hours worked | | 10% more or less at each payday | Evenly | No two weeks are the same |
| Kept out of the money for stock (`set_aside`) | | 0 to all of the next rent and payday | Evenly | From an owner who never thinks of it to a careful one |
| In the bank on the first day (`months_in_bank`) | | 0 to 6 months of these costs | Evenly | From nothing to a safe start |
| Money of the owner's own (`own_money_months`) | | None in 50% of stores, else 1 to 12 months of these costs | Evenly | Many have put in all they have |
| How long a landlord and a staff wait (`patience_days`) | | 30 to 90 days | Evenly | From one missed rent to three |

Together rent and wages take at most all of the margin the owner expects: nobody opens a shop that
loses money by their own plan, but some leave nothing over. Owners do not count on markdowns or on
shoppers who leave with nothing, so a store can earn less than it owes.

## How a store goes broke

1. **A bill is due that the cash does not cover.** An owner who has money of their own pays it
   (`out_of_pocket`). In the books it is a credit: the bill is gone, and the store's cash stays as it was.
2. **Without that money the bill stays owed.** It comes before everything else, so the owner cannot order,
   the shelves empty, and sales fall further.
3. **Once the oldest one is as late as the landlord or the staff will wait, the store closes for good**
   (`closes_down`).

Shaurya pointed out on 28 December that stores that go broke are data that matter. An owner on that way is
who Jambo has to warn. The first version had no end. There, 9 of 128 stores ran out of money and stayed open
with empty shelves for months, which no real shop does, and the rent did not count what shoppers bring back.
The second had an owner who always paid, and no store could fail. Both are gone.

## One trial in the real runtime

32 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, with the thirteen settings
proposed for training, `collections`, all the habits, the calendar and the four newest pieces on. Computed
once, by the session that built this. All stores reconciled.

| 128 stores | Without | With rent and wages |
| --- | ---: | ---: |
| Stores that close | 0 | 4 |
| Stores where the owner helps out | 0 | 4 |
| First choices missed | 13.2% | 13.7% |
| Shoppers who left with nothing | 9.3% | 9.7% |
| Stores that miss over 30% | 3 | 9 |
| Stores that miss over 50% | 0 | 4 |
| Cash in all stores at the end | $101.0M | $66.1M |
| Rent and wages owed in the 480 days | | $42.2M |

**The way down can be seen.** First choices missed in the four stores that close, by four weeks before the end:

| Store | Closes on day | 29 to 32 weeks before | 21 to 24 | 13 to 16 | 5 to 8 | Last 4 weeks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seed 42, store-31 | 317 | 24% | 58% | 70% | 78% | 75% |
| Seed 11, store-21 | 416 | 34% | 78% | 89% | 100% | 98% |
| Seed 7, store-23 | 240 | 8% | 2% | 5% | 24% | 40% |
| Seed 11, store-10 | 448 | 42% | 42% | 52% | 35% | 57% |

- **99 of the 128 stores ordered for the same amounts every week.** They have money enough, as before.
- **18 stores miss at least one point more, and 1 one point less.**
- **Four in 128 is what the ranges give. We did not aim for it.** We widened the two shares once, because
  a plan may leave nothing over, and measured after that. Whether so few is right is for the founders.
- **Most stores are still rich.** No owner takes a salary out, and there are no taxes, loans or
  other bills.

**Rent says something about how busy a store is.** From the opening stock alone a simple rule tells
a store's hidden weekly requests with a usual error of 61%. With the rent and the wages it is 49% (1,556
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
4. **The evening.** In `_pay_bills`, post every bill of `bills(seed, store, costs, today)`. If it is more than
   the cash, and not more than what is left of `costs.own_money_cents`, post `out_of_pocket(bill)` and take it off
   what is left. All other rent and wages go to the front of the unpaid bills, before the suppliers'.
5. **The end.** After the payments ask `closes_down(costs, today, oldest_due)`. From the next morning there are no
   shoppers, no orders, no bills and no deliveries. **There should be no rows either.** A day with no sales in a
   store that is gone is not a day without demand, and a model would learn that it is. A hidden table, or the
   manifest, says which store closed and when. The scoring has to leave out what comes after.
6. **The buyer.** Add `costs.set_aside_cents` to `due_cents` where `_ask_the_world` calls `plan`.
7. **The books.** The bills are ordinary `invoice` lines, so no new kind is needed. Their references begin with
   `landlord/` and `staff/`. **Whoever reads invoices as goods has to leave those out** (`audit/attacks.py`
   takes every invoice for a supplier's).
8. **The manifest.** `resolved["fixed_costs"]` with every number of the draw. The amounts are the owner's own
   and are seen in the books. The other shares, months and days are hidden truth.
9. **Papers and tests.** The data card needs a row, the checks lane has to know the name, and
   `FOR_TRAINING` in `simulate/audit/dice.py` needs it.

## What it does not do

- **Rent never rises,** and nobody is hired or let go when it gets busy.
- **A store that closes just stops.** No sale of the last stock, no news of it beforehand, and what it owes
  stays owed. In our trial, goods still on the way were not looked at.
- **Only rent and wages.** No taxes, power, card fees, loans or money taken out by the owner.
