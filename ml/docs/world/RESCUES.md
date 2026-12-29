# Owners who try to save the shop

**Built on 29 December 2026, off by default, and not wired yet.** Ishnoor asked for it: "Each owner should also do only a few of these, with different owners having different personalities like how some
get paranoid, some would react too late, and some efforts would fail, etc. Every rescue effort obviously shouldnt work, since then the data would be too rosy."

**Every number below is our assumption.** Ishnoor's answers of 29 December are a guide to how wide the ranges have to be, and nothing is fitted to the surveys they name.

The setting is `rescues`. It needs `fixed_costs`, and it goes best with [`owner_pay`](OWNER-PAY.md): without that, shops have so much money in the bank that it hardly ever runs out.
The code is `world/rescues.py`, with [`asks_for_time.py`](ASKS-FOR-TIME.md) and [`wins_back.py`](WINS-BACK.md) for two of the efforts.

## What an owner sees

Two things, and both are the store's own:

1. **The bank balance,** as weeks: the cash less every bill that is late, over what the store owes in a usual week (rent, wages and loan).
2. **The books since the last look:** earned (sales less refunds, less what those goods cost) and owed, as `cuts_hours` has them.

Never why the shop loses money, who left with nothing, or how it was drawn. So an owner on a street that lost its people tries the same things as one who bought badly, and mostly in vain.

## Four kinds of owner

| | Of 100 | Looks every | Acts when the cash covers fewer weeks than | Or after so many bad looks in a row | Begins at once |
| --- | ---: | --- | --- | --- | --- |
| **Paranoid** | 8 | 7 to 14 days | 8 to 20 | 1 | 2 or 3 efforts |
| **Early** | 20 | 7 to 28 days | 4 to 10 | 2 to 3 months of them | 1 or 2 |
| **When they must** | 57 | 28 to 35 days | 1 to 4 | 3 to 6 months of them | 1 |
| **Late** | 15 | 28 to 91 days | 0: something is late already | Never | 1 |

- With `owner_types` a careful owner is more often an early one and a careless one more often late.
- **A quiet season looks like a loss, and a good one hides a loss.** Nobody corrects for that. So the paranoid act without need, and most others notice late.
- **The four shares are averages.** Each run draws its own around them (each times 0.5 to 1.5, then made to add up), for Ishnoor's numbers are no fixed values.
- After the first efforts the owner goes on looking. While it is still bad they begin the next one. After two good looks in a row they stop what can be stopped.
- **Nobody tries the same thing again for half a year,** but for a sale, which comes up to three times in a year. Nobody asks a bank twice.

## What they try

Each owner has a list of their own: 1 or 2 quick efforts, then 1 to 3 hard ones, in an order of their own. **Nobody has all of them.** The quick ones come first because they need no hard talk.
The dice of a failure are only thrown where somebody else answers. Everything else succeeds or fails by what happens in the shop.

| | What the owner does | How it can fail | Dice for the outcome? | Who builds it |
| --- | --- | --- | --- | --- |
| **Quick** | | | | |
| `own pay` | Pays themselves 0 to 70% of what they did, and takes nothing home | It is too little | No | World lane |
| `loan` | Asks the bank for 1 to 4 months of rent and wages, to pay back in 12 to 36 months with 5 to 20% a year on all of it | The bank says no, more often to a shop with late bills. Or it only puts the end off | Yes, for the bank's answer | World lane |
| `sale` | 15 to 35% off everything for 3 to 14 days | Sells at a loss what would have sold anyway, and people learn to wait | No | World lane |
| **Hard** | | | | |
| `freeze` | (a) No new shoe, and a refill only of what sold in the last weeks | The good sizes run out too | No | World lane |
| `clear` | (b) What is quiet is marked down sooner and deeper: 30 to 70% off after 14 to 60 days without a sale of any size | Nobody wants it, or the margin goes | No | World lane |
| `narrow` | (c) Drops the slowest 10 to 30% of the shoes at once | Drops one that would have sold | No | World lane |
| `light season` | (d) Buys 40 to 70% of what they would for a season, and refills what sells | The supplier has none left, or it comes too late | No | World lane |
| `ask for time` | (e) Asks the landlord and the suppliers | They say no, or it only puts the bill off | Yes | Integrator's helper |
| `win back` | (f) Messages and small events | It costs money and hardly anybody comes | Yes | Integrator's helper |
| **The end** | | | | |
| `close` | (g) One owner in five closes on purpose when the list is spent and it is still bad: 4 to 8 weeks of sale, then shut | | No | World lane |

- **Own savings are there already** (`fixed_costs`: half of the owners have some, and pay with them what the shop cannot).
- **`cuts_hours` stays as it is, beside this.** It is a habit of its own with its own looks. Three owners in ten never look at the books there, and here 15 in 100 act late. That is no contradiction:
  who looks at the bank balance does not have to lay out the books.

## One trial

32 stores (8 of each of the seeds 42, 7, 11 and 23) for 480 days from 5 January 2026, with every setting that was wired at `1f1b3cd` but `one_back`, so without `fair_beliefs` and with the older range of
`baskets`. A changed copy of the runtime did what the last section asks for, but `win back` had no effect. Computed once, by the session that built this.

| 32 stores | As they are | With `owner_pay` | With `rescues` too |
| --- | ---: | ---: | ---: |
| In the bank, in weeks of its sales, middle store: day 0 | 29 | 29 | 30 |
| Day 240 | 23 | 11 | 12 |
| Day 479 | 15 | 1.7 | 2.0 |
| Closed for good | 1 | 5 | 4 |
| Lose money over the whole run, before what the owner takes | 10 | 13 | 11 |
| Units sold | 419,236 | 405,331 | 410,469 |
| First choices missed, average store | 25.9% | 28.4% | 28.1% |
| Stores that miss over 40% | 1 | 3 | 3 |
| Bills that owners paid out of their own pocket | $200 | $697,000 | $495,000 |

