# Owners who try to save the shop

**Design, 29 December 2026. Nothing is built yet.** Ishnoor asked for it: "Each owner should also do only a few of these, with different owners having different personalities like how some
get paranoid, some would react too late, and some efforts would fail, etc. Every rescue effort obviously shouldnt work, since then the data would be too rosy."

**Every number below is our assumption.** Ishnoor's answers of 29 December are a guide to how wide the ranges have to be, and nothing is fitted to the surveys they name.

The setting is `rescues`, off by default. It needs `fixed_costs`. The code will be `world/rescues.py`.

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
- After the first efforts the owner goes on looking. While it is still bad they begin the next one. After two good looks in a row they stop what can be stopped.

## What they try

Each owner has a list of their own: 1 or 2 quick efforts, then 1 to 3 hard ones, in an order of their own. **Nobody has all of them.** The quick ones come first because they need no hard talk.

| | What the owner does | How it can fail | Dice for the outcome? | Who builds it |
| --- | --- | --- | --- | --- |
| **Quick** | | | | |
| `loan` | Asks the bank for 1 to 4 months of rent and wages, to pay back with interest in 12 to 36 months | The bank says no, more often to a shop with late bills. Or it only puts the end off | Yes, for the bank's answer | World lane |
| `sale` | 15 to 35% off everything for 3 to 14 days, up to three times | Sells at a loss what would have sold anyway, and people learn to wait | No | World lane |
| **Hard** | | | | |
| `freeze` | (a) No new shoe, and a refill only of what sold in the last weeks | The good sizes run out too | No | World lane |
| `clear` | (b) What is quiet is marked down sooner and deeper | Nobody wants it, or the margin goes | No | World lane |
| `narrow` | (c) Drops the slowest 10 to 30% of the shoes at once | Drops one that would have sold | No | World lane |
| `light season` | (d) Buys 40 to 70% of what they would for a season, and refills what sells | The supplier has none left, or it comes too late | No | World lane |
| `ask for time` | (e) Asks the landlord and the suppliers | They say no, or it only puts the bill off | Yes | Integrator's helper |
| `win back` | (f) Messages and small events | It costs money and hardly anybody comes | Yes | Integrator's helper |
| **The end** | | | | |
| `close` | (g) One owner in five closes on purpose when the list is spent and it is still bad: 4 to 8 weeks of sale, then shut | | No | World lane |

- **Own savings are there already** (`fixed_costs`: half of the owners have some, and pay with them what the shop cannot). Less pay for the owner is not, because no owner here draws a wage. That stays out.
- **`cuts_hours` stays as it is, beside this.** It is a habit of its own with its own looks. Three owners in ten never look at the books there, and here 15 in 100 act late. That is no contradiction:
  who looks at the bank balance does not have to lay out the books.

## Where the code goes

- **`world/rescues.py`, pure and without state of the store:** the draw (`rescues(seed, store_id, owner)`), what the owner knows of their own trouble (`Trouble`: bad looks, good looks, what was begun and when,
  what is on), and one function that takes it from one look to the next. The runtime keeps the `Trouble` and asks what is on.
- **One look, one set of sums.** The runtime counts what was earned and owed from the first day on, and each rule takes the difference to its own last look. So `cuts_hours` and this one go by the same
  books, also when they look on other days.
- **For the helper: `world/asks_for_time.py` and `world/wins_back.py`.** Each has a draw per store, and pure functions of the seed, the store and the day. Neither decides when it begins or ends: that is `Trouble`.
  - `asks_for_time`: what a landlord, or one supplier, answers to an owner who asks on this day: no, or so many days more. The rent comes later and is not less. A shop that was late before hears no more often.
  - `wins_back`: what it costs in a month, as a bill, and what it adds to the visits: 0 for many, at most a tenth, and fading once it ends.

## What the checks lane counts

Of the shops that lose money: how many try something, and what; how many earn again after it; **how many of the same shops earn again without the setting;** how many were made worse; how many close, and how
many on purpose. The same world with and without the setting answers all of it.

## What it will not do

- **No owner learns.** The second time goes like the first.
- **No owner sells the shop, moves, or changes what kind of shop it is.**
- **Shoppers do not know that a shop is in trouble.**
