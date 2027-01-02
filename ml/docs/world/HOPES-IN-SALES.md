# A new owner hopes for sales, and not for people who ask

**The setting is `hopes_in_sales`, off by default.** The code is `world/hopes_in_sales.py`. It needs `new_openings` and `plans_by_sales`.

## What was wrong

**No new owner ever sold what they had planned.** In 21 new openings of up to 800,000 dollars all 21 sold less in their first year, and the middle one sold 0.47 of its plan. After four years 5 of 21 were still open. In the US about 53 of 100 new shoe firms are (R4-037).

A shop here sells about half of what it is made to be asked for: some never come, some look at the wall and leave, some find their size gone ([FITS-ITS-SALES.md](FITS-ITS-SALES.md)). Older owners know that since `fits_its_sales` and [`plans_by_sales`](ONE-PLAN.md). New ones were left out, because "their owners signed for what they hoped". But that half is how this world counts and no hope. No landlord and no bank agrees on people who ask and do not buy. What a new owner really hopes too much is drawn already, and comes on top: a guess of half to twice as many shoppers, and a poorer eye.

## What it does

For a new opening only:

| What | How |
| --- | --- |
| The plan: goods of a week, the money it begins with, the owner's pay, what the brands expect | Times 0.5, as in older shops (`SOLD_OF_ASKED`) |
| The first stock | As many weeks as were drawn, of what the shop sells |
| The rent | What was agreed on hopes, times 0.45, the share of older shops (`SELLS` times `REALLY_SELLS`) |
| Staff, small bills, loan | Times 0.73, as in older shops (`REALLY_SELLS`) |
| The owner's hope and the eye | As before |

**There is no new number in it.** Older shops are the same to the last pair.

## What it changes

160 places (seeds 6501 to 6540), four years, `3cd73bad`, each shop with and without. 21 are new openings of up to 800,000 dollars. Computed once. One more new opening became another shop with the setting, because of the line for the smallest shop, and is left out. The same places on `4ea005a5`, without the setting, were the reason to build this, so the gain is measured on shops that were known to do badly.

| | Without | With | Real |
| --- | ---: | ---: | ---: |
| Sold less than planned in the first year | 21 of 21 | **13 of 21: 62%** (41 to 79) | about 62% |
| Sold of the plan, middle shop | 0.47 | 0.78 | |
| Closed in year 1 | 3 of 21: 14% | 3 of 21: 14% (5 to 35) | 19% |
| Closed in year 2, of those still open | 7 of 18: 39% | 6 of 18: 33% (16 to 56) | 16% |
| Closed in year 3 | 4 of 11: 36% | 4 of 12: 33% (14 to 61) | 14% |
| Closed in year 4 | 2 of 7: 29% | 0 of 8 (0 to 32) | 10% |
| **Open after four years** | 5 of 21: 24% (11 to 45) | **8 of 21: 38%** (21 to 59) | 53% |
| Sales of the first year against the same shop without it, middle | | 0.96 | |

The real closings are R4-037: US shoe firms by age. The 62% are US founders of all trades who really opened (Cassar 2010, Strategic Management Journal). **That paper was read only as a search engine quotes it,** because its page is closed to the machine that looked. Somebody should check it. It was used to look at the result, and no setting comes from it.

## What it does not show

- **That as many close as in life.** 38 of 100 open and not 53. With 21 shops that can be luck, and years two and three look too hard in both columns.
- **That closings fall with age.** Three in the first year and none in the fourth, but the two years between are the worst. 21 shops cannot say more.
- **That 62 beside 62 is more than luck.** With 21 shops anything from 41 to 79 fits.
- New openings over 800,000 dollars were not run.

**What real shop data would settle it:** what a pilot owner wrote in the plan for the bank or the landlord, beside the sales of the first year.
