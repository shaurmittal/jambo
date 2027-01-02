# What a shop asks as a whole, and what the ends live by

`price_levels`, in `world/price_levels.py`. Off by default, and not in the rebuilt world yet. Built by the checks lane on 2 January 2027 after Ishnoor's answer ([20-markups.md](../realism-rebuild/20-markups.md)).

**What was wrong.** A shop drew its middle markup from 1.6 to 3.2 times cost, and nothing about the shop said why. Of 160 opening shops, 27 of 100 asked under 1.9 and 15 of 100 over 2.8. Ishnoor says an ordinary shop of brands goes broke at the low end, and that hardly any reseller asks over 2.8 for everything.

| 160 shops, middle tag of the opening range | Before | With it |
| --- | ---: | ---: |
| Middle shop | 2.17 | 2.37 |
| Under 1.9 | 27% | 8% |
| 2.2 to 2.5 | 20% | 49% |
| Over 2.8 | 15% | 7% |

| Kind | Share | Asks | Lives by | Where from |
| --- | ---: | --- | --- | --- |
| Sells brands | 83% | 1.95 to 2.75, likeliest 2.35 | as before | The level: Ishnoor. The width: our estimate |
| Cheap place | 5% | 1.6 to 1.9 | 0.4 of the rent, 0.9 of the wages | That there are such shops: Ishnoor. How many and how much: **our guess** |
| Self-service | 5% | 1.6 to 1.9 | 0.5 of the wages, 0.7 of the rent | The same |
| Own label | 7% | 2.8 to 3.6 | nobody else has its shoes, so they are dear beside nobody | The same |

**Not in it, and it matters:**
- His low-priced shops also turn their stock 3 to 4 times a year, get rebates, or never mark down. None of that is drawn here. So a shop that asks little may still do worse than his do.
- Brands that forbid discounts are not modelled for a whole shop.
- `sound_shops` trims the costs of an older shop to what its goods can bear, whatever they were. There, most of the cheaper rent can be lost in the trimming.

**What would prove it wrong:** price lists with costs of twenty real shops whose middle markups lie as often at 1.8 or 3.0 as at 2.3.

**How it was checked:** 8 tests, and 9 planted mistakes. Two slipped through at first, the tests were made stricter, and now all nine are found. A test also found a real fault: rent was drawn anew after the discount and wiped it out.

**Written before the comparison was run (2 January, 14:12 IST):** 24 fresh shops, seeds 5050, 5151, 5252, one year, with and without it. It is not taken in if the middle shop's earnings before owner's pay move by more than 3 points of sales, or if more than 2 more shops close. The prices of most shops move, so no shop is expected to stay as it was. Shops that ask little are expected to do worse than the others, and that is reported either way. One year says nothing about living ten years.

## What came out (2 January, 16:00 IST, `3daff81b`, computed once)

| 24 shops, a year, middle of the 22 older ones still open | Without | With it |
| --- | ---: | ---: |
| Result at cost before the owner's pay, of 100 dollars sold | 22.3 | 22.2 |
| Missed, of 100 who asked | 26.7 | 25.8 |
| Times the stock is sold in a year | 3.2 | 3.5 |
| Closed, of 24 | 1 | 1 |

**It holds the line written before.** Single shops move a lot, since most of them ask other prices now: one shop now at 2.15 keeps 48 of 100 dollars on its goods where it kept 33, and one now at 2.27 keeps 47 where it kept 56. Two cheap places and one own label are too few to say how the ends do.

**The independent checker found a fault in it:** in 92 of 103 older cheap places nothing at all is left of the cheaper rent, and in 87 of 103 of those with few staff nothing of the lower wages. `sound_shops` sets both to what the goods can bear and never asks why they were low. So in an older shop `price_levels` changes the tags and no more, and its two ends live as well as the middle for another reason than Ishnoor's. Rent also comes to 1 or 2 of 100 dollars there, where he says 8 to 12 is usual and a cheap place is well below. **Open: a floor for rent in `sound_shops`.**
