# The same shops before and after the rebuild

**Checks lane, 2 January 2027. Measured, and the rebuilt world still has faults: too much stock at the end of a year, and markdowns that do not pay.**

24 shops nobody had looked at (seeds 2424, 2525 and 2626, 8 each), 365 days from 5 January 2026. Computed once, on `5b084950`. The same seeds make the shops in both worlds, but the rebuilt world draws some of them differently (range, size, owner). So read the columns as two groups of 24, and not shop by shop. The world "before" is `EVERYTHING` in `audit/dice.py`, and the world "after" is `REBUILT`. To run it again:

```bash
uv run python scripts/realism_rebuild/stress.py --world before --seeds 2424,2525,2626 --shops 8 --out data/before
uv run python scripts/realism_rebuild/stress.py --seeds 2424,2525,2626 --shops 8 --out data/after
```

## The shops themselves

Middle shop, with the 10th and 90th of 100 in brackets. The founders' numbers are centres of ranges.

| | Before | After | What the founders said |
| --- | ---: | ---: | --- |
| First choice not there, of 100 wishes | 27.6 (15 to 51) | 33.9 (19 to 53) | 20 to 40. Inside |
| Leave with nothing, of 100 wishes | 18.6 (8 to 39) | 25.9 (12 to 46) | 10 to 25. **Just over** |
| Weeks of stock, mean of the year | 26.0 (16 to 78) | 24.0 (13 to 41) | 13 to 20 usual, 20 to 26 and more sluggish. **Too many** |
| Sold on offer, of 100 pairs | 11.5 (3 to 46) | 15.7 (5 to 26) | 10 to 25 of the stock. Not the same measure |
| Stock not sold for 90 days, of 100 at cost | 42.9 (16 to 84) | 34.9 (19 to 85) | Glad to be rid of 20 to 30. **Still over** |
| Earned before the owner's pay, of 100 sold | 15.2 (-67 to 33) | 14.1 (-40 to 31) | |
| Shops that lose money | 4 of 24 | 5 of 24 | 1 to 2 of 5 |
| Closed within the year | 3 of 24 | 1 of 24 | Too few shops to say. The checker's 60: 5 in the first year, 11 of 55 in the second |

In the shops that stayed open the stock at cost after a year is 1.75 times the first in the middle shop before, and **1.41 times after**. So the rebuild made it less and did not end it. About half of that growth is a first day with too little stock (`docs/world/OVERBUYING.md`).

## Does a decision cost what it should?

One thing is changed in the same shop. Points of a year's sales in the first 26 weeks, middle shop, with 90 of 100 draws in brackets, and how many shops gain and lose.

| The decision | Before | After | What it means |
| --- | ---: | ---: | --- |
| Half the staff hours | +5.5 (4.9 to 9.7), 20 / 0 | +0.4 (-0.3 to 2.7), 11 / 6 | Was free money. Now it helps some shops and hurts others |
| Prices 10% higher | +7.4 (6.8 to 8.7), 24 / 0 | +1.7 (-1.0 to 3.1), 13 / 9 | Was free money. Now it depends on the shop |
| Prices 10% lower | -7.1 (-8.7 to -6.6), 0 / 23 | -4.0 (-5.3 to -2.7), 1 / 19 | Costs less than it did, and still nearly always costs |
| Three times the stock, in debt | -14.4 (-27.0 to -6.4), 3 / 19 | -16.5 (-31.7 to -9.5), 2 / 21 | Ruins shops, as it should. Half of them close |
| An adviser with the sales | +1.1 (0.3 to 2.3), 12 / 1 | +0.6 (0.4 to 0.9), 7 / 1 | Small in both |
| Refills to six weeks | +2.3 (0.3 to 3.7), 14 / 4 | +2.7 (1.4 to 4.7), 18 / 2 | **No better** |
| A buyer who knows only six weeks | +6.2 (2.1 to 9.9), 17 / 5 | +5.1 (3.0 to 8.5), 21 / 0 | **No better.** A plain rule beats our owner |
| Never marks down | +3.3 (2.0 to 7.8), 21 / 0 | +2.3 (0.8 to 3.8), 15 / 0 | **Still wrong,** if less so |
| An owner who knows no seasons | +1.6 (0.4 to 2.6), 15 / 6 | +1.5 (1.1 to 3.5), 17 / 4 | **No better** |

Counting, only in the rebuilt world: the best shoes every week -0.4 (-0.6 to -0.1), the whole shop four times a year -0.1 (-0.2 to 0.0). So counting more costs a little more than it brings.

## What follows

