# Can we say what a store lost while an item was out?

Taken over from Codex on 28 Dec 2026, for the inventory audit. **In short: we can estimate how many requests a store could not fill. We cannot say how many of those were lost sales.**

Measured on 128 made-up stores (seeds 42, 7, 11 and 23, 480 days, twelve settings, the first 90 days left out). There we know what every shopper wanted. The ratios are not proven for real stores.

## The three rules

All use the store's own records only. The rate of an item is its units sold divided by its days in stock.

- **Simple.** A day is out when the record says 0 at closing and nothing was sold. Rate times days out.
- **By the hour.** Also counts a day on which the item sold out: the part of the opening hours after its last sale.
- **By the hour, with a nearby rate. This is the one we suggest.** The rate comes from the 60 days before and after each day, and from the whole period when the item was in stock for fewer than 14 of those days.

| | Simple | By the hour | By the hour, nearby rate |
|---|---:|---:|---:|
| Estimate over the true number of unfilled requests, all stores together | 0.50 | 0.57 | **0.70** |
| The middle store | 0.59 | 0.64 | **0.83** |
| 9 of 10 stores are between | 0.32 and 0.90 | 0.39 and 0.94 | 0.51 and 1.14 |
| Stores within 25% of the truth, of 128 | 23 | 33 | **83** |
| Stores where it is more than 25% too high | 0 | 0 | 3 |
| Stores where it is over twice the shoppers who left with nothing | 15 | 18 | **30** |

**Read the last row.** A better estimate of unfilled requests is a worse estimate of lost sales. An unfilled request is not always lost: many shoppers take something else, from none of them to over 90% by store, and the records do not show it.

## Why the simple rule is low

Of the 92,402 requests it misses:

- **28%** came after the item had sold out during the day.
- **31%** came on days that were out, in the item's own busy time. Items run out when they sell fast, and an average over the year hides that.
- **15%** came where the record said there was stock at closing and the shelf had run empty or was empty all day. No sum finds those. A count does.
- **The rest** is days on which a piece came in and went out again, and stores that were busier on those days.

## What the audit should say

- Call the line **"Requests you could not fill (estimate)"** and never "lost sales".
- With money: "worth up to $X at your prices, if none of them bought something else".
- With the suggested rule: "In our simulated stores this usually found between half and all of the true number, and in a few stores it was too high."
- Always: "It cannot see items your system says you have but that are not on the shelf. A count finds those."
- Without sale times or opening hours, count half a day for a day on which an item sold out.

## How this was checked

Two separate programs gave the same totals and the same counts of stores for all three rules. The split of the reasons and the half-day rule were worked out once, by the separate checker. About 30 variants were tried on these stores, so a real store will probably look somewhat worse. The 60 days and the 14 days must not be tuned further on this data.
