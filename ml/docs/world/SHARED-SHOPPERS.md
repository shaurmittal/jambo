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

RESULTS
