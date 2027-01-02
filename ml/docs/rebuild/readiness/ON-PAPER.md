# Four new rules, checked on paper

By the independent checker, 2 January 2027. **No shop was run for this page.** It asks each rule by itself what it does to very many made-up places, and lays that beside what Ishnoor said. The lines were posted on issue #1 before the numbers came. Each number was computed once. A rule that is right on paper can still do harm in a whole shop.

| Rule | What it is for | On paper | Advice |
| --- | --- | --- | --- |
| `place_year` | A shop's twelve months | Right after one mend. December in Ontario is 7 of 100 under his number | Take it into the joined runs |
| `winters` | Snow, and a December without | Right after one mend | Take it into the joined runs |
| `old_street` | Older streets have a past | Level over six years. Single streets go far | Take it into the joined runs |
| `price_levels` | What shops ask, and why | The levels are right. The reasons do nothing in an older shop | Take the levels. Give rent a floor |

## The twelve months

1,200 shops of seeds 9201 to 9300.

- **Fault found and mended the same day (`fd3d84e6`).** Ishnoor's table is made of shares of a year, so a short February is low in it already. The rule took it as the mean of a day, and February lost its three days twice: 0.72 and not 0.78.
- After the mend every month is within 5 of 100 of his, but for December in Ontario: 1.32, and he has 1.42. Shut days seem to be most of that.
- December is twice January in the middle shop, as he says.
- December is 8 to 16 of 100 of a year in 96 of 100 shops. With the good and bad weeks of `swing` on top it is 87, and my line was 95. So that line is missed, by `swing`.

## Winters

4,000 winters.

- No snow before January in 3.8 winters of 100. Little or none in 57 of 100 as in Toronto and 29 as in Ottawa. All as he said.
- **Fault found and mended the same day (`fd3d84e6`).** A December without snow was counted twice, by this rule and by two older ones for warm weather. A lined boot lost 76 of 100 and up to 85. Now it loses 58, and he says 40 to 60. A shoe of middling feeling loses 40.
- In the first three weeks of snow 1.65 to 3.3 times as many want a lined boot as without the rule (measured before the mend, which leaves this part alone). He says 2 to 4. Against the days just before the snow it is 2 to 4.
- It adds no trade: 0.99 over 14 real ranges.

## A street with a past

4,000 streets of seeds 9501 to 9600, with `19c3b6eb`.

- All streets together have as many people in years two to four as in the first, and 0.99 in year six. Before, they lost 5 to 6 of 100 in the second year (measured by the Mac).
- By year four 30 of 100 streets are down by more than 5 of 100, and 26 are up.
- **Nobody has checked how far single streets go.** Within four years 13 of 100 fall to half at some time, and 2 of 100 double.

## What a shop asks

103 older shops of seeds 9401 to 9420, each asked five times with only its level changed. Of 100 dollars sold at full tags, before markdowns, loans and lost goods, middle shop:

| | Kept on the goods | Rent and staff before `sound_shops` | After it | Left after monthly costs |
| --- | ---: | ---: | ---: | ---: |
| Brands at 2.35 times cost | 57 | 37 | 29 | 29 |
| Brands at 1.75, no reason | 43 | 37 | 16 | 27 |
| Cheap place at 1.75 | 43 | 28 | 16 | 27 |
| Self-service at 1.75 | 43 | 20 | 15 | 28 |
| Own label at 3.2 | 69 | 37 | 41 | 30 |

- **The saving of a cheap place is gone in 92 of 103 shops**, and that of few staff in 87. `sound_shops` sets rent and staff together to what the goods can bear, and never asks why they were low.
- So both ends live as well as the middle, but not for the reasons that are given.
- **Rent gets too small.** It is 1 of 100 dollars sold in a cheap place and 2 in a shop of brands at 1.75. Ishnoor's text has 8 to 12 as usual.
- New openings are not trimmed. The third cloud Claude tests them.

## What I could not check

- Whether Ishnoor's twelve numbers are right for any single shop.
- Rain in place of snow, and San Francisco against Walnut Creek.
- Whether anyone would see these shops and streets as real.
- What the rules do to a whole shop. Twelve Ontario shops with a full and a snowless winter are running.

## How to repeat it

From `ml/` of a checkout of `19c3b6eb`, with `D` the folder `scripts` beside this page. The price table came from `9713feb2`.

```bash
for t in year winter no_snow trade street price; do PYTHONPATH=src python $D/on_paper_$t.py; done
```

# Whole shops: a snowless winter beside a full one

2 January 2027, evening. 12 older Ontario shops of fresh towns (seeds 9303 to 9316), two years, each run twice with `place_year` and `winters` on `19c3b6eb`. All is the same but the second winter: snow from 18 November on, or none before 18 January. One shop had closed in March, before any of it, so 11 count. The lines were written before anything had run (issue #1). Computed once.

| Line | What came out | |
| --- | --- | --- |
| 6. Until the winters part, every sale and every order is the same | The first difference is on 18 or 19 November in all 11 | **holds** |
| 7. In the snowless December the middle shop sells 20 to 60 of 100 fewer pairs for the cold | 38 fewer (22 to 55 in single shops) | **holds** |
| 7. In 9 of 12 more of them are left on 1 February | 6 of 11, and 3% more in the middle shop | **misses** |

- **Nobody knows the winter beforehand.** That was the line that mattered most.
- **But a bad winter hardly hurts the owner.** From November to January they order 24% fewer pairs for the cold, for they see that fewer sell. So on 1 January only 5% more are left (in all 11), and by April 2%.
- Takings from November to February are 6% lower in the middle shop, and those of the next year the same. No shop closed for it. Next autumn they order as many boots as after a full winter (0.99).
- **Is that how it is?** In the middle shop a third of the pairs for the cold that are ordered from March to January are ordered from November on, and the rest before. Those orders are what an owner can still cut. **A question for Ishnoor and Shaurya: how much of the winter boots is bought before the season, and can an owner still stop or cut orders in December?**

`scripts/winter_whole_run.py` and `winter_whole_read.py` repeat it.
