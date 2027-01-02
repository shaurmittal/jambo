# One person decides how full a shop is

**The setting is `stocks_as_meant`, off by default.** The code is `world/stocks_as_meant.py` and one argument of `sized_range` and `catalog` (`place`). It needs `owner_habits` and `fits_its_sales`.

## What was wrong

**What an owner means to hold made the first day and nothing after it.** The independent checker found that after a year the stock of a shop has nothing to do with it any more: -0.13 in one set of shops and 0.28 in another, where 1 would be full agreement.

I looked at what the stock after a year does go with, in 67 older shops of up to 400,000 dollars (runs of 1 and 2 January on three versions, computed once):

| Weeks of stock after a year, against | Agreement |
| --- | ---: |
| How many shoes the shop has for what it sells | 0.60 |
| How often the owner orders (seldom goes with less) | -0.36 |
| How much spare the owner keeps of a size that sells | 0.20 |
| The weeks the owner means to hold | 0.15 |

The weeks, the number of shoes and the spare were three dice, as if three people ran the shop.

## What it does

An owner has one place among all owners, from the leanest to the fullest. It is the place of the weeks they drew (`cover_weeks`). That is now their place too

- in the number of shoes, between the fewest and the most for a shop of their kind, and
- in the spare they keep of a size that sells (`margin_pct`, 0 to 260).

**No range changes and there is no new number.** Over many shops there are as many wide ranges and as many large spares as before. They are only with other people. How often an owner orders, how long they think a delivery takes and all other habits stay as they were.

## What it changes

120 fresh places (seeds 6701 to 6760), a year, `aa33f17b`, each shop with and without. 43 are older shops of up to 400,000 dollars, 39 of them open in both after a year. Computed once. Before it ran I had written that it must raise the agreement by 0.2, or I would not propose it.

| | Without | With |
| --- | ---: | ---: |
| **What the owner means, against what is there after a year** | 0.04 (-0.27 to 0.36) | **0.33** (0.01 to 0.58) |
| The rise | | **0.29** (0.13 to 0.45) |
| The same on the first day | 0.44 | 0.48 |
| Weeks after a year, the third that means to hold least (11 weeks) | 23.4 | 18.9 |
| The middle third (16 weeks) | 18.8 | 17.1 |
| The third that means to hold most (26 weeks) | 21.8 | 23.9 |
| Stock after a year against the same shop without, middle | | 0.99 (0.94 to 1.04) |
| Pairs sold | | 1.00 (0.99 to 1.02) |
| Sales | | 1.00 (0.97 to 1.03) |
| Closed in the year | 4 of 43 | 4 of 43 |

## What it does not do

- **It does not keep a lean shop lean.** Who means to hold 11 weeks still ends the year with 19, where it was 23. The growth of the first year is another question.
- **It is no full agreement and should not be.** Real owners miss their own aim too. How far, nobody here knows.
- **A careful owner no longer keeps more spare for being careful** (`owner_types.py` leaned on that habit). The spare goes by how full they want the shop.
- Larger shops, new openings and a second year were not run.

**What real shop data would settle it:** the weeks of stock that a few pilot owners say they aim for, beside what their records show over a year.
