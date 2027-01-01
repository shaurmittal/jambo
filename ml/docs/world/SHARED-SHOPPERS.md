# More shoes, the same shoppers

**The setting is `shared_shoppers`, off by default and in `REBUILT`.** The code is `world/shared_shoppers.py`. Found on 2 January 2027, when a buyer who knows no seasons earned more than the simulated owner in 29 of 48 shops.

## What was wrong

**An owner read off what one shoe sells today, and bought as if every shoe of the next season would sell as much.** A season brings more shoes and hardly more people. In all four shops looked at the owner bought for shoppers who were not there:

| Shop | Sizes in season and in stock, January and the most by June | Wishes for each 1,000 of them a day | Pairs in stock |
| --- | --- | --- | --- |
| 1818, 3 | 234, then 380 | 35, then 17 | 759, then 2,079 |
| 1818, 4 | 176, then 620 | 66, then 24 | 796, then 2,400 |
| 1919, 5 | 1,280, then 2,809 | 8, then 7 | 2,137, then 4,424 |
| 2020, 0 | 824, then 1,167 | 28, then 21 | 2,438, then 3,373 |

(`REBUILT` of 2 January with the World lane's and the third cloud Claude's rules, a year, computed once.) Before the cut that every owner makes (`depth` in [CORE-STYLES.md](CORE-STYLES.md)) they expected 1.3 to 2.4 times what was then wished for.

## What it is

When the owner buys for a season, they set two counts beside each other, both from their own list: **the sizes that were in stock and in season on the days their sales are from, and the sizes that will be on offer in that season.** What one size is expected to sell is changed by now over then. It works both ways.

| What | Number | Where it comes from |
| --- | --- | --- |
| Owners who never think of it | 1 in 5 | Our assumption |
| How much of it the others allow for | 30 to 100 of 100, evenly | Our assumption. That most small shops keep no written buying budget is an inference in `docs/reality-audit` (R-024) |

**So owners still buy too much, some of them far too much.** That is meant: it is the mistake that shop owners tell of, and Jambo has to have something to find.

**The owner's count is a fair one:** they expected 395 and 1,362 sizes on offer where 330 to 380 and 1,120 to 1,170 were then in stock.

## What it does not do

- **It is about buys for a season only.** A refill goes by what a size sells now.
- **More shoes do bring some more people to ask** (`range_pull`). The owner does not work that out. It is a part of why nobody has to allow for all of it.
- **Styles that are not announced yet** are not in the count, for the owner has not heard of them.

## What it did

24 shops (seeds 1818, 1919, 2020), a year, `REBUILT` with the five rules that were joined the same night, each shop against its own control, computed once. Earned at 26 weeks, in points of sales. In brackets: where the middle shop lands in 90 of 100 draws of shops.

| | Middle shop | Gain / lose over 1 point |
| --- | ---: | ---: |
| With it, against without | +0.4 (0.0 to +0.7) | 7 / 1 |
| An owner who forgets the seasons, against one without it | +2.0 (+0.8 to +4.1) | 16 / 5 |
| The same, against one with it | +1.2 (-0.9 to +3.4) | 12 / 6 |
| **The same when nobody marks anything down** | **-0.2 (-1.0 to +1.7)** | **10 / 8** |

- **For what is bought, knowing the seasons does no more harm now.** It does no good either, and a real owner would say that it should.
- **What is left lies in the clearing at the end of a season.** An owner who forgets the seasons clears nothing, and here that pays. Why it should not is question 37, for a shop owner: [WHY-MARKDOWNS-LOSE.md](WHY-MARKDOWNS-LOSE.md).

**What it is not,** each tried alone on the same 24 shops before the five rules were joined:

| Our owner, or the buyer who knows only six weeks, with one thing changed | Against our owner |
| --- | ---: |
| The buyer who knows only six weeks | +4.7 (+2.7 to +6.4) |
| The same, and it puts back no pair of what did not sell | +4.4 (+1.7 to +7.0) |
| The same, where brands run out in the season, against our owner there | +3.0 (+1.3 to +5.3) |
| Our owner, who forgets the seasons | +2.7 (+0.5 to +4.8) |
| Our owner, who orders nothing months ahead | +0.2 (-0.3 to +1.0) |
| Our owner, never careful with refills | -0.8 (-1.2 to -0.2) |

**So about a third of that buyer's lead is a world in which a brand always has more.** `seasonal_sells_out` stays off until an owner has said what a brand still has in mid-season.
