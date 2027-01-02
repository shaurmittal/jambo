# The base with all stock mends, measured on 60 fresh shops

By the independent checker, 2 January 2027. Code `4ea005a5`: the settled mix, the slow shoes, the pay by the books, two sellers and the mended smallest order, all on. Seeds 8209, 8219 and 8221, 20 shops each, two years, computed once. "Before" is `5b084950` with 60 **other** shops ([PLANS.md](PLANS.md)), so a small difference says nothing. Nothing was trained.

## What matters

1. **No sign that fewer shops close or that the slide is mended.** Both look a little worse, within what luck does.
2. **The stock sits a little lower and still grows through the first year.**
3. **How much stock an owner means to hold makes no difference after a year.** Who means to hold 9 weeks and who means to hold 27 both end at about 20, in the middle. This is the finding I would mend first.
4. **No class changes.**

## Closings

| Closed | Before, first year | Before, second | Now, first year | Now, second |
| --- | ---: | ---: | ---: | ---: |
| All | 3 of 60 | 8 of 57 (14%, 8 to 23) | 5 of 60 | 12 of 55 (22%, 14 to 32) |
| New openings | 2 of 13 | 2 of 11 | 3 of 13 | 4 of 10 |
| Older shops | 1 of 47 | 6 of 46 (13%, 7 to 23) | 2 of 47 | 8 of 45 (18%, 10 to 29) |
| Older, under $250,000 | 0 of 13 | 3 of 13 | 0 of 8 | 3 of 8 |
| Older, from $250,000 | 1 of 34 | 3 of 33 | 2 of 39 | 5 of 37 |

Takings in shops that stayed open: the third half-year was 0.79 of the first (0.93 before), the fourth 0.86 of the second (0.86 before). 34 and 32 of 43 fell. **I cannot say that the new rules made it worse:** other shops, and the third cloud Claude's 16 shops, each against itself, show the sales of year two unchanged.

## Bank, days of outgoings, February to October

| | Shops | A quarter under | Middle | A quarter over |
| --- | ---: | ---: | ---: | ---: |
| **Real, all small retail** | | **10** | **19** | **45** |
| First year, under $250,000 | 11 | 14 | 20 | 24 |
| First year, from $250,000 | 45 | 36 | 62 | 91 |
| Second year, under $250,000 | 10 | 9 | 18 | 19 |
| Second year, from $250,000 | 35 | 30 | 60 | 110 |

Small shops are at the real middle. Large ones are still rich, and the real figure holds shops of every size.

## Stock

| Older shops, middle | Before | Now |
| --- | ---: | ---: |
| Weeks of the first year's sales, first day, at cost | 19 | 15 |
| The same, after a year | 24 | 21 |
| The same in pairs, first day and after a year | 18, 23 | 14, 21 |
| Stock after 3, 6, 9 and 12 months, first day = 1 | 1.22, 1.23, 1.49, 1.44 | 1.27, 1.35, 1.75, 1.56 |
| After 18 and 24 months | 1.44, 1.33 | 1.63, 1.72 |
| Turns of year one over its **mean** stock | 2.3 | 2.6 |
| Turns of year one over the stock on its **last day** | 2.1 | 2.4 |
| Turns of year two over its mean stock | 2.0 | 1.9 |
| Of 100 dollars of first stock, in sizes that sold none in the year | 20 | 17 |
| First-day shoes that sold none, gone after a year, of 100 | 47 | 59 |

So the first day is leaner, slow shoes leave sooner, and the level after a year is lower. The turns of year one lie between Canada's 1.85 to 2.13 and the US 2.7 to 2.9, whichever way one counts. **Those of year two do not hold:** the shops sell 0.80 of the year before (0.70 to 0.93) on 1.20 times the stock (1.01 to 1.39).

## What an owner means to hold, and what they hold

Weeks of their own sales, at cost, middle shop. "Means to hold" is what the simulator draws for that owner.