1. Two ways to earn for nothing are gone: fewer staff, and higher prices.
2. **The six-week buyer does not win by holding less.** Its stock after a year is 1.47 times the first, and the owner's is 1.41. It turns it faster (2.55 times against 2.27) and misses fewer wishes (26.5 of 100 against 33.9). It looks at every size every evening, forgets none, and pays nothing for the time. Whether a plain rule beats a buyer by that much in real shops is open. Two field tests give no clear answer: at a US chain for car parts the published result is that what people changed in the forecasts **raised** profit by 4.92% (Management Science 2026, doi 10.1287/mnsc.2024.06321), and a university's news page about the same work says that the shops with the changes earned 5.77% **less**. Only the summaries were read.
3. **Nobody may compare Jambo with this owner.** Jambo would win against a weak buyer, and a plain six-week rule already does. Any claim has to beat that rule.
4. Nothing here says that a real shop is like this. No real shop's books have been seen.

## Later the same day: the newest rules, on other shops

24 fresh shops (seeds 3737, 3838 and 3939), the world of the morning (`3759ff7e`), a year, computed once. **Do not read this beside the table above as an improvement:** these shops are larger (762,000 dollars a year in the middle against 477,000) and fewer lose money (2 of 24). The fair comparison is below.

| The decision | Points of sales, 26 weeks | Gain / lose |
| --- | ---: | ---: |
| Half the staff hours | -2.9 (-4.9 to -1.1) | 2 / 16 |
| Prices 10% higher | 0.0 (-0.8 to +2.6) | 9 / 8 |
| Prices 10% lower | -4.2 (-5.9 to -2.4) | 3 / 18 |
| Three times the stock, in debt | -23.7 (-35.8 to -14.7) | 2 / 22, and 10 close |
| Never marks down | +0.8 (+0.5 to +2.5) | 11 / 1 |
| An owner who knows no seasons | +1.1 (-0.4 to +4.7) | 12 / 7 |
| Refills to six weeks | +0.9 (-0.2 to +1.5) | 12 / 4 |
| A buyer who knows only six weeks | +2.4 (+0.7 to +5.5) | 16 / 6 |

### The same 24 shops in the world of the night

`5b084950` against `3759ff7e`, each shop against itself, computed once. Between them lie `settled_mix`, `slow_shoes`, `pay_by_books`, `two_sellers` and the mended smallest order.

**The shops are better run.** The owner earns 2.9 points of sales more in 26 weeks (1.5 to 3.8), in 21 of 24 shops. In the middle shop the stock is 20.9 weeks (24.2), and 23.7 of 100 first choices are not there (28.4).

**What a decision is worth has not changed.** Change in its gain, points of sales, middle shop:

| The decision | The night | Now | Change, shop by shop |
| --- | ---: | ---: | ---: |
| Never marks down | +1.0 | +0.8 | +0.1 (-0.2 to +0.6) |
| Half the staff hours | -2.3 | -2.9 | 0.0 (-0.3 to +0.4) |
| A buyer who knows only six weeks | +2.3 | +2.4 | -0.2 (-1.0 to +0.7) |
| Refills to six weeks | +0.9 | +0.9 | +0.3 (0.0 to +0.9) |
| Prices 10% higher | +0.9 | 0.0 | +0.1 (-0.9 to +0.3) |
| An owner who knows no seasons | +0.5 | +1.1 | +0.7 (-0.2 to +1.1) |

So the nicer numbers on these shops come from the shops. **In larger and healthier shops the lazy rules pay less.** That was not looked for, and it is one group of 24. The two lazy rules, never marking down and a plain six-week buyer, are as open as they were.

## The lazy rules with the new seasons (2 January, 15:48 IST)

`0cecfe7f` with and without `place_year` and `winters`, 24 shops of seeds 4040, 4141 and 4242, a year, computed once. Result at cost before the owner's pay, points of sales against the owner as they are. February and the winters had the two faults then that are mended since.

| | Without the seasons | With them |
| --- | ---: | ---: |
| Never marks down | +1.8 (13 shops better, 2 worse at 26 weeks) | +1.6 (16 better, 0 worse) |
| Replaces what it sold in six weeks | +3.0 (19 better, 3 worse) | +3.4 (16 better, 4 worse) |
| An owner who knows no seasons | +1.5 (14 better, 4 worse) | +1.6 (15 better, 5 worse) |

**The new seasons do not mend this.** An owner who knows no seasons still does better than ours, also in a world with stronger seasons. By Ishnoor's order the shoe that is no longer there is mended first, and then all three are measured again.
