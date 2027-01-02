# A new owner hopes for sales, and not for people who ask

**The setting is `hopes_in_sales`, off by default.** The code is `world/hopes_in_sales.py`. It needs `new_openings` and `plans_by_sales`.

## What was wrong

**No new owner ever sold what they had planned.** In 22 new openings of up to 800,000 dollars all 22 sold less in their first year, and the middle one sold 0.45 of its plan. After four years 6 of 22 were still open. In the US about 53 of 100 new shoe firms are (R4-037).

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

160 places (seeds 6501 to 6540), four years, `3cd73bad`, each shop with and without. 22 are new openings of up to 800,000 dollars. Computed once. The same places on `4ea005a5`, without the setting, were the reason to build this, so the gain is measured on shops that were known to do badly.

| | Without | With | Real |
| --- | ---: | ---: | ---: |
| Sold less than planned in the first year | 22 of 22 | **14 of 22: 64%** (43 to 80) | about 62% |
| Sold of the plan, middle shop | 0.45 | 0.74 | |
| Closed in year 1 | 3 of 22: 14% | 3 of 22: 14% (5 to 33) | 19% |
| Closed in year 2, of those still open | 7 of 19: 37% | 6 of 19: 32% (15 to 54) | 16% |
| Closed in year 3 | 4 of 12: 33% | 4 of 13: 31% (13 to 58) | 14% |
| Closed in year 4 | 2 of 8: 25% | 0 of 9 (0 to 30) | 10% |
| **Open after four years** | 6 of 22: 27% (13 to 48) | **9 of 22: 41%** (23 to 61) | 53% |
| Sales of the first year against the same shop without it, middle | | 0.97 | |

The real closings are R4-037: US shoe firms by age. The 62% are US founders of all trades who really opened (Cassar 2010, Strategic Management Journal). **That paper was read only as a search engine quotes it,** because its page is closed to the machine that looked. Somebody should check it. It was used to look at the result, and no setting comes from it.

## What it does not show

- **That as many close as in life.** 41 of 100 open and not 53. With 22 shops that can be luck, and years two and three look too hard in both columns.
- **That closings fall with age.** Three in the first year and none in the fourth, but the two years between are the worst. 22 shops cannot say more.
- **That 64 beside 62 is more than luck.** With 22 shops anything from 43 to 80 fits.
- New openings over 800,000 dollars were not run.

**What real shop data would settle it:** what a pilot owner wrote in the plan for the bank or the landlord, beside the sales of the first year.
