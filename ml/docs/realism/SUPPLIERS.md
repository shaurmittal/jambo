# How many suppliers do we need, and how do we get them

Taken over from Codex on 28 Dec 2026. Measured only, nothing was changed. **Draft: a second person's recount is still to come.**

**In short:** four large runs hold 16 suppliers. Fifty runs of 80 stores hold 200, for the same 4,000 stores, and need no new code in the world.

## Why it is so few

Every style goes to one of four suppliers (`world/catalog.py`), and a supplier's terms depend only on the seed and its name. So a run has four suppliers, whether it has 32 stores or 1,000. The 4,000 stores of our four large runs all buy from the same 16.

What a supplier is like: days to deliver (7, 14 or 28), pack (1, 6 or 12) and trouble (none, some or much). That makes **27 kinds of delivery**. How its bills go wrong gives 109 kinds, so 2,943 together.

**The four development seeds have 14 of the 27 kinds of delivery.** There is no supplier with 7 days and single units that never has trouble, and none with 28 days and packs of 12 that has much trouble. A model has never seen those.

## What more seeds give

Worked out from the chances, without running a seed. The total number of stores can stay 4,000.

| Seeds | Stores in each | Suppliers | Kinds of delivery, of 27 (expected) | Chance to have all 27 | Kinds with bills, of 2,943 (expected) |
|---:|---:|---:|---:|---:|---:|
| 4 | 1,000 | 16 | 12 | 0% | 16 |
| 10 | 400 | 40 | 21 | 0% | 38 |
| 25 | 160 | 100 | 26 | 52% | 90 |
| 50 | 80 | 200 | 27 | 99% | 169 |
| 100 | 40 | 400 | 27 | 100% | 311 |

## It is not only suppliers

Weather, trends and the mood for cheap or dear goods are drawn for a seed and one of four time zones. So four seeds have 16 such histories between them, and fifty seeds have 200. With 1,000 stores in a run, about 250 share one history, and they are less different than they look.

## What we suggest

1. **At least 50 seeds with 80 stores each,** in place of a few seeds with 1,000.
2. **Split by seed for training and testing, never by store.** Two stores of one seed share suppliers, weather and trends.
3. **The gate has to judge many small runs together.** Today it judges each run alone, and a run of 80 stores is small for some rows. That is work for this lane.

**What this does not solve.** 200 suppliers are still drawn from three delivery times and three packs. More seeds mix them better, and do not add a supplier with 10 days. For that the terms have to come from a range ([`RANDOMISATION.md`](RANDOMISATION.md)). Not measured yet: whether many small runs take longer to make than a few large ones.
