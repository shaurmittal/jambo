# Stress tests of the rebuilt world, 1 January 2027

**The question:** does a crude rule win nearly everywhere? If it does, a model trained here learns it, whatever is true outside. The tool is
`scripts/realism_rebuild/stress.py`. It runs the same shops with one decision changed, for a year, with `REBUILT` (`simulate/audit/dice.py`).

**How to read the tables.** "At cost", "26 weeks" and "13 weeks" are the middle change in what a shop earned, in points of its own sales, by how the stock that is left is
valued (`scorecard.py`). "Better" counts the shops that earned more at 26 weeks. Every run was computed once, with 16 shops. **A shop's number moves by a few points for no
good reason, so a difference of one or two points says nothing.**

## First run: seeds 101 and 202, on `eee22d10`

| Changed | At cost | 26 weeks | 13 weeks | Better at 26 weeks | Units | Closed |
| --- | --- | --- | --- | --- | --- | --- |
| as it is | +0.0 | +0.0 | +0.0 | 0 of 16 | +0.0% | 4 |
| never marks down | +2.1 | +0.7 | +0.7 | 11 of 16 | -1.9% | 3 |
| three times the stock | -39.8 | -35.1 | -35.3 | 0 of 16 | -58.3% | 10 |
| tags 10% lower | -3.4 | -1.9 | -1.9 | 4 of 16 | +11.2% | 4 |
| tags 10% higher | +0.5 | -1.0 | -1.0 | 6 of 16 | -16.1% | 3 |
| half the staff hours | +9.5 | +8.5 | +8.5 | 13 of 16 | +0.0% | 1 |
| nobody but the owner | +14.1 | +13.4 | +12.9 | 12 of 16 | -10.4% | 0 |
| six weeks of stock | +4.5 | +5.4 | +4.5 | 13 of 16 | +7.2% | 3 |
| hears more requests | +0.1 | +0.1 | +0.2 | 9 of 16 | +0.6% | 3 |

- **Never marking down** won in 30 of 36 shops by 3.5 points on 31 December, and in 21 of 24 by 1.8 to 4.6 on the joined version. Here it is 0.7 points, in both directions.
- **Triple stock and both price changes lose.** Before the rebuild, prices could be raised for nothing.
- **Sending staff home won everywhere** except in the three family shops, which have nobody to send.

## What we found behind the staff result, and what was done

Two things were outside of what is known about small shops, and one was at its edge (the first row, see the correction in
`docs/world/THIN-FLOOR.md`). Each was measured first, and none was set so that a rule loses.

| Fault | In this world | Outside | Mend | After |
| --- | --- | --- | --- | --- |
| Shoppers noticed the staff only when nobody was free, and extra hours of the owner were free of charge | 10% fewer hours cost 2.3% of the sales (1.2 to 3.5, World lane, a year), 1% in our 120 days | 1.5 to 6.5% (R2-013, R2-014, R7-084) | `thin_floor`, `paid_cover` | About 3.4% in 120 days |
| A loan ate the shop | 5 to 25 of 100 dollars sold, in two shops of five | About 1 to 6, worked out by us from R4-040 and R4-067 | `sound_shops` fits the loan too | 0.6 to 9.6 of what was really sold. Closed in a year: 6 of 24 before, 4 after |
| Wages held the everyday bills | About 26 of 100 dollars sold for staff, 15 for all else | 17 to 20, and 20 to 23 (EM-002, EM-004) | `overheads` | About 20 for staff |

**After all three, 24 shops of seeds 101, 202 and 303** (21 of them established): the middle established shop keeps 6.5 of 100 dollars sold before a loan and the owner's pay (outside 3 to
7), and 5 of 21 lose money (the founders' guide is 1 to 2 of 5). Four of 24 closed within the year. The founders' guide is 11 to 14 of 100 in 16 months, so that may still be too many;
24 shops cannot tell. These are the seeds on which the faults were found.

