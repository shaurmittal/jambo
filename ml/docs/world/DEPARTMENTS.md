# What the till says a style is, the weeks before school, and how hard the winters are

31 December 2026, world lane. Off by default. Connected on 31 December as the setting `departments`, but for what the clerk typed (`filed_under`). Part of WP-06 of the realism rebuild, on top of the checks lane's `goods.py` and `place.py`. Two new modules, `simulate/world/departments.py` and `simulate/world/climate.py`, and tests for them and for those two.

## What was missing

- The world knows whether a style is for the cold or for the warmth. **The shop's own records did not say what anything is.** No real till is like that: a boot is filed under boots. Whoever forecasts from the records had to guess it.
- **No goods sold before school began.**
- **Every shop minded the weather alike,** and half of all seasonal goods were for the cold, in Los Angeles as in Toronto.

## What the rules do

**Departments.** Shoes: casual, athletic, dress, and boots or sandals for goods of a season. Clothes: tops, bottoms, basics, and outerwear or summer. How much of each a shop has is its own. The clerk files 0 to 15 of 100 styles under nothing, and 0 to 8 of 100 under a wrong department.

**School.** Athletic shoes, casual ones, tops and bottoms sell more in the weeks before the first day of school, and children's goods most of all. It comes slowly, over about six weeks, is highest ten days before the first day, and is over about a week after that day. **Over a year it brings nobody:** what is sold more in August is sold less in the other months. In Canada school begins on the day after Labour Day. In the United States each shop has its own day, between 5 August and 8 September.

**Winters.** Each shop has a winter from 0 (none) to 1 (the hardest). It sets how many of the styles that go with a season are for the cold, and how much a warm or a cold day moves its shoppers. A time zone is wide: Miami and Boston have one clock. So shops of one region differ, and their weather stays the same.

**Who sees what.** The store's catalog has the department **as the clerk typed it**. The true one, the shop's winter and how much school matters to it are hidden. When school begins is known to everybody there.

## The assumptions

Every number is **our assumption**, from general knowledge, and none is fitted to anything. The evidence files of the rebuild say that shopping for school starts early (EC-009) and that August is above an ordinary month in shoe shops of the Canadian provinces (R6-013). They were read for the direction only.

| Number | Value |
| --- | --- |
| Styles for all year, one beside the other: casual, athletic, dress | 0.5 to 2, 0.2 to 2, 0.1 to 1 |
| Tops, bottoms, basics | 0.6 to 1.5, 0.5 to 1.5, 0.1 to 0.8 |
| At the height of the weeks before school: athletic, casual, bottoms, tops, children's goods | 1.2 to 2.2, 1 to 1.4, 1 to 1.4, 1 to 1.25, 1.8 to 3.5 times as many ask |
| Filed under nothing, filed wrong | 0 to 15 and 0 to 8 of 100 styles |
| Winter: West coast of the US, East, Toronto, Vancouver | 0 to 0.5, 0.1 to 0.9, 0.7 to 1, 0.3 to 0.6 |
| Seasonal styles for the cold: no winter, the hardest | 20 and 65 of 100 |
| How much a warm or cold day moves shoppers: no winter, the hardest | 0.4 and 1.6 times a middling shop |

**Question for a shop owner:** how many times an ordinary week is your best week before school?

## What was checked

- Each number does what this paper says, over up to 600 shops.
- `goods.py` and `place.py` now have tests of their own for the seasons and the weather. The price part has not: the integrator writes those tests with their change of it.
- 37 mistakes were planted in the four files, 9 of them in the change of `goods.py` below. The first tests missed nine, so tests were added. Now all are caught.
- **Tried on 32 shops** ([TRADES-CALENDAR.md](TRADES-CALENDAR.md), third column). Missed wishes, sales and closings stay the same beyond chance. School and the winters show up where they should.

## A fault in `goods.py`, corrected here

**Shoppers knew the coming winter.** The independent checker read it in the code; the size was measured here. Over 200 made-up years, how well boots sold from 20 August to 19 September went with how warm the winter from October to March turned out to be: −0.74, where 0 is no link and 1 or −1 a perfect one. For sandals in February and the coming summer it was 0.78.
A model could have learned that and would have looked better than it can be in a real shop.

Now a season begins early or late by the weather of the **30 days before it** (48 to 18 days before the usual start), and a warm or cold half-year shows only once it has begun: in full after 45 days, and gone 90 days after its end. Both links are gone, up to chance. The numbers are our assumption.
**Results of runs with `goods` on from before this change carry the fault.** With `goods` off nothing changes.

## What the runtime has to change to switch it on

1. A setting in `WorldOptions`, for instance `departments`, off by default. It needs `goods`, which knows the kind of a style.
2. `goods.kind_of`: for a style of the opening range, `lot < climate(seed, store).for_the_cold` in place of `lot < 0.5`.
3. `goods.goods_rule`: `weather` times `climate(seed, store).minds_it`.
4. `Goods.draws`: times `school_draw(seed, store, rule, department, today, for_children=...)`. `for_children` is true for a style whose sizes begin with `kids`, once `size_runs` is on.
5. `CatalogRow`: a field `department`, from `filed_under`. `""` means the clerk typed nothing.
6. The manifest, as hidden truth: `asdict` of both draws, and the true department of each style.

## Known limits

- **The mix of a warm place holds for later collections only with `when_the_trade_delivers`** ([TRADES-CALENDAR.md](TRADES-CALENDAR.md)). Without it a style is for the season in which it happens to come, and the mix drifts back towards half and half.
- One shop has one winter for good. There is no warming over the years.
- A basic, a dress shoe and a boot know no school.
