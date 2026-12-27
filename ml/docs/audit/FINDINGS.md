# Findings of the audit lane

One row per finding. "Computed once" unless it says otherwise. All runs: 32 stores, 365 days from 2026-01-05, the thirteen settings, seeds 42, 7, 11 and 23 (development seeds, never test seeds).

## Side doors: an engineer's fix

| # | What, in plain words | The number | Seeds | Whose file | State |
|---|---|---|---|---|---|
| S1 | **A small seed can be found by trying numbers.** With it and the code, every hidden row can be made again | The seed is the only match below 100,000, found in about a second | all four | How runs are made (Shaurya's session) | Left as it is: known since the first audit. Seeds for training and testing have to be large random numbers |
| S2 | **Two runs of one seed name each other's lost shoppers** | Against the same stores under `last_month`: 21% of lost shoppers named, 93.5% of the names right. Under `weeks_of_stock`: 31%, 98.1% right | 42. The third audit has all four | The loader that will feed a model (Shaurya's session) | Open: `exports_that_share_a_seed` finds such pairs, and nothing calls it yet |
| S3 | **When a supplier is in trouble, one late box tells the exact day all the others come** | Right to the day for 82%, 80%, 80% and 79% of the late orders it speaks about (517, 1,074, 203 and 184). The commonest lateness of all other suppliers and fortnights is right for 0.2%, 1.1%, 31% and 0%. It speaks about 0.5% to 2% of orders | all four | `world/network.py` | Open, known since the second audit (habit E) |

**Tried again and closed:** gaps in the row numbers at any moment, order of rows in a file, rows that point at something not yet visible, a cut at the exact moment a late sale is keyed in, a stock record or a bank balance that moves without a visible reason, hidden words or columns, and fits that look for lost shoppers or second choices in row numbers, clock digits, the books, orders and counts.

**Not a side door after all:** the owner pays for the units that really came while the stock record stays wrong. But the units ordered less the units cancelled already say the same in 99.3% to 99.8% of those deliveries, and a store has both. What stays odd is that an owner who knows does not correct the record (habit F of the third audit).
