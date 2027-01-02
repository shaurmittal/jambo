# An owner who remembers last year

> **Answered on 2 January 2027, and it stays off.** Shaurya: "the owners looks back a few weeks usually. but for specific items, they may look back a season or so (for eg winter clothes or some particular seasonal items)". That is how the world works *without* this setting. Here 70 of 100 owners also go by last year for all-year shoes, and "usually" leaves room for a few. Do not turn it on as it is drawn.

**The setting is `year_memory`, off by default. It needs `core_styles`.** The code is `world/year_memory.py`, with one optional argument in `world/merchant.py` (`before`) and one in `world/buying.py`.

## What was wrong

An owner judged a size by its last 14 to 54 days and by nothing else. After a lucky month they ordered for that month, and the quiet month after it took nothing back. Nobody in the world knew what the same size had sold last year, which any till can tell.

That real owners compare with last year is **our assumption**, and a question for the founders (46 in [NOTES-FOR-SHAURYA.md](NOTES-FOR-SHAURYA.md)).

## The rule

- **The owner goes by both:** the last weeks as today, and what the same size sold in the year before those weeks.
- **The year counts like so many weeks of their own eyes,** and never for more than the evenings on which the size was there. So a size that was gone for most of the year says little.
- **What is not isolated gets its margin.** An owner keeps something extra only for a size that sold three times in what they look at. Now that is the last weeks and the year together, as much as it counts.
- **Who sees the seasons coming** knows that a year has every month in it, and the last weeks have one.
- **Only for all-year shoes.** A seasonal shoe is bought by its last season (`last_season`).
- A simple buying rule in the owner's place has no such memory.

| What | Number | Why |
| --- | --- | --- |
| The year counts like | 4 to 12 weeks, each owner their own | About as much as the two to eight weeks they see. Ours |
| Owners who never look | 30 of 100 | Ours |

## For one size

The real refill rule, 60 owners, four years, a box after 12 days, customers at random. Weeks of stock, and of 100 wishes those that were lost. No shop was run for this.

| The size is asked for, times a year | 1.5 | 4.5 | 12 | 30 | 60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Without it | 65, 3 | 24, 7 | 15.5, 9 | 9.1, 5 | 5.7, 3 |
| With it, owners as they are drawn | 46, 5 | 18, 13 | 14.0, 10 | 7.9, 4 | 5.0, 3 |

- **What sells well needs less stock and loses no more.**
- **What sells slowly is held more thinly and loses more.** That is what a real owner chooses too: they no longer order two because one sold last week.
- **My first version was wrong.** The margin went by the last weeks alone, so nearly nothing had one, and a size that is asked for 12 times a year lost 21 of 100 wishes. That was mended before any shop was run.

## In whole shops

29 shops with up to 800,000 dollars, two years, each against itself (`15d67b59`, seeds 42, 7, 11, 23, computed once). 8 of the 29 owners never look at last year, and their shops stay the same to the last pair. Of the other 21, the middle shop with it against the same shop without it, and the range that 90 of 100 resamples give:

| | First year, 19 shops | Second year, 17 shops |
| --- | ---: | ---: |
| Stock at the end of the year | 0.96 (0.95 to 0.98) | **0.94 (0.90 to 0.96)** |
| Pairs sold | 1.00 (0.99 to 1.00) | 0.99 (0.99 to 1.01) |
| Pairs that came in | 0.98 (0.97 to 1.00) | 0.99 (0.98 to 1.01) |
| Wishes met, points of 100 | -0.1 (-0.6 to 0.3) | -0.3 (-1.0 to 0.4) |
| Shops closed, of all 29, in the two years | 4 without, 3 with | |

A year counts only the shops that were open through it in both runs.

- **About 6% less stock after two years, for the same sales.** It was not built to do that, and it does not end the creep by itself.
- **No sign that shoppers find less.** For one size they do (above), so a loss of up to a point is not ruled out.
- One more or one fewer closing says nothing in 29 shops.
- **Not measured:** shops above 800,000 dollars.

## Four years

Written down before it ran: if the stock of year four against year one is not at least 5% lower with it, it is no help against the creep. **It is no help.** 34 older small shops whose owners look at last year, each against itself (the same seeds, computed once):

| | Year 1 | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: | ---: |
| Shops open in both runs | 31 | 22 | 12 | 11 |
| Stock at the end, with against without | 0.96 | 0.95 | 0.96 | 0.96 |
| Pairs sold | 1.00 | 1.01 | 1.03 | 1.03 |
| Wishes met, points | -0.1 | 0.9 | 1.1 | 0.6 |

The stock is about 4% lower in every year and not ever lower. Year four against year one it is 1.08 with it and 1.05 without. 23 of the 34 shops closed with it and 23 without it. The last three figures of the lower two rows rest on few shops, and only year three's wishes stand clear of zero.

## Tests

Eight of the rule and five of the runtime. One of those counts the memory again from the exported tables, for every line of every evening. Of 21 planted mistakes 19 were caught. The other two change nothing today: a sales row is always one pair, and a year in which nothing sold stays nothing in any season. Off, both reference fingerprints are as they were.

## What is left out (INTERIM)

- **The records begin on the first day of the run,** so an older shop has no last year before it has lived one. Whoever cuts off the first 52 weeks has that right by itself.
- What sold at a lower price counts in full, as it does in the last weeks.
- Nobody remembers two years.
