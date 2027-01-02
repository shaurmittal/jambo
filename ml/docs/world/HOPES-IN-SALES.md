# A new owner hopes for sales, and not for people who ask

**The setting is `hopes_in_sales`, off by default.** The code is `world/hopes_in_sales.py`. It needs `new_openings` and `plans_by_sales`.

## What was wrong

**No new owner ever sold what they had planned.** In 22 new openings of up to 800,000 dollars all 22 sold less in their first year, and the middle one sold 0.45 of its plan. After four years 6 of 22 were still open. In the US about 53 of 100 new shoe firms are (R4-037).

A shop here sells about half of what it is made to be asked for: some never come, some look at the wall and leave, some find their size gone ([FITS-ITS-SALES.md](FITS-ITS-SALES.md)). Older owners know that since `fits_its_sales` and [`plans_by_sales`](ONE-PLAN.md). New ones were left out, because "their owners signed for what they hoped". But that half is how this world counts and no hope. No landlord and no bank agrees on people who ask and do not buy. What a new owner really hopes too much is drawn already, and comes on top: a guess of half to twice as many shoppers, and a poorer eye.

**And a third of them opened almost empty.** New ones drew 3 to 40 weeks of stock and older ones 9 to 34. One shop sells 280,000 dollars in its first year and opened with 5,000 dollars of stock. A franchise of running shops asks for 80,000 to 120,000 dollars, and its new shops sell about 624,000 in the first year (R4-093). At a margin of 45 to 52 of 100 that is 12 to 21 weeks. It is one chain and its own guidance, so a direction.

## What it does

For a new opening only:

| What | How |
| --- | --- |
| The plan: goods of a week, the money it begins with, the owner's pay, what the brands expect | Times 0.5, as in older shops (`SOLD_OF_ASKED`) |
| The first stock | 9 to 34 weeks of what the shop sells, as in older shops (`settled_weeks`). What is out of season stays in the bank, as before, so the shelves hold less |
| The rent | What was agreed on hopes, times 0.45, the share of older shops (`SELLS` times `REALLY_SELLS`) |
| Staff, small bills, loan | Times 0.73, as in older shops (`REALLY_SELLS`) |
| The owner's hope and the eye | As before |

**There is no new number in it.** Older shops are the same to the last pair.

## What it changes

320 places (seeds 6501 to 6580), four years, each shop with and without. 46 are new openings of up to 800,000 dollars. Computed once. The first 22 (to seed 6540) had shown the fault before this was built, so the 24 fresh ones count more.

| | Without, all 46 | **With, all 46** | With, the 24 fresh ones | Real |
| --- | ---: | ---: | ---: | ---: |
| Sold less than planned in the first year | 46 of 46 | **70%** (55 to 81) | 79% (60 to 91) | about 62% |
| Sold of the plan, middle shop | 0.41 | 0.77 | 0.72 | |
| Weeks of the plan on the shelves on the first day, middle | 6.8 | 11.4 | 11.0 | 12 to 21 |
| Closed in year 1 | 17% | **9%** (3 to 20) | 4% | 19% |
| Closed in year 2, of those still open | 45% | **29%** (17 to 44) | 30% | 16% |
| Closed in year 3 | 43% | **20%** (10 to 37) | 25% | 14% |
| Closed in year 4 | 17% | **17%** (7 to 36) | 33% | 10% |
| **Open after four years** | 22% (12 to 36) | **43%** (30 to 58) | 33% (18 to 53); without it 17% | 53% |

The real closings are R4-037: US shoe firms by age. The 62% are US founders of all trades who really opened (Cassar 2010, Strategic Management Journal). **That paper was read only as a search engine quotes it,** because its page is closed to the machine that looked. Somebody should check it. It was used to look at the result, and no setting comes from it.

**An earlier form was worse.** With the plan halved and the first stock halved with it, 9 of the first 22 were open after four years. With full shelves it is 12 of 22, and 6 without the setting.

## What it does not show

