# What an owner takes out of the shop to live on

Without this setting no owner is ever paid. Every cent that a shop earns stays in its bank, for stock. So the middle store has 29 weeks of its sales in the bank on the first day and 15 after 16 months (32 stores,
computed once), and an owner hardly ever has to choose what to buy because money is short.

**Every number below is our assumption.** Both founders are asked how many weeks an ordinary shop could pay everything from its bank, and what owners do with the rest.

**It is off by default and not wired yet.** The code is `world/owner_pay.py`. It needs `fixed_costs`.

## How it works

1. **Once a month the owner pays themselves,** on a day of their own, after tonight's bills. The pay is a part of what their own plan leaves: the margin they expect, less rent, wages and the loan.
2. **It is not a bill.** Whoever waits for money comes first. Most owners pay themselves from what is left once every open bill is taken off the balance, and three in ten only take off what is late already. With less than the pay they take what is there, and with nothing they take nothing. No shop closes over it.
3. **A few times a year most owners take home what is over:** the cash, less all that is owed and all that is on order, less a cushion.
4. **An owner who tries to save the shop** ([rescues](RESCUES.md)) may cut their own pay, and takes nothing home meanwhile.

## What an owner draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Pays themselves nothing (`NO_PAY`) | All | 1 in 10 | | A pension, or a partner who earns |
| The pay, of what the plan leaves in a month (`PAY_SHARE`) | | 30 to 100% | Evenly | From one who builds the shop up to one who lives on all of it |
| Pays themselves only from what nobody is owed (`MINDS_THE_BILLS`) | | 7 in 10 | | The others look at the balance, and take the money for next week's bills |
| Never takes home more than the pay (`LEAVES_IT`) | All | 2 in 10 | | They put it into the shop |
| The others look every (`HOME_EVERY_DAYS`) | | 13, 26 or 52 weeks | Each as likely | With the taxes, twice a year, or once |
| The cushion, in weeks of all that the shop pays (`CUSHION_WEEKS`) | | 4 to 26 | Evenly | From one who trusts the next month to one who sleeps badly |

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

- **Money gets short, as it does in shops,** and that is what the setting is for. It makes the world harder: 2.5 points more misses and four more closed shops in 16 months.
- **The money goes down all the time and does not settle.** Half of the stores end with less than two weeks of their sales in the bank. In a second year more would close. **So the founders should see this number before it is switched on.**
  The first day is far too rich (29 weeks), and the last may be too poor.
- **Most of what is taken is the monthly pay:** $10.7M against $1.8M taken home on top. One large store took $7.2M of it, so the sums say little about a usual shop.
- **Why the pay is too much for many:** it follows the owner's plan, and shops earn less than their owners planned.

## What the runtime has to change to switch it on

1. **The setting `owner_pay`** in `WorldOptions`, off by default, only with `fixed_costs`. `resolved["owner_pay"]` holds the draw.
2. **Once per store:** `owner_pay(seed, store_id, left_by_plan_cents)`, where the plan is `(expected_margin(...) - rescues.weekly_cents(costs, loan))` times 365 / 84 (a month has 365 / 84 weeks).
3. **In the evening, after the bills are paid and after an owner's look at the bank (`rescues`), before the orders:**
   - `pay_tonight(rule, today, cash_cents=..., late_cents=..., owed_cents=..., share=...)`.
   - `home_tonight(rule, first_day, today, free_cents=cash less all that is owed and reserved, paid_out_cents=...)`, where the last is all payments of the last 91 days without the owner's own. Not while `trouble.acting`.
4. **In the store's books** both are lines of their own (`owner/pay`, `owner/home`), and no cost of the shop. **They must not count when a table asks whether a shop loses money,** or every owner who lives well has a bad shop.
   The owner's look at the books (`cuts_hours`, `rescues`) leaves them out too.
5. **Papers:** the gate, the dice (`owner-pay-v1/`), and the policy table: what a buying rule earns has to count what went home, or the better rule looks poorer.

## What it does not do

- **The pay never goes up** with a good year, but what goes home does.
- **No taxes.** They are in nobody's bills here.
- **The pay follows the plan and not the shop.** An owner who hoped for too much wants too much. That is meant.
