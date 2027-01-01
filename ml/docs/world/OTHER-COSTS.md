# Money that leaks away

With `other_costs` a store also pays a loan, card fees and freight, and its rent goes up. Off by default. It does
nothing without `fixed_costs`. The code is `world/other_costs.py`. Both founders asked for it on 28 December 2026.

**Every number is our assumption.** None was measured in a store, and none comes from a dataset.

## Why

With rent and wages alone most stores still get rich, so few of their orders are hard
([FIXED-COSTS](FIXED-COSTS.md)). Real shops name debt, card fees, freight and rising rents as what wears them
down.

## What is drawn

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Card fees | 1% to 3.5% of all sales | Evenly | From a cheap terminal to a dear one. The few who pay in cash are in it |
| No freight | 30% of stores | | Their suppliers pay it |
| Freight | 1% to 8% of what the goods cost | Evenly, in the others | From one big box to many small ones |
| A loan | 40% of stores | | Many opened on borrowed money |
| Loan payment | 3% to 20% of the margin the owner expects, a month | Evenly | From a small rest to one that hurts. Interest is in it |
| Payments still to come | 6 to 60 | Evenly | From nearly done to just begun |
| Rent that stays | 20% of stores | | A long lease, or a kind landlord |
| Rent goes up by | 1% to 10% a year | Evenly, in the others | On the first of one month, the store's own |

**Together with rent and wages it can be more than the owner expects to earn.** Nobody plans that, but shops do
end up there.

## How it works

1. **Fees and freight** come on the first of the month, for what was sold and what came in since the last bill.
   A refund gives no fee back.
2. **The loan** is due on one day of the month until it is paid off.
3. **The rent** goes up on each lease day after the run began. What the owner keeps for the next rent goes with it.
4. **All of it is paid before any supplier,** as rent and wages are. The owner's own money helps out here too.
   A store that stays behind for as long as `patience_days` closes for good.

## What it leaves out

- **With `sound_shops` the loan is another one:** 0.5 to 7% of the sales, likeliest 2%, for the same shops (`world/sound_shops.py`). Without it, it takes 5 to 25%
  of the sales of a shop that has one, which no bank would have lent (seen on 1 January 2027, 24 shops of seeds 101, 202 and 303).
- **No new loans** during the run, and no cash advances.
- **No tax,** and no salary for the owner.
- **The owner does not raise prices** because of any of this.

## What is hidden

The draw is in the manifest. The bills are in the store's own `postings`, with a `reference` that begins with
`bank/` or `carrier/`, because a real owner knows them.