- **That as many live as in life.** 43 of 100 and not 53, and in the fresh ones 33. Luck can do that with so few, but all signs point the same way: too few.
- **That closings fall with age as in life.** From the second year on they go 29, 20, 17. But hardly any shop closes in the first year, and in life that is the worst one. Every shop begins with money enough to get through it.
- **The fourth year of the fresh ones** is no better than the second (4 of 12).
- New openings over 800,000 dollars were not run.

## Two later runs (2 January 2027)

**It may help less than the table above says.** In another 13 new openings of up to 400,000 dollars (seeds 6801 to 6830, four years, this rule together with `stocks_as_meant` and `year_memory`) 11 closed with them and 11 without. 13 is few.

**Better markups do not save new openings.** 33 fresh ones of up to 800,000 dollars (seeds 7001 to 7070, four places each, two years, `9713feb2`, this rule on in both, computed once):

| | Without `price_levels` | With it |
| --- | ---: | ---: |
| Closed in year one | 2 of 33 | 1 of 33 |
| Closed in year two | 6 of 31 | 6 of 32 |
| **Closed within two years** | **8 of 33: 24% (13 to 41)** | **7 of 33: 21% (11 to 38)** |
| Middle markup | 2.28 | 2.34 |

Shop against shop 2 closed only without it and 1 only with it. What was written before the run was: fewer must close, or markups are not the cause. They are not.

**Two leads from older runs were looked at in these fresh shops.**
- *Goods that take 42 of 100 dollars or more:* does not hold. 2 of 10 below it closed and 6 of 23 above it.
- *Small shops:* **holds.** Under 200,000 dollars a year at the pace of the first year 8 of 16 closed, above it none of 17. (Before refunds. After them 8 of 17 and none of 16.) With `price_levels` 6 of 15 and 1 of 18. In life small firms close more often too (R4-038), but not so that one size hardly ever does.

**When they close is wrong.** Of 79 new openings with this rule (the 46 above and these 33) 6 closed in year one and 18 of the 73 left in year two: 8 and 25 of 100. Ishnoor asks for 15 to 20 and then 10 to 12.

**Where their money goes, and why they close late.** The first half-year of the same 33 shops, of 100 dollars sold after refunds, middle shop (the three sizes are by sales before refunds):

| | Small, closed (8) | Small, open (8) | Over 200,000 (17) |
| --- | ---: | ---: | ---: |
| Goods sold | 50 | 45 | 44 |
| Wages | 25 | 25 | 13 |
| Overheads | 15 | 7 | 6 |
| Left before the owner's pay | **-16** | 9 | 22 |
| Boxes that came in | **84** | 73 | 59 |

They lose money from the start, and buy more than they sell. Of the 24 of 79 that closed within two years, 21 had a bank under half a week of sales at some time in year one. Of the 55 that stayed open it was 12. From that day to the closing it takes about 290 days in the middle, because a shop closes only when rent or wages are 30 to 90 days late (`closes_down`), and never for a brand's bill. A line that closes them sooner is no mend: 14 of the 55 owed more than they had for 90 days on end and came through.

**What carries them is their own shelf, and not the patience of brands.** `late_again` (a large brand that is paid late twice gives no more time) was tried on the 79: 5 close in year one and 24 within two years with it, 6 and 24 without, and none closes sooner. The line was more than 6 and at most 28, so it fails here. In the 7 closed shops of the newer set that were followed from the empty bank to the closing, brands were sent 224,000 dollars of bills in all and got 237,000. In 4 of the 7 the stock fell to between 22 and 36 of 100 in that time. In the other three it hardly fell, and two of those closed within three months. A shop sells what it has, pays rent and wages with it, and buys less. **Nobody in this world closes by choice for want of money:** an owner retires, falls ill, or is put out. Whether real owners stop while there is still stock to sell is a question for the founders.

**What real shop data would settle it:** what a pilot owner wrote in the plan for the bank or the landlord, beside the sales of the first year.
