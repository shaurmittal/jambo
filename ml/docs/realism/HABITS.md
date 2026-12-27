# What the habits of owners and suppliers do

28 Dec 2026, `--owner-habits` and `--supplier-habits` as wired on `shaurya/wire-habits` at `feea9cd`, before its builder was done. Generated data only. Four runs of 32 stores for 480 days (seeds 42, 7, 11 and 23) with the thirteen settings: without habits, with each one, and with both. Every store is compared with itself. A separate agent recomputed the numbers with its own code.

**In short:** the stores differ much more, none of them breaks, and the largest gap hardly moves.

| 128 stores | Without | Owners | Suppliers | Both |
|---|---:|---:|---:|---:|
| First choices missed, all requests | 13.5% | 14.0% | 14.3% | 15.2% |
| The same, worst store | 25.6% | 35.3% | 28.1% | 35.6% |
| Stores that miss over 30% | 0 | 1 | 0 | 2 |
| Stores at least one point worse / better | | 50 / 48 | 68 / 37 | 68 / 40 |
| Units per item, times the real figure | 13.5 | 13.6 | 12.5 | 13.1 |
| Stores in the real range for weeks without a sale | 0 | 0 | 0 | 0 |

## What holds

- **Off means off.** With both settings off, the four runs have the same fingerprints on `feea9cd` as on `4a1cfc9`.
- **Shoppers do not change.** Visits are the same in every store. Requests change in 42 of 128 stores, because a discount makes a visitor ask more often.
- **The habits show in the tables a store can see:** promised days, late, early and split orders, days to pay, wrong bills, the depth of discounts, the wait before a markdown, and the packs of a first order.
- **The misses follow the owner.** Stores that review their stock less often, or keep a smaller safety margin, tend to miss more (rank correlations 0.37 and -0.34 with the change).
- **Fewer numbers are the same in every store:** five of the recorded ones instead of eight. These are left: the share of returns that can be sold again, the chance of a wrong count at a delivery, the split between theft and damage (two numbers), and how late an entry can be made.

## What to know before using them

1. **The first quarter can be bad.** store-13 of seed 23 misses about 52% in its first quarter with supplier habits, and 30% without. A yearly average hides it. Leave out the first 13 weeks when a model is trained or scored, or start stores with stock that fits their suppliers.
2. **A box can be 157 days late** (63 without habits). A delay of up to 120 days and the wait of a bad fortnight add up. `SUPPLIER-HABITS.md` names only the 120.
3. **Some recorded habits leave no trace.** 84 of 128 owners have a `doubt_days` but no doubts. How often items are counted hardly shows, because a count is only recorded when it finds a difference. We found no trace of the cash an owner keeps back. No model can learn these, so they must not be used as answers to learn.
4. **One supplier can have two payment terms in one store:** its own, and another for cartons. This was so before the habits. No table that a store sees says that an order came in cartons, so it looks like an exception without a reason. It deserves a line in the data card.
5. **A run still has four suppliers,** so 128 stores share 16 sets of supplier habits. Many small runs, or a larger pool of suppliers, are needed for variety here.

All ranges are assumptions of the builders and come from no real store.