| The owner means to hold | Shops | First day | After a year |
| --- | ---: | ---: | ---: |
| Up to 10 weeks | 5 | 8 | 21 |
| 10 to 15 | 15 | 11 | 22 |
| 15 to 20 | 7 | 17 | 22 |
| Over 20 | 18 | 19 | 19 |
| **Agreement with what they mean to hold** (1 is perfect, 0 is none) | 45 | **0.74** | **-0.13** |

In `5b084950`, 46 other older shops: 0.64 on the first day and 0.28 after a year. After two years it is -0.06 (37 shops) and 0.30 (40). So over both sets there is next to nothing left.

This is the third cloud Claude's finding, that tight owners end at twice what they mean to hold, seen from both ends in more shops. The code says why: a refill goes by the last weeks' sales, the wait and a margin, and never asks how much this owner means to hold.

**Correction, the same morning.** I first wrote that all owners become the same owner, and that is too strong. Shops do differ after a year, and they stay different: stock for each pair sold goes together between year one and year two by 0.69 (43 shops) and 0.72 (49). So there is something lasting to learn. What is lost is that it comes from the owner's intent. It goes with how thinly the sales are spread: the fewer pairs a size sells in a year, the more weeks of stock (-0.64 and -0.53 over shops, and a part of that is only that both have the sales in them). The wait for the brands hardly shows (0.02 and 0.19), nor the owner's margin (-0.09 and 0.27).

**Other things a shop's own records say, year one against year two** (`scripts/lasts.py`, 1 is the same order of shops in both years):

| | These shops (43) | `5b084950` (49) |
| --- | ---: | ---: |
| How often it counts a shoe | 0.98 | 0.99 |
| Bank, in weeks of what goes out | 0.87 | 0.64 |
| How deep it marks down | 0.82 | 0.68 |
| How much it sells marked down | 0.68 | 0.68 |
| How many days before its day a goods bill is paid | 0.40 | 0.23 |

So shops have a character that lasts, and paying early or late is the weakest part of it. I also set these beside the habits that the simulator drew for each owner, and found little agreement (0.4 at most). **I draw nothing from that:** my traces are crude, for campaigns and later markdowns lie on top of a habit.

I would mend the refills so that the intent counts, and hold the mend to one thing: **the agreement after a year, and not the turns.** Nobody should turn it until a number fits the Census. I do not know how strong it is in real shops, and it should not be made 1: a real owner misses their own aim too.

## The arithmetic and the questions to learn

| | Before | Now |
| --- | ---: | ---: |
| 1.6 What vanishes, agreement with the truth, from an export | 0.80 | 0.76 |
| 1.6 The same, if the shop notes what went back to a brand | 0.93 | 0.95 |
| 1.7 Wrong dollars in 20 counts, of 100 (at best) | 8.8 (27.6) | 8.7 (31.9) |
| 2.6 Wrong bills found, of 100 | 99.7 | 99.8 |
| 3.1 Slow or not, by weeks of stock | 0.90 | 0.86 |
| 3.2 Pairs left, agreement with the rule | 0.75 | 0.66 |
| 3.4 Asleep or dead, by last year's season | 0.74 | 0.71 |
| 4.1 Plain rule, pairs off for each wanted, 13 weeks | 0.67 | 0.72 |
| 5.3 Bank in 30 days by adding up, miss of a month's takings | 0.25 | 0.26 |
| 5.4 Running low within 60 days | 0.97 | 0.96 |
| A shop's own guess why a shoe is dead, and always saying the commonest reason | 0.47, 0.48 | 0.45, 0.55 |

The plain rules are a little worse at what shoes will do (3.1, 3.2, 3.4, 4.1), so a model has a little more to gain there. Each moves by less than these 60 shops and the 60 before can tell apart.

## What I could not check

- Whether any of it holds in a real shop.
- Which of the mends does what. The other lanes' runs of one shop against itself say that.
- Years three and four of this base. 60 shops over four years, on the next one, are in [FOUR-YEARS.md](FOUR-YEARS.md).

`scripts/closings.py`, `cushion.py`, `drift.py`, `mean_stock.py`, `meant.py` and `lasts.py` repeat the tables.