**21 of the 32 owners tried something:** 13 because of the books and 8 because of the bank. Without `owner_pay`, in an earlier version of the draws, it was 15 because of the books and 2 because of the bank.
They held 26 sales and cut their own pay 18 times. Nine asked a bank, and four got a loan.

- **It saves few shops.** Two that would have closed were still open at the end, both on a loan (stores 3 and 6 of seed 42). One owner closed on purpose a shop that would have been open (store 5 of seed 7). Two closed in spite of what they
  tried, and one had tried nothing but a loan that it did not get.
- **None got well.** 17 of the 21 lost money in the last 120 days, or had closed, without the setting. With it none of the 17 earned money in those days.
- **Over the whole run 6 of the 21 did better for it, 12 did worse and 3 the same,** before the money for a loan is counted. Sales at a low price and interest cost more than they bring.
- **Why so few:** in this world most shops lose money because their rent and wages are too high for what they sell, and none of these efforts changes that. Only `cuts_hours` does, for the wages. **Ishnoor wanted it not to be rosy. It may be too dark now,
  and that is for the founders to say.** Nothing was tuned.

## What the runtime has to change to switch it on

Written against `assembly_back_office.py` at `1f1b3cd`. A changed copy of it did all of this but `win back` for the trial.

1. **The setting `rescues`** in `WorldOptions`, off by default. It means nothing without `fixed_costs`. `resolved["rescues"]` holds the draw.
2. **Once per store:** `rescues(seed, store_id, owner)`, and an empty `Trouble()` that the runtime keeps from one evening to the next.
3. **The books from the first day on.** Count what was earned and what was owed and never set it back. `cuts_hours` and this rule each take the difference to their own last look.
4. **The look, on each evening on which `looks_at_the_bank` says so,** after tonight's bills are paid and before the owner orders:
   - `late_cents` is every bill whose day has come and that is not paid, suppliers included, as `payable_cents` has it.
   - `weeks_left(cash_cents=..., late_cents=..., a_week_cents=weekly_cents(costs of today, what the bank gets a month))`.
   - `look(rule, trouble, today, weeks=..., left_cents=..., cannot=...)` answers with the new `Trouble` and what begins tonight. `cannot` is what would do nothing tonight, and the owner may come back to it later: `narrow` while
     `narrowed(rule, items)` is empty (as in the first eight weeks of a run), `clear` without markdowns, `sale` without campaigns, `loan` for a shop without rent and wages, `own pay` for an owner who has none.
5. **What begins tonight:**
   - **`loan`:** `bank_says_yes(...)`, then `loan(rule, monthly_cents)`. The money comes in tonight, with a line of a kind of its own in the books (like `clearing`), never as a sale. The bill of each month begins
     with `bank/`, so that it comes first, for `loan_payments` months. It counts in `weekly_cents` from then on.
   - **`sale`:** `sale_on_everything(...)` joins the campaigns. **`close`:** `closing_sale(...)` does.
   - **`narrow`:** `narrowed(rule, items)` tonight, with the items that `range_drops` goes by. What it names is dropped like anything else.
   - **`ask for time`:** `more_days` for everybody with a late bill, the oldest first, and always for the landlord. A yes is for all unpaid bills of that party, and for the next rent if the landlord is owed nothing. A bill counts as late
     here if its day was before today.
6. **While it is on** (`trouble.on`): `what_to_buy(rule, on, line, closing=trouble.closes is not None)` for every line before `plan`. With `clear`, what `cleared(rule, sizes)` names is marked down at least that much, for as
   long as it is on. A tag stays when it ends. With `light season`, a seasonal shoe that sells fast is refilled as if it were one of the exceptions (`is_refilled`). With `win back`, `win_back_bills` and `visits_factor`, with
   the two days of `trouble.since("win back")`;
   while an older one fades, the larger of the two factors. With `own pay`, `pay_tonight(..., share=rule.own_pay)`.
7. **The end on purpose** comes only while money is short, and half a year after the first effort at the earliest (`TRIES_FOR_DAYS`). It comes before the list begins again. The store closes for good on the evening of `trouble.closes`, like one whose landlord has waited too long.
8. **What the records show:** the loan, the bills and the sale are in the store's own books and prices. **Why** is hidden: `Trouble`, the draw, and who closed on purpose. None of it is ever a feature.
9. **Papers.** The gate, the dice in `simulate/audit/dice.py` (`rescues-v1/`, `rescues-bank-v1/`, `rescues-shares-v1/`, which every store of a run throws alike on purpose, and those of the two other files), and the policy table: what an owner tries goes by how their shop does, so
   two buying rules no longer have the same sales and markdowns, and with `win back` not the same shoppers.

## What the checks lane counts

Of the shops that lose money: how many try something, and what; how many earn again after it; **how many of the same shops earn again without the setting;** how many were made worse; how many close, and how
many on purpose. The same world with and without the setting answers all of it.

## What it will not do

- **No owner learns.** The second time goes like the first.
- **Few get a lower rent** ([LOWER-RENT.md](LOWER-RENT.md)). Most shops whose rent is too high for their street stay in trouble.
- **Who narrows the range does not buy deeper of the rest on purpose.** The money that is freed goes there by itself, as far as the owner's rules ask for it.
- **No owner sells the shop, moves, or changes what kind of shop it is.**
- **Shoppers do not know that a shop is in trouble.**
